# Oolel-Voices API dans Docker

Serveur FastAPI autonome pour **soynade-research/Oolel-Voices** (synthèse vocale wolof et clonage vocal).
L'image embarque le modèle (`/opt/oolel-model`) et ses dépendances afin de fonctionner sans téléchargement ultérieur.

Le modèle est publié sous licence **AGPL-3.0** par **Soynade Research**. Conservez l'attribution et vérifiez la compatibilité de cette licence avant toute diffusion ou intégration dans un service.

## 1. Construire et lancer le serveur API (Port 8001)

Depuis ce dossier (`scripts/oolel`) :

```powershell
docker-compose up -d --build
```

Ou directement avec `docker` :

```powershell
docker build -t oolel-voices-api:latest .
docker run -d --name oolel-voices-api -p 8001:8001 --restart unless-stopped oolel-voices-api:latest
```

*(Avec GPU NVIDIA : ajoutez `--gpus all` dans `docker run` ou décommentez la section `deploy` dans `docker-compose.yml`.)*

Vérification :
- État du modèle : `http://localhost:8001/api/health`
- Documentation Swagger : `http://localhost:8001/docs`

## 2. Mode CLI (optionnel)

Le script `generer_oolel.py` reste disponible dans l'image pour générer un WAV en ligne de commande :

```powershell
docker run --rm --gpus all `
  --entrypoint python `
  -v "${PWD}\..\comparaison:/input:ro" `
  -v "${PWD}\..\comparaison\sorties:/output" `
  oolel-voices-api:latest `
  /app/generer_oolel.py `
  --text "Nanga def? Maa ngi fi rekk." `
  --reference-audio /input/reference.wav `
  --output /output/oolel_exemple.wav
```
