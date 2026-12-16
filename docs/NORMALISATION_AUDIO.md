# Copies normalisees destinees a l'ecoute

## Protocole retenu

- Cible de loudness integre : **-23 LUFS**.
- Plafond de true peak : **-1 dBTP**.
- LRA cible FFmpeg : **7 LU**.
- Outil : filtre EBU R128 `loudnorm`, en deux passes; seconde passe en mode lineaire
  (`linear=true`) si le plafond le permet, sinon FFmpeg utilise son mode dynamique.
- Une correction de gain constante peut etre appliquee apres la mesure de verification
  afin de compenser les ecarts de gating des extraits courts; elle est consignee dans le
  manifeste et ne modifie pas la dynamique.
- Format conserve : WAV PCM s16, mono, 22 050 Hz.
- Les fichiers sources restent dans `audio/` et ne sont jamais ecrases.

La sortie est ecrite sous `audio_ecoute/kiriku/` et `audio_ecoute/oolel/`. Le fichier
`audio_ecoute/manifest_ecoute.csv` consigne les chemins source et derives, les mesures
LUFS/true peak avant et apres traitement, le mode de normalisation et la version de
FFmpeg. Le script remesure chaque derive et refuse de publier le lot si une sortie
depasse 0,2 LU de la cible, 0,1 dBTP au-dessus du plafond, ou si la frequence, les canaux
ou la duree ont change.

Les copies normalisees servent uniquement a l'ecoute comparative. Elles ne remplacent
pas les originaux et ne doivent pas servir a recalculer les durees ou les facteurs temps
reel.

## Outil installe

FFmpeg `n9.1-34-g0cad0744d7-20261214`, build Windows x64 **LGPL shared** de
[FFmpeg-Builds](https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases), telecharge depuis
la source de builds Windows referencee par la
[page officielle FFmpeg](https://ffmpeg.org/download.html). L'archive a ete verifiee par
SHA-256 avant extraction. Le binaire indique LGPL v3 ou ulterieure; sa configuration ne
contient ni `--enable-gpl` ni `--enable-nonfree`. L'installation utilisateur est dans
`%LOCALAPPDATA%\Programs\FFmpeg-9.1` et n'est pas ajoutee au PATH global.

Documentation de la methode : [filtre loudnorm FFmpeg](https://ffmpeg.org/ffmpeg-filters.html#loudnorm)
et [licence FFmpeg](https://ffmpeg.org/legal.html). Ces informations ne constituent pas
un avis juridique.

Depuis la racine du depot, executer :

```powershell
python .\src\normaliser_audio_ecoute.py
```
