"""Prueba 4, en números: diferencia banco − original dentro de cada semilla. python3 analizar.py piloto|final"""
import sys

import numpy as np
import pandas as pd
from scipy import stats

d = pd.read_csv(f"resultados/repetir_{sys.argv[1]}.csv").pivot_table(index=["par", "identidad", "semilla"], columns="modelo", values="valor")
d["dif"] = d.banco - d.original
for k, g in d.groupby(level=[0, 1]):
    n, e = len(g), stats.t.ppf(0.975, len(g) - 1) * g.dif.std() / np.sqrt(len(g))
    print(f"{k[0]:9} identidad={k[1]} n={n}  original {g.original.mean():.3f}  banco {g.banco.mean():.3f}  "
          f"dif {g.dif.mean():+.3f} [{g.dif.mean() - e:+.3f}, {g.dif.mean() + e:+.3f}]  sd {g.dif.std():.3f}")
# ¿se repite también cuánto ayuda la identidad?
x = d.reset_index("identidad").pivot(columns="identidad", values=["original", "banco"])
for p, g in x.groupby(level=0):
    y = {q: g[q][1] - g[q][0] for q in ("original", "banco")}
    z = y["banco"] - y["original"]
    e = stats.t.ppf(0.975, len(z) - 1) * z.std() / np.sqrt(len(z))
    print(f"{p:9} efecto de la identidad: original {y['original'].mean():+.3f}, banco {y['banco'].mean():+.3f}, dif {z.mean():+.3f} [{z.mean() - e:+.3f}, {z.mean() + e:+.3f}]")
