"""S9: todas las cifras del apunte y de la propuesta, desde los CSV.   python analizar.py"""
import warnings

import numpy as np
import pandas as pd
from scipy import stats

from base import AQUI, e

warnings.filterwarnings("ignore")
pd.set_option("display.width", 250)
R, S1 = AQUI / "resultados", AQUI.parent / "S1/resultados"
NOM = {-1: "nada", 0: "igual", 1: "tolerar 1", 2: "tolerar 2", 3: "tolerar 3", 4: "tolerar 4", 6: "tolerar 6", 8: "tolerar 8", 12: "tolerar 12", 99: "más parecido", "auto": "automática"}


def linea(que, x, esc=1, dec=1):
    m, w = e.intervalo(np.asarray(x) * esc)
    return f"  {que:<58} {m:+.{dec}f} ± {w:.{dec}f}   a favor {int((np.asarray(x) > 0).sum())}/{len(x)}"


def potencia(d, sd, n, margen):
    """Probabilidad de declarar ganadora una regla (intervalo del 95 % completo más allá del margen) si la ventaja real es d. Por sorteo."""
    x = np.random.default_rng(0).normal(d, sd, (20_000, n))
    return float((x.mean(1) - stats.t.ppf(.975, n - 1) * x.std(1, ddof=1) / n ** .5 > margen).mean())


def semillas(que, x, margen, esc=1):
    """Con la variación vista (y con una pesimista: el borde de 80 % de confianza), margen de error y ventaja real necesaria para declarar en 80 % de los casos."""
    x = np.asarray(x) * esc
    sd, k = x.std(ddof=1), len(x)
    malo = sd * ((k - 1) / stats.chi2.ppf(.2, k - 1)) ** .5
    s = f"  {que:<44} variación {sd:.2f} (pesimista {malo:.2f})"
    for n in (35, 50):
        for z in (sd, malo):
            d = next(d for d in np.arange(margen, margen + 6 * z, z / 20) if potencia(d, z, n, margen) >= .8)
            s += f" | n={n}: ±{stats.t.ppf(.975, n - 1) * z / n ** .5:.2f}, hace falta {d:.2f}"
    print(s)


def con_auto(d, ks):
    """Agrega las filas de la regla automática: la fila cuya tolerancia es la que ese modelo eligió."""
    F = [d]
    for k in ks:
        otras = [o for o in ks if o != k]
        x = d[(d[k] == d.r_auto) & (d[otras] == 0).all(axis=1)].copy()
        x[k] = "auto"
        F.append(x)
    return pd.concat(F)


KS = ["dia", "noche", "decidir"]


def perillas(d, medida, situ, reglas, esc, dec):
    """Una perilla por vez, las otras en «igual»."""
    a = con_auto(d.astype({k: object for k in KS}), KS)
    peso = {}
    for k in KS:
        x = a[(a[[o for o in KS if o != k]] == 0).all(axis=1)]
        t = x.pivot_table(index=k, columns=situ, values=medida, aggfunc="mean", sort=False) * esc
        t["promedio"] = t.mean(axis=1)
        t = t.loc[[r for r in ("auto", *reglas) if r in t.index]]
        q = t.loc[[r for r in t.index if r not in (-1, 99)], "promedio"]
        peso[k] = q.max() - q.min()
        print(f"\nPerilla {k}: mejor {NOM[q.idxmax()]}, peor {NOM[q.idxmin()]}, distancia {peso[k]:.{dec}f}")
        print(t.rename(index=NOM).round(dec).to_string())
        s = x.groupby([k, "semilla"])[medida].mean().unstack(k)
        for r in t.index:
            if r not in (0, -1):
                print(linea(f"{NOM[r]} - igual, promedio de situaciones", s[r] - s[0], esc, dec))
    return peso


# ---------------------------------------------------------------- mapa
d = pd.read_csv(R / "mapa_piloto.csv")
s = d[d.version == "sueño"]
print("=" * 30, "MAPA (metas alcanzadas, %)")
print("pesos", perillas(s, "metas", "paseos", (-1, 0, 1, 2, 99), 100, 1))
print("\nCruce día (filas) × noche, 800 paseos, por forma de decidir")
for x in (0, 99):
    print(NOM[x], "\n", (s[(s.decidir == x) & (s.paseos == 800)].pivot_table(index="dia", columns="noche", values="metas") * 100).round(1).rename(index=NOM, columns=NOM).to_string())
print("\nNoche con «el más parecido» al decidir (como A3 y S1)")
v = pd.concat([pd.read_csv(R / f"mapa_{f}.csv") for f in ("ancho", "poco") if (R / f"mapa_{f}.csv").exists()])
v = v[v.version == "sueño"]
w = v[v.decidir == 99]
print((w.pivot_table(index="paseos", columns="noche", values="metas") * 100).round(1).rename(columns=NOM).to_string())
print("sueños aceptados que son falsos, %\n", (w.pivot_table(index="paseos", columns="noche", values="falsas") * 100).round(1).rename(columns=NOM).to_string())
print("sueños aceptados\n", w.pivot_table(index="paseos", columns="noche", values="sonadas").round(0).rename(columns=NOM).to_string())
if "lugares_vistos" in w:
    print("lugares ya pisados", w.groupby("paseos").lugares_vistos.mean().round(3).to_dict())
for x in (0, 99):
    q = v[v.decidir == x].pivot_table(index=["paseos", "semilla"], columns="noche", values="metas")
    for r in (2, 3, 12):
        for n, g in q.groupby("paseos"):
            print(linea(f"decidir {NOM[x]}, {n} paseos: noche {NOM[r]} - igual", g[r] - g[0], 100))
print("\nSueño menos despierto, 100 metas gastan P")
z = d[(d.dia == 0) & d.decidir.isin([0, 99])]
S, W = (z[(z.version == u) & (z.M == M)].set_index(["decidir", "noche", "paseos", "semilla"]).metas for u, M in (("sueño", 0), ("despierto", 100)))
for x in (0, 99):
    for r in (0, 2):
        for n in (400, 800, 1600):
            print(linea(f"decidir {NOM[x]}, filtro {NOM[r]}, {n}: {100 * S[x, r, n].mean():.0f} contra {100 * W[x, r, n].mean():.0f}", (S - W)[x, r, n], 100))
print("\nCurva del despierto, 800 paseos, decidir más parecido, filtro igual:", {int(M): round(100 * g.metas.mean(), 1) for M, g in z[(z.version == "despierto") & (z.decidir == 99) & (z.noche == 0) & (z.paseos == 800)].groupby("M")})
print("\nModelos\n", d.groupby(["paseos", "semilla"])[["r_auto", "r_libre", "exactas", "peor_accion", "codigos_distintos", "contradicciones"]].first().to_string())

print("\nDos corridas ya usadas de S1 (20-29 y 30-39): variación de «sueño - despierto» con 800 paseos")
F = []
for f in (S1 / "mapa_final.csv", S1 / "replica_30_39/mapa_final_30-40.csv"):
    y = pd.read_csv(f)
    y = y[y.paseos == 800]
    for k, g in y.groupby("semilla"):
        u = g[g.version == "despierto"]
        u = u[u.veces == 1]
        F.append(g[g.version == "sueño"].exito.mean() - (u.exito * (u.usadas <= e.cupo_igualado(u.usadas, int(u.P.iloc[0]), 100))).mean())
print(linea("S1, 20 semillas juntas", F, 100))
print("\nCuántas semillas (margen 5 puntos)")
semillas("soñar - despierto, igual, 800 (S1)", F, 5, 100)
q = w[w.paseos == 800].pivot_table(index="semilla", columns="noche", values="metas")
semillas("noche tolerar 2 - igual, 800, más parecido", q[2] - q[0], 5, 100)
q = v[(v.decidir == 0) & (v.paseos == 800)].pivot_table(index="semilla", columns="noche", values="metas")
semillas("noche tolerar 2 - igual, 800, decidir igual", q[2] - q[0], 5, 100)
print("\n¿Cuánto del daño de tolerar de día queda si también se tolera de noche y al decidir? (800 paseos)")
q = s[s.paseos == 800].set_index(["dia", "noche", "decidir", "semilla"]).metas
for r in (1, 2):
    print(linea(f"día {NOM[r]} - igual, con lo demás en igual", q[r, 0, 0] - q[0, 0, 0], 100))
    print(linea(f"día {NOM[r]} - igual, noche tolerar 2 y decidir más parecido", q[r, 2, 99] - q[0, 2, 99], 100))

# ---------------------------------------------------------------- libreta
d = pd.read_csv(R / "libreta_piloto.csv")
print("\n" + "=" * 30, "LIBRETA (recompensa; lo mejor posible 4,16)")
p = d.groupby(["version", *KS, "datos", "ruido", "semilla"], as_index=False)[["recompensa", "r_auto", "sin_fila", "filas", "predicciones", "segundos"]].mean()
s = p[p.version == "sueño"]
print("pesos", perillas(s, "recompensa", ["datos", "ruido"], (-1, 0, 1, 2, 3, 4), 1, 2))
print("\nLa noche según cómo se decide (promedio de las ocho situaciones)")
print(s[s.dia == 0].pivot_table(index="decidir", columns="noche", values="recompensa").round(2).to_string())
print("\nCruce día (filas) × noche, decidir igual")
print(s[s.decidir == 0].pivot_table(index="dia", columns="noche", values="recompensa").round(2).to_string())
print("\nLa misma regla en las tres")
print(s[(s.dia == s.noche) & (s.dia == s.decidir)].pivot_table(index="dia", columns=["datos", "ruido"], values="recompensa").round(2).to_string())
print("\nOtras versiones, con «igual»")
o = p[p.version != "sueño"]
print(pd.concat([s[(s[KS] == 0).all(axis=1)], o]).pivot_table(index="version", columns=["datos", "ruido"], values="recompensa").round(2).to_string())
print(pd.concat([s[(s[KS] == 0).all(axis=1)], o]).pivot_table(index="version", columns=["datos", "ruido"], values="predicciones").round(0).to_string())
print("sin fila al decidir\n", s[(s.dia == 0) & (s.noche == 0)].pivot_table(index="decidir", columns=["datos", "ruido"], values="sin_fila").round(2).to_string())
print("tolerancia automática\n", p.groupby(["datos", "ruido"]).r_auto.agg(["min", "mean", "max"]).round(1).to_string())
B = s.set_index([*KS, "datos", "ruido", "semilla"]).recompensa
D = o.set_index(["version", "datos", "ruido", "semilla"]).recompensa
print()
for u in ("repaso", "repaso y pensar, S1", "repaso y pensar", "red"):
    y = B[0, 0, 0] - D[u]
    print(linea(f"soñar - {u}, las ocho", y.groupby("semilla").mean(), 1, 2))
    for r, g in y.groupby("ruido"):
        print(linea(f"    ruido {r}", g.groupby("semilla").mean(), 1, 2))
print()
for x in (0, 2, 4):
    for r in (1, 2, 4):
        y = B[0, r, x] - B[0, 0, x]
        print(linea(f"decidir {NOM[x]}: noche {NOM[r]} - igual, las ocho", y.groupby("semilla").mean(), 1, 2))
        if r == 2:
            for u, g in y.groupby("ruido"):
                print(linea(f"    ruido {u}", g.groupby("semilla").mean(), 1, 2))
print("\nCuántas semillas (margen 0,2)")
for x in (0, 2, 4):
    semillas(f"noche tolerar 1 - igual, decidir {NOM[x]}, las ocho", (B[0, 1, x] - B[0, 0, x]).groupby("semilla").mean(), .2)
semillas("soñar - repasar y pensar, igual, las ocho", (B[0, 0, 0] - D["repaso y pensar"]).groupby("semilla").mean(), .2)
g = d[(d.version == "sueño") & (d[KS] == 0).all(axis=1)].groupby(["datos", "ruido", "semilla"]).recompensa
print("\nSuerte al soñar: desviación entre repeticiones del mismo modelo", round(float((g.var().mean()) ** .5), 2), "| entre semillas, ya promediadas las 5 repeticiones", round(float(g.mean().groupby(["datos", "ruido"]).var().mean() ** .5), 2),
      "| error de juego", round(float((d.error ** 2).mean() ** .5), 3))
print("segundos de entrenar un modelo", d.groupby("datos").seg_modelo.mean().round(0).to_dict())

f = R / "libreta_decidir.csv"
if f.exists():
    print("\n" + "=" * 30, "LIBRETA, con otras formas de decidir")
    z = pd.concat([d, pd.read_csv(f)]).groupby(["version", *KS, "datos", "ruido", "semilla"], as_index=False)[["recompensa", "r_auto", "predicciones"]].mean()
    q = z[z.version == "sueño"].set_index([*KS, "datos", "ruido", "semilla"]).recompensa.sort_index()
    w = z[z.version == "repaso y pensar"].set_index(["decidir", "datos", "ruido", "semilla"]).recompensa.sort_index()
    au = z[z.version == "repaso y pensar"].groupby(["datos", "ruido", "semilla"]).r_auto.first()
    tomar = lambda g: pd.Series({k: g(int(r), k) for k, r in au.items()}).rename_axis(["datos", "ruido", "semilla"])
    # la forma de decidir «automática» y la noche «automática» se leen con la tolerancia que eligió cada modelo
    noche = {(n, x): (q[0, n, x] if x != "auto" else tomar(lambda r, k: q[(0, n, r, *k)])) if n != "auto" else tomar(lambda r, k: q[(0, r, r if x == "auto" else x, *k)])
             for n in (0, 1, 2, 4, "auto") for x in (0, 1, 2, 3, 4, "auto")}
    desp = {x: w[x] if x != "auto" else tomar(lambda r, k: w[(r, *k)]) for x in (0, 1, 2, 3, 4, "auto")}
    print("Promedio de las ocho. Filas: cómo decide; columnas: regla de la noche, y el que repasa y piensa")
    print(pd.DataFrame({NOM[x]: {**{NOM[n]: noche[n, x].mean() for n in (0, 1, 2, 4, "auto")}, "repasa y piensa": desp[x].mean()} for x in (0, 1, 2, 3, 4, "auto")}).T.round(2).to_string())
    for x in (0, 1, 2, 4, "auto"):
        for n in (0, 1):
            y = noche[n, x] - desp[x]
            print(linea(f"decidir {NOM[x]}: soñar con {NOM[n]} - repasar y pensar", y.groupby("semilla").mean(), 1, 2))
            if x in (2, "auto") and n == 0:
                for u, g in y.groupby("ruido"):
                    print(linea(f"    ruido {u}", g.groupby("semilla").mean(), 1, 2))
                for u, g in y.groupby("datos"):
                    print(linea(f"    {u} datos", g.groupby("semilla").mean(), 1, 2))
        for n in (1, "auto"):
            y = noche[n, x] - noche[0, x]
            print(linea(f"decidir {NOM[x]}: noche {NOM[n]} - igual", y.groupby("semilla").mean(), 1, 2))
    semillas("decidir tolerar 2: soñar - repasar y pensar", (noche[0, 2] - desp[2]).groupby("semilla").mean(), .2)
    semillas("decidir automática: noche tolerar 1 - igual", (noche[1, "auto"] - noche[0, "auto"]).groupby("semilla").mean(), .2)
    semillas("decidir automática: soñar - repasar y pensar", (noche[0, "auto"] - desp["auto"]).groupby("semilla").mean(), .2)
    print("\n¿Cuánto del daño de tolerar de día queda si se decide con tolerancia?")
    for r in (1, 2, 4):
        for x in (0, 2, 4):
            print(linea(f"día {NOM[r]} - igual, noche igual, decidir {NOM[x]}", (q[r, 0, x] - q[0, 0, x]).groupby("semilla").mean(), 1, 2))
