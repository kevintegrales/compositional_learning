"""Idea 1 y 2 · Buscar un camino dentro del modelo de mundo.

Dos lugares donde preguntar «¿es el mismo?»:
    r_visto  al llegar a un estado: ¿ya pasé por aquí?      (no volver sobre los pasos)
    r_meta   al comparar con la meta: ¿ya llegué?
Se entrena un modelo por configuración y semilla; todas las reglas usan ese mismo modelo, las mismas tareas y el mismo presupuesto.
"""
import sys

import numba as nb
import numpy as np

from comun import guardar, modelo, paralelo
from reglas import _buscar, _clave, nombre


@nb.njit(cache=True)
def _procesar(Z, zg, capa, nA, M, idx, r, r_meta, sig, real, padre, acc, vistos, n, falsas, perdidas):
    """Recorre los hijos en orden. Devuelve (hijo que llegó a la meta o -1, predicciones usadas, n, falsas, perdidas)."""
    for i in range(len(Z)):
        p, a = capa[i // nA], i % nA
        if np.abs(Z[i].astype(np.int16) - zg).sum() <= r_meta:
            return i, i + 1, n, falsas, perdidas
        s = sig[real[p], a]
        if _buscar(M, n, idx, Z[i], r) >= 0:
            falsas += not vistos[s]          # descartó un estado que en verdad era nuevo
            continue
        perdidas += vistos[s]                # guardó como nuevo uno que ya tenía
        vistos[s] = True
        M[n], real[n], padre[n], acc[n] = Z[i], s, p, a
        k = _clave(Z[i])
        if k not in idx:
            idx[k] = n
        n += 1
    return -1, len(Z), n, falsas, perdidas


def buscar(cong, sig, s0, z0, zmeta, r_visto, r_meta, cupo):
    """Búsqueda en anchura con a lo sumo `cupo` predicciones. Devuelve el plan (o None) y medidas.

    `sig` es la tabla real del mundo: solo sirve para contar errores de reconocimiento, nunca para decidir.
    """
    nA, zg, r = cong.n_acc, zmeta.astype(np.int16), -1 if r_visto is None else r_visto
    M, real, padre, acc = np.zeros((cupo + 1, cong.d), np.uint8), np.zeros(cupo + 1, np.int64), np.full(cupo + 1, -1), np.full(cupo + 1, -1)
    vistos, idx = np.zeros(len(sig), np.bool_), nb.typed.Dict.empty(nb.int64, nb.int64)
    M[0], real[0], vistos[s0], idx[_clave(z0)] = z0, s0, True, 0
    ini, n, usadas, falsas, perdidas = 0, 1, 0, 0, 0
    while ini < n and usadas < cupo:
        capa = np.arange(ini, min(n, ini + -(-(cupo - usadas) // nA)))
        Z = cong.siguiente(np.repeat(M[capa], nA, 0), np.tile(np.arange(nA), len(capa)))[:cupo - usadas]
        ini = n
        i, u, n, falsas, perdidas = _procesar(Z, zg, capa, nA, M, idx, r, r_meta, sig, real, padre, acc, vistos, n, falsas, perdidas)
        usadas += u
        if i >= 0:
            p, plan = capa[i // nA], [i % nA]
            while padre[p] >= 0:
                plan.append(int(acc[p]))
                p = padre[p]
            return plan[::-1], usadas, n, falsas, perdidas
    return None, usadas, n, falsas, perdidas


def tareas(m, n, pasos, rng):
    """n pares inicio-meta cuya distancia real está en `pasos`."""
    T = []
    while len(T) < n:
        s = int(rng.choice(m.inicios))
        d = m.distancias(s)
        k = int(rng.choice(pasos))
        c = np.flatnonzero(d == k)
        if len(c):
            T.append((s, int(rng.choice(c)), k))
    return T


def correr(t):
    from modelo_simple import Congelado, entrenar
    from mundos import MUNDOS
    m = MUNDOS[t["mundo"]]()
    kw = {k: t[k] for k in ("d", "L", "ruido", "n_trans", "semilla", "parches")}
    c = Congelado(modelo(entrenar, m, **kw))
    rng = np.random.default_rng(77 + t["semilla"])
    # calidad del modelo, medida contra el mundo real
    s = rng.choice(m.inicios, 3000)
    a, z = rng.integers(0, m.n_acc, 3000), c.codigo(m.ver(s, rng, t["ruido"]))
    estable = float((z == c.codigo(m.ver(s, rng, t["ruido"]))).all(1).mean())
    acierto = float((c.siguiente(z, a) == c.codigo(m.ver(m.paso(s, a), rng, t["ruido"]))).all(1).mean())
    filas = []
    for i, (s0, sg, k) in enumerate(tareas(m, t["n_tareas"], t["pasos"], rng)):
        z0, zg = c.codigo(m.ver(np.array([s0]), rng, t["ruido"]))[0], c.codigo(m.ver(np.array([sg]), rng, t["ruido"]))[0]
        for rv, rg in t["reglas"]:
            plan, usadas, nodos, falsas, perdidas = buscar(c, m.sig, s0, z0, zg, rv, rg, t["cupo"])
            f = s0
            for x in plan or []:
                f = int(m.sig[f, x])
            filas.append({**{q: t[q] for q in ("exp", "mundo", "d", "L", "ruido", "n_trans", "semilla", "cupo")}, "tarea": i, "pasos": k,
                          "visto": nombre(rv), "meta": nombre(rg), "exito": int(plan is not None and f == sg), "hallo": int(plan is not None),
                          "largo": len(plan or []), "usadas": usadas, "nodos": nodos, "falsas": falsas, "perdidas": perdidas,
                          "estable": round(estable, 4), "acierto": round(acierto, 4)})
    return filas


BASE = {"llaves": dict(mundo="llaves", d=32, L=5, ruido=0.1, n_trans=200_000, parches=1, cupo=4000, pasos=[5, 10, 15, 20, 25, 30]),
        "rompecabezas": dict(mundo="rompecabezas", d=27, L=5, ruido=0.1, n_trans=200_000, parches=9, cupo=20_000, pasos=[4, 6, 8, 10, 12, 14])}
VISTO = (None, 0, 1, 2, 4)

if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "reglas"
    T = []
    if modo in ("prueba", "reglas"):       # (por defecto) todas las combinaciones de las dos reglas
        for w, b in BASE.items():
            for s in range(1 if modo == "prueba" else 5):
                T.append({**b, "exp": "reglas", "semilla": s, "n_tareas": 12 if modo == "prueba" else 60, "reglas": [(v, g) for v in VISTO for g in (0, 1, 2, 4)]})
    if modo == "barrido":      # qué pasa al cambiar el tamaño del código, el ruido y los datos
        for s in range(3):
            for q, vals in (("d", (8, 16, 64)), ("ruido", (0.05, 0.2, 0.3)), ("n_trans", (3000, 6000, 12_000))):
                T += [{**BASE["llaves"], q: v, "exp": q, "semilla": s, "n_tareas": 60, "reglas": [(v, g) for v in VISTO for g in (0, 2)]} for v in vals]
    F = [f for r in paralelo(correr, T, n=2 if modo != "prueba" else 4) for f in r]
    guardar(f"idea1_{modo}.csv", F)
