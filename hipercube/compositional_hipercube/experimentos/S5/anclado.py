"""Exploración, decidida después del plan (aviso de S1): los mismos filtros en la libreta, pero todos los sueños parten de una fila vivida de día.
Así «igual» y los demás parten de los mismos lugares, y solo cambia qué sueños se guardan. Uso: python3 anclado.py 20 30
"""
import inspect
import sys

import numba as nb
import numpy as np
import pandas as pd

import libreta
from libreta import _cerca_dif, _clave, fila, logp, muestrear, real_de, valor, GAMMA      # noqa: F401 (los usa la copia de `sonar`)
from comun import paralelo

fuente = inspect.getsource(libreta.sonar.py_func).replace("def sonar(", "def sonar_ancla(nd, ").replace("np.random.randint(n)", "np.random.randint(nd)")
assert "np.random.randint(nd)" in fuente
exec(fuente.replace("cache=True", "cache=False"))
partida = {}


def sonar(*x):
    n, cuenta = x[10], x[-1]
    if cuenta[0] == 0:          # primer tramo de esta libreta: todavía solo hay filas del día
        partida["nd"] = n
    return sonar_ancla(partida["nd"], *x)      # noqa: F821


def correr(t):
    libreta.sonar = sonar
    return libreta.correr(t)


if __name__ == "__main__":
    from anclado import correr
    T = [dict(ruido=0.3, n_trans=n, semilla=s, dias=5, sorteos=3, B=[1000, 3000, 10_000, 30_000]) for s in range(int(sys.argv[1]), int(sys.argv[2])) for n in (1500, 5000, 200_000)]
    F = []
    for r in paralelo(correr, T):
        F += r
        pd.DataFrame(F).sort_values(["n_trans", "semilla"], kind="stable").to_csv(libreta.RES / "libreta_anclado.csv", index=False)
