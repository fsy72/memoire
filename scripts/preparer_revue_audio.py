"""Prépare la liste des extraits signalés par le filtre automatique.

Cette étape ne modifie aucun WAV ni manifeste existant. Elle crée un CSV conçu
pour une revue à l'écoute par un locuteur compétent.

Exemple :
    python preparer_revue_audio.py
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


OUTPUT_FIELDS = [
    "fichier_audio", "texte", "duree_secondes_reelle", "taux_silence", "motifs",
    "decision_humaine", "evaluateur", "commentaire",
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=Path("corpus_prototype/rapport_qualite_audio.csv"))
    parser.add_argument("--output", type=Path, default=Path("corpus_prototype/revue_audio_a_faire.csv"))
    args = parser.parse_args()

    with args.report.open(encoding="utf-8-sig", newline="") as source:
        rows = [row for row in csv.DictReader(source) if row.get("statut") == "a_revoir"]
    if not rows:
        raise ValueError("Aucun extrait à revoir dans le rapport.")

    rows.sort(key=lambda row: float(row["taux_silence"]), reverse=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "fichier_audio": row["fichier_audio"],
                "texte": row["texte"],
                "duree_secondes_reelle": row["duree_secondes_reelle"],
                "taux_silence": row["taux_silence"],
                "motifs": row["motifs"],
                "decision_humaine": "a_ecouter",
                "evaluateur": "",
                "commentaire": "",
            })
    print(f"Liste de revue créée : {args.output} ({len(rows)} extrait(s))")


if __name__ == "__main__":
    main()
