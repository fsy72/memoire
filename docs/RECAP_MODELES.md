# Recapitulatif des modeles — etape 0

Date de reconnaissance : 10 decembre 2026.

## Perimetre effectivement disponible

Le banc initial envisageait quatre systemes. A cette date, seules les images Docker de
**Kiriku-Wolof-TTS** et **Oolel-Voices** sont declarees disponibles. Ce recapitulatif se
limite donc a ces deux systemes. `xTTS-v2-wolof` et `speecht5_tts-wolof` ne seront ni
telecharges ni inclus dans les scripts sans une image, des poids locaux, ou une
autorisation explicite de les recuperer.

| Systeme | Statut pour le banc | Documentation officielle consultee |
| --- | --- | --- |
| Kiriku-Wolof-TTS (`AIHubSN/Kiriku-Wolof-TTS`) | Candidat, image Docker locale verifiee (non executee) | [Fiche Hugging Face](https://huggingface.co/AIHubSN/Kiriku-Wolof-TTS) |
| Oolel-Voices (`soynade-research/Oolel-Voices`) | Candidat, image Docker locale verifiee (non executee) | [Fiche Hugging Face](https://huggingface.co/soynade-research/Oolel-Voices) |

**Statut d'execution : non teste.** Docker Desktop est joignable (moteur/client 29.10.1).
Les images locales et leur configuration ont ete inspectees mais aucun modele n'a ete
execute. Le runtime Docker `nvidia` est installe; `nvidia-smi` n'est pas disponible sur
l'hote et l'acces effectif a un GPU dans un conteneur n'est donc pas encore etabli.

### Inventaire Docker local (verifie le 10 decembre 2026)

| Systeme | Image retenue | Digest | Taille locale | Commande/port declares |
| --- | --- | --- | --- | --- |
| Kiriku | `kiriku-wolof-tts-api:latest` (aussi taggee `fsy72/kiriku-wolof-tts-api:latest`) | `sha256:e32f9cc4f7f66d39fc52552e6a4ac6c9df6007e8d7ee9a32fe572f3e4b16af2c` | 5,48 Go | Uvicorn, port 8000, healthcheck `/api/health` |
| Oolel | `oolel:latest` | `sha256:446187aab94d55a3af84f6f22ba00581467a7700cb0201bbdfff8b1208fccc33` | 10,6 Go | Uvicorn, port 8001, healthcheck `/api/health` |

Les routes de synthese et leurs schemas ne sont pas deduits de l'image : ils seront lus
dans sa documentation OpenAPI ou son code avant tout appel.

### Verification d'execution des images (etape 3, sans synthese)

- **Kiriku : teste et pret.** Son API locale a repondu `ready` sur `/api/health`, avec
  poids et configuration presents, sur CPU, a 22 050 Hz. Son OpenAPI declare
  `POST /api/synthesize` et `POST /api/synthesize-json`; les parametres documentes sont
  `text`, `length_scale` (defaut 1,0) et `noise_scale` (defaut 0,667).
- **Oolel : teste et pret.** Le conteneur actif `oolel-oolel-1` monte le volume Docker
  `oolel_oolel-model-data` sur `/opt/oolel-model`. Ce volume contient les poids, le code
  distant et le dossier `models/`; l'API locale repond `ready` sur `/api/health`, a
  22 050 Hz, sur CPU. Aucun telechargement n'est necessaire. Le demarrage avec
  `--gpus all` reste bloque : le runtime NVIDIA est installe, mais WSL ne detecte aucun
  adaptateur GPU.

### Generation et manifeste (etape 4)

Les 60 sorties Kiriku et les 60 sorties Oolel ont ete generees manuellement par
l'utilisateur via son interface locale. Les metadonnees de `data/manifest_audio.csv`
(durees, frequences, canaux et SHA-256) ont ete rafraichies depuis les 120 WAV actuels;
les temps de generation ont ete preserves et les facteurs temps reel recalcules comme
`temps_generation_secondes / duree_secondes`.

### Copies normalisees pour l'ecoute (etape 5)

Le 15 decembre 2026, 120 copies ont ete creees sous `audio_ecoute/`, sans modifier les
originaux. Le protocole est -23 LUFS integres, plafond -1 dBTP et format mono a
22 050 Hz. `audio_ecoute/manifest_ecoute.csv` consigne les mesures et la methode. La
verification independante a confirme les empreintes des 120 originaux, les durees et le
format des derives, ainsi que la tolerance de loudness de 0,2 LU et le plafond true peak
de -0,9 dBTP. Les copies sont destinees a l'ecoute comparative, pas au recalcul des
facteurs temps reel.

## Kiriku-Wolof-TTS

- **Architecture et cadre.** VITS (modele generatif variationnel conditionnel avec
  apprentissage adversarial), fourni via Coqui TTS. Modele mono-locuteur : acoustique et
  vocodeur sont entraines de bout en bout, sans vocodeur separe.
- **Entree.** Texte wolof brut, represente par 93 graphemes. Aucun phonemiseur. La fiche
  indique `text_cleaner: null`; elle mentionne toutefois minuscules et conversion des
  nombres lors de l'inference. Le futur script devra donc journaliser ce comportement et
  ne modifier aucun texte source silencieusement.
- **Voix de reference.** Non requise; pas d'embedding locuteur (`num_speakers: 0`).
- **Sortie.** WAV a 22 050 Hz. La fiche ne donne pas explicitement le nombre de canaux;
  le manifeste devra l'inspecter sur les fichiers produits.
- **Poids et acces.** `model.pth` est annonce a environ 952 Mo, avec `config.json`.
  Le depot est *gated* : connexion Hugging Face et acceptation des conditions requises.
  Cela reste sous le seuil de 2 Go, mais aucun telechargement n'est autorise ni realise
  dans cette etape. Une image Docker existante peut eviter ce telechargement si elle
  contient deja les poids.
- **Dependances declarees par la fiche.** `transformers==4.46.3`, `TTS==0.19.0`.
  Elles doivent rester isolees dans le conteneur/environnement Kiriku.
- **API documentee.** `snapshot_download`, puis `TTS.utils.synthesizer.Synthesizer` avec
  `tts_checkpoint` et `tts_config_path`; synthese par `synthesizer.tts(text=...)` et
  sauvegarde par `save_wav`.
- **Doutes/blocages.** La licence n'est pas renseignee dans les metadonnees visibles de
  la fiche, et les conditions du depot gated ne sont pas accessibles sans connexion. Le
  tag et l'interface HTTP de l'image Docker doivent etre inspectes apres demarrage de
  Docker Desktop; aucune API de conteneur n'est supposee.

## Oolel-Voices

- **Architecture et cadre.** Modele TTS wolof a code distant Hugging Face
  (`trust_remote_code=True`), annonce a 0,5 milliard de parametres. La fiche le decrit
  comme un modele de clonage vocal avec controles d'expressivite. L'architecture interne
  n'est pas explicitement qualifiee dans la fiche; ne pas la presenter comme VITS ou un
  autre type sans source supplementaire.
- **Entree.** Texte brut et chemin/URL d'un prompt audio via `audio_prompt_path`.
  Une voix de reference est donc necessaire. Les parametres exposes sont notamment
  `cfg_weight`, `exaggeration` et `temperature`; leurs valeurs par defaut du
  `config.json` sont respectivement 0,5, 0,5 et 0,8.
- **Sortie.** `model.generate(...)` retourne un tenseur audio; la fiche le sauvegarde
  avec `torchaudio.save`. `model.sr` est annonce a **22 050 Hz**. La forme/canal exact
  devra etre controle sur une sortie reelle.
- **Taille et acces.** Depot public, non gated d'apres la fiche. Taille totale annoncee :
  **8,51 Go**, donc superieure au seuil de 2 Go. Parmi les fichiers principaux :
  `model.safetensors` 2,13 Go, `s3gen.safetensors` 1,06 Go,
  `t3_cfg.safetensors` 2,13 Go, plus les fichiers de support. Aucun telechargement n'a
  ete lance. Une image Docker locale qui contient les poids sera privilegiee.
- **Dependances declarees par la fiche.** `librosa>=0.10.2`,
  `transformers==4.46.3`, `diffusers==0.29.0`, `conformer==0.3.2`, `numpy>=2.0.0`,
  `torchcodec`, `s3tokenizer`, `num2words` et, pour l'exemple de sauvegarde,
  `torchaudio`. Le `config.json` du depot indique `transformers_version: 4.40.0` :
  incoherence a verifier dans l'image retenue.
- **API documentee.** `snapshot_download`,
  `AutoModel.from_pretrained(path, trust_remote_code=True)`, puis
  `model.generate(text, audio_prompt_path=..., cfg_weight=..., exaggeration=...,
  temperature=...)`.
- **Doutes/blocages.** L'usage de code distant et d'un fichier `conds.pt` (chargeur
  Pickle signale par Hugging Face) impose d'utiliser une image/provenance de confiance.
  Avant generation, il faudra proposer trois extraits de reference Anta et attendre le
  choix de la voix, comme demande dans le protocole.

## Decision de reproductibilite

Le protocole doit etre formule comme une **comparaison a deux systemes** tant que seuls
ces deux artefacts sont disponibles. Les identifiants complets d'images, leurs digests,
les versions logicielles detectees et la commande de lancement seront consignes apres
verification de Docker, et non devines maintenant.

