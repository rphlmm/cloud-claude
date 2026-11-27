#!/usr/bin/env python3
"""Classe les 28 x 31 = 868 couples (aller 1-28 février 2027, retour 1-31 octobre 2027).

Produit dans results/ :
- couples_prix_croissant.csv / couples_prix_decroissant.csv / .json : prix min AF/TX par couple
- tous_tarifs_croissant.csv : chaque tarif AF et TX séparément
- grille_min.csv : aller en lignes x retour en colonnes
"""
import csv
import json
from collections import Counter
from datetime import date, timedelta

from matrix_data import fares

OUT = [date(2027, 2, 1) + timedelta(d) for d in range(28)]
RET = [date(2027, 10, 1) + timedelta(d) for d in range(31)]
LAST_OPEN_ASSUMED = date(2027, 10, 23)

ALL = fares() + fares(late=True)
by = {}
for c, a, r, p, o in ALL:
    by.setdefault((a, r), {})[c] = p

rows = []
for a in OUT:
    for r in RET:
        f = by.get((a, r), {})
        best = min(f.items(), key=lambda kv: kv[1]) if f else (None, None)
        rows.append({"aller": a.isoformat(), "retour": r.isoformat(), "nuits": (r - a).days,
                     "prix_min_eur": best[1], "compagnie_min": best[0],
                     "prix_AF_eur": f.get("AF"), "prix_TX_eur": f.get("TX"),
                     "retour_24_31_oct": r > LAST_OPEN_ASSUMED})

priced = [x for x in rows if x["prix_min_eur"]]
empty = [x for x in rows if not x["prix_min_eur"]]
asc = sorted(priced, key=lambda x: (x["prix_min_eur"], x["aller"], x["retour"]))
desc = sorted(priced, key=lambda x: (-x["prix_min_eur"], x["aller"], x["retour"]))

fields = ["rang"] + list(rows[0])
for name, lst in (("croissant", asc), ("decroissant", desc)):
    with open(f"results/couples_prix_{name}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows({"rang": i, **x} for i, x in enumerate(lst, 1))
        w.writerows({"rang": "", **x} for x in empty)

json.dump({"source": "ITA Matrix via flight-cli (ak2k/flight-cli), calendrier aller-retour, collecte 2026-11-27",
           "trajet": "Paris (CDG/ORY) - Cancún (CUN), 1 adulte, économique, EUR",
           "compagnies": {"AF": "routage AF+ (vols commercialisés Air France)", "TX": "routage TX+ (Air Caraïbes)"},
           "couples_total": len(rows), "couples_avec_tarif": len(priced), "couples_sans_tarif": len(empty),
           "par_prix_croissant": asc, "sans_tarif": empty},
          open("results/couples_prix.json", "w"), indent=1, ensure_ascii=False)

with open("results/tous_tarifs_croissant.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["rang", "compagnie", "aller", "retour", "nuits", "prix_eur", "aeroport_paris"])
    for i, (c, a, r, p, o) in enumerate(sorted(ALL, key=lambda f: (f[3], f[0], f[1], f[2])), 1):
        w.writerow([i, c, a, r, (r - a).days, p, o])

with open("results/grille_min.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["aller \\ retour"] + [r.strftime("%d/%m") for r in RET])
    for a in OUT:
        w.writerow([a.strftime("%d/%m")] + [min(by.get((a, r), {}).values(), default="") for r in RET])

print(len(rows), "couples ;", len(priced), "avec tarif ;", len(empty), "sans tarif ;", len(ALL), "tarifs AF+TX")
print("compagnie la moins chère :", Counter(x["compagnie_min"] for x in priced))
print("retours 24-31 oct avec tarif :", sum(x["retour_24_31_oct"] for x in priced))
print("sans tarif, retours :", sorted(Counter(x["retour"][8:] for x in empty).items()))
