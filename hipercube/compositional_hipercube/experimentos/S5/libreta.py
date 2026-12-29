"""S5 · Botar los sueños malos, en la libreta (A complejo, mundo Resbalón, con azar).

Como la idea 6: de día, unos pocos episodios dejan una lista de códigos; de noche el modelo imagina un paso desde un código anotado y se
corrige cuánto vale esa acción. La libreta se lee y se escribe siempre con «igual». Solo cambia qué sueños se usan:
    ninguno     todos; si caen en un código nuevo, se abre una fila (y desde ahí también se sueña)
    igual       solo los que caen en una fila que ya existe
    cerca       los que caen a r casillas o menos de una fila (r automática)
    voto        los que las otras dos dinámicas también creen posibles (el umbral deja pasar el 95 % de los pasos reales vividos)
    confianza   como el voto, pero con la opinión del mismo modelo que sueña: no gasta ni entrena nada extra
    azar:<f>    control: la misma fracción que <f>, al azar
    oraculo     techo: solo los resultados que el mundo permite
    recuerdos   despierto: el mismo número de correcciones, repitiendo pasos reales del día
Con «pegar», si hay una fila a r casillas o menos se lee esa en vez de abrir otra. Un sueño botado gasta su predicción igual. `voto pagado` gasta tres por sueño.
"""
import os
import sys

import numba as nb
import numpy as np

from mapa import RES
from comun import modelo, paralelo
from idea6_libreta import CUPO, GAMMA
from idea8_reconocer import pares, tolerancia
from modelo_complejo import Congelado, entrenar, muestrear, real_de, sembrar
from reglas import _cerca_dif, _clave

MODO = {"ninguno": 0, "igual": 1, "cerca": 2, "voto": 3, "voto pagado": 3, "oraculo": 4, "azar": 5, "confianza": 6}


def dinamicas(mundo, G=16, K=8, ruido=0.3, n_trans=200_000, semilla=0, cuantas=2):
    """Dinámicas extra: mismo codificador y misma cantidad de datos y pasos, otra partida."""
    import jax
    import jax.numpy as jnp
    from modelo_complejo import ANCHO, CAB, perdida_din
    from modelo_simple import _ajustar
    m = modelo(entrenar, mundo, G=G, K=K, ruido=ruido, n_trans=n_trans, semilla=semilla)
    c, nA, val, d = Congelado(m, mundo), mundo.n_acc, m["valores"], G * K
    s, a, t, r = vividas(mundo, n_trans, semilla)
    r1, out = (r[:, None] == val[None]).astype(np.float32), []
    for k in range(cuantas):
        rng, ks = np.random.default_rng(7000 + 10 * semilla + k), jax.random.split(jax.random.PRNGKey(900 + 10 * semilla + k), 12)
        ini = lambda k, *f, e=None: jax.random.normal(k, f) * np.sqrt(2 / (e or f[-2]))
        p = {"W0": ini(ks[2], d + nA, ANCHO, e=G + 1), "b0": jnp.zeros(ANCHO), "W1": ini(ks[3], ANCHO, ANCHO), "b1": jnp.zeros(ANCHO),
             "Wh": ini(ks[4], G, ANCHO, CAB), "Wp": ini(ks[5], G, G, K, CAB, e=G), "bh": jnp.zeros((G, CAB)),
             "Wo": ini(ks[6], G, CAB, K) * 0.1, "bo": jnp.zeros((G, K)), "R0": ini(ks[7], 2 * d, 64, e=2 * G), "c0": jnp.zeros(64),
             "R1": ini(ks[8], 64, len(val)) * 0.1, "c1": jnp.zeros(len(val))}
        p, _ = _ajustar(lambda q, z, a, y, r: perdida_din(q, z, a, y, r, G, K), p, 12000, 1e-3, 256, (c.mirar(s, rng), a, c.mirar(t, rng), r1), rng)
        out.append({**m, "p": {**m["p"], **jax.device_get(p)}})
    return out


def vividas(mundo, n, semilla):
    """Las mismas transiciones con que se entrenó el modelo."""
    rng = np.random.default_rng(1000 + semilla)
    s, a = rng.choice(mundo.inicios, n), rng.integers(0, mundo.n_acc, n)
    return s, a, *mundo.paso_r(s, a, rng)


@nb.njit(cache=True)
def logp(P, z, a, y):
    """Logaritmo de la probabilidad que la dinámica P le da al resultado y."""
    W0, b0, W1, b1, Wh, Wp, bh, Wo, bo = P[:9]
    G, K = len(z), bo.shape[1]
    h = b0 + W0[G * K + a]
    for g in range(G):
        h += W0[g * K + z[g]]
    h2 = b1.copy()
    for i in range(len(h)):
        if h[i] > 0:
            h2 += h[i] * W1[i]
    tot = 0.0
    for g in range(G):
        u = bh[g].copy()
        for i in range(len(h2)):
            if h2[i] > 0:
                u += h2[i] * Wh[g, i]
        for j in range(g):
            u += Wp[g, j, y[j]]
        lg = bo[g].copy()
        for c in range(len(u)):
            if u[c] > 0:
                lg += u[c] * Wo[g, c]
        m = lg.max()
        tot += lg[y[g]] - m - np.log(np.exp(lg - m).sum())
    return tot


@nb.njit(cache=True)
def valor(Q, N, k):
    """El mejor valor entre las acciones ya corregidas (0 si no hay). Una acción nunca probada no vale 0: no se sabe cuánto vale."""
    m, hay = -1e18, False
    for a in range(Q.shape[1]):
        if N[k, a] > 0:
            m, hay = max(m, Q[k, a]), True
    return m if hay else 0.0


@nb.njit(cache=True)
def fila(idx, z):
    k = _clave(z)
    return idx[k] if k in idx else -1


@nb.njit(cache=True)
def sonar(P, P1, P2, canon, tri, idx, M, Q, N, real, n, modo, pegar, r, umbral, propio, p, cuantos, cuenta):
    """cuenta = [sueños, aceptados, falsos, falsos aceptados, buenos botados, caen en código sin fila]."""
    nA, y = Q.shape[1], np.empty(M.shape[1], np.uint8)
    for _ in range(cuantos):
        i, a = np.random.randint(n), np.random.randint(nA)
        prem = muestrear(P, M[i], a, y)
        rl, kl = real_de(canon, y), _clave(y)
        k = fila(idx, y)
        bueno = False
        for q in range(3):
            bueno |= tri[real[i], a, q] == rl
        cuenta[5] += k < 0
        w = _cerca_dif(M, n, y, r) if k < 0 and r > 0 and (pegar or modo == 2) else k
        ok = True
        if modo == 1:
            ok = k >= 0
        elif modo == 2:
            ok = w >= 0
        elif modo == 3:
            ok = min(logp(P1, M[i], a, y), logp(P2, M[i], a, y)) >= umbral
        elif modo == 6:
            ok = logp(P, M[i], a, y) >= propio
        elif modo == 4:
            ok = bueno
        elif modo == 5:
            ok = np.random.random() < p
        cuenta[0] += 1
        cuenta[1] += ok
        cuenta[2] += not bueno
        cuenta[3] += ok and not bueno
        cuenta[4] += bueno and not ok
        if not ok:
            continue
        if pegar:
            k = w
        v = valor(Q, N, k) if k >= 0 else 0.0
        if k < 0 and n < len(M):
            M[n], real[n], idx[kl], n = y, rl, n, n + 1
        N[i, a] += 1
        Q[i, a] += max(1.0 / N[i, a], 0.05) * (prem + GAMMA * v - Q[i, a])
    return n


@nb.njit(cache=True)
def repasar(I, A, R, J, Q, N, cuantos):
    for _ in range(cuantos):
        t = np.random.randint(len(I))
        i, a = I[t], A[t]
        N[i, a] += 1
        Q[i, a] += max(1.0 / N[i, a], 0.05) * (R[t] + GAMMA * valor(Q, N, J[t]) - Q[i, a])


@nb.njit(cache=True)
def filas_de(idx, Z):
    return np.array([fila(idx, z) for z in Z])


def jugar(m, c, idx, Q, N, episodios, rng):
    s = np.resize(m.partidas, episodios)
    R, ciegos = np.zeros(episodios), 0
    for _ in range(m.T):
        k = filas_de(idx, c.mirar(s, rng))
        k = np.where((k >= 0) & (N[k].sum(1) > 0), k, -1)          # solo filas con algo corregido, y solo acciones ya corregidas
        a = np.where(k >= 0, (np.where(N[k] > 0, Q[k], -1e9) + 1e-9 * rng.random((episodios, m.n_acc))).argmax(1), rng.integers(0, m.n_acc, episodios))
        s, r = m.paso_r(s, a, rng)
        R, ciegos = R + r, ciegos + (k < 0).mean()
    return R.mean(), ciegos / m.T


def correr(t):
    from mundos import MUNDOS
    m, s0 = MUNDOS["resbalon"](), t["semilla"]
    kw = dict(G=16, K=8, ruido=t["ruido"], n_trans=t["n_trans"], semilla=s0)
    c = Congelado(modelo(entrenar, m, **kw), m)
    P1, P2 = (Congelado(x, m).P for x in modelo(dinamicas, m, **kw))
    nA = m.n_acc
    pos = np.full(len(m.sig), -1)
    pos[m.inicios] = np.arange(len(m.inicios))
    tri = pos[m.tri[m.inicios]]                         # resultados posibles, en posiciones de `canon`
    # tolerancia y umbral del voto, solo con la experiencia del modelo
    rng = np.random.default_rng(400 + s0)
    s, a, u, _ = (x[:20_000] for x in vividas(m, t["n_trans"], s0))
    zs, zu, zu2 = c.mirar(s, rng), c.mirar(u, rng), c.mirar(u, rng)
    r_auto = tolerancia(*pares(zu != zu2, zu != zu2, zs != zu, zu != zu[rng.permutation(len(zu))]))
    umbral = np.quantile([min(logp(P1, zs[i], a[i], zu[i]), logp(P2, zs[i], a[i], zu[i])) for i in range(min(2000, len(zs)))], 0.05)
    propio = np.quantile([logp(c.P, zs[i], a[i], zu[i]) for i in range(min(2000, len(zs)))], 0.05)
    # de día: los mismos episodios reales para todos
    rng = np.random.default_rng(300 + s0)
    s, D, AA, RR = rng.choice(m.partidas, t["dias"]), [], [], []
    for _ in range(m.T):
        a = rng.integers(0, nA, len(s))
        D.append(c.mirar(s, rng))
        s, rw = m.paso_r(s, a, rng)
        AA.append(a)
        RR.append(rw)
    D.append(c.mirar(s, rng))
    optimo, filas = float(m.optimo(m.T)[0][m.T][m.partidas].mean()), []

    def nueva():
        M, Q, N, real = np.zeros((CUPO, c.G), np.uint8), np.zeros((CUPO, nA)), np.zeros((CUPO, nA), np.int64), np.zeros(CUPO, np.int64)
        idx, n = nb.typed.Dict.empty(nb.int64, nb.int64), 0
        for z in np.concatenate(D):
            if _clave(z) not in idx:
                M[n], real[n], idx[_clave(z)], n = z, real_de(c.canon, z), n, n + 1
        return M, Q, N, real, idx, n

    def medir(nombre, B, idx, Q, N, n, nd, cuenta):
        rec, sin = jugar(m, c, idx, Q, N, 1000, np.random.default_rng(900))
        filas.append({"ruido": t["ruido"], "n_trans": t["n_trans"], "semilla": s0, "B": B, "filtro": nombre, "recompensa": round(rec, 4), "optimo": round(optimo, 4),
                      "sin_fila": round(sin, 4), "filas_dia": nd, "filas": n, "r_auto": r_auto, "umbral": round(float(umbral), 3),
                      **dict(zip(("suenos", "aceptados", "falsos", "falsos_acep", "buenos_botados", "nuevos_vistos"), cuenta.tolist()))})

    fraccion = {}
    base = [(f, 0) for f in MODO if f != "azar"] + [(f, 1) for f in ("ninguno", "cerca", "voto", "oraculo")]
    base += [(f"azar:{f}", g) for f, g in (("igual", 0), ("cerca", 0), ("voto", 0), ("confianza", 0), ("cerca", 1), ("voto", 1))]
    brazos = [(f, g, j) for f, g in base for j in range(t["sorteos"])]
    for f, g, j in brazos:
        M, Q, N, real, idx, nd = nueva()
        n, hechos, cuenta, antes = nd, 0, np.zeros(6, np.int64), np.zeros(6, np.int64)
        sembrar(1000 * s0 + j)
        for B in t["B"]:
            # el control copia la fracción que su filtro aceptó en este mismo tramo
            p = fraccion.get((f[5:], g, j, B), 1.0)
            n = sonar(c.P, P1, P2, c.canon, tri, idx, M, Q, N, real, n, 5 if f.startswith("azar") else MODO[f], g, r_auto, umbral, propio, p,
                      (B - hechos) // (3 if f == "voto pagado" else 1), cuenta)
            x = cuenta - antes
            fraccion[f, g, j, B] = x[1] / max(x[0], 1)
            antes, hechos = cuenta.copy(), B
            medir(f + " + pegar" * g, B, idx, Q, N, n, nd, cuenta)
    for j in range(t["sorteos"]):
        M, Q, N, real, idx, nd = nueva()
        k = np.stack([filas_de(idx, z) for z in D])
        I, J, hechos = k[:-1].ravel(), k[1:].ravel(), 0
        if j == 0:
            medir("sin noche", 0, idx, Q, N, nd, nd, np.zeros(6, np.int64))
        sembrar(1000 * s0 + j)
        for B in t["B"]:
            repasar(I, np.concatenate(AA), np.concatenate(RR).astype(np.float64), J, Q, N, B - hechos)
            hechos = B
            medir("recuerdos", B, idx, Q, N, nd, nd, np.zeros(6, np.int64))
    return filas


if __name__ == "__main__":
    import pandas as pd
    from libreta import correr
    modo = sys.argv[1]
    if modo == "piloto":
        T = [dict(ruido=0.3, n_trans=n, semilla=s, dias=5, sorteos=3, B=[1000, 3000, 10_000, 30_000]) for s in range(int(sys.argv[2])) for n in (1500, 5000, 200_000)]
    else:
        T = [dict(ruido=0.3, n_trans=n, semilla=s, dias=5, sorteos=3, B=[1000, 3000, 10_000, 30_000]) for s in range(int(sys.argv[2]), int(sys.argv[3])) for n in (1500, 5000, 200_000)]
    F, f = [], RES / f"libreta_{modo}.csv"
    if modo == "final" and f.exists():
        F = pd.read_csv(f).to_dict("records")
        ya = {(x["n_trans"], x["semilla"]) for x in F}
        T = [t for t in T if (t["n_trans"], t["semilla"]) not in ya]
    for r in paralelo(correr, T):
        F += r
        pd.DataFrame(F).sort_values(["ruido", "n_trans", "semilla"], kind="stable").to_csv(RES / f"libreta_{modo}.csv", index=False)
