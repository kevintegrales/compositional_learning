"""Orden de las reglas de las ideas 8 y 9: diferencias dentro de la misma semilla, con intervalo t del 95 % (ver PLAN_8_9.md)."""
import sys

import pandas as pd
from scipy.stats import t


def tabla(f, medida, casos, rivales, sube):
    d = pd.read_csv(f)
    p = d.pivot_table(index="regla", columns=casos, values=medida, sort=False)
    p.insert(0, "promedio", p.mean(axis=1))
    s = d.groupby(["regla", "semilla", *casos])[medida].mean().groupby(["regla", "semilla"]).mean().unstack()      # promedio de los casos por semilla
    fijo = p.loc[rivales, "promedio"]
    mejor = fijo.idxmax() if sube else fijo.idxmin()
    for r in ("igual", mejor):
        x = s - s.loc[r]
        p[f"menos {r}"] = [f"{x.loc[q].mean():+.3f} ± {t.ppf(.975, x.shape[1] - 1) * x.loc[q].std() / x.shape[1] ** .5:.3f}" for q in p.index]
    print(f"\n{f}  ({s.shape[1]} semillas)\n", p.sort_values("promedio", ascending=not sube).round(3).to_string())


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    if "9" in sys.argv[1:] or len(sys.argv) == 1:
        tabla("resultados/idea9_final.csv", "costo", ["ruido"], ["parecido 2", "parecido 4"], False)
    if "8" in sys.argv[1:] or len(sys.argv) == 1:
        tabla("resultados/idea8_final.csv", "exito", ["mundo", "n_trans", "ruido"], ["parecido 1", "parecido 2"], True)
