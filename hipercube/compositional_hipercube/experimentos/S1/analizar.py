"""S1: las tablas de la comparación, desde los CSV.   python analizar.py [final|piloto]"""
import sys

import numpy as np
import pandas as pd

import esfuerzo as e

cual = sys.argv[1] if len(sys.argv) > 1 else "final"


def linea(nombre, x, margen):
    m, w = e.intervalo(x)
    dice = "gana el sueño" if m - w > margen else "gana el despierto" if m + w < -margen else "empate" if abs(m) + w < margen else "no alcanza"
    return f"{nombre:<72} {m:+.3f} ± {w:.3f}   a favor en {int((np.asarray(x) > 0).sum())}/{len(x)}   {dice}"


# mapa
d, F = pd.read_csv(f"resultados/mapa_{cual}.csv"), []
for (n, s), g in d.groupby(["paseos", "semilla"]):
    v = {k: x for k, x in g.groupby("version")}
    w, h = (v[k][v[k].veces == 1] for k in ("despierto", "mitad y mitad"))
    P, f = int(w.P.iloc[0]), {"paseos": n, "semilla": s, "nada extra": v["nada extra"].exito.mean(), "sueño": v["sueño"].exito.mean(), "P": int(w.P.iloc[0])}
    for M in (10, 30, 100, 300):
        c = e.cupo_igualado(w.usadas, P, M)
        f[f"despierto M={M}"] = (w.exito * (w.usadas <= c)).mean()
        if M == 100:
            f["tope"], f["gasto"] = c, w.usadas.clip(upper=c).mean() * M
    f["reparto fijo P/100"] = (w.exito * (w.usadas <= P // 100)).mean()
    f["mitad y mitad"] = (h.exito * (h.usadas <= e.cupo_igualado(h.usadas, P - P // 2, 100))).mean()
    f["despierto sin tope"], f["M equilibrio"] = w.exito.mean(), P / w.usadas.mean()
    f["ms sueño"], f["ms pensar"] = 1000 * w.segundos_sueno.iloc[0], 1000 * w.segundos.mean()
    F.append(f)
F = pd.DataFrame(F)
F.round(4).to_csv(f"resultados/mapa_{cual}_resumen.csv", index=False)
pd.set_option("display.width", 250)
print("MAPA\n", F.drop(columns="semilla").groupby("paseos").mean().T.round(3).to_string())
print("mediana de M equilibrio", F.groupby("paseos")["M equilibrio"].median().round(0).to_dict())
F["dif"] = F["sueño"] - F["despierto M=100"]
F["dif0"], F["difd"] = F["sueño"] - F["nada extra"], F["despierto M=100"] - F["nada extra"]
print(linea("D1  sueño - despierto, promedio", F.groupby("semilla").dif.mean(), .05))
for n, g in F.groupby("paseos"):
    print(linea(f"    {n} paseos", g.dif, .05))
    print(linea(f"    {n} paseos, sueño - nada extra", g.dif0, .05))
    print(linea(f"    {n} paseos, despierto - nada extra", g.difd, .05).rsplit("   ", 1)[0])

# libreta
d = pd.read_csv(f"resultados/libreta_{cual}.csv")
print("\nLIBRETA\n", d.pivot_table(index=["version", "extra"], columns="datos", values="recompensa").round(2).to_string())
print(d[d.extra == 10_000].pivot_table(index="version", columns="datos", values=["predicciones", "segundos"]).round(4).to_string())
p = d.groupby(["version", "extra", "datos", "semilla"]).recompensa.mean()
S, R, V = "sueño anclado", "repaso", "repaso, solo lo probado"
for N in (10_000, 1000, 3000, 30_000):
    q = p.xs(N, level="extra")
    for a, b, que in ((S, R, "D2"), (S, V + " + mirar huecos", "D3"), (S, V, ""), (S, R + " + mirar", ""), (S, R + " + mirar huecos", ""), (S, V + " + mirar", ""),
                      ("sueño", R, "sueño de A6"), ("mitad y mitad, anclado", R, "mitad"), (S, "mitad y mitad, anclado", "sueño contra mitad")):
        if a not in q.index or b not in q.index:
            continue
        x = (q[a] - q[b]).unstack("datos")
        print(linea(f"N={N} {que} [500, 2000] - {b}", x[[500, 2000]].mean(axis=1), .2))
        if N == 10_000:
            for n in x:
                print(linea(f"      {n} datos", x[n], .2))
