# segmentation_silences.praat
#
# Détection automatique des segments de parole (basée sur les silences) pour un
# fichier audio, en vue de créer une ébauche de TextGrid à corriger manuellement.
#
# Usage :
#   1. Ouvrir Praat.
#   2. Praat > Open Praat script... > sélectionner ce fichier.
#   3. Modifier les variables ci-dessous (dossier_audio, dossier_sortie) si besoin.
#   4. Run > Run (ou Ctrl+R).
#
# Le script parcourt tous les .wav du dossier d'entrée, détecte les silences,
# crée un TextGrid avec un intervalle "parole"/"silence" par segment détecté,
# et l'enregistre dans le dossier de sortie (même nom de base que le .wav).
#
# Ces TextGrid sont une ÉBAUCHE : à ouvrir ensuite dans Praat pour vérifier/
# corriger les frontières et ajouter la couche d'annotation phonétique.

dossier_audio$ = "corpus_prototype/audio/"
dossier_sortie$ = "corpus_prototype/textgrids_ebauche/"

# Paramètres de détection de silence (à ajuster selon le bruit de fond du corpus)
seuil_silence_dB = -25
duree_min_silence = 0.3
duree_min_parole = 0.1

createDirectory: dossier_sortie$

liste_fichiers = Create Strings as file list: "liste", dossier_audio$ + "*.wav"
nb_fichiers = Get number of strings

for i from 1 to nb_fichiers
    selectObject: liste_fichiers
    nom_fichier$ = Get string: i
    nom_base$ = nom_fichier$ - ".wav"

    son = Read from file: dossier_audio$ + nom_fichier$

    # Détection des silences via l'intensité
    intensite = To Intensity: 100, 0, "yes"
    textgrid_silences = To TextGrid (silences): seuil_silence_dB, duree_min_silence,
        ... duree_min_parole, "silence", "parole"

    Save as text file: dossier_sortie$ + nom_base$ + ".TextGrid"

    selectObject: son
    plusObject: intensite
    plusObject: textgrid_silences
    Remove
endfor

selectObject: liste_fichiers
Remove

writeInfoLine: "Terminé : ", nb_fichiers, " TextGrid(s) d'ébauche créé(s) dans ", dossier_sortie$
