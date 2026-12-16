#!/usr/bin/env python3
"""Calcule le facteur temps reel a partir des temps de generation du manifeste."""

from __future__ import annotations

import argparse
import csv
import math
import os
import tempfile
from pathlib import Path


REQUIRED_COLUMNS = (
    "duree_secondes",
    "temps_generation_secondes",
    "facteur_temps_reel",
)
GENERATION_TIME_COLUMNS = ("modele", "id", "temps_generation_secondes")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("../data/manifest_audio.csv"))
    parser.add_argument(
        "--temps-generation",
        type=Path,
        help="CSV optionnel avec les colonnes modele,id,temps_generation_secondes.",
    )
    parser.add_argument(
        "--sortie",
        type=Path,
        help="Manifeste de sortie (par defaut: <nom>_avec_rtf.csv, sans ecraser l'original).",
    )
    parser.add_argument(
        "--in-place",
        action="store_true",
        help="Met a jour le manifeste source au lieu de creer une copie.",
    )
    args = parser.parse_args()
    if args.in_place and args.sortie:
        parser.error("--in-place et --sortie ne peuvent pas etre utilises ensemble.")
    if not args.sortie and not args.in_place:
        args.sortie = args.manifest.with_name(f"{args.manifest.stem}_avec_rtf{args.manifest.suffix}")
    return args


def read_generation_times(path: Path) -> dict[tuple[str, str], str]:
    with path.open("r", encoding="utf-8-sig", newline="") as times_file:
        reader = csv.DictReader(times_file)
        if not reader.fieldnames:
            raise ValueError(f"Le fichier des temps est vide ou sans en-tete : {path}")
        missing_columns = [column for column in GENERATION_TIME_COLUMNS if column not in reader.fieldnames]
        if missing_columns:
            raise ValueError(f"Colonnes absentes du fichier des temps : {', '.join(missing_columns)}")
        times: dict[tuple[str, str], str] = {}
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"{path}, ligne {line_number} : nombre de colonnes inattendu.")
            key = ((row.get("modele") or "").strip(), (row.get("id") or "").strip())
            if not all(key):
                raise ValueError(f"{path}, ligne {line_number} : modele et id sont requis.")
            if key in times:
                raise ValueError(f"{path}, ligne {line_number} : temps duplique pour {key[0]}/{key[1]}.")
            times[key] = row.get("temps_generation_secondes") or ""
    return times


def real_time_factor(generation_time: str, audio_duration: float) -> str:
    if not generation_time.strip():
        return ""
    generation_seconds = float(generation_time)
    if not math.isfinite(generation_seconds) or generation_seconds <= 0:
        raise ValueError("le temps de generation doit etre un nombre fini positif")
    if not math.isfinite(audio_duration) or audio_duration <= 0:
        raise ValueError("la duree audio doit etre un nombre fini positif")
    return f"{generation_seconds / audio_duration:.6f}"


def update_manifest(
    manifest_path: Path,
    output_path: Path,
    generation_times: dict[tuple[str, str], str] | None = None,
) -> tuple[int, int]:
    with manifest_path.open("r", encoding="utf-8-sig", newline="") as manifest_file:
        reader = csv.DictReader(manifest_file, skipinitialspace=True)
        fieldnames = reader.fieldnames
        if not fieldnames:
            raise ValueError(f"Le manifeste est vide ou sans en-tete : {manifest_path}")
        columns = {column.strip(): column for column in fieldnames}
        if len(columns) != len(fieldnames):
            raise ValueError("Le manifeste contient des noms de colonnes ambigus.")
        missing_columns = [column for column in REQUIRED_COLUMNS if column not in columns]
        if missing_columns:
            raise ValueError(f"Colonnes absentes du manifeste : {', '.join(missing_columns)}")
        if generation_times is not None:
            missing_key_columns = [
                column for column in ("modele", "id") if column not in columns
            ]
            if missing_key_columns:
                raise ValueError(
                    f"Colonnes absentes du manifeste pour faire la correspondance : "
                    f"{', '.join(missing_key_columns)}"
                )
        rows = list(reader)

    if generation_times is not None:
        manifest_keys = {
            (
                (row.get(columns["modele"]) or "").strip(),
                (row.get(columns["id"]) or "").strip(),
            )
            for row in rows
        }
        unmatched_keys = set(generation_times) - manifest_keys
        if unmatched_keys:
            examples = ", ".join(
                f"{model}/{sample_id}" for model, sample_id in sorted(unmatched_keys)[:5]
            )
            raise ValueError(f"Entrees de temps absentes du manifeste : {examples}")

    calculated = 0
    missing_generation_times = 0
    for line_number, row in enumerate(rows, start=2):
        if None in row:
            raise ValueError(f"Ligne {line_number} : nombre de colonnes inattendu.")
        generation_time = row.get(columns["temps_generation_secondes"]) or ""
        if generation_times is not None:
            key = (
                (row.get(columns["modele"]) or "").strip(),
                (row.get(columns["id"]) or "").strip(),
            )
            generation_time = generation_times.get(key, "")
        try:
            duration_value = row.get(columns["duree_secondes"]) or ""
            duration = float(duration_value) if generation_time.strip() else 0
            factor = real_time_factor(generation_time, duration)
            row[columns["facteur_temps_reel"]] = factor
        except ValueError as error:
            raise ValueError(f"Ligne {line_number} : {error}") from error
        if factor:
            calculated += 1
        else:
            missing_generation_times += 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=output_path.parent,
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            writer = csv.DictWriter(temporary_file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        os.replace(temporary_path, output_path)
        temporary_path = None
    finally:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()

    return calculated, missing_generation_times


def main() -> int:
    args = parse_args()
    output_path = args.manifest if args.in_place else args.sortie
    generation_times = (
        read_generation_times(args.temps_generation) if args.temps_generation else None
    )
    calculated, missing_times = update_manifest(
        args.manifest, output_path, generation_times
    )
    print(f"Facteurs calcules : {calculated}")
    print(f"Lignes sans temps de generation (facteur laisse vide) : {missing_times}")
    print(f"Manifeste ecrit : {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
