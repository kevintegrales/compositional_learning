"""Diferencias dentro de la misma semilla, con intervalo t del 95 %. Uso: python3 analizar.py final"""
import sys

import numpy as np
import pandas as pd
from scipy.stats import t


def dif(d, a, b, medida, casos):
    """a - b por semilla y caso; promedia los casos dentro de cada semilla y después entre semillas."""
    p = d.pivot_table(index=["semilla", *casos], columns="filtro", values=medida)      # promedia los sorteos del control al azar
    x = (p[a] - p[b]).groupby("semilla").mean()
    ee = x.std() / len(x) ** .5
    return x.mean(), t.ppf(.975, len(x) - 1) * ee, t.ppf(.99375, len(x) - 1) * ee, int((x > 0).sum()), len(x)


def tabla(d, pares, medida, casos, k=1, grupos=()):
    filas = []
    for a, b in pares:
        if not {a, b} <= set(d.filtro):      # los despiertos del mapa solo existen con 3.000 predicciones
            continue
        for g, e in [("todos", d), *grupos]:
            m, h, h4, n, N = dif(e, a, b, medida, casos)
            filas.append({"a": a, "b": b, "caso": g, "diferencia": round(k * m, 2), "margen_95": round(k * h, 2), "margen_98,75": round(k * h4, 2), "semillas_a_favor": f"{n}/{N}"})
    return pd.DataFrame(filas)


PARES = [("igual", "azar:igual"), ("cerca + pegar", "azar:cerca + pegar"), ("voto + pegar", "azar:voto + pegar"), ("ninguno + pegar", "cerca + pegar"),
         ("ninguno + pegar", "igual"), ("oraculo + pegar", "ninguno + pegar"), ("ninguno + pegar", "ninguno"), ("cerca + pegar", "igual"), ("voto", "azar:voto"),
         ("cerca", "azar:cerca"), ("oraculo", "ninguno")]
NOCHE = [("ninguno + pegar", "despierto reparte: ninguno + pegar"), ("ninguno + pegar", "despierto regala: ninguno + pegar"),
         ("igual", "despierto reparte: igual"), ("igual", "despierto regala: igual")]

if __name__ == "__main__":
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 500)
    modo, sal = sys.argv[1], []
    d = pd.read_csv(f"resultados/mapa_{modo}.csv")
    for B in sorted(set(d.B) - {0}):
        e = d[d.B == B]
        nat, cru = e[e.paseos == e.modelo], e[e.paseos == 800]
        por = lambda x, c: [(f"{c} {v}", y) for v, y in x.groupby(c)]
        for q, x, P, g in (("experiencia", nat, PARES + NOCHE, por(nat, "paseos")), ("calidad (mapa de 800)", cru, PARES, por(cru, "modelo"))):
            y = tabla(x, P, "exito", ["paseos", "modelo"], 100, g)
            y.insert(0, "grupo", q)
            y.insert(0, "B", B)
            y.insert(0, "mundo", "mapa")
            sal.append(y)
    try:
        d = pd.read_csv(f"resultados/libreta_{modo}.csv")
        for B in sorted(set(d.B) - {0}):
            e = d[d.B == B]
            y = tabla(e, PARES + [("confianza", "azar:confianza"), ("voto", "confianza"), ("voto pagado", "ninguno"), ("voto", "ninguno"), ("confianza", "ninguno"), ("voto", "recuerdos"), ("ninguno", "recuerdos"), ("ninguno + pegar", "recuerdos"), ("igual", "recuerdos"), ("igual", "ninguno")], "recompensa", ["n_trans"], 1, [(f"n_trans {v}", z) for v, z in e.groupby("n_trans")])
            y.insert(0, "grupo", "modelo")
            y.insert(0, "B", B)
            y.insert(0, "mundo", "libreta")
            sal.append(y)
    except FileNotFoundError:
        pass
    if modo == "final":
        c = pd.concat([pd.read_csv("resultados/libreta_final.csv").assign(donde="libre"), pd.read_csv("resultados/libreta_anclado.csv").assign(donde="ancla")])
        c = c[(c.B > 0) & (c.filtro != "recuerdos")]
        P = PARES + [("confianza", "azar:confianza"), ("voto", "ninguno"), ("voto", "confianza"), ("igual", "ninguno")]
        for B, e in c[c.donde == "ancla"].groupby("B"):
            y = tabla(e, P, "recompensa", ["n_trans"], 1, [(f"n_trans {v}", z) for v, z in e.groupby("n_trans")])
            y.insert(0, "grupo", "exploración: solo desde lo vivido")
            y.insert(0, "B", B)
            y.insert(0, "mundo", "libreta")
            sal.append(y)
        for B, e in c.groupby("B"):
            e = e[e.filtro.isin(["ninguno", "voto", "confianza", "oraculo"])]
            e = e.assign(filtro=e.filtro + " " + e.donde)
            y = tabla(e, [(f + " libre", f + " ancla") for f in ("ninguno", "voto", "confianza", "oraculo")], "recompensa", ["n_trans"], 1)
            y.insert(0, "grupo", "exploración: libre menos ancla")
            y.insert(0, "B", B)
            y.insert(0, "mundo", "libreta")
            sal.append(y)
    r = pd.concat(sal)
    r.to_csv(f"resultados/diferencias_{modo}.csv", index=False)
    print(r[r.caso == "todos"].to_string(index=False))
