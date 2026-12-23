# Données de démonstration (fictives)

Générées par `python3 scripts/generer_demo.py` (graine 42, 120 dossiers, décembre 2026, agences de démo 9114 et 9113).
Tous les noms, plaques, téléphones, emails, polices et compagnies sont **inventés**. Les structures et les calculs suivent `SPEC.md` :

- `dossier_lignes.csv` : codes action C, CT (temps T1/T2) et FR.
- Pièces = vitrage, kit de collage, gel capteur. Sous-total SGC = recyclage, produits connexes, frais VIN, recalibrage ADAS, forfait réparation.
- MO = temps × taux du tarif × (1 − remise MO).
- Franchise en % (mini, maxi, arrondi à l'euro inférieur) ou fixe ; dû client + dû assurance = TTC.
- Environ 5 % des factures sont suivies d'un avoir lié (`doc_precedent_id` / `doc_suivant_id`).

Séparateur `;`, encodage UTF-8, dates JJ/MM/AAAA, montants avec un point décimal.
