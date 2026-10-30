# Annotation phonétique du corpus wolof dans Praat

Le script `generate_textgrids.py` produit un fichier `.TextGrid` par fichier
audio. Il ne dépend ni de Praat ni de MFA.

```powershell
python generate_textgrids.py
```

Les grilles sont écrites dans `corpus_prototype/textgrids_pre_remplis`. Ouvrir
dans Praat le `.wav` et le `.TextGrid` de même nom, puis cliquer sur **View &
Edit**.

## Couches générées

- `transcription` : énoncé du manifeste, à corriger si nécessaire.
- `mots_estimes` : un intervalle par mot, avec frontières proportionnelles à la
  longueur des mots.
- `phones_provisoires` : découpage grapho-phonémique indicatif ; les étiquettes
  sont IPA approximatives, non validées.
- `controle_manuel` : rappel de vérification. Remplacer par les observations,
  hésitations, bruits ou décisions d'annotation.

## Procédure de correction recommandée

1. Corriger d'abord le texte et les frontières de `mots_estimes` sur le signal.
2. Ajuster les frontières dans `phones_provisoires` à l'aide de l'oscillogramme
   et du spectrogramme ; corriger ensuite les symboles IPA.
3. Décider et documenter un traitement cohérent des pauses, emprunts, géminées,
   voyelles longues et assimilations. Utiliser `controle_manuel` pour les cas
   ambigus.
4. Conserver une copie des grilles initiales avant toute annotation validée.

Les frontières générées ne sont pas des résultats MFA. Quand un dictionnaire
wolof et un modèle acoustique adaptés seront disponibles, importer l'alignement
forcé dans de nouvelles tiers et valider manuellement les sorties.
