"""Audit indépendant de deux échanges sur la banque Pythia strong 61."""
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import gzip
import json
import re

fichier = Path(__file__).resolve().parents[1] / "prospectif/mesures/new-pythia.json.gz"
with gzip.open(fichier, "rt", encoding="utf-8") as flux:
    archive = json.load(flux, parse_float=Fraction)
assert archive["complete"] and archive["model"][0] == "EleutherAI/pythia-14m"
cas, = (c for c in archive["cases"] if c["mode"] == "strong" and c["seed"] == 61)
assert cas["done"] and cas["n"] == 7
votes = [re.search(r"vote: ([AB])\.", texte).group(1) for texte in cas["train"]]
print("Votes", votes)
H = {}
for ligne in cas["paths"]:
    signes = ligne["sign"]
    marges = ligne["train"]["m"]
    assert len(signes) == len(marges) == len(votes) == 7
    assert set(signes) <= {-1, 1}
    i = sum(1 << k for k, s in enumerate(signes)
            if ("A" if s == 1 else "B") == votes[k])
    assert i not in H
    H[i] = signes, marges
assert set(H) == set(range(128))

def avantage(i, j):
    """Score vrai moins score échangé, par coordonnée, avant pondération."""
    a, x = H[i]
    b, y = H[j]
    return [s*m + t*n - t*m - s*n for s, t, m, n in zip(a, b, x, y)]

for i, j in [(55, 62), (99, 110)]:
    z = avantage(i, j)
    print(i, j, [float(v) for v in z], float(sum(z)))
aretes = [(sum(avantage(i, j)), i, j) for i, j in combinations(range(128), 2)
          if (i ^ j).bit_count() == 1]
print("Arêtes", len(aretes), "strictement positives", sum(v > 0 for v, _, _ in aretes))
v, i, j = min(aretes)
print("Minimum", float(v), i, j)

# L'optimalité exige deux avantages positifs ou nuls pour les mêmes poids.
a = avantage(55, 62)
b = avantage(99, 110)
assert a[0] > 0 and b[0] < 0 and b[2] < 0
print("w0/w3 >=", float(-a[3] / a[0]))
print("w0/w3 <=", float(-b[3] / b[0]), "-", float(b[2] / b[0]), "* w2/w3")
certificat = [12*x + y for x, y in zip(a, b)]
assert all(v <= 0 for v in certificat) and any(v < 0 for v in certificat)
assert len(aretes) == 448 and min(aretes)[0] > 0
print("12 fois le premier avantage + le second", [float(v) for v in certificat])
print("Aucune pondération strictement positive ne satisfait les deux échanges.")
