# Contraintes methodologiques et de securite

1. Ne jamais inventer de phrase, traduction ou transcription wolof.
2. Ne jamais modifier silencieusement le texte des 60 phrases. Toute normalisation doit
   etre explicite, journalisee et desactivable.
3. Ne jamais generer d'audio via les modeles : l'utilisateur a demande de s'en charger
   lui-meme. Les WAV deja presents sont des originaux a conserver.
4. Avant de changer l'utilisation d'un modele, relire sa fiche officielle et ne pas
   inventer son API.
5. Signaler tout telechargement de plus de 2 Go avant de le lancer.
6. Ne mettre aucun token Hugging Face dans le code, les fichiers ou Git.
7. Isoler les dependances par famille de modeles. Les scripts de donnees utilisent
   `envs/data_tooling/.venv` avec `openpyxl==3.1.5`.
8. Documenter ce qui est teste et distinguer strictement les resultats verifies des
   elements non testes.
9. Ne pas redistribuer le fichier prive de voix de reference Oolel.
10. Toute conclusion quantitative reste impossible tant que les mesures automatiques et
    le test d'ecoute ne sont pas realises.

## Licences connues

- Kiriku : acces Hugging Face conditionnel; licence explicite non visible dans la fiche
  consultee.
- Oolel-Voices : AGPL-3.0.
- WolBanking77 : CC BY 4.0, attribution a Kandji et al. (2025).

Details : `docs/LICENCES.md`.
