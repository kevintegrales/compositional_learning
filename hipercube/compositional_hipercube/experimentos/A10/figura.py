"""A10 · Figura del apunte. Uso: python figura.py  ->  web/sitio/figuras/A10_apuesta.svg"""
import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt

from apostar import *

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.edgecolor": "#8A929A",
                     "text.color": "#22262B", "axes.labelcolor": "#22262B", "xtick.color": "#66707A", "ytick.color": "#22262B", "axes.titlesize": 9, "axes.titleweight": "bold",
                     "axes.titlelocation": "left", "axes.axisbelow": True, "svg.hashsalt": "A10"})
J = juego("final").sort_index()
b = pd.read_csv(RES / "final_apuestas.csv").set_index([*SIT, "semilla"]).apuesta.loc[J.index]
TIT = {"con azar": ("Con azar", "recompensa perdida", "siempre «igual»", "#1F5F8B", 1), "sin azar": ("Sin azar", "puntos de metas perdidos", "siempre tolerar 1", "#D9822B", 100)}
fig, ejes = plt.subplots(1, 2, figsize=(9, 5.4))
for ax, (fam, (titulo, eje, rival, color, k)) in zip(ejes, TIT.items()):
    j = J.xs(fam, drop_level=False)
    g = j.groupby(SIT).mean()
    top = g.max(axis=1)
    d = pd.DataFrame({"ap": (top - seguir(j, b.loc[j.index]).groupby(SIT).mean()) * k, "ri": (top - g[ELEGIDO[fam][2]]) * k}).reset_index().sort_values(["mundo", "tam", "ruido", "n_trans"], ascending=[False, False, False, True] if fam == "con azar" else [False, False, False, True])
    y = np.arange(len(d))
    ax.hlines(y, d[["ap", "ri"]].min(axis=1), d[["ap", "ri"]].max(axis=1), color="#C9CED3", lw=1.5, zorder=1)
    ax.scatter(d.ri, y, s=48, color=color, marker="s", edgecolor="white", lw=1, zorder=2, label=rival)
    ax.scatter(d.ap, y, s=48, color="#6A5A94", edgecolor="white", lw=1, zorder=3, label="la apuesta")
    nom = {"llaves": "Llaves", "llaves2": "Llaves, mapa nuevo", "rompecabezas": "Rompecabezas", "resbalon": "Resbalón", "resbalon2": "Resbalón, mapa nuevo"}
    ax.set_yticks(y, [f"{nom[r.mundo]} · {r.tam} · {r.ruido:.2f} · {r.n_trans / 1000:g} mil".replace(".", ",") for r in d.itertuples()], fontsize=6.5)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color="#ECEEEF")
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:g}".replace(".", ","))
    ax.set_title(titulo, pad=24)
    ax.set_xlabel(f"{eje} (0 = la mejor)")
    ax.legend(frameon=False, ncol=2, loc="lower left", bbox_to_anchor=(-.02, .99), handletextpad=.2, columnspacing=1)
fig.tight_layout(w_pad=2)
fig.savefig(AQUI.parents[3] / "web/sitio/figuras/A10_apuesta.svg", metadata={"Date": None})
import sys
if len(sys.argv) > 1:
    import matplotlib.backends.backend_agg as agg
    agg.FigureCanvasAgg(fig).print_png(sys.argv[1])
