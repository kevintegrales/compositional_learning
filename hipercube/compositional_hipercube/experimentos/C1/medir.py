"""Qué tan bien imagina un modelo: distancia entre lo imaginado y lo real tras 1, 5 y 10 pasos (0 = igual, 1 = nada en común)."""
import numpy as np


def cercano(canon, Y):
    """Estado real cuyo código limpio está más cerca (suma de diferencias). Solo para medir."""
    out = np.empty(len(Y), np.int64)
    for i in range(0, len(Y), 2000):
        out[i:i + 2000] = np.abs(Y[i:i + 2000, None] - canon[None]).sum(-1).argmin(1)
    return out


def canonicos(c, m, rng):
    return np.mean([c.codigo(m.ver(m.inicios, None, 0), rng) for _ in range(1 if c.m["bits"][4] == "1" else 16)], 0)


def imaginar(c, m, semilla=0, n=60, muestras=200, pasos=(1, 5, 10), ruido=0.2):
    rng = np.random.default_rng(900 + semilla)
    canon, pos = canonicos(c, m, rng), {int(e): i for i, e in enumerate(m.inicios)}
    s0, acc = rng.choice(m.inicios, n), rng.integers(0, m.n_acc, (n, max(pasos)))
    N = len(m.inicios)
    real = np.zeros((n, N))
    real[np.arange(n), [pos[int(s)] for s in s0]] = 1
    mov = np.vectorize(lambda s: pos.get(int(s), 0))(m.tri[m.inicios])      # (N, acciones, 3)
    z = np.repeat(c.codigo(m.ver(s0, rng, ruido), rng), muestras, 0)
    quieto = real.copy()
    out = {}
    for k in range(1, max(pasos) + 1):
        z, _ = c.siguiente(z, np.repeat(acc[:, k - 1], muestras), rng)
        nuevo = np.zeros_like(real)
        for i in range(n):
            for j, p in enumerate(m.P_RES):
                np.add.at(nuevo[i], mov[:, acc[i, k - 1], j], real[i] * p)
        real = nuevo
        if k in pasos:
            im = np.zeros_like(real)
            np.add.at(im, (np.repeat(np.arange(n), muestras), cercano(canon, z)), 1 / muestras)
            out[f"dist_{k}"] = float(np.abs(im - real).sum(1).mean() / 2)
            if k == 1:
                out["dist_quieto"] = float(np.abs(quieto - real).sum(1).mean() / 2)
    s = rng.choice(m.inicios, 3000)
    a, b = (cercano(canon, c.codigo(m.ver(s, rng, ruido), rng)) for _ in range(2))
    out["reconoce_real"] = float((m.inicios[a] == s).mean())
    out["estable"] = float((c.codigo(m.ver(s, rng, ruido), rng) == c.codigo(m.ver(s, rng, ruido), rng)).all(1).mean())
    return out
