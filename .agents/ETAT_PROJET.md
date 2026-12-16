# Etat du projet verifie le 15 decembre 2026

## Objectif

Construire un banc d'essai reproductible, sans entrainement, pour comparer des sorties
TTS wolof. Le perimetre actif est :

- `kiriku` : Kiriku-Wolof-TTS, VITS mono-locuteur ;
- `oolel` : Oolel-Voices, clonage vocal avec une voix de reference.

Les modeles xTTS-v2-wolof et SpeechT5 wolof ne sont pas inclus, car ils ne sont pas
disponibles dans cet environnement.

## Avancement

| Etape | Etat | Evidence |
| --- | --- | --- |
| 0. Reconnaissance des modeles | Terminee | `docs/RECAP_MODELES.md`, `docs/LICENCES.md` |
| 1. Structure du depot | Terminee | `README.md`, `run_all.ps1` |
| 2. Jeu de phrases | Termine | `data/candidats_60_a_valider.csv` contient 60 phrases et passe le validateur |
| 3. Generation | Terminee par l'utilisateur | 60 WAV dans `audio/kiriku/` et 60 WAV dans `audio/oolel/` |
| 4. Manifeste | Termine | `data/manifest_audio.csv` contient 120 lignes `ok`; durees, frequences, canaux et SHA-256 rafraichis depuis les WAV actuels; les 120 facteurs temps reel correspondent a `temps_generation_secondes / duree_secondes` |
| 5. Normalisation pour l'ecoute | Terminee | 120 copies a -23 LUFS dans `audio_ecoute/`, plafonnees a -1 dBTP; les originaux sont inchanges |
| 6. Mesures automatiques | Non commencee | ASR et UTMOS non choisis/configures |
| 7. Test d'ecoute | Non commence | Echelle de notation non choisie |
| 8. Analyse | Non commencee | — |
| 9. Tests/documentation finale | Partiel | Tests pytest a ecrire |

## Donnees et audio

- Jeu final : `data/candidats_60_a_valider.csv`.
- Composition : 45 phrases WolBanking77 et 15 phrases de vie courante.
- Le validateur du jeu final a repondu avec succes le 14 decembre 2026 : 60 phrases avec
  texte, source et validation native presentes.
- Originaux audio : `audio/kiriku/<ID>.wav` et `audio/oolel/<ID>.wav`, avec les memes
  60 IDs (`WB001` a `WB045`, `VC001` a `VC015`).
- Lors de la derniere inspection, chaque dossier contenait 60 WAV mono a 22 050 Hz.
- `data/manifest_audio.csv` contient 120 lignes, 60 par modele, sans doublon `(modele, id)`
  et avec le statut `ok`. Ses durees, frequences, canaux et empreintes SHA-256 ont ete
  rafraichis depuis les WAV actuels; les temps de generation ont ete preserves et les
  facteurs temps reel recalcules comme `temps_generation_secondes / duree_secondes`.
- `audio_ecoute/` contient les 120 derives et `manifest_ecoute.csv`. La verification
  independante confirme les empreintes des 120 originaux, le format mono a 22 050 Hz,
  les durees, les mesures a -23 LUFS (tolerance 0,2 LU) et le true peak au plus a
  -0,9 dBTP. Les originaux restent dans `audio/`.

## Decisions figees

### Kiriku

- Voix fixe du modele; l'utilisateur la conserve comme voix feminine percue.
- Parametres : `length_scale=1.0`, `noise_scale=0.667`.
- Frequence native attendue : 22 050 Hz.

### Oolel

- Voix masculine percue, reference privee externe :
  `C:/Users/fallou_sy/Documents/Enregistrements audio/voice.m4a`.
- Ne jamais copier, versionner, partager ou deplacer ce fichier sans accord explicite.
- Metadonnees et empreinte : `data/reference_voice_oolel.json`.
- Parametres : `cfg_weight=0.5`, `exaggeration=0.2`, `temperature=0.3`.
- La meme reference doit etre utilisee pour toutes les sorties Oolel.

## Docker et execution

Ces informations sont des observations precedentes; re-verifier avec `docker ps` avant
toute action.

| Systeme | Image / service observe | Port | Etat observe |
| --- | --- | --- | --- |
| Kiriku | `kiriku-wolof-tts-api`, conteneur `kiriku` | 8000 | API locale prete sur CPU |
| Oolel | `oolel:latest`, conteneur `oolel-oolel-1` | 8001 | API locale prete sur CPU; volume `oolel_oolel-model-data` monte sur `/opt/oolel-model` |

Le runtime NVIDIA Docker est installe, mais WSL ne detectait pas d'adaptateur GPU. Ce
point n'empeche pas les executions CPU deja effectuees.

## Prochaine action recommandee

Passer a l'etape 6 : choisir/configurer des mesures automatiques (ASR et UTMOS) avant de
les appliquer aux copies d'ecoute. Ne pas tirer de conclusion quantitative avant que ces
mesures et le test d'ecoute soient realises.
