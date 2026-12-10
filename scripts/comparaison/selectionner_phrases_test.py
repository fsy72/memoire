"""
Sélection équilibrée de phrases de test en wolof pour l'évaluation d'un système TTS.

Le script lit un fichier CSV contenant des phrases wolof (par exemple les textes de
WolBanking77), repère automatiquement certains phénomènes phonétiques à partir de
l'orthographe, puis choisit un sous-ensemble qui couvre des objectifs de couverture.

Phénomènes repérés (heuristiques orthographiques, à valider avec un locuteur natif) :
  - voyelle longue   : voyelle doublée (aa, ee, ii, oo, uu, éé, óó, ëë, àà)
  - gémination       : consonne doublée (pp, bb, tt, dd, cc, jj, kk, gg, qq, mm, nn, ññ, ŋŋ, ll, rr, ww, yy)
  - prénasalisée     : mb, nd, nj, ng
  - question         : présence d'un « ? »
Les emprunts au français ne sont PAS détectés automatiquement : à marquer à la main.

Limites connues :
  - un digramme peut apparaître à une frontière de morphèmes sans former une consonne
    prénasalisée ou longue ; le repérage est donc approximatif ;
  - les textes doivent être absents des données d'entraînement des modèles testés
    (par exemple galsenai/wolof_tts pour les modèles GalsenAI et speecht5_tts-wolof).

Prérequis : Python 3, aucune bibliothèque externe.

Usage :
    python selectionner_phrases_test.py --csv phrases_wolof.csv --colonne texte \
        --colonne_traduction traduction --cible 60 --graine 42 --sortie selection.csv
"""

import argparse
import csv
import random
import re
import sys

LONGUES = re.compile(r"(aa|ee|ii|oo|uu|éé|óó|ëë|àà)")
GEMINEES = re.compile(r"(pp|bb|tt|dd|cc|jj|kk|gg|qq|mm|nn|ññ|ŋŋ|ll|rr|ww|yy)")
PRENASALES = re.compile(r"(mb|nd|nj|ng)")

# Objectifs de couverture par défaut (nombre de phrases contenant le phénomène)
OBJECTIFS_PHENOMENES = {
    "voyelle longue": 20,
    "gémination": 15,
    "prénasalisée": 15,
    "question": 8,
}
# Objectifs par longueur (en mots)
OBJECTIFS_LONGUEUR = {"courte": 15, "moyenne": 25, "longue": 10}


def nb_mots(texte):
    return len(texte.split())


def categorie_longueur(n):
    if n <= 6:
        return "courte"
    if n <= 12:
        return "moyenne"
    return "longue"


def phenomenes(texte):
    t = texte.lower()
    trouves = []
    if LONGUES.search(t):
        trouves.append("voyelle longue")
    if GEMINEES.search(t):
        trouves.append("gémination")
    if PRENASALES.search(t):
        trouves.append("prénasalisée")
    if "?" in texte:
        trouves.append("question")
    return trouves


def lire_phrases(chemin, colonne, colonne_traduction):
    vues = set()
    phrases = []
    with open(chemin, newline="", encoding="utf-8") as f:
        lecteur = csv.DictReader(f)
        if colonne not in (lecteur.fieldnames or []):
            sys.exit(f"Colonne '{colonne}' introuvable. Colonnes disponibles : {lecteur.fieldnames}")
        for ligne in lecteur:
            texte = " ".join((ligne.get(colonne) or "").split())
            if not texte or texte.lower() in vues:
                continue
            vues.add(texte.lower())
            trad = ""
            if colonne_traduction:
                trad = " ".join((ligne.get(colonne_traduction) or "").split())
            phrases.append({"texte": texte, "traduction": trad})
    return phrases


def filtrer(phrases, min_mots, max_mots):
    gardees = []
    for p in phrases:
        n = nb_mots(p["texte"])
        if n < min_mots or n > max_mots:
            continue
        if re.search(r"\d", p["texte"]):  # chiffres : normalisation du texte propre à chaque modèle
            continue
        p["mots"] = n
        p["longueur"] = categorie_longueur(n)
        p["phenomenes"] = phenomenes(p["texte"])
        gardees.append(p)
    return gardees


def selectionner(candidates, cible, graine):
    rng = random.Random(graine)
    reste = list(candidates)
    rng.shuffle(reste)
    besoin = {**OBJECTIFS_PHENOMENES, **OBJECTIFS_LONGUEUR}
    choisies = []
    while reste and len(choisies) < cible:
        meilleur, meilleur_score = None, -1
        for p in reste:
            etiquettes = p["phenomenes"] + [p["longueur"]]
            score = sum(1 for e in etiquettes if besoin.get(e, 0) > 0)
            if score > meilleur_score:
                meilleur, meilleur_score = p, score
        choisies.append(meilleur)
        reste.remove(meilleur)
        for e in meilleur["phenomenes"] + [meilleur["longueur"]]:
            if besoin.get(e, 0) > 0:
                besoin[e] -= 1
    manques = {k: v for k, v in besoin.items() if v > 0}
    return choisies, manques


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", required=True, help="CSV d'entrée (UTF-8) contenant les phrases wolof")
    ap.add_argument("--colonne", default="texte", help="Nom de la colonne contenant le texte wolof")
    ap.add_argument("--colonne_traduction", default=None, help="Colonne optionnelle de traduction")
    ap.add_argument("--cible", type=int, default=60, help="Nombre de phrases à sélectionner")
    ap.add_argument("--min_mots", type=int, default=4)
    ap.add_argument("--max_mots", type=int, default=20)
    ap.add_argument("--graine", type=int, default=42, help="Graine aléatoire (reproductibilité)")
    ap.add_argument("--sortie", default="selection.csv")
    args = ap.parse_args()

    phrases = lire_phrases(args.csv, args.colonne, args.colonne_traduction)
    candidates = filtrer(phrases, args.min_mots, args.max_mots)
    print(f"{len(phrases)} phrases uniques lues, {len(candidates)} retenues après filtrage.")
    if not candidates:
        sys.exit("Aucune phrase retenue : vérifiez la colonne et les bornes de longueur.")

    choisies, manques = selectionner(candidates, args.cible, args.graine)

    with open(args.sortie, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "texte", "traduction", "mots", "longueur", "phenomenes_auto"])
        for i, p in enumerate(choisies, start=1):
            w.writerow([f"TS{i:03d}", p["texte"], p["traduction"], p["mots"], p["longueur"],
                        "; ".join(p["phenomenes"])])
    print(f"{len(choisies)} phrases écrites dans {args.sortie}")

    print("\nCouverture obtenue :")
    for nom in list(OBJECTIFS_PHENOMENES) + list(OBJECTIFS_LONGUEUR):
        if nom in OBJECTIFS_PHENOMENES:
            n = sum(1 for p in choisies if nom in p["phenomenes"])
            objectif = OBJECTIFS_PHENOMENES[nom]
        else:
            n = sum(1 for p in choisies if p["longueur"] == nom)
            objectif = OBJECTIFS_LONGUEUR[nom]
        etat = "ok" if n >= objectif else "INSUFFISANT"
        print(f"  {nom:<16} {n:>3} / {objectif:<3} {etat}")
    if manques:
        print("\nObjectifs non atteints (corpus trop petit ou peu varié) :", manques)
    print("\nÀ faire ensuite : marquer à la main les emprunts au français, puis faire valider "
          "chaque phrase par un locuteur natif avant usage.")


if __name__ == "__main__":
    main()
