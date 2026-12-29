"""S9: la figura del apunte, desde los CSV."""
import sys

import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
import pandas as pd

from analizar import KS, con_auto
from base import AQUI

SAL = AQUI.parents[3] / "web/sitio/figuras"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8A929A", "axes.labelcolor": "#22262B",
                     "text.color": "#22262B", "xtick.color": "#5A636B", "ytick.color": "#5A636B", "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
                     "axes.grid": True, "grid.color": "#ECEEEF", "axes.axisbelow": True})
COL = {"dia": "#D9822B", "noche": "#6A5A94", "decidir": "#1F5F8B"}
QUE = {"dia": "al guardar de día", "noche": "al aceptar un sueño", "decidir": "al decidir"}


def panel(ax, d, medida, rs, esc):
    a = con_auto(d.astype({k: object for k in KS}), KS)
    fin = []
    for k in KS:
        x = a[(a[[o for o in KS if o != k]] == 0).all(axis=1)]
        s = x.groupby([k, "semilla"])[medida].mean().unstack(k) * esc
        dif = s.sub(s[0], axis=0)
        ax.plot(range(len(rs)), [dif[r].mean() for r in rs], color=COL[k], lw=2, marker="o", ms=5)
        for i, r in enumerate(rs):
            ax.scatter([i] * len(dif), dif[r], color=COL[k], s=9, alpha=.35, lw=0)
        fin.append((dif[rs[-1]].mean(), k))
    ax.axhline(0, color="#22262B", lw=.8)
    return fin


m = pd.read_csv(AQUI / "resultados/mapa_piloto.csv")
l = pd.read_csv(AQUI / "resultados/libreta_piloto.csv")
l = l[l.version == "sueño"].groupby([*KS, "datos", "ruido", "semilla"], as_index=False)[["recompensa", "r_auto"]].mean()
fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.6))
fa = panel(a, m[m.version == "sueño"], "metas", [0, 1, 2], 100)
fb = panel(b, l, "recompensa", [0, 1, 2, 3, 4], 1)
for ax, fin, paso, n in ((a, fa, 2.2, 3), (b, fb, .2, 5)):
    ax.set_xticks(range(n), ["igual"] + [f"tolerar\n{i}" for i in range(1, n)])
    y0 = 1e9
    for y, k in sorted(fin, reverse=True):
        y0 = min(y, y0 - paso)
        ax.text(n - 1 + .09 * n / 3, y0, QUE[k], color=COL[k], va="center", fontsize=8.5, fontweight="bold", bbox={"fc": "white", "ec": "none", "pad": 1})
    ax.set_xlim(-.15, n - 1 + .62 * n / 3)
    ax.grid(axis="x", visible=False)
a.set(ylabel="cambio en metas alcanzadas (puntos)", title="El mapa, sin azar")
b.set(ylabel="cambio en recompensa", title="La libreta, con azar")
fig.tight_layout()
fig.savefig(SAL / "S9_perillas.svg", metadata={"Date": None})
if sys.argv[1:]:
    fig.savefig(sys.argv[1], format="png", dpi=110)
