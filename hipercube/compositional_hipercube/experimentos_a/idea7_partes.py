"""Idea 7 · Igual por partes.

Un taller de 8x8 con muros, cajas que se empujan y un agente. Con pocas cajas se aprende; con muchas se prueba. El tablero completo casi nunca
se repite, pero lo que pasa en una casilla depende solo de su vecindad, y las vecindades sí se repiten.
Memoria de efectos: clave -> qué pasó. Se compara
    completo    la clave es el tablero entero (se copia el cambio del tablero recordado)
    por partes  la clave es la casilla y sus vecinas a uno y dos pasos
y en cada caso `igual` o `parecido` (hasta r casillas distintas). Si no hay recuerdo, se supone que nada cambia.
Referencias sin memoria: una red que mira la misma vecindad y otra que mira el tablero entero.
"""
import sys

import numba as nb
import numpy as np

from comun import guardar, paralelo

N, PISO, MURO, CAJA, AGENTE = 8, 0, 1, 2, 3
DIB = np.array([[0, 0, 0, 0, 0, 0, 0, 0, 0], [1, 1, 1, 1, 0, 1, 1, 1, 1], [0, 1, 0, 1, 1, 1, 0, 1, 0], [1, 0, 1, 0, 1, 0, 1, 0, 1]], np.float32)
MOV = np.array([[-1, 0], [1, 0], [0, -1], [0, 1]])


def tableros(n, cajas, rng, muros=8):
    """n tableros (n, 10, 10) con borde de muro. `cajas`: (mínimo, máximo)."""
    T = np.full((n, N + 2, N + 2), MURO, np.int8)
    for t in T:
        k = rng.integers(cajas[0], cajas[1] + 1)
        c = rng.permutation(N * N)
        v = np.zeros(N * N, np.int8)
        v[c[:muros]], v[c[muros:muros + k]], v[c[muros + k]] = MURO, CAJA, AGENTE
        t[1:-1, 1:-1] = v.reshape(N, N)
    return T


@nb.njit(cache=True)
def paso(T, A):
    """Reglas reales del taller: avanzar si hay piso; empujar una caja si detrás hay piso."""
    U = T.copy()
    for n in range(len(T)):
        di, dj = ((-1, 0), (1, 0), (0, -1), (0, 1))[A[n]]
        for i in range(1, N + 1):
            for j in range(1, N + 1):
                if T[n, i, j] == AGENTE:
                    x = T[n, i + di, j + dj]
                    if x == PISO or (x == CAJA and T[n, i + 2 * di, j + 2 * dj] == PISO):
                        U[n, i, j], U[n, i + di, j + dj] = PISO, AGENTE
                        if x == CAJA:
                            U[n, i + 2 * di, j + 2 * dj] = CAJA
    return U


class Ojo:
    """Codificador por casillas: cada casilla ruidosa de 3x3 píxeles -> un símbolo entre 125 (tres números de cinco niveles)."""

    def __init__(self, ruido, semilla):
        import jax
        from modelo_simple import _ajustar, codificar, iniciar, perdida_ver
        rng = np.random.default_rng(semilla)
        self.ruido, p = ruido, iniciar(jax.random.PRNGKey(semilla), 9, 4, 3, 64)
        e = DIB[rng.integers(0, 4, 40_000)]
        X, X2 = (e + ruido * rng.standard_normal(e.shape, np.float32) for _ in range(2))      # dos tomas de lo mismo
        p, _ = _ajustar(lambda q, x, y: perdida_ver(q, x, y, 5, True, 1.0), {k: p[k] for k in ("enc", "dec")}, 2000, 1e-3, 256, (X, X2), rng)
        self.f = jax.jit(lambda x: codificar(p, x, 5))
        limpio = np.round((np.asarray(self.f(DIB)) + 1) * 2).astype(int)
        niveles = np.array([[i // 25, i // 5 % 5, i % 5] for i in range(125)])
        self.tipo = np.abs(niveles[:, None] - limpio[None]).sum(-1).argmin(1).astype(np.int8)      # símbolo -> qué casilla dibuja
        self.muro = int(limpio[MURO] @ [25, 5, 1])
        self.distintos = len(np.unique(limpio, axis=0))

    def ver(self, T, rng):
        t = T[:, 1:-1, 1:-1].reshape(-1)
        x = DIB[t] + self.ruido * rng.standard_normal((len(t), 9), np.float32)
        z = np.concatenate([np.asarray(self.f(x[i:i + 100_000])) for i in range(0, len(x), 100_000)])
        out = np.full((len(T), N + 4, N + 4), self.muro, np.uint8)      # dos casillas de margen, vistas como muro
        out[:, 2:-2, 2:-2] = (np.round((z + 1) * 2).astype(int) @ [25, 5, 1]).reshape(-1, N, N)
        return out


VEC = [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)]


def ventanas(Z):
    return np.stack([Z[:, 2 + i:2 + i + N, 2 + j:2 + j + N] for i, j in VEC], -1).reshape(-1, len(VEC))


@nb.njit(cache=True)
def leer(K, V, W, Q, r):
    """Para cada clave de Q, el valor más votado entre las claves de K a distancia mínima (en casillas distintas), si es <= r; si no, -1."""
    out = np.full(len(Q), -1, np.int64)
    for q in range(len(Q)):
        mejor, voto = r + 1, np.zeros(125)
        for k in range(len(K)):
            s = 0
            for j in range(K.shape[1]):
                s += K[k, j] != Q[q, j]
                if s > mejor:
                    break
            if s < mejor:
                mejor = s
                voto[:] = 0
            if s == mejor and s <= r:
                voto[V[k]] += W[k]
        if mejor <= r:
            out[q] = voto.argmax()
    return out


def por_partes(Z, A, Zs, Q, B, r):
    P = np.concatenate([ventanas(Z), np.repeat(A, N * N)[:, None], Zs[:, 2:-2, 2:-2].reshape(-1, 1)], 1).astype(np.uint8)
    P, w = np.unique(P, axis=0, return_counts=True)
    v, b = ventanas(Q), np.repeat(B, N * N)
    out = v[:, 0].astype(np.int64)
    for a in range(4):
        k, q = P[:, -2] == a, b == a
        u, inv = np.unique(v[q], axis=0, return_inverse=True)
        y = leer(P[k, :-2], P[k, -1].astype(np.int64), w[k], u, r)[inv.ravel()]
        out[q] = np.where(y >= 0, y, out[q])
    return out.reshape(-1, N, N)


def completo(Z, A, Zs, Q, B, r):
    z, zs, q = (x[:, 2:-2, 2:-2].reshape(len(x), -1) for x in (Z, Zs, Q))
    out = q.copy()
    for i in range(len(q)):
        k = np.flatnonzero(A == B[i])
        d = (z[k] != q[i]).sum(1)
        if d.min() <= r:
            j = k[d.argmin()]
            out[i] = np.where(z[j] != zs[j], zs[j], q[i])
    return out.reshape(-1, N, N)


def red_neuronal(Z, A, Zs, Q, B, local, semilla):
    """Red que predice el código siguiente con regresión, como en A simple."""
    import jax
    import jax.numpy as jnp
    from modelo_simple import _ajustar, _err, capas, red
    niv = np.array([[i // 25, i // 5 % 5, i % 5] for i in range(125)], np.float32) / 2 - 1
    if local:
        ent = lambda Z, A: np.concatenate([niv[ventanas(Z)].reshape(-1, 27), np.eye(4, dtype=np.float32)[np.repeat(A, N * N)]], 1)
        y, sal = niv[Zs[:, 2:-2, 2:-2].reshape(-1)], 3
    else:
        ent = lambda Z, A: np.concatenate([niv[Z[:, 2:-2, 2:-2]].reshape(len(Z), -1), np.eye(4, dtype=np.float32)[A]], 1)
        y, sal = niv[Zs[:, 2:-2, 2:-2]].reshape(len(Z), -1), 192
    x = ent(Z, A)
    p = capas(jax.random.PRNGKey(semilla), [x.shape[1], 256, 256, sal])
    p, _ = _ajustar(lambda p, x, y: _err(red(p, x), y), p, 3000, 1e-3, 512 if local else 128, (x, y), np.random.default_rng(semilla))
    f, q = jax.jit(lambda x: jnp.round((jnp.clip(red(p, x), -1, 1) + 1) * 2)), ent(Q, B)
    z = np.concatenate([np.asarray(f(q[i:i + 50_000])) for i in range(0, len(q), 50_000)])
    return (z.reshape(-1, 3).astype(int) @ [25, 5, 1]).reshape(-1, N, N)


def correr(t):
    ojo, rng = Ojo(t["ruido"], t["semilla"]), np.random.default_rng(200 + t["semilla"])
    T = tableros(t["n"], (1, 3), rng)
    A = rng.integers(0, 4, len(T))
    Z, Zs = ojo.ver(T, rng), ojo.ver(paso(T, A), rng)
    filas = []
    for cajas in (2, 6, 12):
        Q = tableros(3000, (cajas, cajas), rng)
        B = rng.integers(0, 4, len(Q))
        U = paso(Q, B)
        k = np.flatnonzero((U != Q).any((1, 2)))[:300]       # solo jugadas donde algo cambia
        Q, B, U = Q[k], B[k], U[k]
        zq = ojo.ver(Q, rng)
        met = {("completo", "igual"): lambda: completo(Z, A, Zs, zq, B, 0), ("completo", "parecido"): lambda: completo(Z, A, Zs, zq, B, 64),
               ("partes", "igual"): lambda: por_partes(Z, A, Zs, zq, B, 0), ("partes", "parecido 1"): lambda: por_partes(Z, A, Zs, zq, B, 1),
               ("partes", "parecido 2"): lambda: por_partes(Z, A, Zs, zq, B, 2), ("partes", "parecido 4"): lambda: por_partes(Z, A, Zs, zq, B, 4),
               ("partes", "red"): lambda: red_neuronal(Z, A, Zs, zq, B, True, t["semilla"]), ("completo", "red"): lambda: red_neuronal(Z, A, Zs, zq, B, False, t["semilla"])}
        for (que, regla), f in met.items():
            if regla not in t.get("solo", regla):
                continue
            ok = ojo.tipo[f()] == U[:, 1:-1, 1:-1]
            filas.append({"n": t["n"], "ruido": t["ruido"], "semilla": t["semilla"], "cajas": cajas, "clave": que, "regla": regla,
                          "tablero_ok": round(float(ok.all((1, 2)).mean()), 4), "casilla_ok": round(float(ok.mean()), 5), "simbolos": len(np.unique(Z)), "tipos": ojo.distintos})
    return filas


if __name__ == "__main__":
    prueba = "prueba" in sys.argv
    T = [dict(n=n, ruido=0.2, semilla=s) for s in range(1 if prueba else 5) for n in ((300, 1000) if prueba else (100, 300, 1000, 3000))]
    if not prueba:
        T += [dict(n=1000, ruido=q, semilla=s) for s in range(5) for q in (0.05, 0.1, 0.3, 0.4)]
    guardar("idea7_prueba.csv" if prueba else "idea7_partes.csv", [f for r in paralelo(correr, T, n=2) for f in r])
