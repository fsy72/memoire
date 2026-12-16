# Commandes de controle

Executer depuis la racine du projet (`C:\Users\fallou_sy\Desktop\Mémoire`). Aucune de
ces commandes n'appelle un modele TTS.

## Structure

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\run_all.ps1 -CheckOnly
```

## Jeu final de phrases

```powershell
.\envs\data_tooling\.venv\Scripts\python.exe .\src\verifier_jeu_final.py
```

Cette commande doit afficher : `Jeu final valide : 60 phrases, textes et validations presentes.`

## Manifeste audio

Le script suivant inspecte uniquement les WAV existants, recalcule durees, frequences,
canaux et SHA-256, et n'appelle aucun modele :

```powershell
.\envs\data_tooling\.venv\Scripts\python.exe .\src\creer_manifest_audio.py
```

**Attention :** il reecrit `data/manifest_audio.csv` et pourrait ecraser les temps de
generation renseignes manuellement. Demander l'accord de l'utilisateur avant de
l'executer.

Avant toute analyse de performance, verifier que chaque `facteur_temps_reel` est calcule
selon la convention documentee : `temps_generation_secondes / duree_secondes`.

## Facteur temps reel (si des temps de generation sont disponibles)

Le calcul est `temps_generation_secondes / duree_secondes`, en utilisant les valeurs deja
inscrites dans le manifeste. Le script ajoute le facteur dans une copie du manifeste et
ne modifie pas la colonne `temps_generation_secondes`. Sans temps de generation, le facteur
reste vide. Les temps peuvent etre fournis dans un CSV externe avec les colonnes `modele`,
`id` et `temps_generation_secondes`, associees par modele et ID.

```powershell
python .\src\calculer_facteur_temps_reel.py
```

Pour fournir des temps depuis un CSV externe :

```powershell
python .\src\calculer_facteur_temps_reel.py --temps-generation "C:\my-files-batch\python\frontend\temps_generation_secondes.csv"
```

La sortie par defaut est `data/manifest_audio_avec_rtf.csv`; utiliser `--in-place` pour
remplacer explicitement le manifeste source.

## Copies normalisees pour l'ecoute

Les originaux dans `audio/` ne sont jamais modifies. Le script ci-dessous cree les copies
dans `audio_ecoute/{kiriku,oolel}/` et un manifeste de mesures dans
`audio_ecoute/manifest_ecoute.csv`. La convention retenue est -23 LUFS integres, -1 dBTP
et LRA 7 avec le filtre EBU R128 `loudnorm` de FFmpeg en deux passes. Une correction de
gain constante, consignee dans le manifeste, compense au besoin le gating des extraits
courts. Chaque copie est remesuree; le script s'arrete si le resultat depasse 0,2 LU de
tolerance ou 0,1 dBTP de tolerance au plafond.

```powershell
python .\src\normaliser_audio_ecoute.py
```

Le script utilise `ffmpeg` dans le `PATH` ou, par defaut, l'installation utilisateur
`%LOCALAPPDATA%\Programs\FFmpeg-9.1\bin\ffmpeg.exe`. Il refuse d'ecraser un dossier
`audio_ecoute` existant.

## Etat Docker, lecture seule

```powershell
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
curl.exe --silent http://localhost:8000/api/health
curl.exe --silent http://localhost:8001/api/health
```

Ne lancer ces commandes que si Docker est demarre. Elles ne declenchent pas de synthese.
