"""Títulos ya recolectados en busqueda/ que nombran sueño, imaginación o planificación con modelo, y además algo discreto o de igualdad.
Uso: python3 4_titulos.py -> datos/titulos.csv. (El plan pedía solo la primera condición: daba más de mil títulos, muchos de imágenes médicas.)"""
import csv, gzip, re
from pathlib import Path
A = Path(__file__).resolve().parent
B = A.parent.parent / "busqueda"
SUE = re.compile(r"\bdream|\bsleep|\bimagin(?:ed?|ation|ary|ing)\b|\bdyna\b|prioriti[sz]ed sweeping|consolidat|generative replay|value iteration|tabulation|world model|model.based (?:deep )?(?:rl|reinforcement)|derived.*mdp|synthetic experience", re.I)
DIS = re.compile(r"discret|quanti[sz]|codebook|\bvq|tabul|\bgraph|symbol|hash|count|binary|abstract|finite|token|exact|spik|non-parametric|episodic|state merging|reachab", re.I)
visto = {r["arxiv"] for r in csv.DictReader(open(A / "datos/universo.csv", encoding="utf-8")) if r["arxiv"]}
T = {}
for op, p in ((gzip.open, "candidatos_nivel1.csv.gz"), (gzip.open, "dirigidas_resultados.csv.gz"), (open, "direccion_a/candidatos.csv")):
    for r in csv.DictReader(op(B / p, "rt", encoding="utf-8-sig")):
        t = r["titulo"]
        if SUE.search(t) and DIS.search(t) and r.get("arxiv", "") not in visto:
            T[t.lower()] = dict(arxiv=r.get("arxiv", ""), titulo=t, origen=p.split("/")[-1].split(".")[0] if "/" not in p else "direccion_a")
F = sorted(T.values(), key=lambda r: r["arxiv"])
w = csv.DictWriter(open(A / "datos/titulos.csv", "w", newline="", encoding="utf-8"), ["arxiv", "titulo", "origen"])
w.writeheader(); w.writerows(F)
print(len(F))
for r in F: print(r["arxiv"], r["titulo"][:100])
