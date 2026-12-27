"""Idea 4 · Un árbol que reconoce resultados.

El modelo sortea futuros. Si dos sorteos dan el mismo estado, ¿son una rama o dos? Se prueba en dos planificadores. En ambos las tres
reglas comparten modelo, presupuesto (en predicciones del modelo) y cantidad de sorteos por acción: solo cambia si dos sorteos se funden.
    capas  se dibuja el mapa de futuros capa por capa, con B sorteos por acción, y se calcula el valor hacia atrás (muestreo disperso).
           Un sorteo se compara con todos los nodos del mapa.
    mcts   MCTS con ensanchamiento progresivo: una acción probada n veces recibe unos n^0,5 sorteos y el resto repite uno ya hecho.
           Alcance «hijos»: se compara con los otros resultados de esa acción. «nivel»: con todos los nodos de esa profundidad (como MCGS).
Medida principal: `costo`, cuánta recompensa se pierde por episodio frente a la mejor decisión posible en cada paso (0 = perfecto).
"""
import sys

import numba as nb
import numpy as np

from comun import guardar, modelo, paralelo
from modelo_complejo import Congelado, calidad, entrenar, muestrear, real_de, sembrar
from reglas import _cerca_dif, _dif, nombre

GAMMA, C_UCB, HOJA, H, B, T_EP = 1.0, 1.0, 4, 20, 3, 10


@nb.njit(cache=True)
def decidir(P, canon, z0, nA, presup, r, nivel, horiz, C_UCB=C_UCB, maxi=True, HOJA=HOJA):
    """Devuelve (acción, simulaciones, profundidad media, nodos, reconocidas, falsas, perdidas, sorteos)."""
    G, nmax = len(z0), presup + 2
    Z, prof, real = np.empty((nmax, G), np.uint8), np.zeros(nmax, np.int64), np.empty(nmax, np.int64)
    N, Q = np.zeros((nmax, nA), np.int64), np.zeros((nmax, nA))
    cab, ns = np.full((nmax, nA), -1), np.zeros((nmax, nA), np.int64)       # aristas (acción -> resultado) en listas enlazadas
    sig, hijo, cta, rew = np.full(nmax, -1), np.empty(nmax, np.int64), np.zeros(nmax, np.int64), np.zeros(nmax)
    V, nV = np.zeros(nmax), np.zeros(nmax, np.int64)                        # valor de cada nodo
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
            if ns[s, a] < np.ceil(np.sqrt(N[s, a] + 1)):
                ns[s, a] += 1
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
                rew[e] += (prem - rew[e]) / (cta[e] + 1)
                cta[e] += 1
            else:                                                          # tope de sorteos: repetir uno ya hecho, según su frecuencia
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
        nV[s] += 1
        if N[s].sum() == 0:
            V[s] += (R - V[s]) / nV[s]                                     # nodo sin explorar: promedio de sus jugadas al azar
        for i in range(t - 1, -1, -1):
            s, a = cam_s[i], cam_a[i]
            N[s, a] += 1
            if not maxi:
                R = cam_r[i] + GAMMA * R
                Q[s, a] += (R - Q[s, a]) / N[s, a]
                continue
            x, tc, f = 0.0, 0, cab[s, a]                                   # valor de la acción: promedio de sus ramas según frecuencia
            while f >= 0:
                x += cta[f] * (rew[f] + GAMMA * V[hijo[f]])
                tc += cta[f]
                f = sig[f]
            Q[s, a] = x / tc
            V[s] = -1e18
            for b in range(nA):
                if N[s, b] > 0 and Q[s, b] > V[s]:
                    V[s] = Q[s, b]                                         # valor del estado: el de su mejor acción
        sims += 1
        suma_prof += t
    v = np.where(N[0] > 0, Q[0], -1e18)
    return np.argmax(v), sims, suma_prof / sims, n, reco, falsas, perdidas, sorteos


@nb.njit(cache=True)
def desplegar(P, canon, z0, nA, presup, r, B, horiz):
    """Mapa de futuros por capas: de cada nodo salen B sorteos por acción, en orden de llegada, hasta gastar el presupuesto.
    Con r >= 0 un sorteo reconocido apunta al nodo que ya existía; si no, abre uno nuevo. Después se calcula el valor hacia atrás.
    Devuelve lo mismo que `decidir` (la profundidad es la del último nodo desarrollado; «simulaciones» son nodos desarrollados)."""
    G, nmax = len(z0), presup + 1
    Z, real, prof = np.empty((nmax, G), np.uint8), np.empty(nmax, np.int64), np.zeros(nmax, np.int64)
    nd = presup // (nA * B)
    hijo, rew = np.empty((nd, nA, B), np.int64), np.empty((nd, nA, B))
    visto = np.zeros(len(canon), np.bool_)
    Z[0], real[0], n, i = z0, real_de(canon, z0), 1, 0
    visto[real[0]] = True
    y, reco, falsas, perdidas = np.empty(G, np.uint8), 0, 0, 0
    while i < n and i < nd:
        for a in range(nA):
            for j in range(B):
                rew[i, a, j] = muestrear(P, Z[i], a, y)
                rl = real_de(canon, y)
                k = _cerca_dif(Z, n, y, r) if r >= 0 else -1
                if k >= 0:
                    reco += 1
                    falsas += real[k] != rl
                else:
                    perdidas += visto[rl]
                    k, visto[rl] = n, True
                    Z[n], real[n], prof[n] = y, rl, prof[i] + 1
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
    return m[np.random.randint(len(m))], i, prof[i - 1], n, reco, falsas, perdidas, i * nA * B


def correr(t):
    from mundos import MUNDOS
    m = MUNDOS["resbalon"]()
    c = Congelado(modelo(entrenar, m, G=t["G"], K=t["K"], ruido=t["ruido"], semilla=t["semilla"]), m)
    q = calidad(c, np.random.default_rng(5))
    filas, (V, Qo) = [], m.optimo(T_EP)
    va = np.zeros(len(m.sig))
    for _ in range(T_EP):                                # referencia: valor de jugar al azar
        va = ((m.rec + va[m.tri]) * m.P_RES).sum(-1).mean(1)
    azar = round(float((V[T_EP] - va)[m.partidas].mean()), 4)
    for plan, alcance, r, presup in t["reglas"]:
        rng = np.random.default_rng(100 + t["semilla"])
        sembrar(t["semilla"])
        R, C, est, rr = [], [], [], -1 if r is None else r
        for ep in range(t["episodios"]):
            s, tot, costo = int(m.partidas[ep % len(m.partidas)]), 0.0, 0.0
            for k in range(T_EP, 0, -1):
                z = c.mirar(s, rng)[0]
                if plan == "capas":
                    x = desplegar(c.P, c.canon, z, m.n_acc, presup, rr, B, k)
                else:
                    x = decidir(c.P, c.canon, z, m.n_acc, presup, rr, alcance == "nivel", k)
                costo += V[k][s] - Qo[k][s, x[0]]
                s, prem = m.paso_r(np.array([s]), np.array([x[0]]), rng)
                s, tot = int(s[0]), tot + float(prem[0])
                if k > 1:                               # con un solo paso por delante no hay nada que fundir
                    est.append(x[1:])
            R.append(tot), C.append(costo)
        e = np.array(est, float)
        filas.append({**{k: t[k] for k in ("G", "K", "ruido", "semilla")}, "planificador": plan, "alcance": alcance, "regla": nombre(r), "presupuesto": presup,
                      "costo": round(np.mean(C), 4), "costo_error": round(np.std(C) / np.sqrt(len(C)), 4), "recompensa": round(np.mean(R), 4),
                      "optimo": round(float(np.mean(V[T_EP][m.partidas])), 4),
                      "azar": azar,
                      "simulaciones": round(e[:, 0].mean(), 1), "profundidad": round(e[:, 1].mean(), 3), "nodos": round(e[:, 2].mean(), 1),
                      "reconocidas": round(e[:, 3].sum() / e[:, 6].sum(), 4), "falsas": round(e[:, 4].sum() / max(e[:, 3].sum(), 1), 4),
                      "perdidas": round(e[:, 5].sum() / e[:, 6].sum(), 4), **{k: round(v, 4) for k, v in q.items()}})
    return filas


if __name__ == "__main__":
    from idea4_arbol import correr      # así numba guarda sus compilados con el nombre del módulo y no con «__main__»
    modo = sys.argv[1] if len(sys.argv) > 1 else "arbol"
    pr = modo == "prueba"
    REGLAS = [("capas", "todos", r, p) for p in ((200,) if pr else (200, 800, 2400)) for r in (None, 0, 1, 2, 4)]
    if modo == "tamano":       # mismo ruido, código con más o menos casillas
        T = [dict(G=g, K=8, ruido=0.3, semilla=s, reglas=REGLAS, episodios=24) for g in (8, 32, 64) for s in range(5)]
    else:
        REGLAS += [("mcts", a, r, 200 if pr else 800) for a, r in (("hijos", None), ("hijos", 0), ("hijos", 2), ("nivel", 0), ("nivel", 2))]
        T = [dict(G=16, K=8, ruido=u, semilla=s, reglas=REGLAS, episodios=24)
             for s in range(1 if pr else 5) for u in ((0.3, 0.4) if pr else (0.2, 0.3, 0.35, 0.4))]
    guardar(f"idea4_{modo}.csv", [f for r in paralelo(correr, T, n=2) for f in r])
