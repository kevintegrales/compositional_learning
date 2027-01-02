"""Resume resultados/e4_final.csv segun PLAN3.md y escribe pdf/cifras4.tex. python3 tablas4.py"""
import pandas as pd, numpy as np
from scipy.stats import t
d = pd.read_csv("resultados/e4_final.csv", dtype={"version": str, "nivel": str}).drop_duplicates(["nivel", "semilla", "version", "como"], keep="last")
N = {"500": "500", "2000": "2.000", "10000": "10.000"}; n_ = d.groupby(["nivel", "semilla"]).size(); d = d[pd.MultiIndex.from_frame(d[["nivel", "semilla"]]).isin(n_[n_ == n_.max()].index)]
def s(n, v, c, m="atrapa", e=100): return d[(d.nivel == n) & (d.version == v) & (d.como == c)].set_index("semilla")[m] * e
def dif(a, b): x = (a - b).dropna(); k = len(x); return x.mean(), t.ppf(.975, k - 1) * x.std(ddof=1) / k ** .5, k
def tx(r): c = f"{r[0]:+.1f} \\pm {r[1]:.1f}".replace(".", "{,}"); return f"$\\boldsymbol{{{c}}}$" if abs(r[0]) > r[1] else f"${c}$"
R, S_ = "100100", "000100"; f = []; h = []
for n in N:
    A = dif(s(n, R, "noche"), s(n, S_, "noche")); B = dif(s(n, R, "noche", "distancia", 1000), s(n, S_, "noche", "distancia", 1000)); C = dif(s(n, R, "noche", "imposibles"), s(n, S_, "noche", "imposibles"))
    l = lambda x: x[x.index >= 25]; A2 = dif(l(s(n, R, "noche")), l(s(n, S_, "noche"))); D = dif(s(n, R, "dia_256"), s(n, S_, "dia_256")); E1 = [dif(s(n, v, "noche"), s(n, v, c)) for v in (R, S_) for c in ("dia_64", "dia_256", "vivido_poco")]
    print(n, "n", A[2], "atrapa %.1f±%.1f" % A[:2], "| dist %.1f±%.1f" % B[:2], "| imp %.1f±%.1f" % C[:2], "| solo 25-29 %.1f±%.1f n%d" % A2, "| dia256 %.1f±%.1f" % D[:2], "\n   noche-(64,256,vivido) con/sin ruido", *("%.1f±%.1f" % x[:2] for x in E1), "\n  ", (s(n, R, "noche") - s(n, S_, "noche")).round(0).tolist(), {v: {c: round(s(n, v, c).mean()) for c in ("dia_1", "dia_64", "dia_256", "noche", "vivido_poco", "vivido_mucho")} for v in (R, S_)})
    f.append(f"{N[n]} ejemplos & {s(n,R,'noche').mean():.0f} & {s(n,S_,'noche').mean():.0f} & {tx(A)} & {tx(B)} & {tx(A2)} \\\\"); h.append(f"{N[n]} ejemplos & {tx(E1[3])} & {tx(E1[4])} & {tx(E1[5])} \\\\")
open("pdf/cifras4.tex", "w").write("\\newcommand{\\tresRegla}{%s}\n\\newcommand{\\tresNoche}{%s}\n\\newcommand{\\semCuatro}{%d}\n" % (" \\sep\n".join(f), " \\sep\n".join(h), A[2]))
