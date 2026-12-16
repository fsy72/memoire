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
par ecoute dans cette etape. **Ce choix Anta est remplace.** Le choix utilisateur actuel
pour une voix percue masculine est le fichier prive externe `voice.m4a`; ses metadonnees
de tracabilite sont dans `data/reference_voice_oolel.json`. Son empreinte SHA-256 est
`E7DEE645345434FF0A69564D581668D84D29461FA1FA3D7D525BBCA883A8E3BC` et sa taille est
341 166 octets. Le fichier ne doit pas etre copie ni versionne dans ce depot. Il devra
etre importe dans le site pour chaque generation Oolel et rester identique pour les 60
phrases.

