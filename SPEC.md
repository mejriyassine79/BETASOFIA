# BetaSofia : cahier des charges technique

Version 1, 23/12/2026. Ce document s'appuie sur le prototype `index.html` et sur l'analyse du logiciel actuel (AlphaSofia) utilisé par les agences. Il dit **quoi** construire. Le prototype montre **à quoi ça ressemble**.

## 1. Contexte et objectif

- Utilisateurs : un groupe d'agences de remplacement et de réparation de vitrage automobile (franchise d'un réseau national), environ 7 agences en Essonne.
- Aujourd'hui : un logiciel client lourd (Windows via Citrix), une base par agence, aucune vue consolidée, pas d'usage tablette.
- Cible : une application web multi-agences, utilisable sur PC (bureau) et sur tablette (atelier).
- Agence pilote : **9114 (Corbeil-Essonnes)**. Les autres agences suivent une fois la pilote validée.
- Démarche : BetaSofia commence **en complément** du logiciel actuel (pilotage, atelier, CRM). La facturation officielle reste dans l'ancien outil tant que la bascule n'est pas décidée.

## 2. Périmètre fonctionnel (écrans du prototype)

Le menu est groupé en 4 sections. Chaque écran ci-dessous existe dans le prototype (`data-v="…"`).

### 2.1 Exploitation
| Écran | Clé | Rôle |
|---|---|---|
| Tableau de bord | `tableau` | CA du jour et du mois, poses du jour, dossiers à facturer, alertes (dus, rejets, stock). Vue groupe pour la direction. |
| Dossiers | `dossiers` | Liste filtrable (agence, statut, période, assureur, technicien) et fiche dossier. |
| Nouveau devis | `nouveau` | Saisie rapide : client, véhicule (plaque), assurance, type de dommage, pièce, main-d'œuvre. |
| Planning des poses | `planning` | Agenda par technicien et par jour, glisser-déposer, poses en agence ou à domicile. |
| Ordres de réparation | `atelier` | Vue tablette du technicien : photos obligatoires (avant, dommage, pose), calibrage ADAS avec 3 pièces jointes de diagnostic (entrée, recalibrage, sortie), signature client. |
| Véhicules de courtoisie | `courtoisie` | Prêt et retour : photos et état (km, carburant, dégâts) au départ et au retour, conditions de prêt signées. |
| RDV en ligne | `rdv` | Page publique de prise de rendez-vous par le client final. |

### 2.2 Clients et CRM
| Écran | Clé | Rôle |
|---|---|---|
| Clients | `clients` | Fiche 360° : coordonnées, véhicules, dossiers, factures, consentements RGPD (SMS, email), flottes. |
| Tâches et relances | `taches` | Relances devis, documents manquants, appels de satisfaction. |
| Assureurs | `assureurs` | Conventions, délais de paiement, taux de rejet, motifs de rejet. |
| Apporteurs et prospects | `apporteurs` | Garages, concessions, flottes ; pipeline (À contacter, Contacté, Rendez-vous, Proposition, Signé). |
| Campagnes SMS | `campagnes` | Envoi ciblé, uniquement aux clients ayant donné leur consentement. |
| Satisfaction | `avis` | Note après intervention, suivi des avis négatifs. |

### 2.3 Gestion
| Écran | Clé | Rôle |
|---|---|---|
| Factures et avoirs | `factures` | Facture issue du dossier, avoir lié à une facture d'origine. |
| Encaissements | `caisse` | Règlements (CB, chèque, virement, espèces), remise de chèques, clôture de caisse. |
| Liste des dus | `dus` | Impayés client et assurance, ancienneté, relances. |
| Stock et commandes | `stock` | Stock agence, commandes fournisseurs, réception. |
| Contrôle achats | `achats` | Rapprochement factures de vente et achats fournisseurs (pièce achetée = pièce facturée). |
| Statistiques | `stats` | CA, marge, panier moyen, par agence, technicien, assureur, type de vitrage. |
| Catalogue et tarifs | `tarifs` | Références pièces, prix, grilles de main-d'œuvre par tarif. |

### 2.4 Administration
| Écran | Clé | Rôle |
|---|---|---|
| Comptabilité | `compta` | Export FEC, clôture mensuelle (un mois en cours ne peut pas être clôturé). |
| Paramètres | `parametres` | Agences, utilisateurs, rôles et droits. |
| Journal des accès | `journal` | Qui a vu ou modifié quoi, quand, depuis où. |
| Sécurité | `securite` | MFA, sessions, politique de mots de passe. |

## 3. Cycle de vie d'un dossier

```
Devis ──► Ouvert / En cours ──► Planifié ──► Posé (OR terminé) ──► Facturé ──► Payé ──► Clôturé
   │                                                        │
   └──► Perdu (devis non transformé)                         └──► Avoir (annule tout ou partie d'une facture)
```

Règles :
- Un dossier a un **numéro unique par agence**, incrémental.
- Une facture a un numéro unique, **préfixé par le code agence** (ex. `9114` + séquence). Numérotation continue, sans trou (obligation légale).
- Une facture émise est **non modifiable**. Toute correction passe par un **avoir** qui référence la facture d'origine, puis une nouvelle facture si besoin. Chaque document garde les liens « document précédent » et « document suivant ».
- Indicateurs à afficher dans la liste : statut, envoi électronique à l'assureur fait ou non, comptabilisé ou non.
- Un dossier peut être mis « en sommeil ».

## 4. Règles métier de facturation

### 4.1 Lignes d'un dossier
Chaque ligne : référence, code action, quantité, libellé, prix unitaire HT, remise %, temps de main-d'œuvre T1 ou T2, taux de TVA, numéro d'intervention (un dossier peut avoir plusieurs interventions).

Codes action observés :
- `C` : consommé / fourniture (vitrage, kit de collage, produits connexes, recyclage, gel capteur, recalibrage ADAS, frais de VIN).
- `CT` : main-d'œuvre au temps (forfait de pose avec un temps T1 ou T2).
- `FR` : forfait de réparation d'impact.

### 4.2 Main-d'œuvre
- Deux niveaux de temps : **T1** et **T2**. Chaque **tarif** (grille liée à l'assureur ou au client) donne un taux horaire pour T1 et T2, et peut porter une remise.
- Montant MO = temps × taux × (1 − remise).

### 4.3 Totaux (onglet « Pied »)
- Totaux bruts : pièces, sous-total SGC (fournitures et forfaits), main-d'œuvre.
- Remises hors lignes : sur pièces, sur MO, sur facture (en % et en montant).
- HT, TVA, TTC.
- Répartition **Dû client / Dû assurance** : dû client = franchise + vétusté + à charge + TVA client ; dû assurance = TTC − dû client.
- **Commission** apporteur ou assureur calculée par dossier.

### 4.4 Franchise
- Prise en charge (PEC) par type : bris de glace, réparation. Si un dossier a une intervention bris de glace et une réparation, une règle de cumul s'applique (paramétrable par assureur).
- Franchise exprimée en **% avec mini et maxi**, ou en **montant fixe**. Arrondi paramétrable (ex. euro inférieur).
- Option « assujetti TVA » : le client professionnel récupère la TVA, la TVA reste due par le client.

### 4.5 Assurance et sinistre
Champs : compagnie, assureur (gestionnaire), numéro de police, numéro de sinistre, date et heure du sinistre, lieu, circonstance (projection de cailloux, stationnement, vandalisme…), motif de déplacement, motif de non-réparation (fêlure importante, élément détruit, trop d'impacts…), « pare-brise réparable », « déjà réparé ».

### 4.6 Mode de règlement
Lié au client ou à l'assureur : carte bancaire, 30 jours, 45 jours fin de mois, fin de mois 45 jours, accord de prise en charge assureur (OK / KO), flotte.

### 4.7 Flottes et partenaires
Un client peut être une flotte (loueur, grand compte) avec un partenaire, une procédure, une référence client et un tarif dédiés.

## 5. Modèle de données (première version)

```
agence(id, code, nom, adresse, siret)
utilisateur(id, agence_id, nom, email, role, mfa_actif, actif)
client(id, type[particulier|pro|flotte], nom, adresse, cp, ville, tel_fixe, tel_portable, email,
       consent_sms, consent_email, partenaire_id, tarif_id, mode_reglement_id)
vehicule(id, client_id, immat, marque, modele, couleur, categorie[VL|VU|4X4|MONC], km, vin)
compagnie(id, nom, groupe, delai_paiement_j)
assureur(id, compagnie_id, nom, telephone)
tarif(id, code, taux_t1, taux_t2, remise_mo)
dossier(id, agence_id, numero, date_creation, statut, client_id, vehicule_id, technicien_id,
        lieu_intervention[centre|domicile|relais], origine, compagnie_id, assureur_id, police,
        sinistre_num, sinistre_date, sinistre_lieu, circonstance, motif_deplacement, motif_non_rep,
        tarif_id, mode_reglement_id, date_entree, date_debut, date_fin, date_sortie, en_sommeil, devis_num)
dossier_ligne(id, dossier_id, ordre, reference, action[C|CT|FR], quantite, libelle, prix_ht,
              remise_pct, temps_t1, temps_t2, tva_pct, intervention_num)
franchise(dossier_id, type[BDG|REPARATION], pct, mini, maxi, fixe, arrondi, assujetti_tva)
document(id, dossier_id, type[facture|avoir], numero, date, ht, tva, ttc, du_client, du_assurance,
         commission, doc_precedent_id, doc_suivant_id, envoye_assureur, comptabilise)
reglement(id, document_id, date, mode, montant, payeur[client|assurance], remise_cheque_id)
ordre_reparation(id, dossier_id, statut, signature_client, cal_adas_ok)
photo(id, ordre_reparation_id|pret_id, slot, url, prise_le)
piece_jointe(id, dossier_id, type[diag_entree|recalibrage|diag_sortie|autre], url)
vehicule_pret(id, agence_id, immat, modele) ; pret(id, vehicule_pret_id, dossier_id, depart_km,
     depart_carburant, retour_km, retour_carburant, etat_depart, etat_retour)
journal(id, utilisateur_id, action, objet, objet_id, ip, horodatage)
```

## 6. Rôles et droits

Rôles : Direction, Gérant, Secrétariat, Comptabilité, Technicien. La matrice de droits est dans le prototype (`RIGHTS` dans `index.html`, un caractère par rôle dans cet ordre).

Règles fortes :
- Un utilisateur ne voit que **son agence**, sauf la Direction (toutes les agences).
- Le Technicien n'a accès qu'aux ordres de réparation et au stock (lecture).
- Les coordonnées clients en clair sont réservées à la Direction. Les autres rôles voient des coordonnées masquées sauf besoin (ex. appel du client depuis le dossier).

## 7. Exigences de sécurité (demande de la tête de réseau)

- Authentification forte : mot de passe + **MFA obligatoire**, sessions courtes, verrouillage après échecs.
- Chiffrement : HTTPS (TLS 1.2 minimum) partout ; base chiffrée au repos ; champs sensibles (téléphone, email, adresse) chiffrés en colonne.
- Hébergement en France ou dans l'UE, chez un hébergeur certifié (HDS non requis, ISO 27001 souhaité).
- **Traçabilité** : chaque consultation ou modification d'un dossier ou d'un client est inscrite au journal, non modifiable.
- Sauvegardes chiffrées quotidiennes, conservées 30 jours, copie hors site, test de restauration mensuel.
- RGPD : registre des traitements, consentements SMS et email, droit d'accès et d'effacement, durée de conservation.
- Aucune donnée réelle dans le dépôt Git ni dans les environnements de test.

## 8. Contraintes produit

- **Design original** : BetaSofia a sa propre interface. Ne pas reproduire la marque ni les écrans d'AlphaSofia.
- Couleurs du réseau : bleu `#01438F`, jaune `#FFDD00`.
- Écran atelier pensé pour **tablette** (gros boutons, appareil photo, usage avec des gants).
- Français uniquement, formats français (dates JJ/MM/AAAA, montants `1 234,56 €`).

## 9. Priorités pour l'agence pilote (9114)

1. Authentification, agences, utilisateurs, rôles, journal.
2. Clients, véhicules, dossiers (lignes, totaux, franchise), devis.
3. Planning et ordres de réparation tablette (photos, ADAS).
4. Véhicules de courtoisie.
5. Factures, avoirs, encaissements, liste des dus.
6. Statistiques, CRM, campagnes SMS.
7. Comptabilité (FEC, clôture), import des données de l'ancien logiciel.

## 10. Questions ouvertes

- Envoi électronique des factures aux assureurs : par quel canal (plateforme du réseau, EDI) ? À vérifier avec la tête de réseau.
- Reprise des données : exports disponibles depuis l'ancien logiciel (Excel/CSV) et accord de la tête de réseau.
- Validation du contrat de franchise avant de remplacer la facturation officielle.
