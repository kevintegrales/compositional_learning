"""Planificador por capas (el de la idea 4), para cualquier modelo con `codigo` y `siguiente`. Aquí vive la pieza 6.

De cada nodo salen B sorteos por acción, en orden de llegada, hasta gastar el presupuesto. Con identidad, un código exactamente igual a otro
ya anotado apunta a ese nodo; sin ella, abre uno nuevo. Un modelo sin modos da una sola alternativa, así que se le pide una (B = 1) y con el
mismo presupuesto llega más lejos. `tolerancia` (en niveles sumados) es la otra forma de tener la pieza 6 apagada: juntar los parecidos.
"""
import numba as nb
import numpy as np


@nb.njit(cache=True)
def _clave(c):
    h = np.uint64(1469598103934665603)
    for x in c:
        h = (h ^ np.uint64(np.int64(np.round(x * 1e6)) + 5_000_000)) * np.uint64(1099511628211)
        h ^= h >> np.uint64(29)
    return np.int64(h >> np.uint64(1))


@nb.njit(cache=True)
def anotar(Z, n, idx, Y, hijo, modo, tol):
    """Agrega los códigos de Y al mapa. modo: 0 nunca junta, 1 junta los iguales, 2 junta los que están a `tol` o menos. Devuelve (n, juntados)."""
    juntos = 0
    for i in range(len(Y)):
        k = -1
        if modo == 1:
            q = _clave(Y[i])
            k = idx[q] if q in idx else -1
            if k >= 0 and not (Z[k] == Y[i]).all():
                k = -1
        elif modo == 2:
            mejor = tol + 1e-6
            for j in range(n):
                s = 0.0
                for g in range(Z.shape[1]):
                    s += abs(Z[j, g] - Y[i, g])
                    if s > mejor:
                        break
                if s <= mejor:
                    mejor, k = s, j
        if k >= 0:
            juntos += 1
        else:
            k, Z[n], n = n, Y[i], n + 1
            if modo == 1:
                idx[_clave(Y[i])] = k
        hijo[i] = k
    return n, juntos


@nb.njit(cache=True)
def _valor(hijo, rew, i, n, horiz):
    nA, B = rew.shape[1], rew.shape[2]
    V, Q = np.zeros(n), np.zeros((i, nA))
    for _ in range(horiz):
        for s in range(i):
            for a in range(nA):
                x = 0.0
                for j in range(B):
                    x += rew[s, a, j] + V[hijo[s, a, j]]
                Q[s, a] = x / B
        for s in range(i):
            V[s] = Q[s].max()
    return Q[0]


def decidir(c, Z0, presup, horiz, rng, identidad, tolerancia=None, B=3):
    """Una acción por fila de Z0 (los episodios se planifican a la vez). Devuelve acciones y [nodos desarrollados, nodos, juntados, predicciones]."""
    E, nA, B = len(Z0), c.n_acc, B if c.ramas else 1
    nd, por, modo = presup // (nA * B), nA * B, 1 if identidad else 0 if tolerancia is None else 2
    tol = 0.0 if tolerancia is None else tolerancia * 2 / (c.L - 1)
    Z = np.empty((E, nd * por + 1, c.d), np.float32)
    Z[:, 0] = Z0
    idx = [nb.typed.Dict.empty(nb.int64, nb.int64) for _ in range(E)] if modo == 1 else [nb.typed.Dict.empty(nb.int64, nb.int64)] * E
    if modo == 1:
        for e in range(E):
            idx[e][_clave(Z[e, 0])] = 0
    hijo, rew = np.empty((E, nd, nA, B), np.int64), np.empty((E, nd, nA, B))
    ini, n, junt = np.zeros(E, int), np.ones(E, int), np.zeros(E, int)
    ab = np.repeat(np.arange(nA), B)
    while True:
        fin = np.minimum(n, nd)
        vivos = [(e, ini[e], fin[e]) for e in range(E) if ini[e] < fin[e]]
        if not vivos:
            break
        X = np.concatenate([Z[e, i:f] for e, i, f in vivos])
        Y, R = c.siguiente(np.repeat(X, por, 0), np.tile(ab, len(X)), rng)
        u = 0
        for e, i, f in vivos:
            v = u + (f - i) * por
            h = np.empty(v - u, np.int64)
            n[e], j = anotar(Z[e], n[e], idx[e], Y[u:v], h, modo, tol)
            hijo[e, i:f], rew[e, i:f] = h.reshape(-1, nA, B), R[u:v].reshape(-1, nA, B)
            junt[e], ini[e], u = junt[e] + j, f, v
    A = np.empty(E, np.int64)
    for e in range(E):
        q = _valor(hijo[e], rew[e], ini[e], n[e], horiz)
        A[e] = rng.choice(np.flatnonzero(q >= q.max() - 1e-6))
    return A, np.array([ini.mean(), n.mean(), junt.sum() / (ini.sum() * por), ini.mean() * por])


def jugar(c, m, presup=800, episodios=120, T=10, semilla=0, identidad=None, tolerancia=None, ruido=0.2, B=3):
    """Juega con el planificador. `costo` es la recompensa que se pierde por episodio frente a decidir perfecto (0 = perfecto)."""
    rng = np.random.default_rng(100 + semilla)
    V, Q = m.optimo(T)
    s = np.resize(m.partidas, episodios)
    ident = c.identidad if identidad is None else identidad
    R, C, info = np.zeros(episodios), np.zeros(episodios), []
    for k in range(T, 0, -1):
        A, x = decidir(c, c.codigo(m.ver(s, rng, ruido), rng), presup, k, rng, ident, tolerancia, B)
        C += V[k][s] - Q[k][s, A]
        s, r = m.paso_r(s, A, rng)
        R += r
        if k > 1:
            info.append(x)
    x = np.mean(info, 0)
    return {"costo": C.mean(), "recompensa": R.mean(), "optimo": V[T][np.resize(m.partidas, episodios)].mean(), "desarrollados": x[0], "nodos": x[1],
            "juntados": x[2], "predicciones": x[3]}
