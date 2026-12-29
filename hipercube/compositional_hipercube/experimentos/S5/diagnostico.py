"""Exploración (aviso de C1): ¿hay acciones que el modelo falla siempre en un nivel? Desde el código limpio de cada estado, ¿la predicción es exacta?"""
import sys

import numpy as np
import pandas as pd

from mapa import RES
from comun import modelo
from modelo_simple import Congelado, entrenar
from mundos import MUNDOS

m, F = MUNDOS["llaves"](), []
for s in range(int(sys.argv[2]), int(sys.argv[3])):
    for k in (200, 400, 800, 1600):
        c = Congelado(modelo(entrenar, m, d=32, ruido=0.1, semilla=s, tray=(k, 8), pasos_ver=4000, pasos_din=4000))
        Z = c.codigo(m.imgs)
        E = np.stack([np.abs(c.siguiente(Z, np.full(len(Z), a), 1024).astype(int) - Z[m.sig[:, a]]).sum(1) for a in range(5)], 1)
        F.append({"semilla": s, "modelo": k, "exacta": round((E == 0).mean(), 4), "a_2_o_menos": round((E <= 2).mean(), 4),
                  "peor_accion_exacta": round((E == 0).mean(0).min(), 4)})
pd.DataFrame(F).to_csv(RES / f"diagnostico_{sys.argv[1]}.csv", index=False)
print(pd.DataFrame(F).groupby("modelo").mean().round(3))
