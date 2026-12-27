"""Idea 9 · Maneras nuevas de reconocer un futuro repetido cuando hay azar (A complejo).

Mismo mapa de futuros por capas que la idea 4, mismos sorteos y mismo tope. Solo cambia cómo se decide «es el mismo»:
    nada, igual, parecido 2, parecido 4      las reglas de siempre
    automatica     elige sola la tolerancia con la experiencia de entrenamiento
    casillas       cada casilla pesa según cuánto delata un cambio verdadero
    iman 2, 4      lleva cada código al recuerdo más frecuente que tenga a esa distancia o menos; después exige igualdad
    familias       de noche agrupa los recuerdos cercanos cuyos futuros imaginados se parecen; dos códigos son el mismo si son de la misma familia
Ninguna mira el estado verdadero: solo usan la experiencia con que se entrenó el modelo.
"""
import sys

import numba as nb
import numpy as np

from comun import guardar, modelo, paralelo
from idea4_arbol import B, T_EP
from idea8_reconocer import pares, pesos, tolerancia
from modelo_complejo import Congelado, entrenar, muestrear, real_de, sembrar
from reglas import _cerca_dif, _dif


@nb.njit(cache=True)
def _parecido(Z, n, y, w, tau):
    mejor, donde = tau + 1e-9, -1
    for i in range(n):
        x = 0.0
        for j in range(len(y)):
            if Z[i, j] != y[j]:
                x += w[j]
                if x >= mejor:
                    break
        if x < mejor:
            mejor, donde = x, i
            if x == 0:
                break
    return donde


@nb.njit(cache=True)
def _llevar(M, rep, y, R):
    """Cambia `y` por el representante del recuerdo más cercano, si está a R casillas o menos. M va del más al menos frecuente."""
    k = _cerca_dif(M, len(M), y, R)
    if k >= 0:
        y[:] = M[rep[k]]


@nb.njit(cache=True)
def desplegar(P, canon, z0, nA, presup, w, tau, M, rep, R, horiz):
    """Como `desplegar` de la idea 4, con pesos por casilla (w, tau) y corrección hacia un recuerdo (M, rep, R). tau < 0: nunca reconoce."""
    G, nmax = len(z0), presup + 1
    Z, real = np.empty((nmax, G), np.uint8), np.empty(nmax, np.int64)
    nd = presup // (nA * B)
    hijo, rew = np.empty((nd, nA, B), np.int64), np.empty((nd, nA, B))
    visto = np.zeros(len(canon), np.bool_)
    Z[0] = z0
    if R >= 0:
        _llevar(M, rep, Z[0], R)
    real[0], n, i = real_de(canon, z0), 1, 0
    visto[real[0]] = True
    y, reco, falsas, perdidas = np.empty(G, np.uint8), 0, 0, 0
    while i < n and i < nd:
        for a in range(nA):
            for j in range(B):
                rew[i, a, j] = muestrear(P, Z[i], a, y)
                rl = real_de(canon, y)
                if R >= 0:
                    _llevar(M, rep, y, R)
                k = _parecido(Z, n, y, w, tau) if tau >= 0 else -1
                if k >= 0:
                    reco += 1
                    falsas += real[k] != rl
                else:
                    perdidas += visto[rl]
                    k, visto[rl] = n, True
                    Z[n], real[n] = y, rl
                    n += 1
                hijo[i, a, j] = k
        i += 1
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
    m = np.flatnonzero(Q[0] >= Q[0].max() - 1e-9)
    return m[np.random.randint(len(m))], n, reco, falsas, perdidas, i * nA * B


@nb.njit(cache=True)
def huella(P, M, nA, K, n):
    """Para cada recuerdo y acción: con qué frecuencia sale cada respuesta en n sueños de un paso, y el premio esperado."""
    G = M.shape[1]
    F, r = np.zeros((len(M), nA, G, K), np.float32), np.zeros((len(M), nA), np.float32)
    y = np.empty(G, np.uint8)
    for i in range(len(M)):
        for a in range(nA):
            for _ in range(n):
                r[i, a] += muestrear(P, M[i], a, y) / n
                for g in range(G):
                    F[i, a, g, y[g]] += 1 / n
    return F, r


@nb.njit(cache=True)
def _lejos(F, r, i, j):
    """Diferencia entre dos huellas: respuestas que cambian (en casillas, promedio por acción) más diferencia de premio."""
    x = 0.0
    for a in range(F.shape[1]):
        for g in range(F.shape[2]):
            for k in range(F.shape[3]):
                x += abs(F[i, a, g, k] - F[j, a, g, k]) / 2
        x += abs(r[i, a] - r[j, a])
    return x / F.shape[1]


@nb.njit(cache=True)
def _agrupar(M, F, r, R, tope):
    """El recuerdo más frecuente funda una familia; los demás entran a la familia más parecida o fundan otra."""
    rep = np.arange(len(M))
    for i in range(1, len(M)):
        mejor = tope
        for j in range(i):
            if rep[j] == j and _dif(M[i], M[j], R) <= R:
                x = _lejos(F, r, i, j)
                if x < mejor:
                    mejor, rep[i] = x, j
    return rep


def preparar(c, m, t, rng):
    """Todo lo que las reglas nuevas aprenden, a partir de 20.000 transiciones observadas."""
    s, a = rng.choice(m.inicios, 20_000), rng.integers(0, m.n_acc, 20_000)
    u, _ = m.paso_r(s, a, rng)
    zs, zu, zu2 = c.mirar(s, rng), c.mirar(u, rng), c.mirar(u, rng)      # dos fotos seguidas del mismo momento
    e = pares(zu != zu2, zu != zu2, zs != zu, zu != zu[rng.permutation(len(zu))])
    M, q = np.unique(np.concatenate([zs, zu]), axis=0, return_counts=True)
    M = M[np.argsort(-q, kind="stable")][:3000]
    F, r = huella(c.P, M, m.n_acc, t["K"], 40)
    # tope de la familia: cuánto difieren las huellas de dos fotos del mismo momento (la mediana)
    pos = {x.tobytes(): i for i, x in enumerate(M)}
    par = [(pos[x.tobytes()], pos[y.tobytes()]) for x, y in zip(zu[:6000], zu2[:6000]) if x.tobytes() in pos and y.tobytes() in pos]
    par = [p for p in par if p[0] != p[1]]
    tope = float(np.quantile([_lejos(F, r, i, j) for i, j in par], 0.5)) if len(par) > 20 else 0.5
    if "ver" in t:
        print(t["ruido"], t["semilla"], len(M), len(par), np.round(np.quantile([_lejos(F, r, i, j) for i, j in par] or [0], [.1, .5, .9]), 2), tope, np.round(np.quantile([_lejos(F, r, i, j) for i in range(150) for j in range(i) if (M[i] != M[j]).sum() <= 4] or [0], [0, .02, .1, .5]), 2), flush=True)
    return tolerancia(*e), pesos(*e), M, _iman(M, 2), _iman(M, 4), _agrupar(M, F, r, 8, tope)


@nb.njit(cache=True)
def _iman(M, R):
    """Cada recuerdo apunta al más frecuente que tenga a R o menos (M viene ordenado por frecuencia)."""
    rep = np.arange(len(M))
    for i in range(len(M)):
        for j in range(i):
            if _dif(M[i], M[j], R) <= R:
                rep[i] = j
                break
    return rep


def correr(t):
    from mundos import MUNDOS
    m = MUNDOS["resbalon"]()
    c = Congelado(modelo(entrenar, m, G=t["G"], K=t["K"], ruido=t["ruido"], semilla=t["semilla"]), m)
    r, w, M, i2, i4, fam = preparar(c, m, t, np.random.default_rng(300 + t["semilla"]))
    zz = [c.mirar(m.inicios.repeat(8), np.random.default_rng(k)) for k in (1, 2)]
    estable = round(float((zz[0] == zz[1]).all(1).mean()), 4)
    uno, nada = np.ones(t["G"]), np.arange(len(M))
    # regla: (pesos, umbral, representante, radio de la corrección)
    REG = {"nada": (uno, -1, nada, -1), "igual": (uno, 0, nada, -1), "parecido 2": (uno, 2, nada, -1), "parecido 4": (uno, 4, nada, -1),
           "automatica": (uno, r, nada, -1), "casillas": (w, 1, nada, -1), "iman 2": (uno, 0, i2, 2), "iman 4": (uno, 0, i4, 4), "familias": (uno, 0, fam, 4)}
    V, Qo = m.optimo(T_EP)
    filas = []
    for q, (w_, tau, rep, R) in REG.items():
        rng = np.random.default_rng(100 + t["semilla"])
        sembrar(t["semilla"])
        C, est = [], []
        for ep in range(t["episodios"]):
            s, costo = int(m.partidas[ep % len(m.partidas)]), 0.0
            for k in range(T_EP, 0, -1):
                x = desplegar(c.P, c.canon, c.mirar(s, rng)[0], m.n_acc, t["presupuesto"], w_, tau, M, rep, R, k)
                costo += V[k][s] - Qo[k][s, x[0]]
                s = int(m.paso_r(np.array([s]), np.array([x[0]]), rng)[0][0])
                est.append(x[1:])
            C.append(costo)
        e = np.array(est, float).sum(0)
        filas.append({"G": t["G"], "ruido": t["ruido"], "semilla": t["semilla"], "presupuesto": t["presupuesto"], "estable": estable, "regla": q,
                      "costo": round(float(np.mean(C)), 4), "reconocidas": round(e[1] / e[4], 4), "falsas": round(e[2] / max(e[1], 1), 4),
                      "perdidas": round(e[3] / e[4], 4), "r_auto": r, "recuerdos": len(M), "familias": len(np.unique(fam))})
    return filas


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "final"
    sem, eps = (range(10, 18), 48) if modo == "final" else ((0, 1), 24)
    T = [dict(G=16, K=8, ruido=u, semilla=s, presupuesto=800, episodios=eps) for s in sem for u in (0.2, 0.3, 0.35, 0.4)]
    F = [f for r in paralelo(correr, T) for f in r]
    guardar(f"idea9_{modo}.csv", F)
    import pandas as pd
    d = pd.DataFrame(F)
    for x in ("costo", "falsas", "perdidas"):
        print(x, d.pivot_table(index="regla", columns="ruido", values=x, sort=False).round(3).to_string(), sep="\n")
    print(d.groupby("ruido")[["estable", "r_auto", "recuerdos", "familias"]].mean().to_string())
