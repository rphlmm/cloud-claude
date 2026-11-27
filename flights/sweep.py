#!/usr/bin/env python3
"""Balayage Google Flights Paris <-> Cancún (Air France / Air Caraïbes), allers simples.

Google Flights ne publie pas de tarif aller-retour pour un séjour de ~8 mois
(février -> octobre) : la page de résultats revient vide. On interroge donc
chaque date en aller simple (filtre compagnies AF,TX côté Google), puis on
combine aller x retour pour obtenir le prix des 28 x N couples.

Dépendance : pip install flights  (bibliothèque "fli", transport page de recherche)
Usage : python3 sweep.py out_dir
"""
import json, os, random, sys, time
from datetime import date, timedelta

from fli.search import SearchFlights
from fli.search._decoders import parse_flight_row
from fli.search._proto import encode_tfs_payload, encode_tfs_segment
from fli.search._tfs import fetch_payload, page_url

PAR, CUN, CARRIERS = ["CDG", "ORY"], ["CUN"], ["AF", "TX"]
OUT_DATES = [date(2027, 2, 1) + timedelta(d) for d in range(28)]
RET_DATES = [date(2027, 10, 1) + timedelta(d) for d in range(31)]


def one_way(client, origin, dest, day):
    tfs = encode_tfs_payload(encode_tfs_segment(origin, dest, day.isoformat(), carriers=CARRIERS),
                             is_one_way=True)
    url = page_url(tfs, "EUR", "fr", "FR")
    inner = fetch_payload(client, url)
    if inner is None:
        return None, url
    rows = [r for i in (2, 3) if isinstance(inner[i], list) for r in (inner[i][0] or [])]
    out = []
    for r in rows:
        try:
            f = parse_flight_row(r)
        except Exception:
            continue
        out.append({
            "price": f.price, "currency": f.currency, "stops": f.stops, "duration_min": f.duration,
            "carriers": sorted({l.airline.name for l in f.legs}),
            "legs": [{"flight": f"{l.airline.name}{l.flight_number}", "from": l.departure_airport.name,
                      "to": l.arrival_airport.name, "dep": l.departure_datetime.isoformat(),
                      "arr": l.arrival_datetime.isoformat()} for l in f.legs],
        })
    return out, url


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "oneway_raw.json")
    data = json.load(open(path)) if os.path.exists(path) else {}
    jobs = [("out", d, PAR, CUN) for d in OUT_DATES] + [("ret", d, CUN, PAR) for d in RET_DATES]
    client = SearchFlights().client
    for kind, d, o, de in jobs:
        key = f"{kind}:{d.isoformat()}"
        if key in data and data[key]["flights"] is not None:
            continue
        flights, url = None, None
        for attempt in range(6):
            flights, url = one_way(client, o, de, d)
            if flights is not None:
                break
            wait = 45 * (attempt + 1)
            print(f"{key} throttled, retry in {wait}s", flush=True)
            time.sleep(wait)
        data[key] = {"kind": kind, "date": d.isoformat(), "url": url, "flights": flights,
                     "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        json.dump(data, open(path, "w"), indent=1, ensure_ascii=False)
        best = min((f["price"] for f in flights or [] if f["price"]), default=None)
        print(f"{key}: {len(flights) if flights is not None else 'ERR'} vols, min={best}", flush=True)
        time.sleep(random.uniform(12, 20))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results")
