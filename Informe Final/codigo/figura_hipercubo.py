"""Figura de cobertura del hipercubo {0,1}^6 para el informe.

Uso:  python codigo/figura_hipercubo.py RUTA_REPO_HIPERCUBO
Lee hipercubo/condiciones.csv, hipercubo/contrastes.csv y rubrica/vertices.csv
del repositorio compositional_hipercube y escribe figuras/hipercubo.pdf.
"""
import csv, sys, itertools
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

repo = Path(sys.argv[1])
salida = Path(__file__).resolve().parent.parent / "figuras" / "hipercubo.pdf"
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))

cond = rd(repo / "hipercubo/condiciones.csv")
con = rd(repo / "hipercubo/contrastes.csv")
dud = {r["bits"] for r in rd(repo / "rubrica/vertices.csv") if r["dudoso"].startswith("s")}

firme, ambigua = set(), set()
for c in cond:
    for v in filter(None, c["vertices"].split(";")):
        (firme if c["ambigua"] == "no" else ambigua).add(v)
ambigua -= firme
limpias = {c["arista"] for c in con if c["limpia"] == "sí"}
directas = {c["arista"] for c in con if c["dist_exacta"] == "sí" and c["dist_min"] == "1"} - limpias

# posiciones: capa = número de piezas activas; dentro de la capa, orden lexicográfico inverso
verts = ["".join(b) for b in itertools.product("01", repeat=6)]
capas = {k: sorted([v for v in verts if v.count("1") == k], reverse=True) for k in range(7)}
pos = {}
for k, vs in capas.items():
    n = len(vs)
    for i, v in enumerate(vs):
        pos[v] = (k * 1.0, -(i - (n - 1) / 2) * 0.42)

TINTA, GRIS, ACENTO = "#191919", "#666666", "#257de0"
plt.rcParams.update({"font.family": "serif", "font.size": 8, "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(6.3, 5.0))

for a, b in itertools.combinations(verts, 2):
    if sum(x != y for x, y in zip(a, b)) == 1:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        ax.plot([x1, x2], [y1, y2], color="#d9d9d9", lw=0.4, zorder=1)

def pieza(ar):
    a, b = ar.split("-")
    return [i + 1 for i in range(6) if a[i] != b[i]][0]

for ar in directas:
    a, b = ar.split("-")
    (x1, y1), (x2, y2) = pos[a], pos[b]
    ax.plot([x1, x2], [y1, y2], color=ACENTO, lw=1.6, ls=(0, (3, 2)), zorder=2)
for ar in limpias:
    a, b = ar.split("-")
    (x1, y1), (x2, y2) = pos[a], pos[b]
    ax.plot([x1, x2], [y1, y2], color=ACENTO, lw=2.4, zorder=2, solid_capstyle="round")
    t = 0.62 if pieza(ar) in (2, 3, 4) else 0.5
    xm, ym = x1 + t * (x2 - x1), y1 + t * (y2 - y1)
    ax.text(xm, ym, str(pieza(ar)), fontsize=7, color=TINTA, ha="center", va="center", zorder=5,
            bbox=dict(boxstyle="circle,pad=0.18", fc="white", ec=ACENTO, lw=1.2))

for v, (x, y) in pos.items():
    if v in firme:
        fc, ec = "#4d4d4d", TINTA
    elif v in ambigua:
        fc, ec = "#cfcfcf", GRIS
    else:
        fc, ec = "white", GRIS
    ls = (0, (1.5, 1.2)) if v in dud else "solid"
    ax.scatter([x], [y], s=26, facecolor=fc, edgecolor=ec, linewidths=1.0, linestyle=ls, zorder=3)
    if v == "000000":
        ax.text(x, y - 0.17, v, fontsize=6.8, family="monospace", color=TINTA, ha="center", va="top")
        continue
    ax.text(x + 0.1, y, v, fontsize=6.8, family="monospace", color=TINTA, ha="left", va="center", zorder=4,
            bbox=dict(boxstyle="square,pad=0.05", fc="white", ec="none", alpha=0.85))

for k in range(7):
    pl = "s" if k != 1 else ""
    ax.text(k * 1.0 + 0.2, 4.55, f"{k} pieza{pl}\nactiva{pl}", fontsize=7.5, color=GRIS, ha="center", va="bottom")

leyenda = [
    Line2D([], [], marker="o", ls="", ms=7, mfc="#4d4d4d", mec=TINTA, label="Evidencia firme"),
    Line2D([], [], marker="o", ls="", ms=7, mfc="#cfcfcf", mec=GRIS, label="Solo condiciones con «?»"),
    Line2D([], [], marker="o", ls="", ms=7, mfc="white", mec=GRIS, label="Sin evidencia"),
    ax.scatter([], [], s=45, facecolor="white", edgecolor=GRIS, linewidths=1.3, linestyle=(0, (1.5, 1.2)), label="Vértice improbable"),
    Line2D([], [], color=ACENTO, lw=2.4, label="Ablación limpia (n.º = pieza)"),
    Line2D([], [], color=ACENTO, lw=1.6, ls=(0, (3, 2)), label="Contraste directo con confusores"),
]
h = ax.legend(handles=leyenda, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=3, frameon=False,
              fontsize=7.5, handletextpad=0.5, columnspacing=1.4)
ax.set_xlim(-0.25, 6.75); ax.set_ylim(-4.35, 5.2)
ax.axis("off")
fig.tight_layout()
fig.savefig(salida, bbox_inches="tight")
fig.savefig(salida.with_suffix(".png"), dpi=150, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------------------
# Figura 2: las 7 aristas con contrastes directos. Una flecha por dirección con apoyo:
# azul si gana el extremo con la pieza activa, naranjo si gana el extremo sin ella;
# el grosor es proporcional al número de contrastes que apoyan esa dirección.
NOMBRE = {1: "Capacidad", 2: "Geometría", 3: "Pérdida", 4: "Modos", 5: "Redondeo", 6: "Identidad"}
apoyo = {}
for c in con:
    if c["dist_exacta"] == "sí" and c["dist_min"] == "1" and c["eje"] == "piezas":
        a, b = c["bits_a"], c["bits_b"]
        i = [k for k in range(6) if a[k] != b[k]][0]
        act = "a" if a[i] == "1" else "b"
        r = apoyo.setdefault(c["arista"], [0, 0, 0])
        if c["resultado"].startswith(act + " mejor"):
            r[0] += 1
        elif "mejor" in c["resultado"]:
            r[1] += 1
        else:
            r[2] += 1

SUBE, BAJA = "#257de0", "#f47230"
filas = sorted(apoyo.items(), key=lambda kv: (pieza(kv[0]), -sum(kv[1])))
fig, ax = plt.subplots(figsize=(6.3, 0.34 * len(filas) + 0.6))
XA, XB = 3.15, 5.7                        # vértice sin la pieza, vértice con la pieza
for fila, (ar, (sube, baja, emp)) in enumerate(filas):
    y = -fila
    a, b = ar.split("-")
    if a.count("1") > b.count("1"):
        a, b = b, a
    ls = "solid" if ar in limpias else "--"
    ax.text(0.0, y, f"{pieza(ar)} {NOMBRE[pieza(ar)]}", fontsize=7.5, ha="left", va="center", color=TINTA)
    for x, v in ((XA, a), (XB, b)):
        ax.scatter([x], [y], s=22, facecolor="#4d4d4d", edgecolor=TINTA, zorder=4)
    ax.text(XA - 0.08, y, a, fontsize=7, family="monospace", ha="right", va="center", color=TINTA)
    ax.text(XB + 0.08, y, b, fontsize=7, family="monospace", ha="left", va="center", color=TINTA)
    dirs = [(k, n) for k, n in (("sube", sube), ("baja", baja)) if n > 0]
    if not dirs:
        ax.plot([XA, XB], [y, y], color="#9a9a9a", lw=0.9, ls="--", zorder=1)
    for k, n in dirs:
        off = 0 if len(dirs) == 1 else (0.13 if k == "sube" else -0.13)
        x0, x1 = (XA + 0.15, XB - 0.15) if k == "sube" else (XB - 0.15, XA + 0.15)
        ax.annotate("", xy=(x1, y + off), xytext=(x0, y + off), zorder=3,
                    arrowprops=dict(arrowstyle="-|>", color=SUBE if k == "sube" else BAJA,
                                    lw=0.6 + 0.1 * n, ls=ls, mutation_scale=6 + 0.2 * min(n, 30),
                                    shrinkA=0, shrinkB=0))
    ax.text(7.2, y, f"{sube} mejor · {baja} peor · {emp} empate o mixto", fontsize=7.5,
            ha="left", va="center", color=TINTA)
ax.text(XA, 0.75, "sin la pieza", fontsize=7, ha="center", color=GRIS)
ax.text(XB, 0.75, "con la pieza", fontsize=7, ha="center", color=GRIS)
ax.text(7.2, 0.75, "resultado del vértice con la pieza", fontsize=7, ha="left", color=GRIS)
ley = [Line2D([], [], color=SUBE, lw=2, label="Gana el vértice con la pieza"),
       Line2D([], [], color=BAJA, lw=2, label="Gana el vértice sin la pieza"),
       Line2D([], [], color=TINTA, lw=1, label="Arista con ablación limpia"),
       Line2D([], [], color=TINTA, lw=1, ls="--", label="Solo contrastes con confusores")]
ax.legend(handles=ley, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=4, frameon=False,
          fontsize=7, handlelength=1.8, columnspacing=1.0)
ax.set_xlim(0, 10.7); ax.set_ylim(-len(filas) + 0.5, 1.05); ax.axis("off")
fig.tight_layout()
s2 = salida.with_name("aristas_direccion.pdf")
fig.savefig(s2, bbox_inches="tight"); fig.savefig(s2.with_suffix(".png"), dpi=150, bbox_inches="tight")

print("firmes", len(firme), "ambiguas", len(ambigua), "limpias", sorted(limpias), "directas", sorted(directas))
