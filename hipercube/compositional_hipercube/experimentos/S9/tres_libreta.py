"""S9, mitad 2: tres perillas en la libreta (día, noche, decidir).   python tres_libreta.py control | piloto | decidir

r = -1 nada, 0 igual, 1, 2 y 4 tolerar esas casillas. La automática se lee con la columna `r_auto` (puede ser 0 a 4).
Todas hacen una pasada por lo vivido y después N correcciones: soñadas desde lo vivido, o con recuerdos reales.
"""
import sys
import time

import numba as nb
import numpy as np

from base import e, tanda
from comun import modelo
from idea6_libreta import GAMMA, Red, lote_sonado
from idea8_reconocer import pares, tolerancia
from modelo_complejo import Congelado, calidad, entrenar, sembrar
from reglas import _cerca_dif

N, DECISIONES = 10_000, 100 * 20
RS = (-1, 0, 1, 2, 3, 4)
# (día, noche, decidir): el cruce día × noche con «igual» al decidir, la perilla de decidir sola, la misma regla en las tres, y la noche con otra forma de decidir
CASOS = sorted({(d, n, 0) for d in RS for n in RS if (3 not in (d, n) or 0 in (d, n))} | {(0, 0, x) for x in RS} | {(x, x, x) for x in (1, 2, 3, 4)} | {(0, n, x) for n in RS for x in (2, 4)})


@nb.njit(cache=True)
def anotar(Z, r, M):
    """Fila de cada código: la más cercana a r casillas o menos, o una nueva. Devuelve las filas y cuántas hay."""
    F, n = np.empty(len(Z), np.int64), 0
    for i in range(len(Z)):
        k = _cerca_dif(M, n, Z[i], r) if r >= 0 else -1
        if k < 0:
            M[n], k, n = Z[i], n, n + 1
        F[i] = k
    return F, n


def automatica(c, m, x, Zs, Zx, rng):
    """La tolerancia de A9, solo con las transiciones de este agente y una segunda foto de cada llegada."""
    Z2 = c.mirar(x, rng)
    return tolerancia(*pares(Zx != Z2, Zx != Z2, Zs != Zx, Zx != Zx[rng.permutation(len(Zx))]))


def red_sonada(c, m, I, A, R, J, M, n0, semilla, orden):
    """Referencia: la red de A6 con una pasada por lo vivido y N sueños desde lo vivido."""
    red, L = Red(c, semilla), 32
    paso = lambda *x: red.paso(red.p, red.obj, red.est, *x)
    for k in range(0, len(orden) - L + 1, L):
        o = orden[k:k + L]
        red.p, red.obj, red.est = paso(M[I[o]], A[o], M[J[o]], R[o].astype(np.float32))
    for _ in range(-(-N // L)):
        i, a, y, r = lote_sonado(c.P, M, n0, L)
        red.p, red.obj, red.est = paso(M[i], a, y, r)
    return red


def correr(t):
    from mundos import MUNDOS
    m, s0, n = MUNDOS["resbalon"](), t["semilla"], t["datos"]
    t0 = time.perf_counter()
    c = Congelado(modelo(entrenar, m, G=16, K=8, ruido=t["ruido"], semilla=s0, n_trans=n), m)
    seg_modelo, q, nA = time.perf_counter() - t0, calidad(c, np.random.default_rng(5)), m.n_acc
    g = np.random.default_rng(1000 + s0)                                 # las mismas transiciones con que se entrenó el modelo (como S1)
    s, A = g.choice(m.inicios, n), g.integers(0, nA, n)
    x, R = m.paso_r(s, A, g)
    rng = np.random.default_rng(300 + s0)
    Zs, Zx = c.mirar(s, rng), c.mirar(x, rng)
    r_auto = automatica(c, m, x, Zs, Zx, np.random.default_rng(9000 + s0))
    fijo = {"datos": n, "ruido": t["ruido"], "semilla": s0, "r_auto": r_auto, "optimo": round(float(m.optimo(m.T)[0][m.T][m.partidas].mean()), 4),
            **{a: round(b, 4) for a, b in q.items()}, "seg_modelo": round(seg_modelo, 1)}
    # de día: filas en el mismo orden que S1 (primero todas las salidas, después las llegadas)
    dias = {}
    for r in RS:
        M = np.zeros((2 * n, c.G), np.uint8)
        F, k = anotar(np.concatenate([Zs, Zx]), r, M)
        dias[r] = (M[:k].copy(), F[:n], F[n:])
    filas = []
    e.repasar(np.zeros(1, np.int64), A[:1], R[:1], np.zeros(1, np.int64), np.zeros(0, np.int64), np.zeros((1, nA)), np.zeros((1, nA), np.int64))

    def medir(version, caso, rep, M, Q, C, seg, k=0, modo=0, sonadas=0):
        assert C is None or C.sum() == n + (0 if version.startswith("nada") else N), "esta versión no hizo las correcciones que dice"
        pr, sin, gasto = e.jugar(m, c, M, Q, C, len(M), caso[2], t["episodios"], np.random.default_rng(900 + rep), k, modo)
        filas.append({**fijo, "version": version, "dia": caso[0], "noche": caso[1], "decidir": caso[2], "rep": rep, "recompensa": round(pr.mean(), 4), "error": round(pr.std() / len(pr) ** .5, 4),
                      "sin_fila": round(sin, 4), "filas": len(M), "predicciones": sonadas + round(gasto * DECISIONES), "segundos": round(seg, 4)})
        return gasto

    for rep in range(t["rep"]):
        base = {}
        for d in RS:      # la pasada de día es la misma para todas las noches
            M, I, J = dias[d]
            Q, C = np.zeros((len(M), nA)), np.zeros((len(M), nA), np.int64)
            orden = np.random.default_rng(700 + s0 + 1000 * rep).permutation(n)
            e.repasar(I, A, R, J, orden, Q, C)
            base[d] = Q, C
        previo = {}
        for caso in t.get("casos") or CASOS:
            d, noche, dec = caso
            M = dias[d][0]
            if (d, noche) not in previo:
                Q, C = (y.copy() for y in base[d])
                sembrar(s0 + 1000 * rep)
                t1 = time.perf_counter()
                e.sonar_anclado(c.P, M, Q, C, len(M), noche, N)
                previo[d, noche] = Q, C, time.perf_counter() - t1
            medir("sueño", caso, rep, M, *previo[d, noche], sonadas=N)
        M, I, J = dias[0]
        if "casos" in t:       # «decidir»: el que repasa y piensa, con otras formas de encontrar la fila al decidir
            Q, C = np.zeros((len(M), nA)), np.zeros((len(M), nA), np.int64)
            g = np.random.default_rng(700 + s0 + 1000 * rep)
            e.repasar(I, A, R, J, g.permutation(n), Q, C, True)
            e.repasar(I, A, R, J, g.integers(0, n, N), Q, C, True)
            for x in (0, 1, 2, 3, 4):
                gasto = medir("repaso y pensar, S1", (0, -1, x), rep, M, Q, C, 0, 1, 3)
                medir("repaso y pensar", (0, -1, x), rep, M, Q, C, 0, int(np.clip(np.ceil(N / max(gasto * DECISIONES, 1)), 1, 40)), 3)
            continue
        medir("nada extra", (0, -1, 0), rep, M, *base[0], 0)
        for solo in (False, True):
            Q, C = np.zeros((len(M), nA)), np.zeros((len(M), nA), np.int64)
            g = np.random.default_rng(700 + s0 + 1000 * rep)
            e.repasar(I, A, R, J, g.permutation(n), Q, C, solo)
            t1 = time.perf_counter()
            e.repasar(I, A, R, J, g.integers(0, n, N), Q, C, solo)
            seg = time.perf_counter() - t1
            if not solo:
                medir("repaso", (0, -1, 0), rep, M, Q, C, seg)
                continue
            gasto = medir("repaso y pensar, S1", (0, -1, 0), rep, M, Q, C, seg, 1, 3)
            k = int(np.clip(np.ceil(N / max(gasto * DECISIONES, 1)), 1, 40))       # para gastar de verdad N; hacia arriba, a favor del despierto
            medir("repaso y pensar", (0, -1, 0), rep, M, Q, C, seg, k, 3)
        if t["red"]:
            sembrar(s0 + 1000 * rep)
            t1 = time.perf_counter()
            red = red_sonada(c, m, I, A, R, J, M, len(M), s0 + 1000 * rep, np.random.default_rng(700 + s0 + 1000 * rep).permutation(n))
            seg, z, ganado = time.perf_counter() - t1, np.resize(m.partidas, t["episodios"]), 0.0
            gr = np.random.default_rng(900 + rep)
            for _ in range(m.T):
                z, p = m.paso_r(z, np.asarray(red.f(red.p, c.mirar(z, gr))).argmax(1), gr)
                ganado = ganado + p
            filas.append({**filas[-1], "version": "red", "noche": -9, "recompensa": round(float(ganado.mean()), 4), "error": round(float(ganado.std() / len(ganado) ** .5), 4),
                          "sin_fila": 0, "predicciones": -(-N // 32) * 32, "segundos": round(seg, 4)})
    e.guardar_parte(t, filas)


if __name__ == "__main__":
    from tres_libreta import correr
    if sys.argv[1] == "control":       # las condiciones del piloto de S1: una repetición y 1.000 episodios
        T = [dict(datos=n, ruido=0.2, semilla=s, episodios=1000, rep=1, red=False) for s in (0, 1) for n in (500, 2000)]
    elif sys.argv[1] == "decidir":     # después del piloto: lo que falta para leer la noche y al despierto con otra forma de decidir
        casos = [(0, n, x) for x in (1, 3) for n in RS] + [(d, d, x) for d in (0, 1, 2, 4) for x in (2, 4) if d != x] + [(d, 0, x) for d in (1, 2, 4) for x in (2, 4)]
        T = [dict(datos=n, ruido=u, semilla=s, episodios=1000, rep=5, red=False, casos=casos) for s in range(5) for u in (0.2, 0.4, 0.3, 0.35) for n in (500, 2000)]
    else:
        T = [dict(datos=n, ruido=u, semilla=s, episodios=1000, rep=5, red=True) for s in range(5) for u in (0.2, 0.4, 0.3, 0.35) for n in (500, 2000)]
    tanda(correr, T, f"libreta_{sys.argv[1]}")
