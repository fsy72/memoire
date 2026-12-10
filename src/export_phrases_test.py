#!/usr/bin/env python3
"""Exporte les phrases TTS depuis le classeur source, sans les normaliser."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Any
import unicodedata

from openpyxl import load_workbook


REQUIRED_HEADERS = {
    "id": "id",
    "phenomenes": "phenomenes",
    "texte wolof": "texte",
    "traduction de reference": "traduction",
    "nb de mots": "longueur",
    "validation locuteur natif": "validation",
}
VALIDATION_VALUES = {"1", "o", "oui", "true", "vrai", "valide", "validé", "validated"}


def as_text(value: Any) -> str:
    """Convertit une cellule en texte pour le CSV sans toucher au texte wolof."""
    if value is None:
        return ""
    return str(value)


def header_key(value: Any) -> str:
    """Normalise seulement les en-tetes pour les reconnaitre, jamais les donnees."""
    text = as_text(value).split("(", maxsplit=1)[0].strip()
    decomposed = unicodedata.normalize("NFKD", text)
    without_accents = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(without_accents.casefold().split())


def is_native_validated(value: Any) -> bool:
    """Interprete uniquement l'indicateur de validation, sans modifier son export."""
    return as_text(value).strip().casefold() in VALIDATION_VALUES


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        default=Path("data/Jeu_de_phrases_test_TTS_wolof.xlsx"),
        help="Classeur Excel source (defaut : data/Jeu_de_phrases_test_TTS_wolof.xlsx).",
    )
    parser.add_argument(
        "--sortie",
        type=Path,
        default=Path("data/phrases_test.csv"),
        help="CSV UTF-8 de sortie (defaut : data/phrases_test.csv).",
    )
    parser.add_argument(
        "--seulement_validees",
        action="store_true",
        help="Exporte seulement les lignes dont l'indicateur de validation est reconnu comme positif.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.source.is_file():
        raise FileNotFoundError(f"Classeur introuvable : {args.source}")

    workbook = load_workbook(args.source, read_only=True, data_only=True)
    if "Phrases" not in workbook.sheetnames:
        raise ValueError("Feuille requise absente : 'Phrases'")
    sheet = workbook["Phrases"]

    rows = sheet.iter_rows(values_only=True)
    try:
        headers = next(rows)
    except StopIteration as error:
        raise ValueError("La feuille 'Phrases' est vide.") from error

    indexed_headers = {header_key(value): index for index, value in enumerate(headers)}
    missing_headers = [header for header in REQUIRED_HEADERS if header not in indexed_headers]
    if missing_headers:
        raise ValueError(f"Colonnes requises absentes : {', '.join(missing_headers)}")

    exported: list[dict[str, str]] = []
    ignored_empty_text = 0
    ignored_not_validated = 0
    for excel_row_number, row in enumerate(rows, start=2):
        source = {
            output_name: row[indexed_headers[header]] if indexed_headers[header] < len(row) else None
            for header, output_name in REQUIRED_HEADERS.items()
        }
        # La verification utilise strip uniquement pour detecter une cellule vide; la valeur exportee reste intacte.
        if not as_text(source["texte"]).strip():
            ignored_empty_text += 1
            continue
        if args.seulement_validees and not is_native_validated(source["validation"]):
            ignored_not_validated += 1
            continue
        exported.append({name: as_text(value) for name, value in source.items()})

    args.sortie.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["id", "texte", "traduction", "phenomenes", "longueur", "validation"]
    with args.sortie.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(exported)

    print(f"Source : {args.source}")
    print(f"Lignes exportees : {len(exported)}")
    print(f"Lignes ignorees (texte vide) : {ignored_empty_text}")
    if args.seulement_validees:
        print(f"Lignes ignorees (validation non positive) : {ignored_not_validated}")
    print("Normalisation du texte wolof : desactivee")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
