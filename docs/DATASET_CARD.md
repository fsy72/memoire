# Carte de donnees — phrases de test TTS wolof

## Identification

- **Fichier source :** `data/Jeu_de_phrases_test_TTS_wolof.xlsx`, feuille `Phrases`.
- **Fichier derive :** `data/phrases_test.csv` (UTF-8, produit par
  `src/export_phrases_test.py`).
- **Date d'export :** 10 decembre 2026.
- **Contenu exporte :** 5 phrases contenant un texte wolof.

## Construction

L'export lit le classeur avec `openpyxl`, ignore les lignes dont la cellule `Texte wolof`
est vide et conserve les champs : `id`, `texte`, `traduction`, `phenomenes`, `longueur`
et `validation`. Le texte wolof est exporte exactement tel qu'il figure dans la cellule :
aucune normalisation linguistique, correction, traduction ou generation de phrase n'est
appliquee.

L'option `--seulement_validees` existe mais est desactivee par defaut. Elle interprete
explicitement les indicateurs positifs usuels (`oui`, `valide`, `1`, etc.) pour filtrer,
tout en conservant dans le CSV la valeur originale de la cellule `validation`.

## Taille actuelle, objectif et adequation au protocole

Le classeur comporte 101 lignes, dont **5 phrases exportables** et **95 lignes ignorees
pour texte absent**. Le jeu est donc inferieur au minimum indicatif de 60 phrases du
protocole. Le jeu actif reste donc provisoire.

L'objectif revise est de disposer de **60 phrases** en combinant des phrases issues de
WolBanking77 et des phrases de vie courante redigees par un locuteur natif. Chaque phrase
devra ensuite etre validee par un locuteur natif avant d'etre incluse dans le jeu final.
La provenance, la licence, l'auteur et le statut de validation de chaque ajout devront
etre renseignes dans le classeur source avant re-export. Aucune phrase ne sera inventee
par les scripts du banc.

## Provenance, licences et validation

- La colonne `Source` du classeur est la source de provenance a conserver lors de toute
  diffusion ou analyse.
- La licence des phrases et de leurs traductions n'est pas renseignee dans ce classeur et
  doit etre eclaircie avant redistribution.
- La colonne `Validation locuteur natif` est exportee sans interpretation par defaut. Les
  cinq phrases portent le statut « À valider » : aucune ne doit donc etre presentee comme
  validee par un locuteur natif a ce stade.

## Biais et limites connus

Le protocole signale un biais de domaine, principalement bancaire. Avec seulement cinq
phrases, la couverture des phenomenes, des longueurs et des registres ne peut pas etre
consideree representative. Les comparaisons obtenues avec ce jeu devront etre presentees
comme exploratoires.

## Reproduction

```powershell
.\envs\data_tooling\.venv\Scripts\python.exe .\src\export_phrases_test.py
```

Pour n'exporter que les lignes explicitement indiquees comme validees :

```powershell
.\envs\data_tooling\.venv\Scripts\python.exe .\src\export_phrases_test.py --seulement_validees
```
