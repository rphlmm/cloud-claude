# Paris ⇄ Cancún, févr. → oct. 2027 : Air France / Air Caraïbes

Comparaison des **868 couples** aller (1–28 février 2027) × retour (1–31 octobre 2027),
1 adulte, classe économique, **vrais tarifs aller-retour** (pas une somme de deux allers simples).

- Source : ITA Matrix, interrogé avec [flight-cli](https://github.com/ak2k/flight-cli) (`flight calendar`), collecte du 27/11/2026.
- Air France : routage `AF+` (tous les vols commercialisés AF ; les moins chers sont AF650/AF651 directs CDG–CUN).
- Air Caraïbes : routage `TX+` (TX648/TX649 directs ORY–CUN).

## Résultats

| Fichier | Contenu |
|---|---|
| `results/couples_prix_croissant.csv` | les 868 couples du moins cher au plus cher (prix min AF/TX, prix AF, prix TX), sans tarif à la fin |
| `results/couples_prix_decroissant.csv` | idem, du plus cher au moins cher |
| `results/couples_prix.json` | même contenu en JSON |
| `results/tous_tarifs_croissant.csv` | les 736 tarifs AF et TX séparément, du moins cher au plus cher |
| `results/grille_min.csv` | grille aller (lignes) × retour (colonnes), prix min |

- 670 couples ont un tarif, 198 n'en ont pas (aucun vol ou aucun tarif pour ce couple).
- Prix : de **1 073 €** (1–4/02 → 12, 15, 17, 19, 22 ou 24/10, Air France direct) à **1 382 €** (20/02 → 10, 23 ou 30/10, Air Caraïbes).
- Air France est la moins chère sur 615 couples, Air Caraïbes sur 55.
- Retours 24–31 octobre : contrairement à l'hypothèse d'un horizon de vente au 23/10, Matrix les tarife déjà (164 couples, colonne `retour_24_31_oct`).
- Aucun tarif pour les retours des 7, 8 et 28 octobre ; les départs des 5 et 7 février n'ont de tarif qu'avec un retour du 24 au 31 octobre.
- Air Caraïbes ne vole qu'à certaines dates : départs les 1, 3, 6, 8, 10, 13, 15, 17, 20, 22, 24 et 27 février ; retours les 10, 11, 13, 16, 18, 20, 23, 25, 27 et 30 octobre.

## Reproduire (Mac)

```sh
git clone https://github.com/ak2k/flight-cli && cd flight-cli
uv venv && uv pip install -e . click
for C in AF TX; do for D in 215-264 265-272; do
  .venv/bin/flight calendar PAR CUN --start 2027-02-01 --end 2027-02-28 -d $D \
    --currency EUR --routing "$C+" --routing-ret "$C+" --format json > cal_${C}_$D.json
done; done
```

`matrix_data.py` restitue ces deux calendriers (contrôle MD5 contre l'export brut) et `rank.py` produit les fichiers de `results/`.

## Limites

- Point de vente non paramétrable dans flight-cli : les prix Matrix peuvent différer légèrement de Google Flights ou du site de la compagnie (exemple : 10/02 → 10/10 Air Caraïbes, 1 252 € sur Matrix contre 1 259 € sur Google Flights).
- Les prix évoluent : ils sont valables au 27/11/2026.
- Google Flights, sans navigateur, ne renvoie aucun aller-retour pour un séjour de cette durée, et a imposé un reCAPTCHA à l'adresse IP du serveur cloud ; d'où le passage par ITA Matrix.
