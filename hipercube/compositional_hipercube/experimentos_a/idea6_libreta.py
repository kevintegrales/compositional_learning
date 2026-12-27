"""Idea 6 · La libreta del sueño.

De día: unos pocos episodios al azar en el mundo real dejan una lista de códigos vistos. De noche no hay mundo: el modelo congelado
imagina un paso desde un código anotado, y el agente corrige en su libreta cuánto vale esa acción (Q-learning). Lo que se compara es la
clave de la libreta: ¿con qué código se busca «esto ya lo anoté»?
    igual       fila del código idéntico
    parecido r  promedio de las filas a r casillas o menos al leer; al escribir, se corrige la fila más cercana dentro de r
    nada        ninguna fila se reconoce: cada sueño abre una hoja nueva (los valores no se encadenan)
    red         referencia sin libreta: una red pequeña aprende los mismos valores con los mismos sueños
Si no hay fila que leer, el valor es 0 y, al actuar, la acción es al azar. Todas las reglas usan el mismo modelo, los mismos episodios
reales y el mismo número de sueños (predicciones del modelo).
"""
import sys

import numba as nb
import numpy as np

from comun import guardar, modelo, paralelo
from modelo_complejo import Congelado, calidad, entrenar, muestrear, real_de, sembrar
from reglas import _dif, nombre

GAMMA, CUPO = 0.95, 20_000


@nb.njit(cache=True)
def leer(M, Q, N, n, c, r, sale):
    """Promedia en `sale` las filas a distancia <= r (peso: cuántas veces se corrigieron). Devuelve la fila más cercana o -1."""
    nA, mejor, donde = Q.shape[1], r + 1, -1
    sale[:] = 0
    w = np.zeros(nA)
    for i in range(n):
        d = _dif(M[i], c, r)
        if d <= r:
            for a in range(nA):
                sale[a] += N[i, a] * Q[i, a]
                w[a] += N[i, a]
            if d < mejor:
                mejor, donde = d, i
                if r == 0:
                    break
    for a in range(nA):
        if w[a] > 0:
            sale[a] /= w[a]
    return donde


@nb.njit(cache=True)
def sonar(P, canon, M, Q, N, real, visto, n, r, cuantos, cuenta):
    """`cuantos` sueños de un paso. `cuenta` = [reconocidas, falsas, perdidas]. Devuelve cuántas filas hay."""
    G, nA = M.shape[1], Q.shape[1]
    y, q = np.empty(G, np.uint8), np.empty(nA)
    for _ in range(cuantos):
        i, a = np.random.randint(n), np.random.randint(nA)
        prem = muestrear(P, M[i], a, y)
        rl = real_de(canon, y)
        k = leer(M, Q, N, n, y, r, q) if r >= 0 else -1
        if k >= 0:
            v = q.max()
            cuenta[0] += 1
            cuenta[1] += real[k] != rl
        else:
            v = 0.0
            cuenta[2] += visto[rl]
            if n < len(M):
                M[n], real[n], visto[rl], n = y, rl, True, n + 1
        N[i, a] += 1
        paso = max(1.0 / N[i, a], 0.05)
        Q[i, a] += paso * (prem + GAMMA * v - Q[i, a])
    return n


@nb.njit(cache=True)
def lote_sonado(P, M, n, m):
    """m transiciones imaginadas para entrenar la red."""
    I, A, Y, R = np.random.randint(0, n, m), np.random.randint(0, 4, m), np.empty((m, M.shape[1]), np.uint8), np.empty(m, np.float32)
    for j in range(m):
        R[j] = muestrear(P, M[I[j]], A[j], Y[j])
    return I, A, Y, R


class Red:
    """Red de valor pequeña (dos capas de 128) con red objetivo, como DQN, pero solo con sueños."""

    def __init__(self, c, semilla, lote=32):
        import jax
        import jax.numpy as jnp
        import optax

        from modelo_simple import capas, red
        self.lote, G, K = lote, c.G, c.K
        self.p = self.obj = capas(jax.random.PRNGKey(semilla), [G * K, 128, 128, c.n_acc])
        opt = optax.adam(1e-3)
        self.est = opt.init(self.p)
        f = lambda p, z: red(p, jax.nn.one_hot(z, K).reshape(len(z), -1))

        @jax.jit
        def paso(p, obj, est, z, a, y, r):
            meta = r + GAMMA * f(obj, y).max(-1)
            g = jax.grad(lambda p: jnp.mean((f(p, z)[jnp.arange(len(a)), a] - meta) ** 2))(p)
            u, est = opt.update(g, est)
            p = optax.apply_updates(p, u)
            return p, jax.tree.map(lambda o, q: 0.99 * o + 0.01 * q, obj, p), est
        self.paso, self.f = paso, jax.jit(f)

    def sonar(self, c, M, n, cuantos):
        for _ in range(cuantos // self.lote):
            I, A, Y, R = lote_sonado(c.P, M, n, self.lote)
            self.p, self.obj, self.est = self.paso(self.p, self.obj, self.est, M[I], A, Y, R)
            j = min(self.lote // 4, len(M) - n)               # también sueña desde lo que ya soñó, como la libreta
            M[n:n + j], n = Y[:j], n + j
        return n


def jugar(m, c, politica, episodios, rng):
    """Recompensa real media de una política que recibe códigos (episodios en paralelo) y fracción de pasos sin fila que leer."""
    s = np.resize(m.partidas, episodios)
    R, ciegos = np.zeros(episodios), 0
    for _ in range(m.T):
        a, sin = politica(c.mirar(s, rng))
        s, r = m.paso_r(s, a, rng)
        R, ciegos = R + r, ciegos + sin
    return R, ciegos / m.T


def correr(t):
    from mundos import MUNDOS
    m = MUNDOS["resbalon"]()
    c = Congelado(modelo(entrenar, m, G=t["G"], K=t["K"], ruido=t["ruido"], semilla=t["semilla"]), m)
    q, nA = calidad(c, np.random.default_rng(5)), m.n_acc
    optimo = float(m.optimo(m.T)[0][m.T][m.partidas].mean())
    filas = []
    for r in t["reglas"]:
        rng = np.random.default_rng(300 + t["semilla"])
        sembrar(t["semilla"])
        # de día: los mismos episodios reales para todas las reglas
        s, D = rng.choice(m.partidas, t["dias"]), []
        for _ in range(m.T):
            D.append(c.mirar(s, rng))
            s = m.paso(s, rng.integers(0, nA, len(s)), rng)
        D = np.concatenate(D)
        rr = -1 if r in (None, "red") else r
        M, Q, N = np.zeros((CUPO, c.G), np.uint8), np.zeros((CUPO, nA)), np.zeros((CUPO, nA), np.int64)
        real, visto, n = np.zeros(CUPO, np.int64), np.zeros(len(c.canon), np.bool_), 0
        x = np.empty(nA)
        for z in D:
            if rr < 0 or leer(M, Q, N, n, z, rr, x) < 0:
                M[n], real[n], n = z, real_de(c.canon, z), n + 1
                visto[real[n - 1]] = True
        dia, cuenta, hechos, red = n, np.zeros(3, np.int64), 0, Red(c, t["semilla"]) if r == "red" else None

        def politica(Z):
            if red is not None:
                return np.asarray(red.f(red.p, Z)).argmax(1), 0.0
            A, sin = np.empty(len(Z), np.int64), 0
            for i, z in enumerate(Z):
                k = leer(M, Q, N, n, z, max(rr, 0), x)          # «nada» solo puede leer una hoja si es la misma, letra por letra
                v = x + 1e-9 * rng.random(nA)
                A[i], sin = (v.argmax() if k >= 0 else rng.integers(nA)), sin + (k < 0)
            return A, sin / len(Z)
        for total in t["suenos"]:
            if red is None:
                n = sonar(c.P, c.canon, M, Q, N, real, visto, n, rr, total - hechos, cuenta)
            else:
                n = red.sonar(c, M, n, total - hechos)
            hechos = total
            R, sin = jugar(m, c, politica, 240, np.random.default_rng(900))
            filas.append({**{k: t[k] for k in ("G", "K", "ruido", "semilla")}, "regla": r if r == "red" else nombre(r), "suenos": total,
                          "recompensa": round(R.mean(), 4), "error": round(R.std() / np.sqrt(len(R)), 4), "optimo": round(optimo, 4), "sin_fila": round(sin, 4),
                          "filas_dia": dia, "filas": n, "reconocidas": round(cuenta[0] / max(total, 1), 4), "falsas": round(cuenta[1] / max(cuenta[0], 1), 4),
                          "perdidas": round(cuenta[2] / max(total, 1), 4), **{k: round(v, 4) for k, v in q.items()}})
    return filas


if __name__ == "__main__":
    from idea6_libreta import correr      # así numba guarda sus compilados con el nombre del módulo y no con «__main__»
    pr = "prueba" in sys.argv
    T = [dict(G=16, K=8, ruido=u, semilla=s, reglas=[None, 0, 1, 2, 4, "red"], dias=5,
              suenos=[1000, 4000, 16000] if pr else [1000, 3000, 10_000, 30_000, 100_000])
         for s in range(1 if pr else 5) for u in ((0.3, 0.4) if pr else (0.2, 0.3, 0.35, 0.4))]
    guardar("idea6_prueba.csv" if pr else "idea6_libreta.csv", [f for r in paralelo(correr, T, n=1 if pr else 2) for f in r])
