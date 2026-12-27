"""Une las dos lecturas del cribado y escribe cribado.csv (n, artículo, ambas decisiones, pasa)."""
import csv
from collections import Counter
from pathlib import Path

A = Path(__file__).resolve().parent


def leer(n):
    return list(csv.DictReader(open(A / n, encoding="utf-8")))


C = {r["s2"]: r for r in leer("candidatos.csv")}
S = {r["n"]: r for i in "12" for r in leer(f"cribado_s_{i}.csv")}
O = {r["n"]: r for i in "12" for r in leer(f"cribado_o_{i}.csv")}
F = []
for r in leer("orden.csv"):
    a, b, c = S[r["n"]], O[r["n"]], C[r["s2"]]
    F.append({"n": r["n"], "s2": r["s2"], "arxiv": c["arxiv"], "titulo": c["titulo"], "vias": c["vias"], "lector1": a["decision"], "lector2": b["decision"],
              "pasa": "si" if {a["decision"], b["decision"]} & {"si", "duda"} else "no", "nota1": a["nota"], "nota2": b["nota"]})
with open(A / "cribado.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(F[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(F)
print(Counter((x["lector1"], x["lector2"]) for x in F))
n = len(F)
p = lambda x: x != "no"
o = sum(p(x["lector1"]) == p(x["lector2"]) for x in F) / n
a1, a2 = (sum(p(x[k]) for x in F) / n for k in ("lector1", "lector2"))
e = a1 * a2 + (1 - a1) * (1 - a2)
print(f"pasan {sum(x['pasa'] == 'si' for x in F)} de {n}; coinciden en pasa/no pasa {o:.0%}, kappa {(o - e) / (1 - e):.2f}")
