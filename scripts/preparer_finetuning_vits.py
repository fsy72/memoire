"""Prépare et valide les métadonnées du corpus pour une expérience VITS.

Le script lit les trois manifests finaux et écrit des fichiers ``nom_wav|texte``
compatibles avec un formateur Coqui TTS personnalisé. Il ne copie, ne déplace et
ne modifie aucun audio.

Exemple :
    python preparer_finetuning_vits.py
"""

from __future__ import annotations

import argparse
import csv
import json
import wave
from pathlib import Path


SPLITS = ("train", "validation", "test")


def load_manifest(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    required = {"fichier_audio", "texte", "duree_secondes"}
    fields = set(rows[0]) if rows else set()
    if not rows or not required.issubset(fields):
        raise ValueError(f"Manifeste invalide : {path}")
    return rows


def validate_audio(audio_path: Path) -> tuple[int, int, float]:
    with wave.open(str(audio_path), "rb") as sound:
        if sound.getcomptype() != "NONE":
            raise ValueError("WAV compressé")
        rate = sound.getframerate()
        channels = sound.getnchannels()
        duration = sound.getnframes() / rate
    return rate, channels, duration


def write_metadata(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as destination:
        for row in rows:
            # La transcription ne doit pas contenir de retour ligne ou séparateur.
            text = row["texte"].replace("\n", " ").replace("|", " ").strip()
            destination.write(f"{row['fichier_audio']}|{text}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifests-dir", type=Path, default=Path("corpus_prototype/manifests"))
    parser.add_argument("--audio-dir", type=Path, default=Path("corpus_prototype/audio"))
    parser.add_argument("--output-dir", type=Path, default=Path("corpus_prototype/fine_tuning"))
    args = parser.parse_args()

    manifests = {name: load_manifest(args.manifests_dir / f"{name}.csv") for name in SPLITS}
    all_names: set[str] = set()
    summary: dict[str, object] = {"splits": {}, "sample_rates_hz": [], "channels": []}
    text_characters: set[str] = set()
    for name, rows in manifests.items():
        duration_total = 0.0
        for row in rows:
            filename = row["fichier_audio"]
            if filename in all_names:
                raise ValueError(f"Audio présent dans plusieurs jeux : {filename}")
            all_names.add(filename)
            if not row["texte"].strip():
                raise ValueError(f"Transcription vide : {filename}")
            rate, channels, duration = validate_audio(args.audio_dir / filename)
            duration_total += duration
            summary["sample_rates_hz"].append(rate)
            summary["channels"].append(channels)
            text_characters.update(row["texte"].lower())
        summary["splits"][name] = {
            "extraits": len(rows),
            "duree_secondes": round(duration_total, 3),
            "duree_heures": round(duration_total / 3600, 3),
        }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in manifests.items():
        write_metadata(args.output_dir / f"metadata_{name}.txt", rows)
    summary["total_extraits"] = len(all_names)
    summary["caracteres_observes"] = "".join(sorted(text_characters))
    summary["sample_rates_hz"] = sorted(set(summary["sample_rates_hz"]))
    summary["channels"] = sorted(set(summary["channels"]))
    with (args.output_dir / "resume_preparation.json").open("w", encoding="utf-8") as destination:
        json.dump(summary, destination, ensure_ascii=False, indent=2)

    print(f"Métadonnées VITS créées dans : {args.output_dir}")
    print(f"Extraits vérifiés : {len(all_names)}")
    print(f"Fréquences : {summary['sample_rates_hz']} Hz | canaux : {summary['channels']}")
    for name in SPLITS:
        print(f"{name} : {summary['splits'][name]['extraits']} extraits")


if __name__ == "__main__":
    main()
