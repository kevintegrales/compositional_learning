"""Junta las ideas: ¿cuánto gana «igual» frente a «parecido 2» según lo estable que sea el código?

La diferencia se calcula dentro de cada semilla (mismo modelo y mismas tareas). El intervalo del 95 % usa la t de Student con las semillas
como repeticiones: con solo 5, es ancho y sirve para orientar, no para concluir.
"""
import numpy as np
import pandas as pd
from scipy import stats

from comun import RES


def difs(d, medida, signo=1, a="igual", b="parecido 2", regla="regla", por="ruido"):
    """Una fila por condición: estabilidad media, diferencia media (a - b, positiva si a es mejor) e intervalo."""
    p = d.groupby([por, "semilla", regla])[medida].mean().unstack()
    e = d.groupby([por, "semilla"]).estable.first()
    x = signo * (p[a] - p[b])
    f = []
    for u, g in x.groupby(por):
        n = len(g)
        h = stats.t.ppf(.975, n - 1) * g.std(ddof=1) / np.sqrt(n)
        f.append({por: u, "estable": e[u].mean(), a: p[a][u].mean(), b: p[b][u].mean(), "dif": g.mean(), "ic": h, "n": n})
    return pd.DataFrame(f)


def tablas():
    q4, q5, q6 = (pd.read_csv(RES / f"{x}.csv") for x in ("idea4_arbol", "idea5_curiosidad", "idea6_libreta"))
    return {4: difs(q4[(q4.planificador == "capas") & (q4.presupuesto == 800)], "costo", -1),
            5: difs(q5, "estados_50"),
            6: difs(q6[q6.suenos == 10_000], "recompensa")}


if __name__ == "__main__":
    for k, t in tablas().items():
        print("idea", k)
        print(t.round(3).to_string(index=False))
