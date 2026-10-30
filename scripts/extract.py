"""
Extraction d'un sous-ensemble (1 à 2 heures) du dataset galsenai/anta_women_tts
pour constituer un premier corpus de prototype TTS wolof.

Prérequis (à installer avant exécution) :
    pip install datasets soundfile pandas

Ce script :
1. Télécharge le dataset galsenai/anta_women_tts depuis Hugging Face (streaming,
   pour éviter de tout charger en mémoire d'un coup).
2. Sélectionne des échantillons jusqu'à atteindre la durée cible (par défaut 90 min).
3. Sauvegarde chaque extrait audio en .wav dans un dossier local.
4. Génère un manifeste CSV (nom de fichier, texte, durée) prêt à servir de base
   pour l'étape de validation prononciation/intonation/débit et pour l'annotation
   phonétique ultérieure.

Utilisation :
    python extraire_sous_ensemble_tts.py --duree_cible_minutes 90 --sortie ./corpus_prototype
"""

import argparse
import os
import csv

from datasets import load_dataset
import soundfile as sf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--duree_cible_minutes",
        type=float,
        default=90.0,
        help="Durée totale visée pour le sous-ensemble, en minutes (défaut : 90 = 1h30).",
    )
    parser.add_argument(
        "--sortie",
        type=str,
        default="./corpus_prototype",
        help="Dossier de sortie où seront enregistrés les fichiers audio et le manifeste.",
    )
    parser.add_argument(
        "--dataset",
        type=str,
        default="galsenai/anta_women_tts",
        help="Identifiant du dataset Hugging Face à utiliser.",
    )
    args = parser.parse_args()

    duree_cible_secondes = args.duree_cible_minutes * 60
    os.makedirs(args.sortie, exist_ok=True)
    audio_dir = os.path.join(args.sortie, "audio")
    os.makedirs(audio_dir, exist_ok=True)

    print(f"Chargement du dataset '{args.dataset}' en mode streaming...")
    dataset = load_dataset(args.dataset, split="train", streaming=True)

    manifest_path = os.path.join(args.sortie, "manifest.csv")
    duree_cumulee = 0.0
    nb_extraits = 0

    with open(manifest_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fichier_audio", "texte", "duree_secondes"])

        for exemple in dataset:
            if duree_cumulee >= duree_cible_secondes:
                break

            audio = exemple["audio"]
            texte = exemple["text"]
            array = audio["array"]
            sampling_rate = audio["sampling_rate"]
            duree = len(array) / sampling_rate

            nb_extraits += 1
            nom_fichier = f"extrait_{nb_extraits:04d}.wav"
            chemin_fichier = os.path.join(audio_dir, nom_fichier)

            sf.write(chemin_fichier, array, sampling_rate)
            writer.writerow([nom_fichier, texte, f"{duree:.2f}"])

            duree_cumulee += duree

            if nb_extraits % 50 == 0:
                print(f"  {nb_extraits} extraits traités — {duree_cumulee/60:.1f} min cumulées")

    print("\nExtraction terminée.")
    print(f"  Nombre d'extraits      : {nb_extraits}")
    print(f"  Durée totale           : {duree_cumulee/60:.1f} minutes ({duree_cumulee/3600:.2f} h)")
    print(f"  Fichiers audio         : {audio_dir}")
    print(f"  Manifeste (CSV)        : {manifest_path}")
    print("\nProchaine étape : écouter un échantillon de ces extraits pour la validation")
    print("prononciation/intonation/débit, puis passer au découpage/annotation phonétique.")


if __name__ == "__main__":
    main()