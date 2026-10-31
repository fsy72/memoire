# Revue manuelle des extraits signalés

Le fichier `corpus_prototype/revue_audio_a_faire.csv` contient les extraits
signalés par le filtre automatique. Ils ne sont pas nécessairement mauvais :
un silence important peut correspondre à une pause naturelle avant ou après la
phrase.

1. Ouvrir le WAV correspondant dans `corpus_prototype/audio/` et écouter avec
   un casque dans un environnement calme.
2. Dans `decision_humaine`, choisir une seule valeur :
   - `garder` : le silence est acceptable et l'audio est exploitable ;
   - `exclure` : silence excessif, audio tronqué ou autre défaut audible ;
   - `a_corriger` : l'audio serait exploitable après coupe des silences.
3. Renseigner `evaluateur` et noter le motif dans `commentaire`.

Ne modifiez pas le WAV original. Conservez le CSV rempli comme trace de
décision pour la méthodologie du mémoire.
