#!/usr/bin/env python3
"""Classe les 28 x 23 couples (aller février 2027, retour 1-23 octobre 2027) par prix décroissant."""
import csv
import json
from datetime import date, timedelta

from matrix_data import fares

OUT = [date(2027, 2, 1) + timedelta(d) for d in range(28)]
RET = [date(2027, 10, 1) + timedelta(d) for d in range(23)]

by = {}
for c, a, r, p, o in fares():
    by.setdefault((a, r), {})[c] = p

rows = []
for a in OUT:
    for r in RET:
        f = by.get((a, r), {})
        best = min(f.items(), key=lambda kv: kv[1]) if f else (None, None)
        rows.append({"aller": a.isoformat(), "retour": r.isoformat(), "nuits": (r - a).days,
                     "prix_min_eur": best[1], "compagnie_min": best[0],
                     "prix_AF_eur": f.get("AF"), "prix_TX_eur": f.get("TX")})

priced = sorted((x for x in rows if x["prix_min_eur"]),
                key=lambda x: (-x["prix_min_eur"], x["aller"], x["retour"]))
empty = [x for x in rows if not x["prix_min_eur"]]

with open("results/couples_prix_decroissant.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(priced + empty)
json.dump({"source": "ITA Matrix via flight-cli (ak2k/flight-cli), calendrier aller-retour, collecte 2026-11-27",
           "trajet": "Paris (CDG/ORY) - Cancún (CUN), 1 adulte, économique, EUR",
           "compagnies": {"AF": "routage AF+ (vols commercialisés Air France)", "TX": "routage TX+ (Air Caraïbes)"},
           "couples_total": len(rows), "couples_avec_tarif": len(priced), "couples_sans_tarif": len(empty),
           "par_prix_decroissant": priced, "sans_tarif": empty},
          open("results/couples_prix_decroissant.json", "w"), indent=1, ensure_ascii=False)

# grille lisible : aller en lignes, retour en colonnes, prix min AF/TX
with open("results/grille_min.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["aller \\ retour"] + [r.strftime("%d/%m") for r in RET])
    for a in OUT:
        w.writerow([a.strftime("%d/%m")] + [min(by.get((a, r), {}).values(), default="") for r in RET])

print(len(rows), "couples ;", len(priced), "avec tarif ;", len(empty), "sans tarif")
from collections import Counter
print("répartition prix :", sorted(Counter(x["prix_min_eur"] for x in priced).items(), reverse=True))
print("compagnie la moins chère :", Counter(x["compagnie_min"] for x in priced))
print("TOP 10 décroissant :", [(x["aller"][5:], x["retour"][5:], x["prix_min_eur"], x["compagnie_min"]) for x in priced[:10]])
print("10 moins chers :", [(x["aller"][5:], x["retour"][5:], x["prix_min_eur"], x["compagnie_min"]) for x in priced[-10:]])
print("sans tarif, départs :", Counter(x["aller"][5:] for x in empty).most_common(8))
print("sans tarif, retours :", Counter(x["retour"][5:] for x in empty).most_common(8))
