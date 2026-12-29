"""Figuras del apunte. Uso: python3 figuras.py (lee resultados/ y escribe web/sitio/figuras/S5_*.svg)"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

A = Path(__file__).resolve().parent
SAL = A.parents[3] / "web/sitio/figuras"
AZUL, NARANJA, TINTA, GRIS, EJE = "#257de0", "#f47230", "#191919", "#666666", "#c2c2c2"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "svg.fonttype": "path", "svg.hashsalt": "S5", "axes.edgecolor": EJE, "text.color": TINTA, "axes.labelcolor": GRIS, "xtick.color": GRIS})
coma = lambda x, n: f"{x:+.{n}f}".replace(".", ",").replace("-", "−")


def limpiar(ax):
    for q in ("top", "right", "left"):
        ax.spines[q].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)


def decisivas():
    r = pd.read_csv(A / "resultados/diferencias_final.csv")
    r = r[(r.caso == "todos") & r.grupo.isin(["experiencia", "modelo"])]
    fig, ax = plt.subplots(1, 2, figsize=(9, 2.9), constrained_layout=True)
    for x, mundo, B, F, m, uni, n in ((ax[0], "mapa", 3000, [("cerca + pegar", "solo cerca de\nlo conocido"), ("igual", "solo en lugar\nconocido (igual)")], 5, "puntos de metas alcanzadas", 1),
                                   (ax[1], "libreta", 10000, [("igual", "solo en lugar\nconocido (igual)"), ("voto", "solo si tres\nmodelos coinciden")], 0.2, "recompensa por episodio", 2)):
        x.axvspan(-m, m, color="#efefef", lw=0)
        x.axvline(0, color=EJE, lw=1)
        for i, (f, _) in enumerate(F):
            q = r[(r.mundo == mundo) & (r.B == B) & (r.a == f) & (r.b == "azar:" + f)].iloc[0]
            y = 1 - i
            x.plot([q.diferencia - q.margen_95, q.diferencia + q.margen_95], [y, y], color=AZUL, lw=2, solid_capstyle="round")
            x.plot(q.diferencia, y, "o", ms=9, color=AZUL, mec="white", mew=2)
            x.text(q.diferencia, y + .17, coma(q.diferencia, n), ha="center", va="bottom")
        x.set(yticks=[1, 0], yticklabels=[t for _, t in F], ylim=(-.5, 1.6), xlim=(-1.6 * m, 1.6 * m) if mundo == "mapa" else (-1.4, 1.4), xlabel=f"← mejor botar al azar    mejor filtrar →\n{uni}")
        x.set_xticks([-m, 0, m] if mundo == "mapa" else [-1, 0, 1])
        x.tick_params(axis="y", labelcolor=TINTA)
        x.set_title({"mapa": "Mapa: 3.000 predicciones", "libreta": "Libreta: 10.000 predicciones"}[mundo], loc="left", fontsize=11)
        limpiar(x)
    fig.savefig(SAL / "S5_filtro_azar.svg", metadata={"Date": None})
    fig.savefig("/tmp/S5_a.png", dpi=110)


def mapa():
    d = pd.read_csv(A / "resultados/mapa_final.csv")
    d = d[(d.paseos == d.modelo) & d.B.isin([0, 3000])]
    p = d.groupby(["filtro", "semilla", "paseos"]).exito.mean().groupby(["filtro", "paseos"]).mean().unstack() * 100
    fig, x = plt.subplots(figsize=(7.4, 3.7), constrained_layout=True)
    X = range(4)
    for f, t, c, dy in (("ninguno + pegar", "guardar todo, uniendo lo cercano", AZUL, 0), ("cerca + pegar", "solo cerca de lo conocido", NARANJA, 1), ("igual", "solo en lugar conocido (igual)", "#00b894", -1.5), ("sin noche", "sin dormir", GRIS, 0)):
        x.plot(X, p.loc[f], "-o", color=c, lw=2, ms=8, mec="white", mew=2, label=t)
        x.text(1.06, p.loc[f].iloc[1] - 5.5, f"{p.loc[f].iloc[1]:.0f}", color=TINTA)
    x.set(xticks=X, xticklabels=["200", "400", "800", "1.600"], xlabel="paseos vividos (el modelo aprende de los mismos)", ylabel="metas alcanzadas (%)", ylim=(0, 100))
    x.grid(axis="y", color="#e7e7e7", lw=.8)
    x.legend(frameon=False, loc="lower right", fontsize=9)
    limpiar(x)
    x.tick_params(axis="y", labelcolor=GRIS)
    fig.savefig(SAL / "S5_mapa.svg", metadata={"Date": None})
    fig.savefig("/tmp/S5_b.png", dpi=110)


decisivas()
mapa()
