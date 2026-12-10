# Constitution du jeu de 60 phrases

## Plan provisoire

Le jeu cible comprend 60 lignes : 45 candidats issus de WolBanking77 et 15 emplacements
de vie courante. Cette repartition est une hypothese de travail explicite pour concretiser
la demande de combiner les deux sources; elle peut etre modifiee avant validation finale.

`data/candidats_60_a_valider.csv` n'est **pas** le jeu final. Il contient :

- 45 phrases WolBanking77 selectionnees de maniere deterministe (graine 42), sans
  modification de leur texte ni de leur traduction francaise;
- 15 lignes vides `VC001` a `VC015`, a rediger par un locuteur natif pour les usages de
  vie courante, puis valider par un locuteur natif;
- pour toutes les lignes, un statut de validation non final.

## Source WolBanking77

- Depot : `karim155/WolBanking77`, revision visible `b530b0a` lors de la consultation.
- Fichiers employes : `WolBanking77/text/full/train/train.csv` (7 832 lignes) et
  `WolBanking77/text/full/test/test.csv` (1 959 lignes).
- Champ wolof : `input_wo`; traduction francaise : `input_fr`; categorie : `label`.
- Licence : CC BY 4.0. Attribution requise : Kandji et al. (2025), WolBanking77.
- Risque : les donnees sont bancaires et leur eventuelle presence dans l'entrainement des
  systemes TTS n'est pas etablie. Ce risque doit etre discute dans le rapport.

## Validation native obligatoire

Avant de remplacer `data/phrases_test.csv` et de lancer la generation, le locuteur natif
doit :

1. renseigner les 15 textes et, si necessaire, leurs traductions et sources;
2. verifier l'orthographe, le sens et la naturalite de chaque ligne WolBanking77;
3. marquer chaque ligne comme validee ou rejetee dans `validation_locuteur_natif`;
4. renseigner les remarques et corriger uniquement dans le classeur source, avec une
   trace de la modification.

Les etiquettes de phenomenes sont des reperages orthographiques automatiques; elles ne
valident pas la realisation phonologique.

## Garde-fou avant generation

La commande suivante doit reussir avant toute synthese. Elle exige exactement 60
identifiants uniques, un texte et une source pour chaque ligne, ainsi qu'un statut de
validation natif positif pour chacune.

```powershell
.\envs\data_tooling\.venv\Scripts\python.exe .\src\verifier_jeu_final.py
```
