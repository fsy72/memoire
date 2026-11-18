# Guide de lecture ciblé — 4 articles de TTS général

*Pour chaque article, ce guide indique pourquoi le lire, où regarder en priorité et les questions auxquelles ta fiche de lecture doit répondre. Il ne contient volontairement aucun résumé : c'est à toi de répondre avec tes propres mots, en remplissant la fiche de lecture type (une fiche par article). Pense à noter pour chaque article la ou les langues de l'étude, car c'est ce qui te permettra plus tard de discuter la transposabilité au wolof.*

**Ordre de lecture conseillé** : Tacotron 2, puis FastSpeech 2, puis HiFi-GAN, puis UTMOS.

**Méthode de lecture rapide** : résumé, introduction, schéma de la méthode, tableau des résultats, section limites ou conclusion. Ne lis le détail mathématique que si une question de ta fiche l'exige.

## 1. Tacotron 2

**Référence** : Shen et al. (2018), *Natural TTS synthesis by conditioning WaveNet on mel spectrogram predictions*, ICASSP 2018, pp. 4779–4783.

**Pourquoi la lire** : c'est un modèle de référence des architectures neuronales de TTS. Elle t'aide à expliquer, dans tes bases théoriques, comment un système moderne est découpé.

**À lire en priorité** : le schéma d'ensemble du système, la description des deux blocs, la section d'évaluation.

**Questions pour ta fiche**

- Comment le système est-il découpé ? Que produit le premier bloc, et que fait le second ? Refais le schéma avec tes mots.
- Quelle représentation intermédiaire relie les deux blocs, et pourquoi ce choix ?
- Sur quelles données l'entraînement est-il fait (langue, heures, nombre de locuteurs) ? Ce volume est-il comparable à ton prototype de 1 à 2 heures ?
- Comment la qualité est-elle évaluée (type de score, auditeurs, systèmes de comparaison) ? Note les scores exacts avec la page.
- Comment le texte et l'audio sont-ils alignés ? Fais le lien avec la piste d'alignement évoquée par ton encadreur.
- Quelles limites les auteurs reconnaissent-ils ? Quelles limites vois-tu toi-même pour une langue peu dotée ?

**Où l'utiliser dans ton plan** : 2.1 (fonctionnement d'un TTS) et 2.2 (évolution des approches).

## 2. FastSpeech 2

**Référence** : Ren et al. (2021), *FastSpeech 2: Fast and high-quality end-to-end text to speech*, ICLR 2021.

**Pourquoi la lire** : elle permet de comparer deux familles de modèles acoustiques et de comprendre le rôle de l'alignement, de la durée et de la prosodie.

**À lire en priorité** : l'introduction (le problème des modèles précédents), le schéma du modèle, la partie sur les informations de prosodie, les tableaux de résultats.

**Questions pour ta fiche**

- Quel problème des modèles précédents les auteurs veulent-ils résoudre ? Reformule-le en une phrase.
- Comment le modèle gère-t-il la durée et l'alignement entre texte et audio ? A-t-il besoin d'un outil d'alignement externe, et lequel ? Fais le lien avec tes tâches de découpage et d'annotation phonétique.
- Quelles informations supplémentaires de prosodie le modèle utilise-t-il ? En quoi cela peut-il compter pour le wolof (voyelles longues, intonation) ?
- Sur quelles données (langue, volume) et avec quels résultats ? Compare avec les résultats de Tacotron 2, en notant bien si les conditions sont les mêmes.
- Quelles limites, et que faudrait-il pour l'adapter à peu de données ?

**Où l'utiliser dans ton plan** : 2.2, 2.4 (prosodie et spécificités du wolof) et 3.1 pour la comparaison d'architectures.

## 3. HiFi-GAN

**Référence** : Kong et al. (2020), *HiFi-GAN: Generative adversarial networks for efficient and high fidelity speech synthesis*, NeurIPS 2020, vol. 33, pp. 17022–17033.

**Pourquoi la lire** : ton encadreur a cité HiFi-GAN comme option de vocodeur. Elle t'aide à justifier ce choix dans la méthodologie.

**À lire en priorité** : l'introduction, la description générale du générateur et des discriminateurs, les résultats de qualité et de vitesse.

**Questions pour ta fiche**

- Quel est le rôle d'un vocodeur dans la chaîne ? Quelle est son entrée et sa sortie ?
- Explique avec tes mots le principe d'un réseau antagoniste génératif (GAN) : que fait le générateur, que font les discriminateurs ?
- Comment les auteurs mesurent-ils la qualité et la vitesse ? Avec quels systèmes comparent-ils ? Note les chiffres et la page.
- Sur quelles données le modèle est-il entraîné (un seul ou plusieurs locuteurs, quelle langue) ?
- Question ouverte à creuser dans d'autres sources : peut-on réutiliser un vocodeur déjà entraîné sur une autre langue pour le wolof, ou faut-il le réentraîner ?

**Où l'utiliser dans ton plan** : 2.3 (vocodeur) et la méthodologie (choix du vocodeur).

## 4. UTMOS

**Référence** : Saeki et al. (2022), *UTMOS: UTokyo-SaruLab system for VoiceMOS Challenge 2022*, Interspeech 2022, pp. 4521–4525.

**Pourquoi la lire** : elle te donne le fondement de l'une de tes métriques d'évaluation et surtout de quoi en discuter les limites.

**À lire en priorité** : le résumé, la section sur le VoiceMOS Challenge (données et objectif), la description du système, les résultats.

**Questions pour ta fiche**

- Que prédit exactement ce système, et à partir de quelles données a-t-il été entraîné ?
- Quel est le principe général (pas besoin du détail technique) ?
- Comment les auteurs mesurent-ils la fiabilité de la prédiction par rapport aux notes humaines ? Quelles métriques utilisent-ils, et quels sont les résultats ?
- Sur quels types de parole et quelles langues la validation a-t-elle été faite ? Qu'est-ce que cela implique pour une utilisation sur du wolof ?
- Que disent les auteurs ou le contexte du challenge sur le besoin d'évaluations humaines ?
- Conséquence pour ton protocole : comment justifier de combiner une note estimée automatiquement et un test d'écoute avec des locuteurs natifs ?

**Où l'utiliser dans ton plan** : 3.5 (évaluation).

## Après les quatre fiches

- Fais un tableau de synthèse : article, langue(s) de l'étude, volume de données, mesure utilisée, résultat principal, transposable au wolof (oui, non, à vérifier).
- Repère les questions restées sans réponse : elles indiquent les sources complémentaires à chercher.
- Envoie-moi une fiche remplie si tu veux que je relise ce qui manque ou ce qui est inexact.
