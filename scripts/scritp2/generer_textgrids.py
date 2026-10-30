"""
Génère un fichier TextGrid (format Praat) par extrait audio, à partir du
manifest.csv produit par extraire_sous_ensemble_tts.py.

Chaque TextGrid contient deux tiers (niveaux d'annotation) :
  - "phrase"   : un seul intervalle couvrant tout le fichier, pré-rempli avec
                 le texte orthographique (pratique pour visualiser le texte
                 pendant l'annotation phonétique dans Praat).
  - "phonemes" : un seul intervalle vide, à découper et annoter manuellement
                 dans Praat (Alt+I pour insérer une frontière, taper le
                 symbole phonétique dans chaque intervalle).

Prérequis :
    pip install soundfile

Usage :
    python generer_textgrids.py --manifest ./corpus_prototype/manifest.csv \
        --audio_dir ./corpus_prototype/audio \
        --sortie ./corpus_prototype/textgrids
"""

import argparse
import csv
import os

import soundfile as sf


TEXTGRID_TEMPLATE = """File type = "ooTextFile"
Object class = "TextGrid"

xmin = 0
xmax = {xmax}
tiers? <exists>
size = 2
item []:
    item [1]:
        class = "IntervalTier"
        name = "phrase"
        xmin = 0
        xmax = {xmax}
        intervals: size = 1
        intervals [1]:
            xmin = 0
            xmax = {xmax}
            text = "{texte}"
    item [2]:
        class = "IntervalTier"
        name = "phonemes"
        xmin = 0
        xmax = {xmax}
        intervals: size = 1
        intervals [1]:
            xmin = 0
            xmax = {xmax}
            text = ""
"""


def echapper_texte(texte):
    # Dans le format TextGrid, les guillemets internes doivent être doublés.
    return texte.replace('"', '""')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, help="Chemin vers manifest.csv")
    parser.add_argument("--audio_dir", required=True, help="Dossier contenant les .wav")
    parser.add_argument("--sortie", required=True, help="Dossier de sortie pour les .TextGrid")
    args = parser.parse_args()

    os.makedirs(args.sortie, exist_ok=True)

    nb_crees = 0
    nb_erreurs = 0

    with open(args.manifest, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            nom_audio = row["fichier_audio"]
            texte = row["texte"]
            chemin_audio = os.path.join(args.audio_dir, nom_audio)

            if not os.path.exists(chemin_audio):
                print(f"  [!] Fichier introuvable, ignoré : {chemin_audio}")
                nb_erreurs += 1
                continue

            info = sf.info(chemin_audio)
            duree = info.frames / info.samplerate

            nom_base = os.path.splitext(nom_audio)[0]
            chemin_textgrid = os.path.join(args.sortie, nom_base + ".TextGrid")

            contenu = TEXTGRID_TEMPLATE.format(
                xmax=f"{duree:.6f}",
                texte=echapper_texte(texte),
            )

            with open(chemin_textgrid, "w", encoding="utf-8") as out:
                out.write(contenu)

            nb_crees += 1

    print(f"\n{nb_crees} TextGrid(s) créé(s) dans {args.sortie}")
    if nb_erreurs:
        print(f"{nb_erreurs} fichier(s) audio introuvable(s), ignoré(s).")
    print("\nProchaine étape : ouvrir chaque paire (audio, TextGrid) dans Praat")
    print("(Open > Read from file... pour les deux, puis View & Edit) et découper/")
    print("annoter le niveau 'phonemes' manuellement.")


if __name__ == "__main__":
    main()
