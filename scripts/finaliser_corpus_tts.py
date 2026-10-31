"""Finalise le corpus TTS après la revue humaine et crée des jeux reproductibles.

Les fichiers marqués ``a_corriger`` sont exclus par défaut : ils ne doivent
être réintégrés qu'après une correction réelle de leur WAV et une nouvelle
vérification. Le script ne modifie aucun audio source.

Exemple :
    python finaliser_corpus_tts.py --seed 20261031
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
from pathlib import Path


ALIASES = {
    "garder": "garder",
    "gaerder": "garder",
    "garedr": "garder",
    "exclure": "exclure",
    "a_corriger": "a_corriger",
}
FIELDS = ["fichier_audio", "texte", "duree_secondes"]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def normalized_text(text: str) -> str:
    """Clé légère pour empêcher la même phrase d'être dans deux jeux."""
    return " ".join(re.findall(r"[\wÀ-ÖØ-öø-ÿÑñŊŋËëÓó]+", text.lower()))


def split_by_text(rows: list[dict[str, str]], seed: int) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    """Sépare le corpus en gardant chaque transcription identique dans un seul jeu."""
    groups: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        groups.setdefault(normalized_text(row["texte"]), []).append(row)

    def group_key(text: str) -> str:
        return hashlib.sha256(f"{seed}:{text}".encode("utf-8")).hexdigest()

    total = len(rows)
    targets = {"train": round(total * 0.80), "validation": round(total * 0.10)}
    targets["test"] = total - targets["train"] - targets["validation"]
    splits: dict[str, list[dict[str, str]]] = {name: [] for name in targets}
    priority = {"train": 0, "validation": 1, "test": 2}
    for _, group in sorted(groups.items(), key=lambda item: group_key(item[0])):
        # On remplit d'abord le jeu ayant le plus de places restantes. Une phrase
        # répétée reste donc dans le même jeu, même si cela crée un léger écart.
        destination = max(
            splits,
            key=lambda name: (targets[name] - len(splits[name]), -priority[name]),
        )
        splits[destination].extend(group)
    return splits["train"], splits["validation"], splits["test"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("corpus_prototype/manifest.csv"))
    parser.add_argument("--auto-filtered-manifest", type=Path,
                        default=Path("corpus_prototype/manifest_filtre.csv"))
    parser.add_argument("--review", type=Path, default=Path("corpus_prototype/revue_audio_a_faire.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("corpus_prototype/manifests"))
    parser.add_argument("--seed", type=int, default=20261031)
    parser.add_argument("--include-a-corriger", action="store_true",
                        help="Inclut les fichiers marqués a_corriger, uniquement après correction effective.")
    args = parser.parse_args()

    master_rows = read_csv(args.manifest)
    auto_rows = read_csv(args.auto_filtered_manifest)
    review_rows = read_csv(args.review)
    master_by_name = {row["fichier_audio"]: row for row in master_rows}
    auto_names = {row["fichier_audio"] for row in auto_rows}

    review_by_name: dict[str, str] = {}
    normalizations: list[tuple[str, str, str]] = []
    for row in review_rows:
        filename = row["fichier_audio"]
        raw_decision = row.get("decision_humaine", "").strip().lower()
        if filename not in master_by_name:
            raise ValueError(f"Audio de revue absent du manifeste principal : {filename}")
        if raw_decision not in ALIASES:
            raise ValueError(f"Décision inconnue pour {filename} : {raw_decision!r}")
        decision = ALIASES[raw_decision]
        review_by_name[filename] = decision
        if decision != raw_decision:
            normalizations.append((filename, raw_decision, decision))

    reviewed_names = set(review_by_name)
    overlap = auto_names & reviewed_names
    if overlap:
        raise ValueError("Un audio apparaît à la fois accepté automatiquement et dans la revue : " + ", ".join(sorted(overlap)))

    kept_review = {name for name, decision in review_by_name.items() if decision == "garder"}
    pending_review = {name for name, decision in review_by_name.items() if decision == "a_corriger"}
    if args.include_a_corriger:
        kept_review |= pending_review
    final_names = auto_names | kept_review
    final_rows = [row for row in master_rows if row["fichier_audio"] in final_names]

    if len(final_rows) != len(final_names):
        raise ValueError("Le manifeste final contiendrait des doublons de noms audio.")
    total = len(final_rows)
    train, validation, test = split_by_text(final_rows, args.seed)

    write_csv(args.output_dir / "manifest_final.csv", final_rows)
    write_csv(args.output_dir / "train.csv", train)
    write_csv(args.output_dir / "validation.csv", validation)
    write_csv(args.output_dir / "test.csv", test)

    report_path = args.output_dir / "rapport_finalisation.txt"
    with report_path.open("w", encoding="utf-8") as report:
        report.write("Finalisation du corpus TTS wolof\n")
        report.write(f"Graine de séparation : {args.seed}\n")
        report.write(f"Acceptés automatiquement : {len(auto_names)}\n")
        report.write(f"Ajoutés après revue : {len(kept_review)}\n")
        report.write(f"Exclus après revue : {sum(v == 'exclure' for v in review_by_name.values())}\n")
        report.write(f"En attente de correction : {len(pending_review)}\n")
        report.write(f"Total final : {total}\n")
        report.write(f"Entraînement : {len(train)}\n")
        report.write(f"Validation : {len(validation)}\n")
        report.write(f"Test : {len(test)}\n")
        if normalizations:
            report.write("\nDécisions normalisées :\n")
            for filename, original, normalized in normalizations:
                report.write(f"- {filename}: {original} -> {normalized}\n")

    print(f"Corpus final : {total} extraits")
    print(f"Entraînement : {len(train)} | validation : {len(validation)} | test : {len(test)}")
    print(f"Manifests : {args.output_dir}")
    if normalizations:
        print(f"Décisions normalisées : {len(normalizations)}")


if __name__ == "__main__":
    main()
