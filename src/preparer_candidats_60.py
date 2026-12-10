#!/usr/bin/env python3
"""Prepare des candidats de test, sans modifier le texte de leurs sources."""

from __future__ import annotations

import argparse
import csv
import random
import re
from pathlib import Path
from typing import Iterable


LONG_VOWEL = re.compile(r"aa|ee|ii|oo|uu|éé|óó|ëë|àà", re.IGNORECASE)
GEMINATION = re.compile(r"pp|bb|tt|dd|cc|jj|kk|gg|qq|mm|nn|ññ|ŋŋ|ll|rr|ww|yy", re.IGNORECASE)
PRENASAL = re.compile(r"mb|nd|nj|ng", re.IGNORECASE)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, default=Path("data/raw/wolbanking77/train.csv"))
    parser.add_argument("--test", type=Path, default=Path("data/raw/wolbanking77/test.csv"))
    parser.add_argument("--sortie", type=Path, default=Path("data/candidats_60_a_valider.csv"))
    parser.add_argument("--nb-wolbanking", type=int, default=45)
    parser.add_argument("--nb-vie-courante", type=int, default=15)
    parser.add_argument("--graine", type=int, default=42)
    return parser.parse_args()


def tags(texte: str) -> str:
    """Repere des phenomenes sans changer le texte exporte; validation humaine requise."""
    found: list[str] = []
    if LONG_VOWEL.search(texte):
        found.append("voyelle longue (auto)")
    if GEMINATION.search(texte):
        found.append("gemination (auto)")
    if PRENASAL.search(texte):
        found.append("prenasalisee (auto)")
    if "?" in texte:
        found.append("question (auto)")
    return "; ".join(found)


def word_count(texte: str) -> int:
    return len(texte.split())


def read_wolbanking(path: Path, split: str) -> Iterable[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as source_file:
        reader = csv.DictReader(source_file)
        required = {"input_wo", "input_fr", "label"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path}: colonnes absentes : {', '.join(sorted(missing))}")
        for row_number, row in enumerate(reader, start=2):
            # `input_wo` est recopie tel quel; strip sert seulement a ignorer une cellule vide.
            texte = row["input_wo"] or ""
            if not texte.strip():
                continue
            yield {
                "texte": texte,
                "traduction": row["input_fr"] or "",
                "source": f"WolBanking77/{split}.csv ligne {row_number}",
                "categorie": row["label"] or "",
            }


def select_candidates(rows: list[dict[str, str]], count: int, seed: int) -> list[dict[str, str]]:
    """Selectionne de maniere deterministe, en favorisant les labels et tags peu vus."""
    rng = random.Random(seed)
    remaining = list(rows)
    rng.shuffle(remaining)
    selected: list[dict[str, str]] = []
    label_counts: dict[str, int] = {}
    tag_counts: dict[str, int] = {}

    while remaining and len(selected) < count:
        def score(row: dict[str, str]) -> tuple[int, int]:
            row_tags = tags(row["texte"]).split("; ") if tags(row["texte"]) else []
            rarity = sum(10 - min(10, tag_counts.get(tag, 0)) for tag in row_tags)
            return (100 - min(100, label_counts.get(row["categorie"], 0) * 100) + rarity, -word_count(row["texte"]))

        best_index, best = max(enumerate(remaining), key=lambda item: score(item[1]))
        selected.append(best)
        label_counts[best["categorie"]] = label_counts.get(best["categorie"], 0) + 1
        for tag in tags(best["texte"]).split("; ") if tags(best["texte"]) else []:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
        remaining.pop(best_index)
    return selected


def main() -> int:
    args = parse_args()
    if args.nb_wolbanking < 0 or args.nb_vie_courante < 0:
        raise ValueError("Les effectifs doivent etre positifs ou nuls.")
    candidates = list(read_wolbanking(args.train, "train")) + list(read_wolbanking(args.test, "test"))
    selected = select_candidates(candidates, args.nb_wolbanking, args.graine)
    if len(selected) != args.nb_wolbanking:
        raise ValueError(f"Candidats WolBanking insuffisants : {len(selected)} / {args.nb_wolbanking}")

    fieldnames = [
        "id", "origine", "texte", "traduction", "categorie_source", "phenomenes_auto",
        "nb_mots", "source", "validation_locuteur_natif", "remarques",
    ]
    output_rows: list[dict[str, str]] = []
    for index, row in enumerate(selected, start=1):
        output_rows.append({
            "id": f"WB{index:03d}", "origine": "WolBanking77", "texte": row["texte"],
            "traduction": row["traduction"], "categorie_source": row["categorie"],
            "phenomenes_auto": tags(row["texte"]), "nb_mots": str(word_count(row["texte"])),
            "source": row["source"], "validation_locuteur_natif": "a_valider", "remarques": "",
        })
    for index in range(1, args.nb_vie_courante + 1):
        output_rows.append({
            "id": f"VC{index:03d}", "origine": "Vie courante (locuteur natif)", "texte": "",
            "traduction": "", "categorie_source": "", "phenomenes_auto": "",
            "nb_mots": "", "source": "A renseigner par le locuteur natif",
            "validation_locuteur_natif": "a_rediger_et_valider", "remarques": "",
        })

    args.sortie.parent.mkdir(parents=True, exist_ok=True)
    with args.sortie.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"Candidats WolBanking77 : {len(selected)}")
    print(f"Emplacements vie courante a rediger : {args.nb_vie_courante}")
    print(f"Total de lignes : {len(output_rows)}")
    print("Texte source : conserve sans normalisation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
