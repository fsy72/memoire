#!/usr/bin/env python3
"""Cree des copies audio normalisees pour l'ecoute, sans modifier les originaux."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import wave
from collections import Counter
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FFMPEG = (
    Path.home()
    / "AppData"
    / "Local"
    / "Programs"
    / "FFmpeg-9.1"
    / "bin"
    / "ffmpeg.exe"
)
TARGET_LUFS = -23.0
TARGET_TRUE_PEAK = -1.0
LOUDNESS_TOLERANCE = 0.2
TRUE_PEAK_TOLERANCE = 0.1
REQUIRED_COLUMNS = {
    "modele",
    "id",
    "chemin",
    "duree_secondes",
    "frequence_hz",
    "canaux",
    "sha256",
    "statut",
}
OUTPUT_COLUMNS = (
    "modele",
    "id",
    "chemin_original",
    "chemin_ecoute",
    "duree_secondes",
    "frequence_hz",
    "canaux",
    "cible_lufs",
    "plafond_dbtp",
    "lufs_entree",
    "true_peak_entree_dbtp",
    "lufs_ecoute",
    "true_peak_ecoute_dbtp",
    "mode_loudnorm",
    "correction_lineaire_db",
    "ffmpeg_version",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=PROJECT_ROOT / "data" / "manifest_audio.csv",
    )
    parser.add_argument(
        "--sortie",
        type=Path,
        default=PROJECT_ROOT / "audio_ecoute",
        help="Dossier neuf pour les copies normalisees et leur manifeste.",
    )
    parser.add_argument(
        "--ffmpeg",
        type=Path,
        help="Chemin de ffmpeg.exe (sinon recherche dans PATH puis AppData local).",
    )
    return parser.parse_args()


def resolve_project_path(path: Path) -> Path:
    return path.resolve() if path.is_absolute() else (PROJECT_ROOT / path).resolve()


def read_manifest(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as manifest_file:
        reader = csv.DictReader(manifest_file, skipinitialspace=True)
        if not reader.fieldnames:
            raise ValueError(f"Manifeste vide ou sans en-tete : {path}")
        columns = {name.strip(): name for name in reader.fieldnames}
        if len(columns) != len(reader.fieldnames):
            raise ValueError("Le manifeste contient des noms de colonnes ambigus.")
        missing = REQUIRED_COLUMNS - columns.keys()
        if missing:
            raise ValueError(f"Colonnes absentes du manifeste : {', '.join(sorted(missing))}")

        rows = []
        seen = set()
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"{path}, ligne {line_number} : trop de colonnes.")
            normalized = {
                name: (row.get(original_name) or "").strip()
                for name, original_name in columns.items()
            }
            key = (normalized["modele"], normalized["id"])
            if key in seen:
                raise ValueError(f"{path}, ligne {line_number} : cle modele/id dupliquee {key}.")
            seen.add(key)
            rows.append(normalized)
    if len(rows) != 120:
        raise ValueError(f"120 lignes audio attendues, {len(rows)} trouvees.")
    counts = Counter(row["modele"] for row in rows)
    if counts != Counter({"kiriku": 60, "oolel": 60}):
        raise ValueError(f"Repartition des modeles inattendue : {dict(counts)}")
    return rows


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as audio_file:
        for block in iter(lambda: audio_file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def wav_metadata(path: Path) -> tuple[float, int, int]:
    with wave.open(str(path), "rb") as wav_file:
        sample_rate = wav_file.getframerate()
        channels = wav_file.getnchannels()
        frames = wav_file.getnframes()
    if sample_rate <= 0 or frames <= 0:
        raise ValueError(f"Frequence ou nombre de trames nul : {path}")
    return frames / sample_rate, sample_rate, channels


def run_ffmpeg(command: list[str], description: str) -> str:
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    output = f"{result.stdout}\n{result.stderr}"
    if result.returncode:
        raise RuntimeError(
            f"{description} a echoue (code {result.returncode}) :\n{result.stderr[-3000:]}"
        )
    return output


def parse_loudnorm_stats(output: str, description: str) -> dict[str, str]:
    matches = re.findall(r'\{\s*"input_i".*?\}', output, flags=re.DOTALL)
    for candidate in reversed(matches):
        try:
            stats = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        required = ("input_i", "input_tp", "input_lra", "input_thresh")
        if all(key in stats for key in required):
            for key in required:
                value = float(stats[key])
                if not math.isfinite(value):
                    raise ValueError(f"Mesure loudnorm non finie ({key}) : {description}")
            return stats
    raise ValueError(f"Statistiques JSON loudnorm introuvables : {description}")


def measure_loudness(ffmpeg: Path, source: Path) -> dict[str, str]:
    filter_expression = (
        f"loudnorm=I={TARGET_LUFS:g}:TP={TARGET_TRUE_PEAK:g}:LRA=7:print_format=json"
    )
    output = run_ffmpeg(
        [
            str(ffmpeg),
            "-hide_banner",
            "-nostats",
            "-loglevel",
            "info",
            "-i",
            str(source),
            "-map",
            "0:a:0",
            "-af",
            filter_expression,
            "-f",
            "null",
            os.devnull,
        ],
        f"Mesure de {source}",
    )
    return parse_loudnorm_stats(output, str(source))


def normalize_copy(
    ffmpeg: Path,
    source: Path,
    destination: Path,
    input_stats: dict[str, str],
    correction_db: float,
) -> dict[str, str]:
    offset = TARGET_LUFS - float(input_stats["input_i"])
    loudnorm_filter = (
        f"loudnorm=I={TARGET_LUFS:g}:TP={TARGET_TRUE_PEAK:g}:LRA=7:"
        f"measured_I={input_stats['input_i']}:"
        f"measured_TP={input_stats['input_tp']}:"
        f"measured_LRA={input_stats['input_lra']}:"
        f"measured_thresh={input_stats['input_thresh']}:"
        f"offset={offset:.2f}:linear=true:print_format=json"
    )
    filter_expression = loudnorm_filter
    if abs(correction_db) >= 0.005:
        filter_expression += f",volume={correction_db:.2f}dB"
    output = run_ffmpeg(
        [
            str(ffmpeg),
            "-hide_banner",
            "-nostats",
            "-loglevel",
            "info",
            "-i",
            str(source),
            "-map",
            "0:a:0",
            "-af",
            filter_expression,
            "-ar",
            "22050",
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(destination),
        ],
        f"Normalisation de {source}",
    )
    return parse_loudnorm_stats(output, str(source))


def find_ffmpeg(requested_path: Path | None) -> Path:
    if requested_path:
        ffmpeg = requested_path.expanduser().resolve()
    else:
        executable = shutil.which("ffmpeg")
        ffmpeg = Path(executable) if executable else DEFAULT_FFMPEG
    if not ffmpeg.is_file():
        raise FileNotFoundError(
            f"ffmpeg.exe introuvable : {ffmpeg}. Fournir son chemin avec --ffmpeg."
        )
    return ffmpeg


def ffmpeg_version(ffmpeg: Path) -> str:
    output = run_ffmpeg([str(ffmpeg), "-hide_banner", "-version"], "Verification de FFmpeg")
    version = output.splitlines()[0].strip()
    filters = run_ffmpeg([str(ffmpeg), "-hide_banner", "-filters"], "Verification des filtres")
    if not re.search(r"\bloudnorm\b", filters):
        raise RuntimeError("Le binaire FFmpeg ne fournit pas le filtre loudnorm.")
    return version


def main() -> int:
    args = parse_args()
    manifest_path = resolve_project_path(args.manifest)
    output_root = resolve_project_path(args.sortie)
    ffmpeg = find_ffmpeg(args.ffmpeg)
    version = ffmpeg_version(ffmpeg)
    rows = read_manifest(manifest_path)

    try:
        output_root.relative_to(PROJECT_ROOT)
    except ValueError as error:
        raise ValueError("Le dossier de sortie doit rester dans le depot du projet.") from error
    if output_root == PROJECT_ROOT / "audio" or output_root == manifest_path:
        raise ValueError("Le dossier de sortie ne peut pas remplacer les originaux.")
    if output_root.exists():
        raise FileExistsError(f"Le dossier de sortie existe deja : {output_root}")

    staging = Path(
        tempfile.mkdtemp(prefix=f".{output_root.name}-staging-", dir=output_root.parent)
    )
    output_rows = []
    modes = Counter()
    try:
        for index, row in enumerate(rows, start=1):
            model = row["modele"]
            audio_id = row["id"]
            if model not in {"kiriku", "oolel"} or not re.fullmatch(r"[A-Za-z0-9_-]+", audio_id):
                raise ValueError(f"Modele ou identifiant invalide : {model}/{audio_id}")
            if row["statut"] != "ok":
                raise ValueError(f"Audio non valide dans le manifeste : {model}/{audio_id}")

            relative_source = Path(row["chemin"])
            source = (PROJECT_ROOT / relative_source).resolve()
            try:
                source.relative_to(PROJECT_ROOT)
            except ValueError as error:
                raise ValueError(f"Chemin audio hors du depot : {row['chemin']}") from error
            if not source.is_file():
                raise FileNotFoundError(f"Audio source introuvable : {source}")
            original_hash = sha256(source)
            if original_hash != row["sha256"].upper():
                raise ValueError(f"SHA-256 different du manifeste : {model}/{audio_id}")
            original_duration, sample_rate, channels = wav_metadata(source)
            if sample_rate != 22050 or channels != 1:
                raise ValueError(
                    f"Format source inattendu pour {model}/{audio_id} : "
                    f"{sample_rate} Hz, {channels} canal(aux)."
                )
            manifest_duration = float(row["duree_secondes"])
            if abs(original_duration - manifest_duration) > 1 / sample_rate:
                raise ValueError(f"Duree WAV differente du manifeste : {model}/{audio_id}")

            input_stats = measure_loudness(ffmpeg, source)
            destination = staging / model / f"{audio_id}.wav"
            destination.parent.mkdir(parents=True, exist_ok=True)
            correction_db = 0.0
            pass_stats = {}
            for attempt in range(3):
                candidate = destination.with_name(
                    f".{audio_id}.normalisation-{attempt + 1}.wav"
                )
                pass_stats = normalize_copy(
                    ffmpeg, source, candidate, input_stats, correction_db
                )
                output_duration, output_rate, output_channels = wav_metadata(candidate)
                if output_rate != sample_rate or output_channels != channels:
                    raise ValueError(f"Format modifie pour {model}/{audio_id}.")
                if abs(output_duration - original_duration) > 1 / sample_rate:
                    raise ValueError(f"Duree modifiee pour {model}/{audio_id}.")

                verified_stats = measure_loudness(ffmpeg, candidate)
                output_lufs = float(verified_stats["input_i"])
                output_peak = float(verified_stats["input_tp"])
                if output_peak > TARGET_TRUE_PEAK + TRUE_PEAK_TOLERANCE:
                    raise ValueError(
                        f"{model}/{audio_id} : true peak {output_peak:.2f} dBTP, "
                        f"au-dessus du plafond tolere."
                    )
                if abs(output_lufs - TARGET_LUFS) <= LOUDNESS_TOLERANCE:
                    os.replace(candidate, destination)
                    break
                candidate.unlink()
                if attempt == 2:
                    raise ValueError(
                        f"{model}/{audio_id} : loudness mesure {output_lufs:.2f} LUFS, "
                        f"hors tolerance de {LOUDNESS_TOLERANCE:.1f} LU apres correction."
                    )
                correction_db += TARGET_LUFS - output_lufs
            else:
                raise RuntimeError(f"Normalisation non terminee pour {model}/{audio_id}.")

            if sha256(source) != original_hash:
                raise RuntimeError(f"L'original a change pendant le traitement : {source}")

            modes[pass_stats.get("normalization_type", "inconnu")] += 1
            output_rows.append(
                {
                    "modele": model,
                    "id": audio_id,
                    "chemin_original": relative_source.as_posix(),
                    "chemin_ecoute": (output_root / model / f"{audio_id}.wav")
                    .relative_to(PROJECT_ROOT)
                    .as_posix(),
                    "duree_secondes": f"{output_duration:.6f}",
                    "frequence_hz": str(output_rate),
                    "canaux": str(output_channels),
                    "cible_lufs": f"{TARGET_LUFS:.1f}",
                    "plafond_dbtp": f"{TARGET_TRUE_PEAK:.1f}",
                    "lufs_entree": input_stats["input_i"],
                    "true_peak_entree_dbtp": input_stats["input_tp"],
                    "lufs_ecoute": f"{output_lufs:.2f}",
                    "true_peak_ecoute_dbtp": f"{output_peak:.2f}",
                    "mode_loudnorm": pass_stats.get("normalization_type", "inconnu"),
                    "correction_lineaire_db": f"{correction_db:.2f}",
                    "ffmpeg_version": version,
                }
            )
            print(f"{index}/{len(rows)} - {model}/{audio_id} : {output_lufs:.2f} LUFS")

        staged_manifest = staging / "manifest_ecoute.csv"
        with staged_manifest.open("w", encoding="utf-8", newline="") as manifest_file:
            writer = csv.DictWriter(manifest_file, fieldnames=OUTPUT_COLUMNS)
            writer.writeheader()
            writer.writerows(output_rows)
        if output_root.exists():
            raise FileExistsError(f"Le dossier de sortie a ete cree pendant le traitement : {output_root}")
        os.replace(staging, output_root)
    except Exception:
        if staging.exists():
            shutil.rmtree(staging)
        raise

    print(f"Copies normalisees : {len(output_rows)}")
    print(f"Modes loudnorm : {dict(modes)}")
    print(f"Manifeste de verification : {output_root / 'manifest_ecoute.csv'}")
    print(f"Dossier de sortie : {output_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
