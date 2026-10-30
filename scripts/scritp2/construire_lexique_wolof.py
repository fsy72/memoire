"""
Construit un premier lexique de prononciation wolof, au format attendu par
Montreal Forced Aligner (MFA) : une ligne par mot, "mot phone1 phone2 ...".

Principe : l'orthographe wolof standardisée par le CLAD (Centre de Linguistique
Appliquée de Dakar) est quasi-phonémique — chaque graphème correspond presque
toujours à un seul phonème. La conversion graphème → phonème se ramène donc
surtout à un découpage correct des graphèmes complexes (digrammes nasaux,
gémination consonantique, voyelles longues) plutôt qu'à de vraies règles
phonologiques.

⚠️ Ceci reste une PREMIÈRE ÉBAUCHE heuristique, à valider/corriger avec un
locuteur natif avant utilisation, en particulier pour :
  - l'assourdissement final (p, c, k n'apparaissent jamais en position finale
    en wolof natif : ce sont des allophones de b, j, g en fin de mot) ;
  - les mots d'emprunt (français, arabe) qui peuvent ne pas suivre ces règles ;
  - les cas ambigus de segmentation (ex. "ngg" en fin de composé).

Usage :
    python construire_lexique_wolof.py --manifest ./corpus_prototype/manifest.csv \
        --sortie ./lexique_wolof.txt
"""

import argparse
import csv
import re


# Graphèmes à plusieurs caractères, du plus long au plus court, pour un
# découpage "plus long match d'abord". Chaque graphème est mappé vers un
# symbole phonétique unique (on garde ici une notation proche de l'IPA,
# simplifiée pour rester en ASCII + quelques caractères usuels).
GRAPHEMES_MULTI = [
    # Voyelles longues (gémination vocalique) — ordre : digrammes accentués d'abord
    ("éé", "eː"), ("óó", "oː"), ("ëë", "əː"), ("àà", "aː"),
    ("aa", "aː"), ("ee", "eː"), ("ii", "iː"), ("oo", "oː"), ("uu", "uː"),
    # Consonnes prénasalisées (digrammes nasaux)
    ("mb", "mb"), ("nd", "nd"), ("nj", "nj"), ("ng", "ŋg"),
    # Gémination consonantique (consonnes doublées)
    ("pp", "pː"), ("bb", "bː"), ("tt", "tː"), ("dd", "dː"),
    ("cc", "cː"), ("jj", "ɟː"), ("kk", "kː"), ("gg", "gː"),
    ("mm", "mː"), ("nn", "nː"), ("ññ", "ɲː"), ("ŋŋ", "ŋː"),
    ("ll", "lː"), ("rr", "rː"), ("ww", "wː"), ("yy", "yː"),
    ("qq", "qː"),
]

GRAPHEMES_SIMPLE = {
    # Voyelles courtes
    "a": "a", "à": "a", "ã": "ã", "e": "e", "é": "e", "ë": "ə",
    "i": "i", "o": "o", "ó": "o", "u": "u",
    # Consonnes
    "p": "p", "b": "b", "t": "t", "d": "d", "c": "c", "j": "ɟ",
    "k": "k", "g": "g", "q": "q", "f": "f", "s": "s", "x": "χ",
    "h": "h", "m": "m", "n": "n", "ñ": "ɲ", "ŋ": "ŋ",
    "l": "l", "r": "r", "w": "w", "y": "y",
    # Lettres réservées aux emprunts
    "v": "v", "z": "z",
}

# Tri par longueur décroissante pour garantir le "plus long match d'abord"
GRAPHEMES_MULTI.sort(key=lambda x: -len(x[0]))


def decouper_mot(mot):
    """Découpe un mot wolof en une liste de phonèmes, par correspondances
    graphème → phonème successives (plus long match d'abord)."""
    phonemes = []
    i = 0
    mot = mot.lower()
    while i < len(mot):
        match_trouve = False
        for graph, phone in GRAPHEMES_MULTI:
            if mot[i:i + len(graph)] == graph:
                phonemes.append(phone)
                i += len(graph)
                match_trouve = True
                break
        if match_trouve:
            continue
        car = mot[i]
        if car in GRAPHEMES_SIMPLE:
            phonemes.append(GRAPHEMES_SIMPLE[car])
        # sinon : caractère non reconnu (ponctuation, apostrophe...) → ignoré
        i += 1
    return phonemes


def extraire_mots_uniques(chemin_manifest):
    mots = set()
    with open(chemin_manifest, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            texte = row["texte"]
            # Nettoyage simple : ponctuation retirée, découpage sur les espaces
            texte_nettoye = re.sub(r"[.,;:!?«»\"“”()]", " ", texte)
            for mot in texte_nettoye.split():
                mots.add(mot.lower())
    return sorted(mots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, help="Chemin vers manifest.csv")
    parser.add_argument("--sortie", required=True, help="Chemin du lexique à générer (.txt)")
    args = parser.parse_args()

    mots = extraire_mots_uniques(args.manifest)
    print(f"{len(mots)} mots uniques trouvés dans le manifest.")

    with open(args.sortie, "w", encoding="utf-8") as f:
        for mot in mots:
            phonemes = decouper_mot(mot)
            if phonemes:
                f.write(f"{mot}\t{' '.join(phonemes)}\n")

    print(f"Lexique généré : {args.sortie}")
    print("\n⚠️  Rappel : ce lexique est une ébauche heuristique.")
    print("À faire relire par un locuteur natif avant utilisation avec MFA,")
    print("en particulier pour l'assourdissement final (p/c/k finaux → b/j/g)")
    print("et les mots d'emprunt.")


if __name__ == "__main__":
    main()
