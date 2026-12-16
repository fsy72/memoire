#!/usr/bin/env python3
"""Cree le manifeste audio sans appeler les modeles TTS."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import wave
from pathlib import Path


MODELS = ("kiriku", "oolel")
FIELDNAMES = [
    "modele", "id", "texte", "chemin", "duree_secondes", "frequence_hz", "canaux",
    "temps_generation_secondes", "facteur_temps_reel", "parametres", "voix_reference",
    "sha256", "statut", "erreur",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phrases", type=Path, default=Path("data/candidats_60_a_valider.csv"))
    parser.add_argument("--audio", type=Path, default=Path("audio"))
    parser.add_argument("--reference-oolel", type=Path, default=Path("data/reference_voice_oolel.json"))
    parser.add_argument("--sortie", type=Path, default=Path("data/manifest_audio.csv"))
    return parser.parse_args()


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
        raise ValueError("frequence ou nombre de trames nul")
    return frames / sample_rate, sample_rate, channels


def model_parameters(model: str) -> str:
    if model == "kiriku":
        return json.dumps({"length_scale": 1.0, "noise_scale": 0.667}, ensure_ascii=False, sort_keys=True)
    return json.dumps({"cfg_weight": 0.5, "exaggeration": 0.2, "temperature": 0.3}, ensure_ascii=False, sort_keys=True)


def main() -> int:
    args = parse_args()
    with args.phrases.open("r", encoding="utf-8", newline="") as phrases_file:
        phrases = list(csv.DictReader(phrases_file))
    if not phrases:
        raise ValueError("Aucune phrase dans le CSV source.")
    for row in phrases:
        if not row.get("id") or not row.get("texte"):
            raise ValueError("Chaque phrase doit contenir un id et un texte.")

    reference = json.loads(args.reference_oolel.read_text(encoding="utf-8"))
    ref_label = f"{Path(reference['path']).name}; sha256={reference['sha256']}"
    rows: list[dict[str, str]] = []
    failures = 0

    for model in MODELS:
        for phrase in phrases:
            audio_path = args.audio / model / f"{phrase['id']}.wav"
            row = {
                "modele": model,
                "id": phrase["id"],
                "texte": phrase["texte"],
                "chemin": audio_path.as_posix(),
                "duree_secondes": "",
                "frequence_hz": "",
                "canaux": "",
                # Le site ne conserve pas ces valeurs dans les WAV telecharges.
                "temps_generation_secondes": "",
                "facteur_temps_reel": "",
                "parametres": model_parameters(model),
                "voix_reference": "" if model == "kiriku" else ref_label,
                "sha256": "",
                "statut": "ok",
                "erreur": "",
            }
            if not audio_path.is_file():
                row["statut"] = "erreur"
                row["erreur"] = "fichier WAV absent"
                failures += 1
            else:
                try:
                    duration, sample_rate, channels = wav_metadata(audio_path)
                    row["duree_secondes"] = f"{duration:.6f}"
                    row["frequence_hz"] = str(sample_rate)
                    row["canaux"] = str(channels)
                    row["sha256"] = sha256(audio_path)
                except (wave.Error, OSError, ValueError) as error:
                    row["statut"] = "erreur"
                    row["erreur"] = str(error)
                    failures += 1
            rows.append(row)

    args.sortie.parent.mkdir(parents=True, exist_ok=True)
    with args.sortie.open("w", encoding="utf-8", newline="") as manifest_file:
        writer = csv.DictWriter(manifest_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Lignes ecrites : {len(rows)}")
    print(f"Fichiers en erreur : {failures}")
    print("Temps de generation et facteur temps reel : non enregistres par le site")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
