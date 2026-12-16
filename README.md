# Banc d'essai TTS wolof

Ce depot contient un protocole reproductible de comparaison de synthese vocale en wolof,
sans entrainement. Le perimetre courant comprend Kiriku-Wolof-TTS et Oolel-Voices, sous
forme d'images Docker locales.

## Statut

- **Etape 0 — reconnaissance : terminee.** Voir `docs/RECAP_MODELES.md` et
  `docs/LICENCES.md`.
- **Etape 1 — structure : terminee.** Les repertoires et le point d'entree sont en
  place.
- **Etape 2 — jeu de phrases : export termine, jeu provisoire.** Cinq phrases ont ete
  exportees sans normalisation. L'objectif revise est de constituer et faire valider un
  jeu de 60 phrases avec WolBanking77 et des phrases de vie courante redigees par un
  locuteur natif. La liste de travail est `data/candidats_60_a_valider.csv`; voir
  `docs/CONSTITUTION_JEU_60.md` et `docs/DATASET_CARD.md`.
- **Etape 3 — pre-verification : en attente du choix de voix.** Kiriku et Oolel sont
  prets sur CPU; les poids Oolel sont fournis par un volume Docker local. Le choix de la
  voix Anta est requis avant toute generation Oolel.
- **Etape 4 — manifeste audio : terminee.** Les 120 WAV generes manuellement sont
  inventories dans `data/manifest_audio.csv`. Les durees, frequences, canaux et empreintes
  sont mesures; les temps de generation et facteurs temps reel sont renseignes, mais les
  RTF doivent etre audites avant interpretation.

## Arborescence

| Repertoire | Role |
| --- | --- |
| `data/` | Jeux de phrases, manifestes et metadonnees derives |
| `envs/` | Specifications d'environnements isoles par famille de modeles |
| `src/` | Scripts Python du banc |
| `audio/` | Audio original genere, conserve a la frequence native |
| `mesures/` | Mesures automatiques et sorties d'analyse |
| `ecoute/` | Clips anonymises et feuilles de notation, separes des originaux |
| `docs/` | Protocole, licences et recapitulatif des modeles |
| `tests/` | Tests pytest |

## Point d'entree

`run_all.ps1` controle d'abord la structure. Les phases ulterieures seront ajoutees une
fois leurs scripts implementes et verifies. Il ne telecharge ni n'execute de modele a ce
stade.

```powershell
.\run_all.ps1
```

Les poids, tokens Hugging Face et fichiers audio de production ne doivent pas etre
versions dans Git.
