"""S1: las figuras del apunte, desde los CSV."""
import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import esfuerzo as e

SAL = e.AQUI.parents[3] / "web/sitio/figuras"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8A929A",
                     "axes.labelcolor": "#22262B", "text.color": "#22262B", "xtick.color": "#5A636B", "ytick.color": "#5A636B", "axes.titlesize": 9.5,
                     "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.grid": True, "grid.color": "#ECEEEF", "axes.axisbelow": True})
SUENO, DESP, NADA = "#1F5F8B", "#D9822B", "#8A929A"


def barras(ax, x, casos, forma):
    for j, (nombre, col, Y) in enumerate(casos):
        m, w = zip(*(e.intervalo(y) for y in Y))
        p = np.arange(len(x)) + (j - (len(casos) - 1) / 2) * .26
        ax.bar(p, m, .24, color=col, label=nombre)
        ax.errorbar(p, m, w, fmt="none", ecolor="#22262B", elinewidth=.8, capsize=2)
        for a, b, c in zip(p, m, w):
            ax.text(a, max(b + c, 0) + ax.get_ylim()[1] * .012, forma(b), ha="center", va="bottom", fontsize=7.5, bbox={"fc": "white", "ec": "none", "pad": .6})
    ax.set_xticks(range(len(x)), x)
    ax.grid(axis="x", visible=False)


f = pd.read_csv("resultados/mapa_final_resumen.csv")
d = pd.read_csv("resultados/mapa_final.csv")
fig, (a, b) = plt.subplots(1, 2, figsize=(8.4, 3.4), width_ratios=(1.25, 1))
a.set_ylim(0, 105)
barras(a, ["400", "800", "1.600"], [(n, c, [100 * g[k] for _, g in f.groupby("paseos")]) for n, c, k in
       (("nada extra", NADA, "nada extra"), ("despierto, mismo esfuerzo", DESP, "despierto M=100"), ("sueño", SUENO, "sueño"))], lambda v: f"{v:.0f}")
a.set(xlabel="paseos vividos", ylabel="metas alcanzadas (%)", title="Mismo esfuerzo, repartido en 100 metas")
a.legend(frameon=False, fontsize=8, loc="upper left")
Ms = [5, 10, 20, 30, 50, 100, 200, 300, 500, 1000]
Y = []
for s, g in d[(d.paseos == 800) & (d.version == "despierto")].groupby("semilla"):
    Y.append([100 * (g.exito * (g.usadas <= e.cupo_igualado(g.usadas, int(g.P.iloc[0]), M))).mean() for M in Ms])
b.plot(Ms, np.mean(Y, 0), color=DESP, marker="o", ms=4, lw=2)
g = f[f.paseos == 800]
b.axhline(100 * g["sueño"].mean(), color=SUENO, lw=2)
b.axhline(100 * g["nada extra"].mean(), color=NADA, lw=2)
b.text(1000, 100 * g["sueño"].mean() + 1.5, "sueño", color=SUENO, ha="right")
b.text(1000, 100 * g["nada extra"].mean() - 5, "nada extra", color="#5A636B", ha="right")
b.text(230, 61, "despierto", color="#99520F")
b.set_xscale("log")
b.set_xticks([5, 20, 100, 300, 1000], ["5", "20", "100", "300", "1.000"])
b.minorticks_off()
b.set(ylim=(30, 85), xlabel="metas entre las que se reparte el esfuerzo", title="Con 800 paseos: ¿cuántas veces se usa?")
fig.tight_layout()
fig.savefig(SAL / "S1_mapa.svg", metadata={"Date": None})

p = pd.read_csv("resultados/libreta_final.csv")
p = p[p.extra == 10_000].groupby(["version", "datos", "semilla"]).recompensa.mean()
fig, a = plt.subplots(figsize=(7.2, 3.3))
a.set_ylim(-.6, 4.7)
barras(a, ["500", "2.000", "8.000", "32.000"], [(n, c, [p[k, x].values for x in (500, 2000, 8000, 32000)]) for n, c, k in
       (("repasar lo vivido", NADA, "repaso"), ("repasar y pensar al decidir", DESP, "repaso, solo lo probado + mirar huecos"), ("soñar", SUENO, "sueño anclado"))],
       lambda v: f"{v:.1f}".replace(".", ",").replace("-", "−"))
a.axhline(4.158, color="#22262B", lw=1, ls=":")
a.text(-.45, 4.24, "lo mejor posible", fontsize=8)
a.axhline(0, color="#8A929A", lw=.7)
a.set(xlabel="pasos reales vividos", ylabel="recompensa", title="Tras 10.000 correcciones para cada uno")
a.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0, .92))
fig.tight_layout()
fig.savefig(SAL / "S1_libreta.svg", metadata={"Date": None})
if __import__("sys").argv[1:]:
    fig.savefig(__import__("sys").argv[1] + "/l.png", format="png", dpi=110)
    plt.figure(1).savefig(__import__("sys").argv[1] + "/m.png", format="png", dpi=110)
print("M=", dict(zip(Ms, np.mean(Y, 0).round(1))))
