"""Idea 4 · Un árbol que reconoce resultados.

El modelo sortea futuros. Si dos sorteos de la misma acción dan el mismo estado, ¿son una rama o dos? Se planifica con MCTS y
ensanchamiento progresivo (una acción probada n veces puede tener a lo sumo n^0,5 resultados distintos). Las tres reglas comparten
modelo, tope de ramas y presupuesto, que se mide en predicciones del modelo (incluidas las de las jugadas al azar en las hojas).
    alcance «hijos»: solo se compara con los otros resultados de esa misma acción
    alcance «nivel»: se compara con todos los nodos de la misma profundidad (el árbol pasa a ser un grafo, como MCGS)
"""
import sys

import numba as nb
import numpy as np

from comun import guardar, modelo, paralelo
from modelo_complejo import Congelado, calidad, entrenar, muestrear, real_de, sembrar
from reglas import _dif, nombre

GAMMA, C_UCB, HOJA, H = 0.97, 2.0, 4, 12


@nb.njit(cache=True)
def decidir(P, canon, z0, nA, presup, r, nivel, horiz):
    """Devuelve (acción, simulaciones, profundidad media, nodos, reconocidas, falsas, perdidas, sorteos)."""
    G, nmax = len(z0), presup + 2
    Z, prof, real = np.empty((nmax, G), np.uint8), np.zeros(nmax, np.int64), np.empty(nmax, np.int64)
    N, Q = np.zeros((nmax, nA), np.int64), np.zeros((nmax, nA))
    cab, nh = np.full((nmax, nA), -1), np.zeros((nmax, nA), np.int64)       # aristas (acción -> resultado) en listas enlazadas
    sig, hijo, cta, rew = np.full(nmax, -1), np.empty(nmax, np.int64), np.zeros(nmax, np.int64), np.zeros(nmax)
    cap_cab, cap_sig = np.full(H + 2, -1), np.full(nmax, -1)                # nodos de cada profundidad
    Z[0], real[0], n, m = z0, real_de(canon, z0), 1, 0
    usadas = sims = suma_prof = reco = falsas = perdidas = sorteos = 0
    y, y2, w = np.empty(G, np.uint8), np.empty(G, np.uint8), np.empty(G, np.uint8)
    cam_s, cam_a, cam_r = np.empty(H + 1, np.int64), np.empty(H + 1, np.int64), np.empty(H + 1)
    while usadas < presup:
        s, t, nuevo = 0, 0, False
        while t < horiz and usadas < presup and not nuevo:
            # acción: primero las no probadas; después, valor más curiosidad (UCB)
            a, mejor, tot = 0, -1e18, N[s].sum()
            for b in range(nA):
                v = 1e9 + np.random.random() if N[s, b] == 0 else Q[s, b] + C_UCB * np.sqrt(np.log(tot) / N[s, b])
                if v > mejor:
                    a, mejor = b, v
            e = -1
            if nh[s, a] < np.ceil(np.sqrt(N[s, a] + 1)):
                prem = muestrear(P, Z[s], a, y)
                usadas, sorteos = usadas + 1, sorteos + 1
                rl, dm, repetido = real_de(canon, y), r + 1, False
                f = cab[s, a]
                while f >= 0:                                              # ¿ya salió este resultado con esta acción?
                    repetido |= real[hijo[f]] == rl
                    x = _dif(Z[hijo[f]], y, dm - 1) if dm > 0 else 1
                    if x < dm:
                        dm, e = x, f
                    f = sig[f]
                k = hijo[e] if e >= 0 else -1
                if nivel and dm > 0:                                       # ¿o en otra rama de la misma profundidad?
                    f = cap_cab[t + 1]
                    while f >= 0:
                        repetido |= real[f] == rl
                        x = _dif(Z[f], y, dm - 1)
                        if x < dm:
                            dm, k, e = x, f, -1
                        f = cap_sig[f]
                if k >= 0:
                    reco += 1
                    falsas += real[k] != rl
                else:
                    perdidas += repetido
                    k, nuevo = n, True
                    Z[n], prof[n], real[n] = y, t + 1, rl
                    cap_sig[n], cap_cab[t + 1] = cap_cab[t + 1], n
                    n += 1
                if e < 0:
                    e, m = m, m + 1
                    hijo[e], sig[e], cab[s, a] = k, cab[s, a], e
                    nh[s, a] += 1
                rew[e] += (prem - rew[e]) / (cta[e] + 1)
                cta[e] += 1
            else:                                                          # tope de ramas: repetir una ya sorteada, según su frecuencia
                x, tc = 0.0, 0
                f = cab[s, a]
                while f >= 0:
                    tc += cta[f]
                    f = sig[f]
                x, f = np.random.random() * tc, cab[s, a]
                while sig[f] >= 0 and x >= cta[f]:
                    x -= cta[f]
                    f = sig[f]
                e = f
            cam_s[t], cam_a[t], cam_r[t] = s, a, rew[e]
            s, t = hijo[e], t + 1
        # hoja: unos pasos al azar dentro del modelo
        R, g, tt = 0.0, 1.0, t
        w[:] = Z[s]
        for _ in range(HOJA):
            if tt >= horiz or usadas >= presup:
                break
            R += g * muestrear(P, w, np.random.randint(nA), y2)
            w[:] = y2
            g, tt, usadas = g * GAMMA, tt + 1, usadas + 1
        for i in range(t - 1, -1, -1):
            R = cam_r[i] + GAMMA * R
            N[cam_s[i], cam_a[i]] += 1
            Q[cam_s[i], cam_a[i]] += (R - Q[cam_s[i], cam_a[i]]) / N[cam_s[i], cam_a[i]]
        sims += 1
        suma_prof += t
    v = np.where(N[0] > 0, Q[0], -1e18)
    return np.argmax(v), sims, suma_prof / sims, n, reco, falsas, perdidas, sorteos


def correr(t):
    from mundos import MUNDOS
    m = MUNDOS["resbalon"]()
    c = Congelado(modelo(entrenar, m, G=t["G"], K=t["K"], ruido=t["ruido"], semilla=t["semilla"]), m)
    q = calidad(c, np.random.default_rng(5))
    filas = []
    for presup in t["presupuestos"]:
        for r, nivel in t["reglas"]:
            rng = np.random.default_rng(100 + t["semilla"])
            sembrar(t["semilla"])
            R, est = [], np.zeros(7)
            for _ in range(t["episodios"]):
                s, tot = m.inicio, 0.0
                for i in range(m.T):
                    x = decidir(c.P, c.canon, c.mirar(s, rng)[0], m.n_acc, presup, -1 if r is None else r, nivel, min(H, m.T - i))
                    s, prem = m.paso_r(np.array([s]), np.array([x[0]]), rng)
                    s, tot, est = int(s[0]), tot + float(prem[0]), est + np.array(x[1:])
                R.append(tot)
            n = t["episodios"] * m.T
            filas.append({**{k: t[k] for k in ("G", "K", "ruido", "semilla")}, "presupuesto": presup, "regla": nombre(r), "alcance": "nivel" if nivel else "hijos",
                          "recompensa": round(np.mean(R), 4), "error": round(np.std(R) / np.sqrt(len(R)), 4), "simulaciones": round(est[0] / n, 1),
                          "profundidad": round(est[1] / n, 3), "nodos": round(est[2] / n, 1), "reconocidas": round(est[3] / est[6], 4),
                          "falsas": round(est[4] / max(est[3], 1), 4), "perdidas": round(est[5] / est[6], 4), **{k: round(v, 4) for k, v in q.items()}})
    return filas


REGLAS = [(None, False), (0, False), (1, False), (2, False), (4, False), (0, True), (1, True), (2, True), (4, True)]

if __name__ == "__main__":
    pr = "prueba" in sys.argv
    T = [dict(G=16, K=8, ruido=u, semilla=s, reglas=REGLAS, episodios=8 if pr else 40, presupuestos=[100, 400] if pr else [50, 150, 500, 1500])
         for s in range(1 if pr else 5) for u in ((0.3, 0.4) if pr else (0.2, 0.3, 0.35, 0.4))]
    guardar("idea4_prueba.csv" if pr else "idea4_arbol.csv", [f for r in paralelo(correr, T, n=2) for f in r])
