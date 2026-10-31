# Préparation du fine-tuning VITS wolof

## État de préparation

Le script `preparer_finetuning_vits.py` crée les trois fichiers de métadonnées
de la future expérience :

- `corpus_prototype/fine_tuning/metadata_train.txt` ;
- `corpus_prototype/fine_tuning/metadata_validation.txt` ;
- `corpus_prototype/fine_tuning/metadata_test.txt`.

Chaque ligne utilise le format `nom_du_wav|transcription`. Les audios restent
dans `corpus_prototype/audio` ; ils ne sont ni copiés ni modifiés.

## Décision expérimentale retenue

Le premier système sera un VITS monolocuteur, avec les transcriptions wolof
orthographiques et une représentation caractère par caractère. Cette première
expérience sert de référence reproductible. Elle évite de considérer le
lexique phonétique heuristique comme une vérité linguistique avant sa
validation par un spécialiste.

Le modèle est entraîné sur `metadata_train.txt`, contrôlé pendant
l'entraînement sur `metadata_validation.txt`, puis évalué une seule fois sur
`metadata_test.txt`. Le jeu de test ne doit pas être utilisé pour choisir des
hyperparamètres.

## Pré-requis matériels et logiciels

L'entraînement VITS demande une machine avec GPU. L'environnement actuel a
Python 3.9, sans PyTorch ni GPU NVIDIA détecté ; il ne faut donc pas démarrer
l'entraînement ici.

Sur la machine GPU retenue, créer un environnement Python 3.10 à 3.14, puis :

```powershell
py -3.11 -m venv .venv-tts
.\.venv-tts\Scripts\Activate.ps1
```

Installer d'abord PyTorch et torchaudio avec la commande adaptée à votre GPU,
fournie par https://pytorch.org/get-started/locally/ ; installer ensuite Coqui
TTS :

```powershell
pip install coqui-tts
```

Vérifier enfin :

```powershell
python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'GPU CUDA absent')"
tts --list_models
```

## Avant le lancement

1. Copier ce dossier de projet, y compris `scripts/corpus_prototype/audio`, sur
   la machine GPU.
2. Exécuter depuis `scripts` :

```powershell
python preparer_finetuning_vits.py
```

3. Fixer le modèle pré-entraîné et le checkpoint exact dans la fiche
   d'expérience, puis enregistrer la version de PyTorch, de Coqui TTS, le GPU,
   la graine aléatoire et les hyperparamètres.

## Limite importante

Ne pas réintégrer les 15 fichiers `a_corriger` avant d'avoir remplacé ou
re-découpé leurs WAV et répété le contrôle de qualité. Les données finales
actuelles constituent la référence de l'expérience 1.
