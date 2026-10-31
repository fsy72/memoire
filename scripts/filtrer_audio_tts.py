"""Contrôle qualité automatique d'un corpus WAV pour l'entraînement TTS.

Le script ne modifie jamais les fichiers audio. Il mesure des indicateurs
techniques simples, écrit un rapport CSV détaillé et produit un manifeste ne
contenant que les extraits acceptés. Les décisions nécessitant une écoute
(prononciation, bruit léger, naturel de la voix) restent humaines.

Exemple :
    python filtrer_audio_tts.py --manifest corpus_prototype/manifest.csv

Les seuils par défaut conviennent à un premier filtrage prudent de courts
énoncés TTS. Documentez et, si besoin, adaptez-les avant une expérience finale.
"""

from __future__ import annotations

import argparse
import audioop
import csv
import math
import sys
import wave
from array import array
from pathlib import Path


def dbfs(value: float) -> float:
    """Convertit une amplitude normalisée en dBFS, sans erreur pour le zéro."""
    return -120.0 if value <= 0 else 20.0 * math.log10(value)


def pcm_samples(raw: bytes, sample_width: int) -> array:
    """Retourne des échantillons PCM signés. Les WAV 24 bits sont étendus en 32 bits."""
    if sample_width == 1:
        values = array("b", (byte - 128 for byte in raw))
    elif sample_width == 2:
        values = array("h")
        values.frombytes(raw)
    elif sample_width == 3:
        values = array("i")
        for index in range(0, len(raw), 3):
            value = int.from_bytes(raw[index:index + 3], "little", signed=False)
            values.append(value - (1 << 24) if value & (1 << 23) else value)
    elif sample_width == 4:
        values = array("i")
        values.frombytes(raw)
    else:
        raise ValueError(f"Largeur PCM non prise en charge : {sample_width} octet(s)")
    if sys.byteorder != "little" and sample_width in (2, 4):
        values.byteswap()
    return values


def inspect_wav(path: Path, silence_threshold_dbfs: float, window_ms: int) -> dict[str, float | int]:
    """Calcule durée, niveau, écrêtage et proportion de fenêtres silencieuses."""
    with wave.open(str(path), "rb") as sound:
        channels = sound.getnchannels()
        sample_width = sound.getsampwidth()
        sample_rate = sound.getframerate()
        frames = sound.getnframes()
        compression = sound.getcomptype()
        raw = sound.readframes(frames)

    if compression != "NONE":
        raise ValueError(f"Compression WAV non prise en charge : {compression}")
    if not raw:
        raise ValueError("Fichier WAV vide")

    full_scale = float((1 << (8 * sample_width - 1)) - 1)
    peak = audioop.max(raw, sample_width) / full_scale
    rms = audioop.rms(raw, sample_width) / full_scale
    # Le parcours échantillon par échantillon n'est nécessaire que si le pic est
    # déjà proche du maximum numérique ; cela garde l'analyse rapide sur un grand corpus.
    clipped = 0.0
    if peak >= 0.999:
        samples = pcm_samples(raw, sample_width)
        clipped = sum(abs(sample) / full_scale >= 0.999 for sample in samples) / len(samples)

    frames_per_window = max(1, round(sample_rate * window_ms / 1000))
    bytes_per_window = frames_per_window * channels * sample_width
    silent_windows = 0
    window_count = 0
    for start in range(0, len(raw), bytes_per_window):
        window = raw[start:start + bytes_per_window]
        window_rms = audioop.rms(window, sample_width) / full_scale
        silent_windows += dbfs(window_rms) < silence_threshold_dbfs
        window_count += 1

    return {
        "duree_secondes_reelle": frames / sample_rate,
        "frequence_echantillonnage_hz": sample_rate,
        "canaux": channels,
        "largeur_echantillon_bits": sample_width * 8,
        "pic_dbfs": dbfs(peak),
        "rms_dbfs": dbfs(rms),
        "taux_ecretage": clipped,
        "taux_silence": silent_windows / window_count,
    }


def quality_reasons(metrics: dict[str, float | int], args: argparse.Namespace) -> list[str]:
    """Retourne les règles objectives qui excluent un extrait."""
    reasons: list[str] = []
    if not args.min_duration <= metrics["duree_secondes_reelle"] <= args.max_duration:
        reasons.append("duree_hors_plage")
    if metrics["frequence_echantillonnage_hz"] < args.min_sample_rate:
        reasons.append("frequence_echantillonnage_trop_basse")
    if args.require_mono and metrics["canaux"] != 1:
        reasons.append("audio_non_mono")
    if metrics["rms_dbfs"] < args.min_rms_dbfs:
        reasons.append("niveau_moyen_trop_faible")
    if metrics["taux_ecretage"] > args.max_clipping_ratio:
        reasons.append("ecretage_excessif")
    if metrics["taux_silence"] > args.max_silence_ratio:
        reasons.append("trop_de_silence")
    return reasons


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("corpus_prototype/manifest.csv"))
    parser.add_argument("--audio-dir", type=Path, default=None)
    parser.add_argument("--report", type=Path, default=Path("corpus_prototype/rapport_qualite_audio.csv"))
    parser.add_argument("--filtered-manifest", type=Path, default=Path("corpus_prototype/manifest_filtre.csv"))
    parser.add_argument("--min-duration", type=float, default=0.8)
    parser.add_argument("--max-duration", type=float, default=15.0)
    parser.add_argument("--min-sample-rate", type=int, default=16_000)
    parser.add_argument("--require-mono", action="store_true", help="Refuse les WAV stéréo ou multicanaux.")
    parser.add_argument("--min-rms-dbfs", type=float, default=-45.0)
    parser.add_argument("--max-clipping-ratio", type=float, default=0.005)
    parser.add_argument("--silence-threshold-dbfs", type=float, default=-45.0)
    parser.add_argument("--max-silence-ratio", type=float, default=0.70,
                        help="Part maximale de fenêtres silencieuses avant signalement (défaut : 0.70).")
    parser.add_argument("--window-ms", type=int, default=20)
    args = parser.parse_args()

    if args.min_duration <= 0 or args.max_duration <= args.min_duration:
        parser.error("La durée maximale doit être supérieure à la durée minimale.")
    if not 0 <= args.max_clipping_ratio <= 1 or not 0 <= args.max_silence_ratio <= 1:
        parser.error("Les taux doivent être compris entre 0 et 1.")
    if args.window_ms <= 0:
        parser.error("--window-ms doit être strictement positif.")

    audio_dir = args.audio_dir or args.manifest.parent / "audio"
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.filtered_manifest.parent.mkdir(parents=True, exist_ok=True)

    with args.manifest.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        rows = list(reader)
        manifest_fields = set(reader.fieldnames or [])
    if not rows:
        raise ValueError("Le manifeste ne contient aucune ligne.")
    required = {"fichier_audio", "texte", "duree_secondes"}
    if not required.issubset(manifest_fields):
        raise ValueError(f"Colonnes requises absentes : {', '.join(sorted(required))}")

    report_rows: list[dict[str, str | float | int]] = []
    accepted_rows: list[dict[str, str]] = []
    for row in rows:
        filename = row["fichier_audio"]
        audio_path = audio_dir / filename
        result: dict[str, str | float | int] = {"fichier_audio": filename, "texte": row["texte"]}
        try:
            metrics = inspect_wav(audio_path, args.silence_threshold_dbfs, args.window_ms)
            reasons = quality_reasons(metrics, args)
            result.update(metrics)
            result["statut"] = "accepte" if not reasons else "a_revoir"
            result["motifs"] = ";".join(reasons)
            if not reasons:
                accepted_rows.append(row)
        except (FileNotFoundError, EOFError, ValueError, wave.Error) as error:
            result["statut"] = "a_revoir"
            result["motifs"] = f"erreur_lecture: {error}"
        report_rows.append(result)

    report_fields = [
        "fichier_audio", "texte", "duree_secondes_reelle", "frequence_echantillonnage_hz",
        "canaux", "largeur_echantillon_bits", "pic_dbfs", "rms_dbfs", "taux_ecretage",
        "taux_silence", "statut", "motifs",
    ]
    with args.report.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=report_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(report_rows)
    with args.filtered_manifest.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=["fichier_audio", "texte", "duree_secondes"])
        writer.writeheader()
        writer.writerows(accepted_rows)

    rejected = len(rows) - len(accepted_rows)
    print(f"Analysés : {len(rows)} | acceptés : {len(accepted_rows)} | à revoir : {rejected}")
    print(f"Rapport : {args.report}")
    print(f"Manifeste filtré : {args.filtered_manifest}")


if __name__ == "__main__":
    main()
