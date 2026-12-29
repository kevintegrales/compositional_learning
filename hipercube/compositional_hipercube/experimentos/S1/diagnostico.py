"""S1, exploración posterior al plan: ¿alguna semilla del mapa tiene un modelo que falla siempre en la misma acción? (aviso de C1)"""
import numpy as np
import pandas as pd

import esfuerzo as e  # noqa: F401
from comun import modelo
from modelo_simple import Congelado, entrenar
from mundos import MUNDOS

m, F = MUNDOS["llaves"](), []
s = np.arange(len(m.sig))
for n in (400, 800, 1600):
    for k in range(20, 30):
        c = Congelado(modelo(entrenar, m, d=32, ruido=0.1, semilla=k, tray=(n, 8), pasos_ver=4000, pasos_din=4000))
        Z = c.codigo(m.ver(s, None, 0))
        bien = np.stack([(c.siguiente(Z, np.full(len(s), a)) == Z[m.sig[:, a]]).all(1) for a in range(m.n_acc)], 1)
        F.append({"paseos": n, "semilla": k, "exactas": bien.mean(), "peor_accion": bien.mean(0).min(), "codigos_distintos": len(np.unique(Z, axis=0)) / len(Z)})
pd.DataFrame(F).round(4).to_csv("resultados/diagnostico.csv", index=False)
