"""Prix aller-retour ITA Matrix (via flight-cli `flight calendar`), Paris -> Cancún, 1 adulte, éco, EUR.

Collecte du 27/11/2026 : deux requêtes calendrier (départs 01-28/02/2027, séjours 215-264 nuits),
l'une en routage « AF+ » (vols commercialisés Air France), l'autre en « TX+ » (Air Caraïbes).
Le prix de chaque couple suit la structure prix(retour) + supplément(départ) ; cette table la
restitue à l'identique (contrôle MD5 contre l'export brut : 560 couples, cd01d32d9b2b9a38474be88650e51590).
"""
from datetime import date

# --- Air France : CDG -> CUN (AF650 direct à l'aller), retour CUN -> CDG -----------------------
AF_RET = {1: 1099, 2: 1186, 3: 1099, 4: 1099, 5: 1099, 6: 1099, 9: 1099, 10: 1186, 11: 1099,
          12: 1073, 13: 1099, 14: 1140, 15: 1073, 16: 1099, 17: 1073, 18: 1099, 19: 1073,
          21: 1186, 22: 1073}  # pas de tarif AF trouvé les 7, 8, 20 et 23 octobre
AF_DEP_SUPPL = {**{d: 0 for d in (1, 2, 3, 4)},
                **{d: 25 for d in (8, 9, 10, 11, 15, 16, 17, 18, 19, 22, 23, 24, 25, 26, 27, 28)},
                **{d: 66 for d in (12, 13, 21)}, 14: 112, 20: 165, 6: 200}  # 5 et 7 févr. : aucun tarif
AF_ONLY = {6: {1, 3, 12, 15, 17, 19}}
# Retours 24-31 octobre (requête complémentaire 265-272 nuits, 140 couples AF + 36 TX,
# contrôle MD5 29aeb12daf138d4954a267c3b716137d) : ouverts aussi aux départs des 5 et 7 février.
AF_RET_LATE = {24: 1073, 25: 1099, 26: 1098, 29: 1098, 31: 1098}
AF_DEP_SUPPL_LATE = {5: 271, 7: 271}
AF_EXCLUDE = {14: {21}, 20: {2, 10, 14, 21}}

# --- Air Caraïbes : ORY <-> CUN direct (TX648 / TX649) ----------------------------------------
TX_RET = {10: 1252, 11: 1222, 13: 1222, 16: 1252, 18: 1222, 20: 1222, 23: 1252}
TX_RET_LATE = {25: 1222, 27: 1222, 30: 1252}
TX_DEP_SUPPL = {**{d: 0 for d in (1, 3, 8, 10, 15, 17, 22, 24)}, **{d: 30 for d in (6, 13, 27)}, 20: 130}


def fares(late=False):
    """Liste (compagnie, aller, retour, prix_eur, aéroport_paris).

    Retours du 1er au 23 octobre ; avec late=True, retours du 24 au 31 octobre uniquement.
    """
    out = []
    if late:
        for dep, sup in {**AF_DEP_SUPPL, **AF_DEP_SUPPL_LATE}.items():
            for ret, p in AF_RET_LATE.items():
                out.append(("AF", date(2027, 2, dep), date(2027, 10, ret), p + sup, "CDG"))
        for dep, sup in TX_DEP_SUPPL.items():
            for ret, p in TX_RET_LATE.items():
                out.append(("TX", date(2027, 2, dep), date(2027, 10, ret), p + sup, "ORY"))
        return out
    for dep, sup in AF_DEP_SUPPL.items():
        for ret, p in AF_RET.items():
            if dep in AF_ONLY and ret not in AF_ONLY[dep]:
                continue
            if ret in AF_EXCLUDE.get(dep, ()):
                continue
            out.append(("AF", date(2027, 2, dep), date(2027, 10, ret), p + sup, "CDG"))
    for dep, sup in TX_DEP_SUPPL.items():
        for ret, p in TX_RET.items():
            out.append(("TX", date(2027, 2, dep), date(2027, 10, ret), p + sup, "ORY"))
    return out


if __name__ == "__main__":
    import hashlib
    for late in (False, True):
        L = sorted(f"{c},{a},{r},{p},{o}" for c, a, r, p, o in fares(late))
        print(len(L), hashlib.md5("\n".join(L).encode()).hexdigest())
