# Exécuter la préparation VITS sur Kaggle

## 1. Créer un Dataset privé

Dans Kaggle, créer un nouveau Dataset **privé**. Uploader le dossier
`corpus_prototype` en conservant sa structure interne. Le Dataset doit contenir
directement les dossiers suivants :

```text
audio/
fine_tuning/
manifests/
```

Ne rendez pas public ce Dataset sans avoir vérifié la licence du corpus source
et le droit de redistribuer les fichiers audio.

## 2. Importer et configurer le notebook

1. Créer un Notebook Kaggle, puis importer `kaggle_vits_preflight.ipynb`.
2. Dans le panneau **Input**, ajouter votre Dataset privé.
3. Dans **Settings**, sélectionner **Accelerator > GPU**. Le T4 x2 est le
   choix à privilégier lorsqu'il est disponible.
4. Modifier la première cellule de code : remplacer
   `corpus-tts-wolof-v1` par le slug affiché sous votre Dataset Kaggle, si ce
   nom a changé.
5. Exécuter toutes les cellules jusqu'à la confirmation de préparation.

## 3. Pourquoi le notebook ne lance pas encore l'entraînement

Ce notebook valide le GPU, la version de PyTorch, l'accès aux 1 604 WAV et les
métadonnées. Il installe aussi Coqui TTS dans la session. L'étape suivante est
de choisir et documenter le checkpoint exact à adapter.

Un VITS entraîné de zéro peut servir de référence, mais ce n'est pas du
fine-tuning. Le transfert d'un VITS pré-entraîné impose que son vocabulaire,
ses paramètres audio et son checkpoint soient compatibles avec le wolof.
Cette décision doit être consignée dans le protocole expérimental avant de
consommer le quota GPU Kaggle.

## Règles de reproductibilité

- Conserver le Dataset Kaggle privé et versionné.
- Ne pas modifier les fichiers sous `/kaggle/input`, ils sont en lecture seule.
- Écrire les sorties (journaux, checkpoints, échantillons) dans
  `/kaggle/working`.
- Noter dans le mémoire : GPU obtenu, version de PyTorch, version de Coqui TTS,
  date du run, graine et version du Dataset Kaggle.
