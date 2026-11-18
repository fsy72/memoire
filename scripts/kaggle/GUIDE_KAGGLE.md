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

## 3. Lancer la référence VITS

Une fois `kaggle_vits_preflight.ipynb` validé, importer
`kaggle_vits_baseline.ipynb` dans Kaggle, ajouter le même Dataset en entrée,
activer le GPU et exécuter les cellules dans l'ordre.

Le notebook de référence fait trois choses :

- il crée sous `/kaggle/working` une copie mono à 22,05 kHz des seuls jeux
  `train` et `validation` ;
- il vérifie que le vocabulaire déclaré couvre tous les caractères réels des
  transcriptions wolof ;
- il exécute 5 époques de test et écrit les checkpoints sous
  `/kaggle/working/vits_wolof_baseline/`.

Les 5 premières époques sont une vérification technique, pas un résultat de
qualité. Elles permettent notamment de détecter une erreur de format, une
incompatibilité de version ou un dépassement de mémoire GPU avant un run long.
Si la mémoire GPU est insuffisante, passer `BATCH_SIZE = 8` à `4` dans la
dernière cellule.

Si Kaggle attribue deux GPU et que Coqui affiche `2 active GPUs`, redémarrer la
session Kaggle puis exécuter le notebook depuis la première cellule. Celle-ci
fixe `CUDA_VISIBLE_DEVICES=0` avant le chargement de PyTorch afin d'utiliser un
seul GPU. Ce redémarrage est indispensable si PyTorch a déjà été importé dans
la session.

Un VITS entraîné de zéro sert de référence, mais ce n'est pas du fine-tuning.
Le transfert d'un VITS pré-entraîné impose que son vocabulaire,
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
