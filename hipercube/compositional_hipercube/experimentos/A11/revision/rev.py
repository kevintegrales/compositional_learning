"""Revisión de A11. Importa el programa de A11 sin cambiarlo.
  repetir : semillas 20-21, ocho situaciones, las 13 reglas -> debe coincidir con final.csv
  tope    : más presupuesto, mismas reglas y tareas
  iman    : control que falta, `tolerar 1` que también tolera 1 en la meta (semillas 20-29)
Uso: python3 rev.py modo salida.csv semillas(20,21) casos(0,1..) multiplicadores(1,4) n_tareas"""
import sys, os
sys.path.insert(0, "/home/user/a11/hipercube/compositional_hipercube/experimentos/A11")
os.environ["MODELOS_A"] = "/root/rev/modelos"
from aplazar import *
import aplazar
from idea8_reconocer import buscar as vieja
import pandas as pd
R13 = FIJAS + ["espera 2 2", "espera 4 2", "azar-espera 2 2"]
RT = ["igual", "tolerar 1", "tolerar 2", "aplazar 2", "espera 2 2"]
RX = ["igual", "tolerar 1", "tolerar 2", "aplazar 2", "espera 2 2", "iman 1"]
def meta1(t):
    from modelo_simple import Congelado, entrenar
    from mundos import MUNDOS
    m = MUNDOS[t["mundo"]](); base = {k: t[k] for k in ("d", "L", "ruido", "n_trans", "semilla", "parches")}
    c = Congelado(modelo(entrenar, m, **base)); rng = np.random.default_rng(77 + t["semilla"])
    s, _, u = experiencia(m, base)
    for x in (s, u): codigos(c, m, x, t["ruido"], rng)      # gasta los mismos números al azar que A11
    F = []
    for i, (s0, sg, k) in enumerate(tareas(m, t["n_tareas"], t["pasos"], rng)):
        z0, zg = (codigos(c, m, np.array([x]), t["ruido"], rng) for x in (s0, sg))
        for nom, rg in (("tolerar 1", 0), ("tolerar 1, meta 1", 1)):
            plan, us, n, fa, pe = vieja(c.siguiente, m.n_acc, m.sig, s0, z0[0], zg[0], np.ones(t["d"]), 1, 0, t["cupo"], rg)
            f = s0
            for q in plan or []: f = int(m.sig[f, q])
            F.append({**{q: t[q] for q in ("mundo","n_trans","ruido","semilla")}, "tarea": i, "regla": nom, "cupo": t["cupo"], "exito": int(plan is not None and f == sg), "hallo": int(plan is not None), "usadas": us})
    return F
if __name__ == "__main__":
    modo, sal = sys.argv[1:3]
    sem, cas, mul = ([int(x) for x in a.split(",")] for a in sys.argv[3:6]); nt = int(sys.argv[6])
    T = [{**BASE[w], "n_trans": n, "ruido": u, "semilla": s, "n_tareas": nt, "cupo": BASE[w]["cupo"] * k, "reglas": R13 if modo == "repetir" else RX if modo == "replica" else ["igual"] if modo == "soloigual" else RT}
         for k in mul for s in sem for w, n, u in [CASOS[i] for i in cas] if not (w == "rompecabezas" and k > 4)]
    F = []
    for r in paralelo(meta1 if modo == "iman" else correr, T):
        F += r; pd.DataFrame(F).to_csv(sal, index=False)
