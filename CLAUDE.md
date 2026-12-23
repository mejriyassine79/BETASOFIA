# BetaSofia : consignes pour le développement

- Le besoin fonctionnel est dans `SPEC.md`. Le prototype visuel est `index.html` (fichier unique, données fictives générées dans le navigateur).
- Langue de l'interface : français. Formats français (JJ/MM/AAAA, `1 234,56 €`).
- **Jamais de données clients réelles** dans le dépôt, les tests ou les captures. Utiliser des données fictives.
- Design propre à BetaSofia, couleurs `#01438F` et `#FFDD00`. Ne pas reproduire la marque ni les écrans d'un logiciel tiers.
- Les factures émises ne sont jamais modifiées : une correction passe par un avoir lié à la facture d'origine. Numérotation continue par agence.
- Chaque accès ou modification d'un dossier ou d'un client doit être journalisé.
- Tester le prototype : `python3 -m http.server` puis http://localhost:8000.
