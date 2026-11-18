# Plan de l'état de l'art — Synthèse vocale en wolof (TTS)

*Plan thématique pour rédiger l'état de l'art. Il reprend la structure demandée par l'encadreur, mais organise la revue par idées à défendre, plus solide qu'un enchaînement source par source. Chaque section indique l'idée centrale et les sources à lire pour la défendre. Les longueurs sont indicatives.*

## 1. Introduction (1 à 1,5 page)

- **Idée à défendre** : le wolof est massivement parlé mais très peu doté en technologies vocales, ce qui crée un enjeu scientifique et un enjeu social.
- **Contenu** : contexte, problématique (un TTS intelligible et naturel avec peu de données), objectifs, annonce du plan.
- **Sources** : l'article de synthèse arXiv 2601.09716 (état des ressources et de l'écosystème), WolBanking77 (argument de l'inclusion des personnes peu alphabétisées).

## 2. Bases théoriques (2 à 3 pages)

- **2.1 Fonctionnement d'un TTS** : texte → représentation acoustique → vocodeur → audio.
- **2.2 Évolution des approches** : concaténative, paramétrique (HMM), neuronale de bout en bout. Justifie pourquoi seule la dernière est réaliste avec peu de données.
- **2.3 Notions utiles à la suite** : prosodie, spectrogramme mel, vocodeur, transfer learning, few-shot / zero-shot.
- **2.4 Spécificités du wolof qui pèsent sur le TTS** : voyelles courtes et longues, gémination, consonnes prénasalisées, orthographe encore peu standardisée, alternance codique avec le français.
- **Sources** : l'étude sur la longueur vocalique (arXiv 1706.00465), une source sur l'orthographe du CLAD, le chapitre de synthèse de l'article 2601.09716 sur le wolof.

## 3. Revue de la littérature (5 à 7 pages)

### 3.1 Architectures candidates (la partie centrale)

VITS, XTTS v2, SpeechT5. Pour chacune : principe, données d'entraînement, capacité d'adaptation par fine-tuning ou few-shot, limites. Termine par un tableau comparatif qui sert de base à ton choix.

- **Sources** : Kim et al. (2021), Casanova et al. (2024), Ao et al. (2022).

### 3.2 TTS pour langues peu dotées

Quelles stratégies marchent avec peu de données (transfert depuis un modèle multilingue, voice cloning, volumes minimaux).

- **Sources** : Ogayo et al. (2022), plus des articles de TTS multilingue que tu trouveras via les références de XTTS et d'Ogayo.

### 3.3 TTS wolof

Chronologie des travaux (Tamgno et al. 2011, corpus et projet Diop et al., GalsenAI, CONCREE), avec une analyse critique : quels modèles, quelles données, quelle évaluation ont été publiés.

- **Sources** : le projet k4all, le dépôt Zenodo, les pages Hugging Face de GalsenAI et de CONCREE, et la section TTS de l'article 2601.09716.

### 3.4 Travaux connexes (ASR et modèles vocaux wolof)

Ce qu'ils apportent à un projet de TTS (corpus, représentations, difficultés d'orthographe).

- **Sources** : Sy et al. (2025), ALFFA (Gauthier et al. 2016).

### 3.5 Évaluation

MOS, UTMOS, WER, validation par des locuteurs natifs, avec les limites de chacune.

- **Sources** : tes articles d'architectures (leur section évaluation) et Ogayo et al.

### 3.6 Corpus et qualité des données

Pourquoi la qualité prime sur la quantité en TTS (contrairement à l'ASR), et ce que cela implique pour le choix du corpus.

## 4. Synthèse et positionnement (1 page)

- Ce qui existe, ce qui manque (pas de protocole d'évaluation standard, peu de comparaisons entre architectures sur un même corpus, peu de publications académiques).
- Le choix d'architecture que tu retiens, **motivé par les comparaisons de la section 3.1**, comme l'a demandé ton encadreur.
- La contribution visée par ton mémoire.

## 5. Bibliographie

- Format APA ou IEEE, selon la consigne de ton département. Vérifie chaque entrée (voir la liste des références douteuses dans `passation.md`).

## Ordre d'écriture conseillé

3.1 d'abord, car c'est elle qui justifie ton choix, puis 3.3, 2.4, 3.2, 3.5, 3.4, 3.6, et enfin l'introduction et le positionnement.
