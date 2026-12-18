# Plan des mesures automatiques — étape 6a

État de la reconnaissance documentaire au 16 décembre 2026. **Aucun modèle n'a été
chargé ou exécuté; aucun poids ni audio n'a été téléchargé ou envoyé.** Les durées CPU
ci-dessous sont des estimations de planification, pas des mesures. Les WER/CER annoncés
par les fiches des modèles portent sur leurs propres jeux d'essai et ne sont pas
comparables entre eux ni aux mesures de ce mémoire.

## Recommandation ASR

Je recommande de comparer deux familles :

1. **Primaire — SpeechBrain DVoice/Wav2Vec2-CTC** : modèle Wolof dédié, téléchargement
   raisonnable et modèle de référence provenant d'une autre équipe que les deux TTS.
   Son corpus de formation précis et ses recouvrements éventuels restent à éclaircir.
2. **Secondaire — Meta Omnilingual ASR LLM-300M v2** : architecture et entraînement
   multilingue distincts, qui fournissent un contrepoint utile. Le fichier du modèle fait
   **6,1 GiB (> 2 Go)**. Ne pas le télécharger sans accord explicite.

Les deux choix sont locaux : les poids et dépendances seront installés dans des
environnements isolés après le choix de l'utilisateur. Aucune hypothèse de service API
n'est nécessaire.

| Candidat | Famille, langue et licence | Poids, accès et ressources | Données d'entraînement et risques | Estimation CPU pour les 120 clips |
| --- | --- | --- | --- | --- |
| **SpeechBrain `speechbrain/asr-wav2vec2-dvoice-wolof`** — recommandé comme primaire | Wav2Vec 2.0 XLSR-53, sortie CTC/attention, sans modèle de langue externe. Wolof. Carte sous Apache-2.0. | Fichiers du dépôt : environ **1,275 Go décimaux** (dont `wav2vec2.ckpt`, 1,262 Go), soit environ 1,19 GiB; accès public, non gated. La carte documente l'entrée mono 16 kHz et un rééchantillonnage automatique si nécessaire. Prévoir plusieurs Go de RAM; aucune exigence CPU/RAM chiffrée n'est publiée. API documentée `EncoderASR.from_hparams(...).transcribe_file(...)`. | La carte nomme DVoice et donne le chemin d'entraînement `ALFFA_PUBLIC/ASR/WOLOF/data/`; elle ne décrit pas le détail des locuteurs, partitions ou heures. Elle contient aussi une phrase générique mentionnant Darija : l'origine précise de tous les exemples mérite donc vérification. Pas d'indice documenté d'un entraînement par l'équipe Kiriku/Oolel ni d'un recouvrement direct avec Anta/WolBanking; absence de preuve ne signifie pas absence de recouvrement. | Les 120 sorties représentent environ **298 s** d'audio. Estimation exploratoire : **10 à 60 min**, en supposant un RTF CPU de 2 à 12×, hors installation/téléchargement et premier chargement. Aucune mesure CPU publiée pour ce cas ni aucun essai local; le test de 5 clips prévu en 6d doit remplacer cette estimation. |
| **Meta `omniASR_LLM_300M_v2`** — secondaire, sous réserve d'accord | Famille Omnilingual : encodeur audio Wav2Vec2 avec décodeur Llama autoregressif. Wolof est répertorié sous `wol_Latn`; la suite annonce plus de 1 600 langues. Code et modèles annoncés Apache-2.0 par le dépôt officiel. | Modèle annoncé à **6,1 GiB (> 2 Go)**, environ 1,63 milliard de paramètres dans la fiche d'architecture; tokenizer supplémentaire d'environ 100 KiB. Téléchargement automatique au premier usage vers le cache Fairseq2. Le tableau officiel indique environ 5 GiB de VRAM sur A100, pas une exigence CPU; prévoir au moins 16 Go de RAM système pour un essai CPU, sans garantie. Entrée audio 16 kHz. | La table officielle du modèle 7B indique 50,4 h d'entraînement pour `wol_Latn`; cette valeur ne doit pas être attribuée comme résultat d'évaluation au checkpoint 300M v2. La fiche de présentation ne donne pas une liste suffisamment précise des sources de ces heures pour exclure tout recouvrement avec Anta/WolBanking. Pas de lien connu avec l'équipe des deux TTS. | **Réserver 2 à 8 h** pour 298 s d'audio sur CPU comme marge très grossière (RTF hypothétique 24 à 96×); ce n'est pas une performance annoncée par Meta. Pas de benchmark CPU dans la documentation examinée. Le modèle a surtout des mesures GPU; à n'exécuter qu'après un test de 5 clips, si la RAM le permet. |

### Candidats examinés mais non recommandés pour le plancher

- **CAYTU `whosper-large-v2` (Whisper large-v2 + adaptateur LoRA)** : la carte indique
  Wolof, français et anglais. L'adaptateur seul fait environ 63 Mo, mais il dépend de
  `openai/whisper-large-v2`, dont les poids complets font environ **6,17 Go (> 2 Go)**.
  Accès public/non gated; la carte CAYTU marque son adaptateur Apache-2.0. La fiche
  Hugging Face du modèle de base affiche Apache-2.0, tandis que la licence officielle du
  dépôt OpenAI Whisper est MIT : cette divergence de métadonnées doit être vérifiée pour
  les poids avant toute redistribution. La carte cite explicitement **Anta Women TTS
  Dataset** parmi les données d'entraînement. Le corpus local est un sous-ensemble de ce
  même jeu : le score sur le « plancher Anta » serait contaminé par un recouvrement direct.
  Je ne le recommande donc pas pour le plancher. Il pourrait être considéré uniquement
  comme transcription secondaire des sorties synthétiques, avec cette réserve et sans
  comparer son score auto-rapporté (WER/CER) à ceux d'autres fiches. Prévoir une exécution
  CPU de l'ordre de plusieurs heures; estimation non mesurée.
- **AI Hub Senegal `M-Kiriku-ASR`** : Whisper large-v3, Wolof/Pulaar/Sérère, carte
  Apache-2.0 mais dépôt gated : il faut accepter le partage des informations du compte
  Hugging Face pour accéder aux fichiers. Les poids font environ **6,17 Go (> 2 Go)**.
  La carte dit que l'entraînement combine Kallama, FLEURS, Alpha, Urban et **Wolof
  Banking**. Les 45 références WB du jeu de phrases proviennent de WolBanking77 : risque
  manifeste de fuite de données, donc candidat à exclure des mesures principales et du
  plancher WB. Même éditeur que le TTS Kiriku, ce qui ajoute un risque de circularité; cela
  ne prouve pas à lui seul que les données du TTS ont été partagées.
- **AI Hub Senegal `Kiriku-Wolof-ASR`** : Whisper large-v2, Wolof/français, carte
  Apache-2.0 mais gated selon la page du dépôt; poids d'environ **6,17 Go (> 2 Go)**.
  La carte annonce 88,27 h de parole experte, et les métadonnées mentionnent
  `galsenai/wolof-audio-data`, sans description complète des partitions ou des sources.
  Même éditeur que Kiriku TTS et provenance de données insuffisamment détaillée : ne pas
  le choisir comme primaire/plancher avant vérification de la provenance et des
  recouvrements.
- **Sunbird `asr-whisper-51-african-languages`** : l'identifiant exact fourni n'a pas
  permis de retrouver une fiche publique vérifiable. Les fiches Sunbird retrouvées
  concernent les modèles SALT (langues d'Ouganda), pas le wolof. Sans URL exacte, langue,
  licence, poids, données et API ne peuvent pas être établis; je ne propose pas de
  téléchargement sur la base d'un nom supposé.
- **Omnilingual CTC-300M v2**, variante moins coûteuse de la suite Meta : environ
  **1,3 GiB**, 325 millions de paramètres et environ 2 GiB de VRAM dans le tableau Meta.
  C'est une variante CTC sur encodeur Wav2Vec2 : elle est plus proche architecturalement
  du candidat SpeechBrain que la variante LLM proposée ci-dessus. Elle reste une option
  de repli si le téléchargement de 6,1 GiB est refusé; l'équipe doit d'abord confirmer
  l'estimation CPU et les conditions du checkpoint au moment du choix.

Les temps CPU pour les modèles Whisper et Meta ne sont pas publiés pour le matériel de ce
poste. Ils devront être mesurés sur le test à blanc, jamais présentés comme des résultats
connus. Tout téléchargement de modèle de plus de 2 Go sera annoncé et autorisé avant son
lancement.

## Naturalité : UTMOS

**Proposition : `utmos22_strong` via le dépôt SpeechMOS**, version du code épinglée à
`tarepan/SpeechMOS:v1.2.0`. Le dépôt est sous MIT; son `hubconf.py` indique que le
checkpoint provient du learner UTMOS strong officiel et le place également sous MIT.
Le fichier du checkpoint (`utmos22_strong_step7459_v1.pt`) fait **411 179 119 octets,
environ 392 MiB**. Le chargement est via `torch.hub` et le calcul s'effectue dans PyTorch
sur le poste : aucun endpoint distant d'inférence n'est appelé. Le téléchargement initial
du code et des poids vient toutefois de GitHub.

Le modèle resample en interne chaque signal vers **16 kHz**; le taux source doit être
fourni à l'appel. Mono est attendu. Il peut donc recevoir les WAV A à 16 kHz et les WAV B
à 22 050 Hz en transmettant leurs fréquences réelles. Sa référence d'entraînement est
VoiceMOS Challenge 2022, pas du wolof. Le score est une **prédiction MOS hors domaine
linguistique**, non une mesure perceptive validée pour le wolof; le consigner sans
interprétation. Pas de test local effectué.

Environnement proposé : `envs/utmos/.venv`, séparé des ASR, avec versions arrêtées après
le choix et le test d'installation. Le `pip freeze` réel sera conservé dans la
documentation des mesures à l'étape 6f, pas fabriqué à cette étape.

## Plancher ASR : corpus réel Anta disponible

Le chemin mentionné dans la mission, `data/corpus_prototype/`, **n'existe pas** dans le
dépôt. Le corpus présent est `scripts/corpus_prototype/`, extrait de
[`galsenai/anta_women_tts`](https://huggingface.co/datasets/galsenai/anta_women_tts)
(licence CC BY 4.0 sur la fiche du jeu).

Inventaire local constaté :

- `audio/` : 1 626 WAV mono, 44 100 Hz; les textes correspondants sont présents dans
  `manifest.csv`.
- `manifest_filtre.csv` : 1 550 lignes avec texte et fichiers audio existants; ce sont
  les 1 550 entrées classées `accepte` dans `rapport_qualite_audio.csv`.
- `rapport_qualite_audio.csv` : 1 626 entrées, dont 1 550 `accepte` et 76 `a_revoir`.
- `manifests/manifest_final.csv` : 1 604 lignes transcrites; réparties en
  `train.csv` (1 283), `validation.csv` (160) et `test.csv` (161).
- `textgrids/` et `textgrids_pre_remplis/` : 1 626 fichiers TextGrid chacun.
- `fine_tuning/` : métadonnées train/validation/test et résumé de préparation.

### Échantillon proposé

Pour éviter les 76 entrées signalées `a_revoir`, tirer 100 fichiers sans remise parmi les
1 550 lignes de `manifest_filtre.csv`, après tri alphabétique par `fichier_audio`, avec
`random.Random(20261216).sample(lignes, 100)`. La graine et l'ordre sont fixés; l'extrait
peut être régénéré sans modifier les données. Le tirage effectué pour cette proposition
totalise environ **353 s** (5 min 53 s). Les noms tirés sont :

```text
0168, 0945, 0451, 1613, 1185, 1131, 1349, 1561, 1067, 1024
0349, 1325, 0548, 0137, 1300, 1436, 0112, 0996, 1081, 0669
1235, 0887, 1558, 0681, 0074, 1380, 1412, 0929, 1239, 0939
0304, 1305, 0747, 0290, 0325, 0943, 1041, 0426, 1175, 1495
1540, 1215, 1622, 0898, 0120, 0241, 0230, 1002, 0504, 0473
1113, 1575, 0831, 0225, 0785, 0092, 0099, 1218, 0113, 0942
1312, 0377, 0637, 1602, 0808, 0305, 0039, 0762, 0359, 0327
0924, 0957, 0391, 1012, 0959, 0837, 1145, 0476, 1226, 0017
0139, 0852, 0355, 1466, 0406, 1516, 0484, 0636, 0955, 0312
0783, 0441, 1094, 1257, 1557, 0858, 0587, 0022, 1583, 1107
```

Chaque nombre désigne `extrait_<numéro>.wav`; sa référence reste la colonne `texte` du
manifeste. Ces enregistrements sont de la parole lue provenant du jeu Anta, pas des
locuteurs et phrases indépendants du jeu synthétisé. Ils peuvent refléter le domaine, les
voix et les textes employés à l'entraînement des ASR; pour Whosper, le recouvrement avec
Anta est explicitement déclaré. Le plancher sera donc un repère descriptif pour le même
ASR, et non une borne théorique indépendante.

## Protocole proposé après le choix (étapes 6b–6f, non exécutées)

1. Créer un environnement `.venv` distinct par ASR (`envs/asr_<nom>/.venv`) et
   `envs/utmos/.venv`. Pinner les versions après essai d'installation; consigner les
   sorties réelles de `pip freeze` dans `docs/`. Ne pas placer de token Hugging Face dans
   le dépôt.
2. Références : reprendre exclusivement le texte de
   `data/candidats_60_a_valider.csv`. Pour le plancher, reprendre le texte de
   `scripts/corpus_prototype/manifest_filtre.csv`. Tester Jiwer sur des cas connus avant
   les données. Documenter et journaliser les deux normalisations (stricte avec diacritiques,
   souple sans diacritiques), activables/désactivables; produire WER/CER corpus et moyenne
   par phrase.
3. Garder les deux versions sans en choisir une comme principale : **A**, originaux
   localement rééchantillonnés en 16 kHz mono sans changement de gain; **B**, copies de
   `audio_ecoute/`. Rééchantillonner/convertir en mémoire ou dans un dossier temporaire;
   ne pas modifier `audio/`, `audio_ecoute/`, les manifestes ni les phrases.
4. Faire d'abord l'essai à blanc sur cinq clips, afficher hypothèses, temps et mémoire,
   vérifier localement qu'aucun appel réseau ne transporte l'audio, puis exécuter le lot.
   Une erreur sur un clip doit être enregistrée dans sa ligne sans interrompre les autres.
5. Produire les trois CSV demandés : `mesures/mesures_auto.csv`,
   `mesures/plancher_asr.csv` (même ASR sur les 100 audios réels transcrits) et
   `mesures/resume_descriptif.csv` (n, moyenne, médiane, écart-type par modèle, ASR et
   version audio). Le schéma du plancher conserve les colonnes communes; UTMOS sera
   également calculé sur les extraits réels pour renseigner `utmos`, sauf décision
   contraire.
6. Ajouter les tests demandés pour WER, normalisation, schémas et intégrité des originaux;
   rédiger `docs/MESURES_AUTO.md`. Proposer séparément le diff de mise à jour de
   `.agents/ETAT_PROJET.md` et `.agents/COMMANDES.md` et attendre validation avant de
   l'appliquer.

## Contrôle d'intégrité initial et blocage à résoudre

Avant la rédaction de ce plan, les 120 SHA-256 calculés sur les WAV de `audio/` ont été
comparés à `data/manifest_audio.csv` : **120/120 ne correspondent pas**. Exemple :
`kiriku/WB001.wav` présent = `5C2347AD0B4FBBB4B8B2601F6F10D26DF7D10941CD661B7AE5DE77991D11A9F1`,
manifeste = `3E754888E2E74258EE3C22933A5672399E311A58142D040C9F3ACE92C989D2EF`.
Le SHA-256 du fichier manifeste au début du travail était
`56DE123780ED653750D7DE8A7F23B7A5C3C42CAD1F78AECD878FD5EAF6A198C7`. Aucun audio ni
manifeste n'a été écrit pendant cette reconnaissance. Cette incohérence existait donc
avant les travaux de l'étape 6a; il faut l'examiner et convenir de la source de vérité
avant tout calcul de l'étape 6c. Je n'ai pas modifié le manifeste pour la corriger.

## Sources vérifiées

- [SpeechBrain — modèle DVoice Wolof](https://huggingface.co/speechbrain/asr-wav2vec2-dvoice-wolof)
- [AI Hub Senegal — M-Kiriku-ASR](https://huggingface.co/AIHubSN/M-Kiriku-ASR)
- [AI Hub Senegal — Kiriku-Wolof-ASR](https://huggingface.co/AIHubSN/Kiriku-Wolof-ASR)
- [CAYTU — Whosper-large-v2](https://huggingface.co/CAYTU/whosper-large-v2)
- [OpenAI Whisper — licence amont](https://github.com/openai/whisper/blob/main/LICENSE)
- [Meta — dépôt Omnilingual ASR, langues, modèles et licences](https://github.com/facebookresearch/omnilingual-asr)
- [SpeechMOS — code, licence, API locale](https://github.com/tarepan/SpeechMOS)
- [UTMOS22 — implémentation officielle et description VoiceMOS](https://github.com/sarulab-speech/UTMOS22)
- [Anta Women TTS — jeu et licence affichée](https://huggingface.co/datasets/galsenai/anta_women_tts)

## Questions à trancher

1. Choisir DVoice seul, ou DVoice + Omnilingual LLM-300M v2 comme secondaire. Le second
   choix nécessite l'autorisation préalable d'un téléchargement de 6,1 GiB.
2. Confirmer l'utilisation locale de `utmos22_strong` (checkpoint d'environ 392 MiB),
   sachant que son score n'est pas validé pour le wolof.
3. Confirmer que les 100 extraits Anta proposés conviennent comme plancher descriptif.
4. Confirmer la source de vérité des WAV : les empreintes des 120 originaux ne correspondent
   pas à leur manifeste. Aucun traitement automatique ne doit commencer avant résolution
   de cette incohérence.
