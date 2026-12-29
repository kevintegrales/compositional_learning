"""Tablas de A11 a partir del CSV. Uso: python3 analizar.py piloto | final"""
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import t

CASO = ["mundo", "n_trans", "ruido"]


def ic(x):
    """Diferencias por semilla -> media e intervalo t del 95 %, en puntos."""
    return 100 * x.mean(), 100 * t.ppf(.975, len(x) - 1) * x.std() / len(x) ** .5


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    d = pd.read_csv(Path(__file__).resolve().parent / "resultados" / f"{sys.argv[1]}.csv")
    M = lambda y: d.assign(y=y).pivot_table(index="regla", columns=CASO, values="y", sort=False)
    p = M(d.exito)
    p = pd.concat([p.mean(axis=1).rename("promedio"), p], axis=1)
    print("METAS ALCANZADAS, %\n", (100 * p).round(1).to_string())
    print("\nPlan falso (cree llegar y no llega), %\n", (100 * M((d.hallo == 1) & (d.exito == 0))).round(1).to_string())
    ab = d.apertura >= 0
    print("\nTAREAS EN QUE SE ABRE LA SEGUNDA FILA, %\n", (100 * M(ab)).round(1).to_string())
    print("\nMetas alcanzadas tras abrirla, % de todas las tareas\n", (100 * M(ab & (d.exito == 1))).round(1).to_string())
    a = d[ab].assign(gasto=d.apertura / d.cupo, utiles=d.utiles / d.abiertos.clip(lower=1))
    print("\nParte del presupuesto gastada al abrirla (mediana)\n", a.pivot_table(index="regla", columns=CASO, values="gasto", aggfunc="median", sort=False).round(2).to_string())
    print("\nDe los dudosos abiertos, parte que era de verdad un estado nuevo\n", (d.groupby("regla", sort=False).utiles.sum() / d.groupby("regla", sort=False).abiertos.sum()).round(3).to_string())
    s = d.groupby(["regla", "semilla", *CASO]).exito.mean().unstack(CASO)
    g = s.mean(axis=1).unstack("semilla")
    print("\nDIFERENCIAS DENTRO DE LA SEMILLA, promedio de las ocho situaciones, puntos")
    otras = [r for r in g.index if r not in ("aplazar 2", "espera 2 2")]
    P = [("espera 2 2", r) for r in otras if sys.argv[1] == "final"] + [("espera 2 2", "aplazar 2")] + [("aplazar 2", r) for r in otras]
    P += [("aplazar 1", "tolerar 1"), ("aplazar 4", "tolerar 4"), ("aplazar 4", "igual"), ("tolerar 1", "igual"), ("iman 1", "tolerar 1")] + ([("espera 4 2", "tolerar 4"), ("espera 4 2", "igual")] if sys.argv[1] == "final" else [])
    for x, y in P:
        print(f"  {x:10s} - {y:15s} {'%+.1f ± %.1f' % ic(g.loc[x] - g.loc[y])}")
    for x in ("espera 2 2", "aplazar 2"):
        print(f"\nPOR SITUACIÓN: {x} contra las reglas fijas; al final, cuánto queda bajo la mejor de las tres")
        for c in s.columns:
            q = s[c].unstack("semilla")
            f = q.loc[["igual", "tolerar 1", "tolerar 2"]]
            print(" ", c, *("%s %+.1f ± %.1f |" % (y, *ic(q.loc[x] - q.loc[y])) for y in f.index), "bajo la mejor (%s): %.1f" % (f.mean(axis=1).idxmax(), 100 * (f.mean(axis=1).max() - q.loc[x].mean())))
