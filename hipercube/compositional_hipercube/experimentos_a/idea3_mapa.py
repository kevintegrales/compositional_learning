"""Idea 3 · Coser recuerdos en un mapa.

De día: el agente solo tiene paseos cortos al azar. Cada imagen se convierte en código y se busca en el mapa: si se reconoce, se usa ese
nodo; si no, se crea uno. Así dos paseos que pasan por el mismo estado quedan cosidos.
De noche: el modelo de mundo (entrenado con esos mismos paseos) imagina las acciones que no se probaron en cada nodo. La flecha soñada solo
se guarda si cae en un estado que el mapa reconoce.
Luego se pide ir de un estado a otro: camino más corto en el mapa y a ejecutarlo a ciegas en el mundo real.
"""
import sys

import numpy as np

from comun import guardar, modelo, paralelo
from idea1_busqueda import tareas
from reglas import Memoria, nombre


def construir(c, m, S, A, Z, r, sueno):
    """Devuelve la memoria de códigos, las flechas {(nodo, acción): nodo} y los estados reales de cada nodo (solo para medir)."""
    mem, flecha, votos, real = Memoria(c.d, r), {}, {}, []

    def nodo(z, s):
        k = mem.buscar(z)
        if k < 0:
            k = mem.agregar(z)
            real.append({})
        real[k][s] = real[k].get(s, 0) + 1
        return k

    for i in range(len(S)):
        u = nodo(Z[i, 0], S[i, 0])
        for t in range(A.shape[1]):
            v = nodo(Z[i, t + 1], S[i, t + 1])
            w = votos.setdefault((u, int(A[i, t])), {})
            w[v] = w.get(v, 0) + 1
            u = v
    for q, w in votos.items():
        flecha[q] = max(w, key=w.get)      # si hubo desacuerdo, la más vista
    sonadas = set()
    if sueno:
        faltan = [(u, a) for u in range(mem.n) for a in range(m.n_acc) if (u, a) not in flecha]
        if faltan:
            U, B = np.array(faltan).T
            for u, a, z in zip(U, B, c.siguiente(mem.M[U], B)):
                v = mem.buscar(z)
                if v >= 0 and v != u:
                    flecha[int(u), int(a)] = v
                    sonadas.add((int(u), int(a)))
    return mem, flecha, real, sonadas


def camino(flecha, nA, u, v):
    padre, capa = {u: None}, [u]
    while capa and v not in padre:
        nueva = []
        for x in capa:
            for a in range(nA):
                y = flecha.get((x, a))
                if y is not None and y not in padre:
                    padre[y] = (x, a)
                    nueva.append(y)
        capa = nueva
    if v not in padre:
        return None
    plan = []
    while padre[v]:
        v, a = padre[v]
        plan.append(a)
    return plan[::-1]


def cercano(mem, z):
    """Dónde estoy en el mapa: el nodo más parecido. Es igual para las tres reglas, para no mezclar efectos."""
    return int(np.abs(mem.M[:mem.n].astype(np.int16) - z).sum(1).argmin())


def correr(t):
    from modelo_simple import Congelado, entrenar
    from mundos import MUNDOS
    m = MUNDOS["llaves"]()
    md = modelo(entrenar, m, d=t["d"], ruido=t["ruido"], semilla=t["semilla"], tray=(t["paseos"], 8), pasos_ver=4000, pasos_din=4000)
    c, (S, A) = Congelado(md), md["paseos"]
    rng = np.random.default_rng(55 + t["semilla"])
    Z = c.codigo(m.ver(S.ravel(), rng, t["ruido"])).reshape(*S.shape, -1)
    T = tareas(m, 100, [4, 8, 12, 16, 20], rng)
    Z0, Zg = (c.codigo(m.ver(np.array([x[i] for x in T]), rng, t["ruido"])) for i in (0, 1))
    filas = []
    for r in (None, 0, 1, 2, 4):
        for sueno in (0, 1):
            mem, fl, real, son = construir(c, m, S, A, Z, r, sueno)
            tipico = [max(x, key=x.get) for x in real]
            bien = lambda q: m.sig[tipico[q[0]], q[1]] == tipico[fl[q]]
            for (s0, sg, k), z0, zg in zip(T, Z0, Zg):
                plan = camino(fl, m.n_acc, cercano(mem, z0), cercano(mem, zg))
                f = s0
                for a in plan or []:
                    f = int(m.sig[f, a])
                filas.append({"paseos": t["paseos"], "ruido": t["ruido"], "d": t["d"], "semilla": t["semilla"], "regla": nombre(r), "sueno": sueno, "pasos": k,
                              "exito": int(plan is not None and f == sg), "hallo": int(plan is not None), "nodos": mem.n, "estados": len(np.unique(S)),
                              "mezclados": sum(len(x) > 1 for x in real), "flechas": len(fl), "sonadas": len(son),
                              "sonadas_bien": sum(bien(q) for q in son), "vividas_bien": sum(bien(q) for q in fl if q not in son)})
    return filas


if __name__ == "__main__":
    prueba = "prueba" in sys.argv
    T = [dict(paseos=n, ruido=0.1, d=32, semilla=s) for s in range(1 if prueba else 5) for n in ((400,) if prueba else (100, 200, 400, 800, 1600))]
    if not prueba:
        T += [dict(paseos=400, ruido=q, d=32, semilla=s) for s in range(5) for q in (0.05, 0.2)]
    guardar("idea3_prueba.csv" if prueba else "idea3_mapa.csv", [f for r in paralelo(correr, T, n=2) for f in r])
