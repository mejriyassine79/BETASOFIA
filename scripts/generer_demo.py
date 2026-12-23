#!/usr/bin/env python3
"""Génère un jeu de données FICTIF pour BetaSofia, au format du modèle de SPEC.md.

Noms, plaques, téléphones et polices sont inventés. Les structures et les règles
de calcul (lignes C/CT/FR, temps T1/T2, franchise %, mini, maxi ou fixe, avoirs
liés, dû client / dû assurance) reprennent celles du logiciel actuel.

Usage : python3 scripts/generer_demo.py [--seed 42] [--dossiers 120] [--sortie data/demo]
"""
import argparse
import csv
import datetime as dt
import os
import random

PRENOMS = ["Camille", "Hugo", "Inès", "Lucas", "Manon", "Nathan", "Chloé", "Yanis", "Sarah", "Théo",
           "Lina", "Adam", "Julie", "Mehdi", "Emma", "Rayan", "Léna", "Karim", "Zoé", "Bastien"]
NOMS = ["Moreau", "Lefèvre", "Garnier", "Faure", "Rousseau", "Blanchard", "Mercier", "Guérin", "Boyer",
        "Chevalier", "Perrin", "Morin", "Clément", "Gauthier", "Robin", "Masson", "Henry", "Roussel",
        "Mathieu", "Lemoine", "Brunet", "Dumont", "Fontaine", "Picard", "Renaud"]
SOCIETES = ["Transports Delta", "Loca Plus Services", "Flotte Équinoxe", "Atelier Horizon",
            "Batir Essonne", "Coursiers du Sud"]
VILLES = [("91000", "EVRY-COURCOURONNES"), ("91100", "CORBEIL-ESSONNES"), ("91450", "ETIOLLES"),
          ("91130", "RIS-ORANGIS"), ("91350", "GRIGNY"), ("91080", "COURCOURONNES"),
          ("91250", "SAINT-GERMAIN-LES-CORBEIL"), ("91540", "MENNECY"), ("91220", "BRETIGNY-SUR-ORGE")]
RUES = ["rue des Lilas", "avenue de la Gare", "allée des Tilleuls", "rue Victor Hugo", "chemin du Moulin",
        "place de la Mairie", "rue Pasteur", "boulevard de France"]
VEHICULES = [("RENAULT", "CLIO V", "VL"), ("PEUGEOT", "208 II", "VL"), ("PEUGEOT", "3008 II", "VL"),
             ("CITROEN", "C3 III", "VL"), ("VOLKSWAGEN", "GOLF VII", "VL"), ("DACIA", "SANDERO III", "VL"),
             ("TOYOTA", "YARIS IV", "VL"), ("FORD", "FOCUS IV", "VL"), ("SKODA", "FABIA III", "VL"),
             ("RENAULT", "TRAFIC III", "VU"), ("CITROEN", "JUMPY III", "VU"), ("BMW", "X1 F48", "4X4"),
             ("NISSAN", "QASHQAI III", "4X4"), ("VOLKSWAGEN", "TOURAN II", "MONC")]
COULEURS = ["BLANC", "GRIS", "NOIR", "BLEU", "ROUGE"]
# Compagnies fictives (le réseau réel a ses propres conventions, à paramétrer en production)
COMPAGNIES = [("ASSUR'ALPHA", 30), ("MUTUELLE BETA", 45), ("GAMMA ASSURANCES", 30),
              ("DELTA PROTECTION", 60), ("OMEGA FLOTTES", 45)]
TARIFS = [("BASE", 57.20, 57.20, 0), ("A2", 55.00, 55.00, 1), ("C", 44.40, 44.40, 0),
          ("F", 54.85, 54.85, 0), ("B1", 55.00, 55.00, 11), ("E26", 48.76, 48.76, 29)]
MODES = ["CARTE BANCAIRE", "30 JOURS", "45 JOURS FIN DE MOIS", "ACCORD PEC OK", "FLOTTE"]
CIRCONSTANCES = ["PROJECTION DE CAILLOUX", "EN STATIONNEMENT", "VANDALISME", "TEMPETE / GRELE"]
MOTIFS_DEPL = ["TOUS DEPLACEMENTS", "PROMENADE", "TRAJET TRAVAIL", "AUTRES"]
MOTIFS_NONREP = ["FELURE IMPORTANTE", "ELEMENT VITRE DETRUIT", "TROP D'IMPACTS", "IMPACT DANS LE CHAMP DE VISION"]
ORIGINES = ["ORIENTATION ASSUREUR", "RDV VIA INTERNET", "PASSAGE EN AGENCE", "APPORTEUR", "AUTRE"]
TECHNICIENS = ["T. Roux", "M. Benali", "J. Petit", "A. Fontaine"]

# Types d'intervention : (libellé vitrage, prix vitrage min-max, forfait MO, temps, niveau)
TYPES = {
    "PB": ("PARE-BRISE COLLE", (250, 850), ("FTMOPBCO", "REMPLACEMENT PARE-BRISE COLLE"), (1.9, 3.1)),
    "LAT": ("VITRE DE PORTE AV G", (90, 400), ("FTMOGLATJO", "REMPLACEMENT GLACE LATERALE JOINTEE"), (0.5, 1.3)),
    "LUN": ("LUNETTE AR", (300, 650), ("FTMOLUNET", "REMPLACEMENT LUNETTE ARRIERE"), (0.9, 1.6)),
    "REP": None,
}


def r2(x):
    return round(x + 1e-9, 2)


def plaque(rng):
    L = "ABCDEFGHJKLMNPQRSTVWXYZ"
    return f"{rng.choice(L)}{rng.choice(L)}-{rng.randint(100, 999)}-{rng.choice(L)}{rng.choice(L)}"


def telephone(rng):
    return f"06 {rng.randint(10, 99)} {rng.randint(10, 99)} {rng.randint(10, 99)} {rng.randint(10, 99)}"


def fr(d):
    return d.strftime("%d/%m/%Y") if d else ""


def generer(seed, nb, sortie):
    rng = random.Random(seed)
    os.makedirs(sortie, exist_ok=True)
    agences = [(1, "9114", "Agence de Corbeil-Essonnes (démo)"), (2, "9113", "Agence d'Évry (démo)")]
    tarifs = [(i + 1, *t) for i, t in enumerate(TARIFS)]
    compagnies = [(i + 1, n, d) for i, (n, d) in enumerate(COMPAGNIES)]
    assureurs = [(c[0], c[0], f"{c[1]} - GESTION SINISTRES", f"01 {rng.randint(40, 79)} 00 00 {i:02d}")
                 for i, c in enumerate(compagnies)]

    clients, vehicules = [], []
    for i in range(1, int(nb * 0.85) + 1):
        pro = rng.random() < 0.12
        cp, ville = rng.choice(VILLES)
        nom = rng.choice(SOCIETES) if pro else f"{rng.choice(NOMS).upper()} {rng.choice(PRENOMS)}"
        clients.append(dict(id=i, type="flotte" if pro else "particulier", nom=nom,
                            adresse=f"{rng.randint(1, 120)} {rng.choice(RUES)}", cp=cp, ville=ville,
                            tel_portable=telephone(rng), email=f"client{i}@exemple.fr",
                            consent_sms=int(rng.random() < 0.7), consent_email=int(rng.random() < 0.5)))
        marque, modele, cat = rng.choice(VEHICULES if not pro else VEHICULES[9:12])
        vehicules.append(dict(id=i, client_id=i, immat=plaque(rng), marque=marque, modele=modele,
                              couleur=rng.choice(COULEURS), categorie=cat, km=rng.randint(8000, 260000)))

    dossiers, lignes, franchises, documents, reglements = [], [], [], [], []
    num_doss = {1: 20000, 2: 30000}
    num_fac = {1: 9114200000, 2: 9113200000}
    doc_id = 0
    debut = dt.date(2026, 12, 1)
    for d_id in range(1, nb + 1):
        ag = 1 if rng.random() < 0.6 else 2
        num_doss[ag] += 1
        cli = rng.choice(clients)
        veh = vehicules[cli["id"] - 1]
        jour = debut + dt.timedelta(days=(d_id - 1) * 21 // nb)  # chronologique : numérotation continue
        if jour.weekday() == 6:
            jour += dt.timedelta(days=1)
        assure = rng.random() < 0.82
        comp = rng.choice(compagnies) if assure else None
        tarif = rng.choice(tarifs)
        kind = rng.choices(["PB", "LAT", "LUN", "REP"], [60, 22, 8, 10])[0]
        statut = rng.choices(["Devis", "En cours", "Planifié", "Facturé", "Payé"], [6, 8, 6, 40, 40])[0]

        # Lignes
        lg = []
        if kind == "REP":
            lg.append(("FTRPB1", "FR", 1, "REPARATION PARE-BRISE 1 IMPACT", 100.0, 0, 0, 0))
        else:
            lib, (pmin, pmax), (ref_mo, lib_mo), (tmin, tmax) = TYPES[kind]
            lg.append((f"{rng.randint(100000000, 999999999)}R", "C", 1, f"{lib} VE", r2(rng.uniform(pmin, pmax)),
                       rng.choice([0, 5, 10, 15, 18, 20, 25]), 0, 0))
            if kind == "PB":
                if rng.random() < 0.35:
                    lg.append(("FTRRECAL", "C", 1, "RECALIBRAGE ADAS", 115.0, rng.choice([0, 17]), 0, 0))
                    lg.append(("PBCAPTGEL", "C", 1, "GEL CAPTEUR", 25.0, rng.choice([0, 10, 15]), 0, 0))
                lg.append(("PKCK", "C", 1, "KIT COLLAGE", rng.choice([34.0, 36.0, 47.0, 51.75]), rng.choice([0, 10, 20]), 0, 0))
                lg.append(("PCRECY", "C", 1, "RECYCLAGE", rng.choice([3.5, 5.0, 5.5]), 0, 0, 0))
            lg.append(("PCPC", "C", 1, "PRODUITS CONNEXES", rng.choice([3.0, 5.5, 7.5]), 0, 0, 0))
            if rng.random() < 0.6:
                lg.append(("INTVIN", "C", 1, "FACTURATION VIN", rng.choice([2.0, 2.5, 5.0]), 0, 0, 0))
            t = r2(rng.uniform(tmin, tmax))
            t1, t2 = (t, 0) if rng.random() < 0.5 else (0, t)
            lg.append((ref_mo, "CT", None, lib_mo, None, None, t1, t2))

        pieces = sgc = mo = 0.0
        for o, (ref, act, q, lib, prix, rem, t1, t2) in enumerate(lg, 1):
            if act == "CT":
                taux = tarif[2] if t1 else tarif[3]
                mo += (t1 or t2) * taux * (1 - tarif[4] / 100)
            elif act == "FR" or ref in ("PCRECY", "PCPC", "INTVIN", "FTRRECAL"):  # sous-total SGC
                sgc += prix * (1 - rem / 100)
            else:
                pieces += q * prix * (1 - rem / 100)
            lignes.append(dict(dossier_id=d_id, ordre=o, reference=ref, action=act, quantite=q or "",
                               libelle=lib, prix_ht=prix if prix is not None else "", remise_pct=rem or "",
                               temps_t1=t1 or "", temps_t2=t2 or "", tva_pct=20, intervention_num=1))
        ht = r2(pieces + sgc + mo)
        tva = r2(ht * 0.20)
        ttc = r2(ht + tva)

        # Franchise
        du_cli = ttc
        if assure:
            mode_f = rng.choice(["aucune", "pct", "fixe"])
            pct = mini = maxi = fixe = 0
            if mode_f == "pct":
                pct, mini, maxi = rng.choice([10, 20, 25]), rng.choice([0, 30]), rng.choice([100, 260, 290])
                franchise = min(max(ttc * pct / 100, mini), maxi)
                franchise = float(int(franchise))  # arrondi à l'euro inférieur
            elif mode_f == "fixe":
                fixe = rng.choice([45, 79, 80, 100])
                franchise = float(fixe)
            else:
                franchise = 0.0
            if kind == "REP":
                franchise = 0.0
            du_cli = r2(min(franchise, ttc))
            franchises.append(dict(dossier_id=d_id, type="REPARATION" if kind == "REP" else "BDG", pct=pct,
                                   mini=mini, maxi=maxi, fixe=fixe, arrondi="EURO_INFERIEUR", assujetti_tva=0))
        du_ass = r2(ttc - du_cli)

        entree = jour
        fin = jour + dt.timedelta(days=rng.choice([0, 0, 1, 3]))
        dossiers.append(dict(
            id=d_id, agence_id=ag, numero=num_doss[ag], date_creation=fr(jour), statut=statut,
            client_id=cli["id"], vehicule_id=veh["id"], technicien=rng.choice(TECHNICIENS),
            lieu_intervention=rng.choices(["centre", "domicile"], [80, 20])[0], origine=rng.choice(ORIGINES),
            compagnie_id=comp[0] if comp else "", assureur_id=comp[0] if comp else "",
            police=f"P{rng.randint(10**8, 10**9 - 1)}" if assure else "",
            sinistre_num=f"S{rng.randint(10**7, 10**8 - 1)}" if assure else "",
            sinistre_date=fr(jour - dt.timedelta(days=rng.randint(1, 10))) if assure else "",
            sinistre_lieu=f"{cli['cp']} {cli['ville']}", circonstance=rng.choice(CIRCONSTANCES),
            motif_deplacement=rng.choice(MOTIFS_DEPL), motif_non_rep="" if kind == "REP" else rng.choice(MOTIFS_NONREP),
            tarif_id=tarif[0], mode_reglement=rng.choice(MODES[2:4]) if assure else rng.choice(MODES[:2]),
            date_entree=fr(entree), date_sortie=fr(fin) if statut in ("Facturé", "Payé") else "",
            pieces_ht=r2(pieces), sgc_ht=r2(sgc), mo_ht=r2(mo), ht=ht, tva=tva, ttc=ttc,
            du_client=du_cli, du_assurance=du_ass))

        if statut in ("Facturé", "Payé"):
            num_fac[ag] += 1
            doc_id += 1
            fac_id = doc_id
            commission = r2(ht * rng.choice([0, 0.001, 0.05, 0.08]))
            documents.append(dict(id=fac_id, dossier_id=d_id, type="facture", numero=num_fac[ag], date=fr(fin),
                                  ht=ht, tva=tva, ttc=ttc, du_client=du_cli, du_assurance=du_ass,
                                  commission=commission, doc_precedent_id="", doc_suivant_id="",
                                  envoye_assureur=int(assure), comptabilise=int(rng.random() < 0.7)))
            if statut == "Payé":
                if du_cli:
                    reglements.append(dict(document_id=fac_id, date=fr(fin), mode=rng.choice(["CB", "CHEQUE", "ESPECES"]),
                                           montant=du_cli, payeur="client"))
                if du_ass:
                    reglements.append(dict(document_id=fac_id, date=fr(fin + dt.timedelta(days=comp[2] if comp else 30)),
                                           mode="VIREMENT", montant=du_ass, payeur="assurance"))
            # Environ 5 % des factures sont annulées par un avoir (refus de PEC, erreur de saisie)
            if rng.random() < 0.05:
                num_fac[ag] += 1
                doc_id += 1
                documents.append(dict(id=doc_id, dossier_id=d_id, type="avoir", numero=num_fac[ag], date=fr(fin),
                                      ht=-ht, tva=-tva, ttc=-ttc, du_client=-du_cli, du_assurance=-du_ass,
                                      commission=-commission, doc_precedent_id=fac_id, doc_suivant_id="",
                                      envoye_assureur=0, comptabilise=0))
                documents[-2]["doc_suivant_id"] = doc_id

    tables = {
        "agences": ([dict(id=a, code=c, nom=n) for a, c, n in agences]),
        "tarifs": ([dict(id=t[0], code=t[1], taux_t1=t[2], taux_t2=t[3], remise_mo=t[4]) for t in tarifs]),
        "compagnies": ([dict(id=c[0], nom=c[1], delai_paiement_j=c[2]) for c in compagnies]),
        "assureurs": ([dict(id=a[0], compagnie_id=a[1], nom=a[2], telephone=a[3]) for a in assureurs]),
        "clients": clients, "vehicules": vehicules, "dossiers": dossiers, "dossier_lignes": lignes,
        "franchises": franchises, "documents": documents, "reglements": reglements,
    }
    for nom, rows in tables.items():
        with open(os.path.join(sortie, f"{nom}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=";")
            w.writeheader()
            w.writerows(rows)
    return {k: len(v) for k, v in tables.items()}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--dossiers", type=int, default=120)
    p.add_argument("--sortie", default=os.path.join(os.path.dirname(__file__), "..", "data", "demo"))
    a = p.parse_args()
    for table, n in generer(a.seed, a.dossiers, a.sortie).items():
        print(f"{table:16s} {n}")
