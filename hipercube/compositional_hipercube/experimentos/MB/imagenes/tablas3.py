"""Resume resultados/e3_final.csv segun PLAN2.md: escribe pdf/cifras3.tex e imprime los veredictos. python3 tablas3.py"""
import pandas as pd, numpy as np
from scipy.stats import t
K = ["nivel", "semilla", "version", "forma", "noche"]
d = pd.read_csv("resultados/e3_final.csv", dtype={"version": str}).drop_duplicates(K, keep="last")
n_ = d.groupby(["nivel", "semilla"]).size(); ok = n_[n_ == n_.max()].index
d = d[pd.MultiIndex.from_frame(d[["nivel", "semilla"]]).isin(ok)]          # solo corridas completas
N = {"800": "800 imágenes", "3000": "3.000 imágenes", "sin_limite": "Sin límite"}
def s(n, v, f, q, m): return d[(d.nivel == n) & (d.version == v) & (d.forma == f) & (d.noche == q)].set_index("semilla")[m] * 100
def dif(a, b):
    x = (a - b).dropna(); k = len(x)
    return (x.mean(), t.ppf(.975, k - 1) * x.std(ddof=1) / np.sqrt(k), k) if k > 2 else (np.nan, np.nan, k)
def tx(r):
    c = f"{r[0]:+.1f} \\pm {r[1]:.1f}".replace(".", "{,}"); return f"$\\boldsymbol{{{c}}}$" if abs(r[0]) > r[1] else f"${c}$"
R, S_ = "100100", "000100"; A = "reparto_siestas"
P = {"Uno": ("1 separa", (R, A, "ninguna"), (R, "nada", "ninguna"), ("separa", "reconoce")), "Dos": ("2 sirve separar", (R, A, "mezcla"), (R, "nada", "mezcla"), ("completa_8", "reconoce")),
     "Tres": ("3 pieza 1", (R, A, "mezcla"), (S_, A, "mezcla"), ("completa_8", "reconoce")), "Cuatro": ("4 mezcla contra repaso", (R, A, "mezcla"), (R, A, "repaso"), ("completa_8", "reconoce"))}
X = {"filtro-mezcla": ((R, "nada", "mezcla_filtro"), (R, "nada", "mezcla")), "siestas-nada": ((R, "siestas", "mezcla"), (R, "nada", "mezcla")), "reparto-nada": ((R, "reparto", "mezcla"), (R, "nada", "mezcla")),
     "ambas-siestas": ((R, A, "mezcla"), (R, "siestas", "mezcla")), "ruido-sin (nada)": ((R, "nada", "mezcla"), (S_, "nada", "mezcla")), "ambas mezcla-sin dormir": ((R, A, "mezcla"), (R, A, "ninguna")), "sin ruido ambas-nada": ((S_, A, "mezcla"), (S_, "nada", "mezcla"))}
o = []; SEP = " \\sep\n"
def mac(n, fs): o.append("\\newcommand{\\%s}{%s}" % (n, SEP.join(" & ".join(f) + " \\\\" for f in fs)))
for k, (t_, a, b, ms) in P.items():
    rs = {n: [dif(s(n, *a, m), s(n, *b, m)) for m in ms] for n in N}; mac("dosRegla" + k, [[N[n]] + [tx(r) for r in rs[n]] for n in N])
    g = sum(r[0][0] > r[0][1] for r in rs.values()); p = sum(-r[1][0] > r[1][1] for r in rs.values()) if k in ("Dos", "Tres") else 0
    print(f"{t_}: gana {g}/3, pierde reconoce {p} ->", "SE CUMPLE" if g >= 2 and p == 0 else "NO"); [print("  ", n, *(f"{m} {r[0]:+.1f}±{r[1]:.1f} n{r[2]}" for m, r in zip(ms, rs[n]))) for n in N]
print("\nEXPLORACION")
for k, (a, b) in X.items(): print(k, *(f"| {n} " + " ".join(f"{m} {r[0]:+.1f}±{r[1]:.1f}" for m in ("completa_8", "reconoce", "separa") for r in [dif(s(n, *a, m), s(n, *b, m))]) for n in N))
T = {"nada": "Nada", "siestas": "Siestas", "reparto": "Reparto", A: "\\textbf{Reparto y siestas}"}; f = lambda x: f"{x.mean():.0f}" if len(x) else "--"
for v, nom in ((R, "dosConRuido"), (S_, "dosSinRuido")): mac(nom, [[t_] + [f(s(n, v, k, q, m)) for n in N for q, m in (("ninguna", "separa"), ("mezcla", "reconoce"), ("mezcla", "completa_8"))] for k, t_ in T.items()])
c = d[["nivel", "semilla"]].drop_duplicates().groupby("nivel").size(); o.append("\\newcommand{\\semTres}{%s}" % (c.min() if c.min() == c.max() else f"entre {c.min()} y {c.max()}"))
open("pdf/cifras3.tex", "w").write("\n".join(o) + "\n"); print("\n" + "\n".join(o)); print(c.to_dict())
