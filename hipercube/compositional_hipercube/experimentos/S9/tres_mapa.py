"""S9, mitad 1: tres perillas en el mapa (día, noche, decidir).   python tres_mapa.py piloto | control | ancho | poco

r = -1 nada, 0 igual, 1 y 2 tolerar, 99 (solo al decidir) el lugar más parecido sin límite, como en A3 y S1.
La regla automática no se corre aparte: siempre es 0, 1 o 2, así que se lee con la columna `r_auto`.
"""
import copy
import sys
import time

import numpy as np

from base import e, tanda
from comun import modelo
from idea1_busqueda import tareas
from idea3_mapa import camino, cercano, construir
from idea8_reconocer import pares, tolerancia

MS = (1, 3, 10, 30, 100, 300, 1000)


def automatica(c, m, S, A, Z, rng):
    """La tolerancia de A8, solo con los paseos de este agente y una segunda foto de cada llegada. Devuelve la usada (hasta 2) y la libre."""
    dif = lambda x, y: np.abs(x.astype(int) - y.astype(int))
    zs, a, zt = Z[:, :-1].reshape(-1, c.d), A.ravel(), Z[:, 1:].reshape(-1, c.d)
    zt2 = c.codigo(m.ver(S[:, 1:].ravel(), rng, 0.1))
    r = tolerancia(*pares(dif(c.siguiente(zs, a), zt2), dif(zt, zt2), dif(zs, zt), dif(zt, zt[rng.permutation(len(zt))])))
    return min(r, 2), r


def con_regla(mem, r):
    q = copy.copy(mem)
    q.r = r
    return q


def contradicciones(m, S, A, Z):
    """Lo que el agente puede ver sin ayuda: de los pares (código, acción) vividos dos veces o más, cuántos llevaron a códigos distintos."""
    d = {}
    for i in range(len(S)):
        for t in range(A.shape[1]):
            d.setdefault((Z[i, t].tobytes(), int(A[i, t])), []).append(Z[i, t + 1].tobytes())
    v = [len(set(x)) > 1 for x in d.values() if len(x) > 1]
    return float(np.mean(v)) if v else 0.0


def correr(t):
    from modelo_simple import Congelado, entrenar
    from mundos import MUNDOS
    m, t0 = MUNDOS["llaves"](), time.perf_counter()
    md = modelo(entrenar, m, d=32, ruido=0.1, semilla=t["semilla"], tray=(t["paseos"], 8), pasos_ver=4000, pasos_din=4000)
    seg_modelo = time.perf_counter() - t0
    c, (S, A), nA = Congelado(md), md["paseos"], m.n_acc
    rng = np.random.default_rng(55 + t["semilla"])                       # mismos sorteos que S1
    Z = c.codigo(m.ver(S.ravel(), rng, 0.1)).reshape(*S.shape, -1)
    T = tareas(m, t["n_tareas"], [4, 8, 12, 16, 20], rng)
    Z0, Zg = (c.codigo(m.ver(np.array([x[i] for x in T]), rng, 0.1)) for i in (0, 1))
    r_auto, r_libre = automatica(c, m, S, A, Z, np.random.default_rng(9000 + t["semilla"]))
    todos = np.arange(len(m.sig))
    L = c.codigo(m.ver(todos, None, 0))
    bien = np.stack([(c.siguiente(L, np.full(len(todos), a)) == L[m.sig[:, a]]).all(1) for a in range(nA)], 1)
    fijo = {"paseos": t["paseos"], "semilla": t["semilla"], "r_auto": r_auto, "r_libre": r_libre, "exactas": round(bien.mean(), 4), "peor_accion": round(bien.mean(0).min(), 4),
            "codigos_distintos": round(len(np.unique(L, axis=0)) / len(L), 4), "contradicciones": round(contradicciones(m, S, A, Z), 4), "seg_modelo": round(seg_modelo, 1)}
    if "noches" in t:        # «ancho»: cuán separados están los códigos limpios de lugares distintos (mide el mundo; el agente no lo ve)
        sep = np.array([np.sort(np.abs(L.astype(np.int16) - z).sum(1))[1] for z in L])
        fijo |= {"lugares_vistos": round(len(np.unique(S)) / len(m.sig), 4), "vecino_min": int(sep.min()), **{f"vecino_{k}": round(float((sep <= k).mean()), 4) for k in (2, 4, 6, 8)}, "vecino_mediana": float(np.median(sep))}
    filas = []

    def exito(i, plan):
        f = T[i][0]
        for a in plan or []:
            f = int(m.sig[f, a])
        return int(plan is not None and f == T[i][1])

    for dia in t.get("dias", (-1, 0, 1, 2)):
        mem, vivido, real, _ = construir(c, m, S, A, Z, None if dia < 0 else dia, 0)
        tip = [max(x, key=x.get) for x in real]
        faltan = [(u, a) for u in range(mem.n) for a in range(nA) if (u, a) not in vivido]
        U, B = np.array(faltan).T
        X, P = c.siguiente(mem.M[U], B), len(faltan)                    # las P predicciones se pagan una vez y son las mismas para toda regla de la noche
        assert len(X) == P == mem.n * nA - len(vivido), "la noche no gastó P predicciones"
        lugar = {}
        for dec in (0, 1, 2, 99):
            q = con_regla(mem, dec)
            donde = (lambda z: cercano(mem, z)) if dec == 99 else q.buscar
            lugar[dec] = [(donde(a), donde(b)) for a, b in zip(Z0, Zg)]
        for noche in t.get("noches", (-1, 0, 1, 2)):
            q = con_regla(mem, noche)
            D = {k: (v if v != k[0] else -1) for k, v in zip(faltan, (q.buscar(z) for z in X))}
            mapa = e.sonar_mapa(vivido, D)
            son = [k for k in D if D[k] >= 0]
            falsas = np.mean([m.sig[tip[u], a] != tip[D[u, a]] for u, a in son]) if son else 0.0
            ya, pensado = {}, {}
            for dec in (0, 1, 2, 99):
                E, H = [], []
                for i, (u, v) in enumerate(lugar[dec]):
                    if u >= 0 and v >= 0 and (u, v) not in ya:
                        ya[u, v] = camino(mapa, nA, u, v)
                    plan = ya.get((u, v))
                    E.append(exito(i, plan)), H.append(plan is not None)
                base = {**fijo, "dia": dia, "noche": noche, "decidir": dec, "P": P, "lugares": mem.n, "sonadas": len(son), "falsas": round(float(falsas), 4),
                        "ubicadas": round(np.mean([u >= 0 and v >= 0 for u, v in lugar[dec]]), 4)}
                filas.append({**base, "version": "sueño", "M": 0, "metas": round(np.mean(E), 4), "hallo": round(np.mean(H), 4), "gasto": P})
                if dia == 0 and noche >= 0 and dec in (0, 99) and t["despierto"]:
                    E, K = [], []
                    for i, (u, v) in enumerate(lugar[dec]):
                        if u >= 0 and v >= 0 and (u, v) not in pensado:
                            pensado[u, v] = e.pensar(mem, vivido, D, nA, u, v, P)
                        plan, k = pensado.get((u, v), (None, 0))
                        E.append(exito(i, plan)), K.append(k)
                    E, K = np.array(E), np.array(K)
                    for M in MS:
                        b = e.cupo_igualado(K, P, M)
                        filas.append({**base, "version": "despierto", "M": M, "metas": round((E * (K <= b)).mean(), 4), "hallo": 0, "gasto": round(np.minimum(K, b).mean() * M)})
    e.guardar_parte(t, filas)


if __name__ == "__main__":
    from tres_mapa import correr
    if sys.argv[1] == "control":      # las mismas 100 metas del piloto de S1
        T = [dict(paseos=n, semilla=s, n_tareas=100, despierto=True) for s in (0, 1) for n in (400, 800, 1600)]
    elif sys.argv[1] == "ancho":      # después del piloto: tolerar 2 era el borde de la grilla y ganaba; ¿dónde se rompe?
        T = [dict(paseos=n, semilla=s, n_tareas=300, despierto=False, dias=(0,), noches=(0, 1, 2, 3, 4, 6, 8, 12)) for s in range(5) for n in (800, 400, 1600)]
    elif sys.argv[1] == "poco":       # con 800 paseos el agente ya pisó casi todos los lugares: ¿y si quedan muchos sin conocer?
        T = [dict(paseos=n, semilla=s, n_tareas=300, despierto=False, dias=(0,), noches=(-1, 0, 1, 2, 3, 4, 6, 8, 12)) for s in range(5) for n in (200, 100)]
    else:
        T = [dict(paseos=n, semilla=s, n_tareas=300, despierto=True) for s in range(5) for n in (800, 400, 1600)]
    tanda(correr, T, f"mapa_{sys.argv[1]}")
