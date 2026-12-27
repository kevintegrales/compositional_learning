"""Idea 8 · Seis maneras nuevas de reconocer un estado repetido (A simple).

Misma búsqueda, mismas tareas y mismo tope de predicciones que la idea 1. Solo cambia cómo se decide «es el mismo»:
    igual, parecido 1, parecido 2    las reglas de siempre
    ..., meta 1    controles: además tolera 1 al comparar con la meta, porque el imán también corrige la meta
    automatica     elige sola la tolerancia, midiendo temblor y separación en la experiencia de entrenamiento
    casillas       aprende cuánto pesa cada casilla del código: las que tiemblan pesan menos
    iman 1, 2      lleva cada código imaginado al recuerdo más frecuente que tenga cerca; después exige igualdad
    iman auto      el mismo imán, con el alcance que elige `automatica`
    consecuencias  dos códigos cercanos son el mismo si la mayoría de sus futuros a un paso son iguales
    voto           tres dinámicas predicen y decide la mediana (`voto pagado` cuenta las tres predicciones)
    siesta         antes de planificar, la dinámica practica desde sus propias predicciones torcidas, atadas a un recuerdo
    estudio        control de la siesta: los mismos pasos extra de entrenamiento, pero sin sueños
Nada de esto mira el estado verdadero: solo usa la experiencia con que se entrenó el modelo.
"""
import sys

import numba as nb
import numpy as np

from comun import guardar, modelo, paralelo
from idea1_busqueda import BASE, tareas
from reglas import _clave


# ---------- La búsqueda ----------

@nb.njit(cache=True)
def _capa(Z, SZ, zg, padres, nA, M, SM, idx, w, tau, cons, sig, real, padre, acc, vistos, n, cupo, extra, rg):
    """Procesa los hijos en orden. cons > 0: acepta un parecido solo si al menos `cons` futuros coinciden."""
    usadas = falsas = perdidas = 0
    for i in range(len(Z)):
        if usadas >= cupo:
            break
        usadas += 1
        p, a = padres[i // nA], i % nA
        s = sig[real[p], a]
        x = 0
        for j in range(Z.shape[1]):
            x += abs(np.int64(Z[i, j]) - np.int64(zg[j]))
            if x > rg:
                break
        if x <= rg:
            return i, usadas, n, falsas, perdidas
        k = _clave(Z[i])
        visto = k in idx
        if not visto and tau > 0:
            mejor, donde = tau + 1e-6, -1
            for m in range(n):
                x = 0.0
                for j in range(Z.shape[1]):
                    x += w[j] * abs(np.int64(M[m, j]) - np.int64(Z[i, j]))
                    if x >= mejor:
                        break
                if x < mejor:
                    mejor, donde = x, m
            if donde >= 0 and cons > 0:
                usadas += extra                       # mirar los futuros del hijo cuesta predicciones
                c = 0
                for b in range(nA):
                    c += np.all(SZ[i, b] == SM[donde, b])
                visto = c >= cons
            else:
                visto = donde >= 0
        if visto:
            falsas += not vistos[s]
            continue
        perdidas += vistos[s]
        vistos[s] = True
        M[n], real[n], padre[n], acc[n] = Z[i], s, p, a
        if cons > 0:
            SM[n] = SZ[i]
        idx[k] = n
        n += 1
    return -1, usadas, n, falsas, perdidas


def buscar(sigue, nA, sig, s0, z0, zg, w, tau, cons, cupo, rg=0):
    d = len(z0)
    M, real, padre, acc = np.zeros((cupo + 1, d), np.uint8), np.zeros(cupo + 1, np.int64), np.full(cupo + 1, -1), np.full(cupo + 1, -1)
    SM = np.zeros((cupo + 1 if cons else 1, nA, d), np.uint8)
    futuros = lambda Z: sigue(np.repeat(Z, nA, 0), np.tile(np.arange(nA), len(Z))).reshape(-1, nA, d)
    vistos, idx = np.zeros(len(sig), np.bool_), nb.typed.Dict.empty(nb.int64, nb.int64)
    M[0], real[0], vistos[s0], idx[_clave(z0)] = z0, s0, True, 0
    if cons:
        SM[0] = futuros(z0[None])[0]
    ini, n, usadas, falsas, perdidas = 0, 1, 0, 0, 0
    while ini < n and usadas < cupo:
        capa = np.arange(ini, min(n, ini + -(-(cupo - usadas) // nA)))
        Z = (SM[capa] if cons else futuros(M[capa])).reshape(-1, d)
        SZ = futuros(Z) if cons else np.zeros((1, nA, d), np.uint8)
        ini = n
        i, u, n, f, q = _capa(Z, SZ, zg, capa, nA, M, SM, idx, w, tau, cons, sig, real, padre, acc, vistos, n, cupo - usadas, nA, rg)
        usadas, falsas, perdidas = usadas + u, falsas + f, perdidas + q
        if i >= 0:
            p, plan = capa[i // nA], [i % nA]
            while padre[p] >= 0:
                plan.append(int(acc[p]))
                p = padre[p]
            return plan[::-1], usadas, n, falsas, perdidas
    return None, usadas, n, falsas, perdidas


# ---------- El imán: ir al recuerdo más frecuente que esté cerca ----------

@nb.njit(cache=True)
def _atraer(C, azar, memo, L, R):
    """Prueba todos los códigos a distancia <= R (1 o 2). La clave es una suma, así cambiar una casilla es barato."""
    out = C.copy()
    d = C.shape[1]
    for i in range(len(C)):
        h = np.int64(0)
        for j in range(d):
            h += azar[j] * np.int64(C[i, j])
        mejor, cual = memo.get(h, 0), (0, 0, 0, 0)
        for j in range(d):
            for u in (-1, 1):
                if not 0 <= int(C[i, j]) + u < L:
                    continue
                h1 = h + u * azar[j]
                c = memo.get(h1, 0)
                if c > mejor:
                    mejor, cual = c, (j, u, 0, 0)
                if R > 1:
                    for k in range(j, d):
                        for v in (-1, 1):
                            t = int(C[i, k]) + v + (u if k == j else 0)
                            if (k == j and v != u) or not 0 <= t < L:
                                continue
                            c = memo.get(h1 + v * azar[k], 0)
                            if c > mejor:
                                mejor, cual = c, (j, u, k, v)
        j, u, k, v = cual
        out[i, j] += u
        out[i, k] += v
    return out


class Iman:
    def __init__(self, codigos, L, R):
        self.L, self.R = L, R
        self.azar = np.random.default_rng(0).integers(-2 ** 55, 2 ** 55, codigos.shape[1])
        h, c = np.unique(codigos.astype(np.int64) @ self.azar, return_counts=True)
        self.memo = nb.typed.Dict.empty(nb.int64, nb.int64)
        _llenar(self.memo, h, c)

    def __call__(self, C):
        return _atraer(C, self.azar, self.memo, self.L, self.R)


@nb.njit(cache=True)
def _llenar(memo, h, c):
    for i in range(len(h)):
        memo[h[i]] = c[i]


# ---------- Lo que se aprende de la experiencia ----------

def pares(ig, foto, paso, azar):
    """Diferencias por casilla: `ig` y `foto` entre códigos del mismo estado; `paso`, antes contra después; `azar`, dos recuerdos cualquiera.
    Parte de los pasos no mueve nada (chocan con un muro): por la forma del temblor en `foto` se estima cuántos, y se les quita ese peso."""
    n, f = paso.sum(1), np.bincount(foto.sum(1), minlength=paso.shape[1] * 4 + 1)
    c = np.bincount(n, minlength=len(f))
    quieto = np.minimum(1, c[0] * f / max(f[0], 1) / np.maximum(c, 1))
    di, q = np.concatenate([paso, azar]), np.r_[1 - quieto[n], np.ones(len(azar))]
    b = (di.sum(1) > 0) & (q > 0)
    return ig, di[b], q[b] / q[b].sum()


def tolerancia(ig, di, q):
    """La r que menos se equivoca. Una fusión falsa pesa 10 veces más: en una búsqueda cada código se compara con muchos."""
    x, y = ig.sum(1), di.sum(1)
    return int(np.argmin([(x > r).mean() + 10 * q[y <= r].sum() for r in range(5)]))


def pesos(ig, di, qd, pasos=3000, tasa=0.05):
    """Regresión logística con pesos no negativos: P(distintos) = s(w·dif - b). Devuelve w escalado para que el umbral sea 1."""
    X = np.concatenate([ig, di]).astype(float)
    y = np.r_[np.zeros(len(ig)), np.ones(len(di))]
    q = np.r_[np.full(len(ig), 1 / len(ig)), 10 * qd]
    q /= q.sum()
    w, b, mw, mb = np.ones(X.shape[1]), 2.0, 0, 0
    vw, vb = 0, 0
    for t in range(1, pasos + 1):
        e = q * (1 / (1 + np.exp(-np.clip(X @ w - b, -30, 30))) - y)
        gw, gb = X.T @ e + 1e-4 * w, -e.sum()
        mw, mb, vw, vb = .9 * mw + .1 * gw, .9 * mb + .1 * gb, .999 * vw + .001 * gw ** 2, .999 * vb + .001 * gb ** 2
        k = tasa * np.sqrt(1 - .999 ** t) / (1 - .9 ** t)
        w, b = np.maximum(w - k * mw / (np.sqrt(vw) + 1e-8), 0.01), max(b - k * mb / (np.sqrt(vb) + 1e-8), 0.05)
    return w / b


def otra_dinamica(mundo, base, modo, semilla, k=0, pasos=3000, R=1, **kw):
    """Entrena de nuevo solo la dinámica. voto: desde cero con otra partida; estudio y siesta: continúa la que había."""
    import jax
    import jax.numpy as jnp
    from modelo_simple import Congelado, _ajustar, _err, iniciar, predecir
    m = modelo(kw.pop("entrenar"), mundo, **base)
    c, L, nA = Congelado(m), m["L"], m["n_acc"]
    s, a, t = experiencia(mundo, base)
    rng = np.random.default_rng(5000 + 10 * semilla + k)
    cod = lambda s: codigos(c, mundo, s, base["ruido"], rng)
    zs, zt = cod(s), cod(t)
    if modo == "voto":
        p, pasos, tasa = iniciar(jax.random.PRNGKey(900 + 10 * semilla + k), m["p"]["enc"][0][0].shape[0] * base["parches"], nA, m["d"], parches=base["parches"])["din"], 6000, 1e-3
    else:
        p, tasa = m["p"]["din"], 5e-4
    if modo == "siesta":
        # sueño: imaginar un paso, buscar el recuerdo que más se parece (a R o menos) y aprender desde ahí lo que pasó de verdad
        orden = rng.permutation(len(s))[:60_000]
        zi = c.siguiente(zs[orden], a[orden])
        j = _recuerdo(zi, zs[orden], R)
        b = j >= 0
        X, A, Y = zi[b], a[orden][j[b]], zt[orden][j[b]]
        r = -(-len(s) // max(len(X), 1))
        X, A, Y = (np.concatenate([q] * r)[:len(s)] for q in (X, A, Y))
        zs, a, zt = np.concatenate([zs, X]), np.concatenate([a, A]), np.concatenate([zt, Y])
    v = lambda z: z / ((L - 1) / 2) - 1.0
    p, _ = _ajustar(lambda q, z, a, y: _err(predecir({"din": q}, z, a, L, nA)[1], y), p, pasos, tasa, 256,
                    (v(zs).astype(np.float32), a, v(zt).astype(np.float32)), rng)
    return {**m, "p": {**m["p"], "din": jax.device_get(p)}}


@nb.njit(cache=True)
def _recuerdo(Z, M, R):
    """Para cada código, un recuerdo entre los más cercanos (al azar si empatan); -1 si ninguno está a R o menos."""
    out = np.full(len(Z), -1)
    np.random.seed(0)
    for i in range(len(Z)):
        mejor = R
        ini = np.random.randint(len(M))
        for q in range(len(M)):
            m = (ini + q) % len(M)
            x = 0
            for j in range(Z.shape[1]):
                x += abs(np.int64(Z[i, j]) - np.int64(M[m, j]))
                if x > mejor:
                    break
            if x < mejor or (x == mejor and out[i] < 0):
                mejor, out[i] = x, m
                if x == 0:
                    break
    return out


def experiencia(mundo, base):
    """Las mismas transiciones con que se entrenó el modelo."""
    from mundos import transiciones
    return transiciones(mundo, base["n_trans"], np.random.default_rng(1000 + base["semilla"]))


def codigos(c, mundo, s, ruido, rng):
    return np.concatenate([c.codigo(mundo.ver(s[i:i + 5000], rng, ruido)) for i in range(0, len(s), 5000)])


def correr(t):
    import time
    from modelo_simple import Congelado, entrenar
    from mundos import MUNDOS
    m = MUNDOS[t["mundo"]]()
    base = {k: t[k] for k in ("d", "L", "ruido", "n_trans", "semilla", "parches")}
    c, nA, t0 = Congelado(modelo(entrenar, m, **base)), m.n_acc, time.time()
    otra = lambda modo, k=0: Congelado(otra_dinamica(m, base, modo, t["semilla"], k, R=r, entrenar=entrenar))
    rng = np.random.default_rng(77 + t["semilla"])
    s, a, u = experiencia(m, base)
    zs, zt = codigos(c, m, s, t["ruido"], rng), codigos(c, m, u, t["ruido"], rng)
    zt2 = codigos(c, m, u[:20_000], t["ruido"], rng)
    dif, z1 = lambda x, y: np.abs(x.astype(int) - y.astype(int)), zt[:20_000]
    e = pares(dif(c.siguiente(zs[:20_000], a[:20_000]), zt2), dif(z1, zt2), dif(zs[:20_000], z1), dif(z1, z1[rng.permutation(len(z1))]))
    r, w = min(tolerancia(*e), 2), pesos(*e)
    uno, idem = np.ones(t["d"]), lambda z: z
    im = {R: Iman(np.concatenate([zs, zt]), t["L"], R) for R in (1, 2)}
    im[0] = idem
    v = [c, otra("voto", 1), otra("voto", 2)]
    voto = lambda z, a: np.median(np.stack([x.siguiente(z, a) for x in v]), 0).astype(np.uint8)
    si, es = otra("siesta"), otra("estudio")
    # regla: (cómo se predice, cómo se corrige lo visto, pesos, umbral, futuros que deben coincidir, costo por predicción)
    R = {"igual": (c.siguiente, idem, uno, 0, 0, 1), "parecido 1": (c.siguiente, idem, uno, 1, 0, 1), "parecido 2": (c.siguiente, idem, uno, 2, 0, 1),
         "igual, meta 1": (c.siguiente, idem, uno, 0, 0, 1), "parecido 1, meta 1": (c.siguiente, idem, uno, 1, 0, 1),
         "automatica": (c.siguiente, idem, uno, r, 0, 1), "casillas": (c.siguiente, idem, w, 1, 0, 1),
         "iman 1": (lambda z, a: im[1](c.siguiente(z, a)), im[1], uno, 0, 0, 1), "iman 2": (lambda z, a: im[2](c.siguiente(z, a)), im[2], uno, 0, 0, 1),
         "iman auto": (lambda z, a: im[r](c.siguiente(z, a)), im[r], uno, 0, 0, 1),
         "consecuencias": (c.siguiente, idem, uno, 4, nA // 2, 1),
         "voto": (voto, idem, uno, 0, 0, 1), "voto pagado": (voto, idem, uno, 0, 0, 3),
         "siesta": (si.siguiente, idem, uno, 0, 0, 1), "estudio": (es.siguiente, idem, uno, 0, 0, 1),
         "siesta + iman 1": (lambda z, a: im[1](si.siguiente(z, a)), im[1], uno, 0, 0, 1),
         "siesta + parecido 1": (si.siguiente, idem, uno, 1, 0, 1)}
    S = rng.choice(m.inicios, 3000)
    A = rng.integers(0, nA, 3000)
    z, y = codigos(c, m, S, t["ruido"], rng), codigos(c, m, m.paso(S, A), t["ruido"], rng)
    ac = {k: float((f[0](f[1](z), A) == f[1](y)).all(1).mean()) for k, f in R.items()}
    filas, tiempo = [], {k: 0.0 for k in R}
    prep = time.time() - t0
    for i, (s0, sg, k) in enumerate(tareas(m, t["n_tareas"], t["pasos"], rng)):
        z0, zg = (codigos(c, m, np.array([x]), t["ruido"], rng) for x in (s0, sg))
        for q, (sigue, ver, w_, tau, cons, costo) in R.items():
            t1 = time.time()
            plan, usadas, n, falsas, perdidas = buscar(sigue, nA, m.sig, s0, ver(z0)[0], ver(zg)[0], w_, tau, cons, t["cupo"] // costo, int(q.endswith("meta 1")))
            tiempo[q] += time.time() - t1
            f = s0
            for x in plan or []:
                f = int(m.sig[f, x])
            filas.append({"mundo": t["mundo"], "ruido": t["ruido"], "n_trans": t["n_trans"], "semilla": t["semilla"], "tarea": i, "pasos": k, "regla": q,
                          "exito": int(plan is not None and f == sg), "hallo": int(plan is not None), "usadas": usadas * costo, "nodos": n,
                          "falsas": falsas, "perdidas": perdidas, "acierto": round(ac[q], 4), "r_auto": r})
    print(t["mundo"], t["n_trans"], t["ruido"], t["semilla"], "prep", round(prep), {k: round(x) for k, x in tiempo.items()}, flush=True)
    return filas


# (mundo, transiciones, ruido): donde la igualdad falla, y una situación fácil para ver si algo estropea lo que ya andaba
CASOS = [("llaves", 1500, .1), ("llaves", 3000, .1), ("llaves", 6000, .1), ("llaves", 200_000, .1), ("llaves", 200_000, .2),
         ("rompecabezas", 5000, .1), ("rompecabezas", 10_000, .1), ("rompecabezas", 200_000, .1)]

if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "final"
    # ajuste: semillas ya usadas, solo para depurar; final: semillas que nunca se habían mirado
    sem, casos, nt = (range(10, 15), CASOS, 60) if modo == "final" else ((0,), CASOS[int(sys.argv[2]):][:int(sys.argv[3])], 24)
    T = [{**BASE[w], "n_trans": n, "ruido": u, "semilla": s, "n_tareas": nt} for s in sem for w, n, u in casos]
    F = []
    for r in paralelo(correr, T):
        F += r
        guardar(f"idea8_{modo}.csv", F)
    import pandas as pd
    d = pd.DataFrame(F)
    print(d.pivot_table(index="regla", columns=["mundo", "n_trans", "ruido"], values="exito", sort=False).mul(100).round(0).to_string())
    print(d.pivot_table(index="regla", columns=["mundo", "n_trans", "ruido"], values="acierto", sort=False).round(3).to_string())
    print(d.groupby(["mundo", "n_trans", "ruido"], sort=False).r_auto.unique().to_string())
