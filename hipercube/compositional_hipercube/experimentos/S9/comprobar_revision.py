"""S9: comprobar las observaciones de la revisión escéptica, desde sus CSV (semillas 40-49) y los nuestros. No corre experimentos."""
import contextlib
import io
import warnings

import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore")
with contextlib.redirect_stdout(io.StringIO()):
    from analizar import R, S1, linea, potencia
from base import e

V = R / "revision_40_49"
M = {"0-4": pd.read_csv(R / "mapa_piloto.csv"), "40-49": pd.read_csv(V / "esc_mapa_4049.csv")}
K = ["dia", "noche", "decidir"]

print("1. Mapa: peso de cada perilla (igual, tolerar 1 y 2), promedio de tamaños, y tolerar 2 - igual")
for s, d in M.items():
    q = d[d.version == "sueño"].set_index([*K, "paseos", "semilla"]).metas.sort_index() * 100
    for x in (0, 99):
        dia, noc = [q[r, 0, x].mean() for r in (0, 1, 2)], [q[0, r, x].mean() for r in (0, 1, 2)]
        print(f" {s}, decidir {x}: día {np.ptp(dia):.1f}, noche {np.ptp(noc):.1f}")
        for n in (400, 800, 1600):
            print(linea(f"   {n}: noche tolerar 2 - igual", q[0, 2, x, n] - q[0, 0, x, n]), "|", linea("día", q[2, 0, x, n] - q[0, 0, x, n]).strip(), "|", linea("igual - tolerar 2 juntas", q[0, 0, x, n] - q[2, 2, x, n]).strip())
P = M["0-4"]
print(" predicciones de la noche según la regla del día\n", P[P.version == "sueño"].groupby(["dia", "paseos"]).P.mean().unstack().round(0).to_string())

L = {"0-4": pd.concat([pd.read_csv(R / f"libreta_{k}.csv") for k in ("piloto", "decidir")]).drop_duplicates(["version", *K, "datos", "ruido", "semilla", "rep"]), "40-49": pd.read_csv(V / "esc_libreta_4049.csv")}
L["juntas (15)"] = pd.concat(L.values())
print("\n2. Libreta: la noche, por ruido y por forma de decidir")
B = {}
for s, d in L.items():
    g = B[s] = d.groupby(["version", *K, "ruido", "semilla"]).recompensa.mean()
    for x in (0, 2, 4):
        for r in (1, 2):
            y = g["sueño", 0, r, x] - g["sueño", 0, 0, x]
            print(linea(f" {s}: decidir {x}, noche tolerar {r} - igual", y.groupby("semilla").mean(), 1, 2), "| por ruido:", ", ".join(f"{u}: {m:+.2f} ± {w:.2f}" for u, z in y.groupby("ruido") for m, w in [e.intervalo(z)]))

print("\n3. Empate, ganar o no concluir entre reglas de la noche con 50 semillas (decidir tolerar 2, tolerar 1 - igual, margen 0,2)")


def reparto(d, sd, n=50, margen=.2):
    x = np.random.default_rng(0).normal(d, sd, (20_000, n))
    m, w = x.mean(1), stats.t.ppf(.975, n - 1) * x.std(1, ddof=1) / n ** .5
    return f"empate {(np.abs(m) + w < margen).mean():.2f}, gana {(m - w > margen).mean():.2f}, no alcanza {1 - (np.abs(m) + w < margen).mean() - (m - w > margen).mean():.2f}"


for s, g in B.items():
    y = (g["sueño", 0, 1, 2] - g["sueño", 0, 0, 2]).groupby("semilla").mean()
    sd = y.std(ddof=1)
    print(f" {s}: {y.mean():.3f}, variación {sd:.2f}: {reparto(y.mean(), sd)} | variación pesimista: {reparto(y.mean(), sd * ((len(y) - 1) / stats.chi2.ppf(.2, len(y) - 1)) ** .5)}")

print("\n4. Rival que mira siempre un paso adelante (40-49)")
g = B["40-49"]
pr = L["40-49"].groupby(["version", "decidir"]).predicciones.mean()
for x in (0, 2, 4):
    for v in ("repaso y pensar", "mirar siempre 1", "mirar siempre 2"):
        print(linea(f" decidir {x}: soñar con igual - {v} ({pr[v, x]:.0f})", (g["sueño", 0, 0, x] - g[v, 0, -1, x]).groupby("semilla").mean(), 1, 2))

print("\n5. Qué tamaño decide en el mapa: soñar - despierto en S1 (20 semillas), y ventaja que hace falta con 50 semillas")
F = []
for f in (S1 / "mapa_final.csv", S1 / "replica_30_39/mapa_final_30-40.csv"):
    for (n, k), h in pd.read_csv(f).groupby(["paseos", "semilla"]):
        u = h[(h.version == "despierto") & (h.veces == 1)]
        F.append((n, k, 100 * (h[h.version == "sueño"].exito.mean() - (u.exito * (u.usadas <= e.cupo_igualado(u.usadas, int(u.P.iloc[0]), 100))).mean())))
F = pd.DataFrame(F, columns=["n", "k", "x"]).pivot(index="k", columns="n", values="x")
NN = {q: pd.concat([(z := d[(d.version == "sueño") & (d.dia == 0) & (d.decidir == 99)].set_index(["noche", "paseos", "semilla"]).metas.sort_index() * 100)[2] - z[0] for d in M.values()]).unstack(0) for q in ("noche",)}["noche"]
for nom, T in (("soñar - despierto (S1)", F), ("noche tolerar 2 - igual (15 semillas)", NN)):
    for c in ((400, 800, 1600), (800,), (400, 800)):
        y = T[list(c)].mean(axis=1)
        sd = y.std(ddof=1)
        malo = sd * ((len(y) - 1) / stats.chi2.ppf(.2, len(y) - 1)) ** .5
        falta = [next(d for d in np.arange(5, 40, .1) if potencia(d, z, 50, 5) >= .8) for z in (sd, malo)]
        print(linea(f" {nom} {c}", y), f"| hace falta {falta[0]:.1f} (pesimista {falta[1]:.1f}) | probabilidad de declarar si lo visto es cierto {potencia(y.mean(), sd, 50, 5):.2f}")
