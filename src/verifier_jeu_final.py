#!/usr/bin/env python3
"""Bloque la generation tant que le jeu de 60 phrases n'est pas complet et valide."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


EXPECTED_COUNT = 60
REQUIRED_COLUMNS = {
    "id", "origine", "texte", "traduction", "categorie_source", "phenomenes_auto",
    "nb_mots", "source", "validation_locuteur_natif", "remarques",
}
VALID_STATUSES = {"valide", "validé", "validee", "validée", "oui", "1", "true"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--phrases", type=Path, default=Path("../data/candidats_60_a_valider.csv"),
        help="CSV a verifier (defaut : ../data/candidats_60_a_valider.csv).",
    )
    return parser.parse_args()


def is_validated(value: str) -> bool:
    return value.strip().casefold() in VALID_STATUSES


def main() -> int:
    args = parse_args()
    with args.phrases.open("r", encoding="utf-8", newline="") as source_file:
        reader = csv.DictReader(source_file)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            print(f"ECHEC: colonnes absentes : {', '.join(sorted(missing))}", file=sys.stderr)
            return 2
        rows = list(reader)

    errors: list[str] = []
    if len(rows) != EXPECTED_COUNT:
        errors.append(f"{len(rows)} lignes; {EXPECTED_COUNT} requises")
    ids = [row["id"].strip() for row in rows]
    if len(set(ids)) != len(ids) or any(not value for value in ids):
        errors.append("identifiants vides ou non uniques")
    empty_text_ids = [row["id"] for row in rows if not row["texte"].strip()]
    if empty_text_ids:
        errors.append(f"texte absent : {', '.join(empty_text_ids)}")
    unvalidated_ids = [row["id"] for row in rows if not is_validated(row["validation_locuteur_natif"])]
    if unvalidated_ids:
        errors.append(f"validation native absente/non positive : {', '.join(unvalidated_ids)}")
    missing_source_ids = [row["id"] for row in rows if not row["source"].strip()]
    if missing_source_ids:
        errors.append(f"source absente : {', '.join(missing_source_ids)}")

    if errors:
        print("JEU FINAL BLOQUE — generation interdite.", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"Jeu final valide : {len(rows)} phrases, textes et validations presentes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
