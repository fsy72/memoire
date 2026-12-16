# Passation du banc d'essai TTS wolof

Ce dossier est le point d'entree pour tout nouvel agent travaillant dans ce depot. Lire,
dans cet ordre :

1. `ETAT_PROJET.md` : faits verifies et blocages actuels ;
2. `CONTRAINTES.md` : regles non negociables ;
3. `COMMANDES.md` : commandes de verification et de regeneration sans synthese ;
4. les documents de `docs/` nommes dans l'etat de projet.

## Regle de prise en main

Ne pas supposer que les conteneurs Docker sont actifs ni que le GPU est disponible :
verifier d'abord leur etat. Ne pas lancer de synthese audio. Les WAV existants ont ete
generes manuellement par l'utilisateur et doivent etre traites comme des originaux.

Le projet compare actuellement deux systemes, pas quatre : Kiriku-Wolof-TTS et
Oolel-Voices.
