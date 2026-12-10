# Candidats Anta pour la voix de reference Oolel

Ces trois extraits proviennent de `scripts/corpus_prototype/audio/`, un sous-ensemble
local issu de `galsenai/anta_women_tts` (voir `scripts/extract.py`). Ils ont ete
selectionnes de maniere deterministe parmi les 217 fichiers dont la duree est comprise
entre 5 et 8 secondes : premier, median et dernier de cette plage dans
`manifest_filtre.csv`.

| Choix | Fichier | Duree | Format verifie |
| --- | --- | --- | --- |
| A | [extrait_0003.wav](C:\Users\fallou_sy\Desktop\Mémoire\scripts\corpus_prototype\audio\extrait_0003.wav) | 5,42 s | mono, PCM 16 bits, 44 100 Hz |
| B | [extrait_0864.wav](C:\Users\fallou_sy\Desktop\Mémoire\scripts\corpus_prototype\audio\extrait_0864.wav) | 7,18 s | mono, PCM 16 bits, 44 100 Hz |
| C | [extrait_1625.wav](C:\Users\fallou_sy\Desktop\Mémoire\scripts\corpus_prototype\audio\extrait_1625.wav) | 5,74 s | mono, PCM 16 bits, 44 100 Hz |

Leur lisibilite et leur adequation perceptive n'ont pas ete evaluees automatiquement ni
par ecoute dans cette etape. **Choix utilisateur : B (`extrait_0864.wav`).** Ses
metadonnees figees sont dans `data/reference_voice_oolel.json` : SHA-256
`586573AC90FFA5AF88BEAE3BECB6535F734EE361C9B2EE086685F4E24244CFDD`, duree
7,176009070294785 s. Ce meme fichier sera employe pour toutes les phrases Oolel du banc.

