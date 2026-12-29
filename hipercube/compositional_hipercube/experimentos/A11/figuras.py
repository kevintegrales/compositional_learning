"""Figuras de A11 para el apunte. Uso: python3 figuras.py"""
from pathlib import Path

import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from scipy.stats import t

AQUI = Path(__file__).resolve().parent
SAL = AQUI.parents[3] / "web" / "sitio" / "figuras"
TINTA, GRIS = "#22262B", "#66707A"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "text.color": TINTA, "axes.labelcolor": TINTA, "xtick.color": GRIS, "ytick.color": GRIS,
                     "axes.edgecolor": "#8A929A", "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .7, "svg.hashsalt": "a11"})


def idea():
    fig, ax = plt.subplots(figsize=(5.6, 2.3))
    ax.set(xlim=(0, 100), ylim=(0, 42))
    ax.axis("off")

    def caja(x, y, w, s, c):
        ax.add_patch(FancyBboxPatch((x, y), w, 8, boxstyle="round,pad=0,rounding_size=1.5", fc=c + "22", ec=c, lw=1.2))
        ax.text(x + w / 2, y + 4, s, ha="center", va="center", fontsize=8)

    def flecha(a, b, s, dx=0, dy=1.6):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9, color=GRIS, lw=1))
        ax.text((a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, s, ha="center", fontsize=7.5, color=GRIS)

    caja(0, 17, 26, "código imaginado", "#66707A")
    caja(60, 32, 40, "primera fila: se revisa ya", "#1F5F8B")
    caja(60, 17, 40, "segunda fila: se revisa luego", "#6B4FB3")
    caja(60, 2, 40, "se descarta", "#66707A")
    flecha((27, 23), (59, 36), "lejos de todo lo anotado", -8, 3.5)
    flecha((27, 21), (59, 21), "parecido a uno anotado", 0)
    flecha((27, 19), (59, 6), "igual a uno anotado", -8, -5)
    fig.savefig(SAL / "A11_filas.svg", bbox_inches="tight", metadata={"Date": None})


def resultado():
    d = pd.read_csv(AQUI / "resultados" / "final.csv")
    s = d.groupby(["regla", "semilla", "mundo", "n_trans", "ruido"]).exito.mean().groupby(["regla", "semilla"]).mean().unstack() * 100
    m, e = s.mean(axis=1), t.ppf(.975, s.shape[1] - 1) * s.std(axis=1) / s.shape[1] ** .5
    fig, ax = plt.subplots(figsize=(5.2, 2.9))
    ax.plot([-.2, 2.1], [m["igual"]] * 2, color="#1F5F8B", lw=1.5, ls=(0, (4, 2)))
    ax.text(2.12, m["igual"] + 2.2, "igual (no depende de esto)", va="center", fontsize=8)
    for nom, R, c, mk, dx in [("descartar (tolerar)", {0: "tolerar 1", 1: "tolerar 2", 2: "tolerar 4"}, "#D9822B", "v", -.04), ("aplazar hasta el final", {0: "aplazar 1", 1: "aplazar 2", 2: "aplazar 4"}, "#6B4FB3", "o", 0),
                              ("aplazar dos pasos", {1: "espera 2 2", 2: "espera 4 2"}, "#2A9D6F", "s", .04)]:
        x = [i + dx for i in R]
        ax.errorbar(x, [m[r] for r in R.values()], [e[r] for r in R.values()], color=c, marker=mk, ms=6, lw=2, elinewidth=1, capsize=2, label=nom)
        ax.text(2.12, m[R[2]] - 1.2, nom, va="center", fontsize=8)
    ax.set_xticks([0, 1, 2], ["1", "2", "4"])
    ax.set(xlim=(-.2, 3.4), ylim=(0, 62), xlabel="Diferencias toleradas", ylabel="Metas alcanzadas, %")
    ax.xaxis.set_label_coords(.33, -.13)
    ax.yaxis.grid(True, color="#ECEEEF")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower left", fontsize=7.5)
    fig.savefig(SAL / "A11_tolerancia.svg", bbox_inches="tight", metadata={"Date": None})


if __name__ == "__main__":
    idea()
    resultado()
