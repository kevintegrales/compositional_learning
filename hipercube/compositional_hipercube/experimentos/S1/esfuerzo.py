"""Cómo igualar el esfuerzo de soñar y el de estar despierto. Para S1, S2, S9, A19 y A20.

Mapa     El sueño predice una vez las P acciones que faltan en el mapa. El despierto predice en cada meta, hasta su cupo, y olvida.
             D = destinos(c, mem, flecha)                  lo que diría el modelo para cada acción que falta
             plan, usadas = pensar(..., cupo=P // M)       M: cuántas decisiones comparten el gasto del sueño
         `pensar` se detiene en la primera conexión, así que una sola corrida con cupo=P sirve para cualquier cupo menor:
         con cupo b el resultado es el mismo plan si usadas <= b, y ninguno si no.
Libreta  El sueño hace N correcciones con transiciones inventadas (`idea6_libreta.sonar`); el despierto, N con recuerdos reales (`repasar`).
         `jugar` puede además gastar `k` predicciones por acción al decidir (modo 2 o 3), para igualar también las predicciones.
"""
import heapq
import os
import sys
from pathlib import Path

import numba as nb
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "experimentos_a"))
from idea3_mapa import camino  # noqa: E402
from idea6_libreta import GAMMA, leer  # noqa: E402
from modelo_complejo import muestrear  # noqa: E402

AQUI = Path(__file__).resolve().parent
os.environ.setdefault("MODELOS_A", str(AQUI / "modelos"))


# ---------- mapa ----------

def destinos(c, mem, flecha):
    """{(nodo, acción): nodo o -1} para cada acción que falta, según el modelo y la regla del mapa. Son las P predicciones del sueño."""
    faltan = [(u, a) for u in range(mem.n) for a in range(c.n_acc) if (u, a) not in flecha]
    if not faltan:
        return {}
    U, B = np.array(faltan).T
    v = [mem.buscar(z) for z in c.siguiente(mem.M[U], B)]
    return {q: (k if k != q[0] else -1) for q, k in zip(faltan, v)}


def sonar_mapa(flecha, D, cuales=None):
    """El mapa después de dormir: lo vivido más los sueños que cayeron en un lugar conocido."""
    return {**flecha, **{q: D[q] for q in (D if cuales is None else cuales) if D[q] >= 0}}


def pensar(mem, flecha, D, nA, u, v, cupo, orden="meta"):
    """Despierto: si lo vivido no une u con v, gasta hasta `cupo` predicciones en unirlos. Devuelve (plan o None, predicciones usadas).

    orden = "meta"    primero las acciones que faltan en los lugares cuyo código se parece más a alguno desde donde ya se llega a la meta
            "cerca"   primero las de los lugares más cercanos al inicio
    """
    plan = camino(flecha, nA, u, v)
    if plan is not None:
        return plan, 0
    atras = {}
    for (x, a), y in flecha.items():
        atras.setdefault(y, []).append(x)
    llega, pila = {v}, [v]
    while pila:
        for x in atras.get(pila.pop(), ()):
            if x not in llega:
                llega.add(x)
                pila.append(x)
    if orden == "meta":
        Z = mem.M[:mem.n].astype(np.int16)
        B, dist = Z[sorted(llega)], np.full(mem.n, 32000)
        for z in B:
            np.minimum(dist, np.abs(Z - z).sum(1), out=dist)
    alcanza, cola, turno, nuevas = set(), [], 0, {}

    def abrir(x):
        nonlocal turno
        capa = [x]
        alcanza.add(x)
        while capa:
            sig = []
            for w in capa:
                for a in range(nA):
                    y = flecha.get((w, a))
                    if y is None:
                        turno += 1
                        heapq.heappush(cola, (int(dist[w]) if orden == "meta" else 0, turno, w, a))
                    elif y not in alcanza:
                        alcanza.add(y)
                        sig.append(y)
            capa = sig

    abrir(u)
    usadas = 0
    while cola and usadas < cupo:
        _, _, w, a = heapq.heappop(cola)
        usadas += 1
        y = D[w, a]
        if y < 0:
            continue
        nuevas[w, a] = y
        if y not in alcanza:
            abrir(y)
        if v in alcanza:
            return camino({**flecha, **nuevas}, nA, u, v), usadas
    return None, usadas


def cupo_igualado(k, P, M):
    """Tope por meta con el que M metas gastan de verdad P predicciones. k: lo que cada meta gastaría sin tope (`pensar` con cupo=P).

    Repartir P // M por meta no basta: las metas fáciles no gastan su parte y el despierto termina trabajando menos que el sueño.
    """
    k, c = np.asarray(k), 0
    while c < P and np.minimum(k, c + 1).mean() * M <= P:
        c += 1
    return c


# ---------- libreta ----------

@nb.njit(cache=True)
def repasar(I, A, R, J, orden, Q, N, solo=False):
    """Una corrección por cada recuerdo real de `orden`: fila I[t], acción A[t], premio R[t], fila siguiente J[t]. Igual fórmula que `sonar`.

    solo: el futuro se estima solo con acciones ya probadas; si no, una acción sin probar vale 0, como en `sonar`."""
    for t in orden:
        i, a, j, v = I[t], A[t], J[t], -np.inf
        for b in range(Q.shape[1]):
            if N[j, b] > 0 or not solo:
                v = max(v, Q[j, b])
        N[i, a] += 1
        paso = max(1.0 / N[i, a], 0.05)
        Q[i, a] += paso * (R[t] + GAMMA * (v if v > -np.inf else 0.0) - Q[i, a])


@nb.njit(cache=True)
def sonar_anclado(P, M, Q, N, n, r, cuantos):
    """`cuantos` sueños de un paso que siempre parten de una fila vivida (las n primeras). Si caen en algo desconocido, ese futuro vale 0."""
    nA = Q.shape[1]
    y, q = np.empty(M.shape[1], np.uint8), np.empty(nA)
    for _ in range(cuantos):
        i, a = np.random.randint(n), np.random.randint(nA)
        prem = muestrear(P, M[i], a, y)
        v = q.max() if leer(M, Q, N, n, y, r, q) >= 0 else 0.0
        N[i, a] += 1
        Q[i, a] += max(1.0 / N[i, a], 0.05) * (prem + GAMMA * v - Q[i, a])


@nb.njit(cache=True)
def acciones(P, Z, M, Q, N, n, r, k, modo):
    """Acción para cada código de Z, cuántos no tenían fila y cuántas predicciones se gastaron.

    modo 0  lee la libreta; una acción sin probar vale 0
         1  lee la libreta y elige solo entre las acciones ya probadas
         2  mira un paso adelante con el modelo, k predicciones por acción, y lee la libreta donde cae
         3  lee la libreta y mira adelante solo para las acciones sin probar; reparte entre ellas las mismas k por acción
    """
    nA = Q.shape[1]
    A, x, y, v, sin, usadas = np.empty(len(Z), np.int64), np.empty(nA), np.empty(Z.shape[1], np.uint8), np.empty(nA), 0, 0
    falta = np.ones(nA, np.bool_)
    for i in range(len(Z)):
        f = leer(M, Q, N, n, Z[i], r, x)
        sin += f < 0
        v[:] = x if f >= 0 else 0 * x
        for a in range(nA):
            falta[a] = f < 0 or N[f, a] == 0
        if modo == 1 and not falta.all():
            v[falta] = -np.inf
        if modo >= 2:
            if modo == 2:
                falta[:] = True
            m = k * nA // max(falta.sum(), 1)
            for a in range(nA):
                if falta[a]:
                    v[a] = 0
                    for _ in range(m):
                        p = muestrear(P, Z[i], a, y)
                        v[a] += (p + (GAMMA * x.max() if leer(M, Q, N, n, y, r, x) >= 0 else 0.0)) / m
                    usadas += m
        A[i] = (v + 1e-9 * np.random.random(nA)).argmax()
    return A, sin, usadas


def jugar(m, c, M, Q, N, n, r, episodios, rng, k=0, modo=0):
    """Recompensa real de cada episodio, fracción de pasos sin fila que leer y predicciones por decisión."""
    s, R, ciegos, pred = np.resize(m.partidas, episodios), np.zeros(episodios), 0, 0
    for _ in range(m.T):
        a, sin, u = acciones(c.P, c.mirar(s, rng), M, Q, N, n, r, k, modo)
        s, p = m.paso_r(s, a, rng)
        R, ciegos, pred = R + p, ciegos + sin, pred + u
    return R, ciegos / m.T / episodios, pred / m.T / episodios


# ---------- correr y comparar ----------

def por_partes(correr, trabajos, salida):
    """Corre los trabajos en paralelo y guarda cada uno al terminar: si se corta, al repetir el comando sigue donde iba."""
    import csv
    import hashlib
    import json

    from comun import paralelo
    partes = AQUI / "partes" / salida
    partes.mkdir(parents=True, exist_ok=True)
    archivo = lambda t: partes / (hashlib.md5(json.dumps(t, sort_keys=True).encode()).hexdigest()[:12] + ".json")
    for t in trabajos:
        t["archivo"] = str(archivo(t))
    list(paralelo(correr, [t for t in trabajos if not Path(t["archivo"]).exists()]))
    F = [f for t in trabajos for f in json.loads(Path(t["archivo"]).read_text())]
    with open(AQUI / "resultados" / f"{salida}.csv", "w", newline="") as g:
        w = csv.DictWriter(g, F[0].keys())
        w.writeheader()
        w.writerows(F)


def guardar_parte(t, filas):
    import json
    f = Path(t["archivo"])
    f.with_suffix(".tmp").write_text(json.dumps(filas, default=lambda x: x.item()))
    f.with_suffix(".tmp").replace(f)


def intervalo(x):
    """Media y mitad del intervalo t del 95 % de las diferencias por semilla."""
    from scipy.stats import t
    x = np.asarray(x, float)
    return x.mean(), t.ppf(.975, len(x) - 1) * x.std(ddof=1) / len(x) ** .5
