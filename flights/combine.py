#!/usr/bin/env python3
"""Combine les allers simples (oneway_raw.json) en couples aller x retour, tri décroissant."""
import csv, json, os, sys
from datetime import date

LAST_OPEN = date(2027, 10, 23)  # horizon de vente à 330 jours depuis le 27/11/2026


def best(flights, rule):
    c = [f for f in flights or [] if f["price"] and rule(f)]
    return min(c, key=lambda f: (f["price"], f["stops"])) if c else None


RULES = {
    "AF": lambda f: set(f["carriers"]) == {"AF"},         # itinéraire 100 % Air France
    "TX": lambda f: set(f["carriers"]) == {"TX"},         # itinéraire 100 % Air Caraïbes
}


def label(f):
    return " + ".join(l["flight"] for l in f["legs"]) + f" ({f['legs'][0]['from']}-{f['legs'][-1]['to']}, {f['stops']} esc.)"


def main(d):
    raw = json.load(open(os.path.join(d, "oneway_raw.json")))
    outs = sorted(v for v in raw.values() if v["kind"] == "out")
    rets = sorted((v for v in raw.values() if v["kind"] == "ret"), key=lambda v: v["date"])
    rows = []
    for o in outs:
        for r in rets:
            if date.fromisoformat(r["date"]) > LAST_OPEN:
                continue
            row = {"aller": o["date"], "retour": r["date"]}
            for k, rule in RULES.items():
                a, b = best(o["flights"], rule), best(r["flights"], rule)
                row[f"prix_{k}"] = a["price"] + b["price"] if a and b else None
                row[f"vols_{k}"] = f"{label(a)} / {label(b)}" if a and b else ""
            a = best(o["flights"], lambda f: set(f["carriers"]) <= {"AF", "TX"})
            b = best(r["flights"], lambda f: set(f["carriers"]) <= {"AF", "TX"})
            row["prix_min_AF_TX"] = a["price"] + b["price"] if a and b else None
            row["vols_min_AF_TX"] = f"{label(a)} / {label(b)}" if a and b else ""
            rows.append(row)
    rows.sort(key=lambda r: (r["prix_min_AF_TX"] is None, -(r["prix_min_AF_TX"] or 0)))
    with open(os.path.join(d, "combinaisons.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    json.dump(rows, open(os.path.join(d, "combinaisons.json"), "w"), indent=1, ensure_ascii=False)
    print(len(rows), "combinaisons")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results")
