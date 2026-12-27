"""Modelo de mundo para A complejo, código 111110: compacto, one-hot, entropía cruzada, varias alternativas (se muestrea) y redondeo.

codificador: imagen -> G preguntas de opción múltiple con K respuestas cada una (como DreamerV2, en pequeño)
dinámica:    código + acción -> probabilidad de cada respuesta siguiente, una pregunta tras otra. Cada pregunta mira las respuestas
             anteriores; si se sortearan por separado, saldrían mezclas de resultados que no existen.
recompensa:  código + código siguiente -> premio
Primero aprende a ver y después a predecir. Se entrena una vez y queda congelado. Ninguna regla de identidad interviene aquí.
No hay memoria continua (la h de Dreamer): dos códigos iguales podrían esconder memorias distintas y la igualdad perdería sentido.
"""
import jax
import jax.numpy as jnp
import numba as nb
import numpy as np

from modelo_simple import _ajustar, capas, red
from reglas import _clave

ANCHO, CAB = 128, 32   # tamaño de la dinámica: pequeño para que muestrear sea rápido


def _logits(p, x, G, K):
    return red(p["enc"], x).reshape(*x.shape[:-1], G, K)


def perdida_ver(p, X, llave, G, K, w_ent):
    """Reconstruir desde una muestra del código. `w_ent` empuja a respuestas seguras: así el ruido cambia menos el código."""
    lg = _logits(p, X, G, K)
    q = jax.nn.softmax(lg)
    z = jax.nn.one_hot(jax.random.categorical(jax.random.wrap_key_data(llave[0].astype(jnp.uint32)), lg), K)
    z = z + q - jax.lax.stop_gradient(q)
    rec = jnp.mean(jnp.sum((red(p["dec"], z.reshape(len(X), -1)) - X) ** 2, -1))
    return rec + w_ent * jnp.mean(-jnp.sum(q * jax.nn.log_softmax(lg), (-1, -2)))


def _pred(p, z, a, zs, G, K):
    """Logits de cada pregunta del código siguiente, viendo las respuestas anteriores (zs en one-hot)."""
    h = jax.nn.relu(jnp.concatenate([z.reshape(len(z), -1), jax.nn.one_hot(a, p["W0"].shape[0] - G * K)], -1) @ p["W0"] + p["b0"])
    h = jax.nn.relu(h @ p["W1"] + p["b1"])
    masc = jnp.tril(jnp.ones((G, G)), -1)                         # la pregunta g solo ve las anteriores
    u = jnp.einsum("bi,gih->bgh", h, p["Wh"]) + jnp.einsum("bjk,gjkh,gj->bgh", zs, p["Wp"], masc) + p["bh"]
    return jnp.einsum("bgh,ghk->bgk", jax.nn.relu(u), p["Wo"]) + p["bo"]


def _premio(p, z, zs):
    h = jax.nn.relu(jnp.concatenate([z.reshape(len(z), -1), zs.reshape(len(z), -1)], -1) @ p["R0"] + p["c0"])
    return h @ p["R1"] + p["c1"]


def perdida_din(p, z, a, zs, r, G, K):
    """Entropía cruzada: que el código que de verdad siguió sea probable, y que el premio también."""
    Z, S = jax.nn.one_hot(z, K), jax.nn.one_hot(zs, K)
    ce = -jnp.mean(jnp.sum(S * jax.nn.log_softmax(_pred(p, Z, a, S, G, K)), (-1, -2)))
    return ce - jnp.mean(jnp.sum(r * jax.nn.log_softmax(_premio(p, Z, S)), -1))


def entrenar(mundo, G=8, K=8, ruido=0.2, n_trans=200_000, semilla=0, ancho=256, pasos_ver=4000, pasos_din=12000, tasa=1e-3, w_ent=0.3):
    rng = np.random.default_rng(1000 + semilla)
    n_pix, nA = mundo.imgs.shape[1], mundo.n_acc
    ks = jax.random.split(jax.random.PRNGKey(semilla), 12)
    ini = lambda k, *f, e=None: jax.random.normal(k, f) * np.sqrt(2 / (e or f[-2]))
    valores = np.unique(mundo.rec)
    s, a = rng.choice(mundo.inicios, n_trans), rng.integers(0, nA, n_trans)
    t, r = mundo.paso_r(s, a, rng)

    ver = {"enc": capas(ks[0], [n_pix, ancho, ancho, G * K]), "dec": capas(ks[1], [G * K, ancho, ancho, n_pix])}
    X = mundo.ver(rng.choice(s, 30_000), rng, ruido)
    semillas = rng.integers(0, 2 ** 31, (30_000, 2))
    for w in (0.0, w_ent):        # primero dibujar bien; después volver seguras las respuestas (al revés, el código colapsa)
        ver, l1 = _ajustar(lambda q, x, k: perdida_ver(q, x, k, G, K, w), ver, pasos_ver // 2, tasa, 128, (X, semillas), rng)
    cod = jax.jit(lambda x: jnp.argmax(_logits(ver, x, G, K), -1).astype(jnp.uint8))
    codt = lambda s: np.concatenate([np.asarray(cod(mundo.ver(s[i:i + 5000], rng, ruido))) for i in range(0, len(s), 5000)])
    d = G * K
    din = {"W0": ini(ks[2], d + nA, ANCHO, e=G + 1), "b0": jnp.zeros(ANCHO), "W1": ini(ks[3], ANCHO, ANCHO), "b1": jnp.zeros(ANCHO),
           "Wh": ini(ks[4], G, ANCHO, CAB), "Wp": ini(ks[5], G, G, K, CAB, e=G), "bh": jnp.zeros((G, CAB)),
           "Wo": ini(ks[6], G, CAB, K) * 0.1, "bo": jnp.zeros((G, K)),
           "R0": ini(ks[7], 2 * d, 64, e=2 * G), "c0": jnp.zeros(64), "R1": ini(ks[8], 64, len(valores)) * 0.1, "c1": jnp.zeros(len(valores))}
    r1 = (r[:, None] == valores[None]).astype(np.float32)
    din, l2 = _ajustar(lambda q, z, a, y, r: perdida_din(q, z, a, y, r, G, K), din, pasos_din, tasa, 256, (codt(s), a, codt(t), r1), rng)
    return {"p": jax.device_get({**ver, **din}), "G": G, "K": K, "n_acc": nA, "valores": valores.astype(np.float32), "ruido": ruido,
            "mundo": mundo.nombre, "perdidas": (l1, l2)}


# ---------- El modelo congelado: muestrear en numba, un hilo, unos microsegundos por paso ----------

@nb.njit(cache=True, fastmath=True, inline="always")
def _mas(y, w, x):
    for j in range(y.shape[0]):
        y[j] += w * x[j]


@nb.njit(cache=True, fastmath=True)
def muestrear(P, z, a, sale):
    """Sortea el código siguiente en `sale` y devuelve la recompensa esperada."""
    W0, b0, W1, b1, Wh, Wp, bh, Wo, bo, R0, c0, R1, c1, val = P
    G, K, H, C = len(z), bo.shape[1], len(b1), bh.shape[1]
    uno = np.float32(1)
    h, h2, u, lg = b0.copy(), b1.copy(), np.empty(C, np.float32), np.empty(K, np.float32)
    _mas(h, uno, W0[G * K + a])
    for g in range(G):
        _mas(h, uno, W0[g * K + z[g]])
    for i in range(H):
        if h[i] > 0:
            _mas(h2, h[i], W1[i])
    for g in range(G):
        u[:] = bh[g]
        for i in range(H):
            if h2[i] > 0:
                _mas(u, h2[i], Wh[g, i])
        for j in range(g):
            _mas(u, uno, Wp[g, j, sale[j]])
        lg[:] = bo[g]
        for c in range(C):
            if u[c] > 0:
                _mas(lg, u[c], Wo[g, c])
        m, t = lg.max(), np.float32(0)
        for k in range(K):
            lg[k] = np.exp(lg[k] - m)
            t += lg[k]
        x, k = np.random.random() * t, 0
        while k < K - 1 and x >= lg[k]:
            x -= lg[k]
            k += 1
        sale[g] = k
    f, o = c0.copy(), c1.copy()
    for g in range(G):
        _mas(f, uno, R0[g * K + z[g]])
        _mas(f, uno, R0[(G + g) * K + sale[g]])
    for i in range(len(f)):
        if f[i] > 0:
            _mas(o, f[i], R1[i])
    m, t, e = o.max(), 0.0, 0.0
    for i in range(len(o)):
        w = np.exp(o[i] - m)
        t += w
        e += w * val[i]
    return e / t


@nb.njit(cache=True)
def sembrar(s):
    np.random.seed(s)


@nb.njit(cache=True)
def muestras(P, z, a, n):
    S, r = np.empty((n, len(z)), np.uint8), np.empty(n, np.float32)
    for i in range(n):
        r[i] = muestrear(P, z, a, S[i])
    return S, r


class Congelado:
    def __init__(self, m, mundo):
        p = m["p"]
        self.G, self.K, self.n_acc, self.ruido = m["G"], m["K"], m["n_acc"], m["ruido"]
        self.P = tuple(np.ascontiguousarray(p[k], np.float32) for k in ("W0", "b0", "W1", "b1", "Wh", "Wp", "bh", "Wo", "bo", "R0", "c0", "R1", "c1")) + (m["valores"],)
        self._enc = [(np.asarray(w), np.asarray(b)) for w, b in p["enc"]]
        self.mundo = mundo
        # solo para medir: el código limpio de cada estado real
        self.canon = self.codigo(mundo.ver(mundo.inicios, None, 0))

    def codigo(self, x):
        for w, b in self._enc[:-1]:
            h = x @ w + b
            h = np.maximum((h - h.mean(-1, keepdims=True)) / np.sqrt(h.var(-1, keepdims=True) + 1e-4), 0)
            x = x + h if x.shape[-1] == h.shape[-1] else h
        return (x @ self._enc[-1][0] + self._enc[-1][1]).reshape(len(x), self.G, self.K).argmax(-1).astype(np.uint8)

    def mirar(self, s, rng):
        return self.codigo(self.mundo.ver(np.atleast_1d(s), rng, self.ruido))


@nb.njit(cache=True)
def real_de(canon, c):
    """A qué estado real se parece más un código (posición en `canon`). Solo para medir errores."""
    m, w = 1 << 30, -1
    for i in range(len(canon)):
        s = 0
        for j in range(len(c)):
            s += canon[i, j] != c[j]
            if s >= m:
                break
        if s < m:
            m, w = s, i
            if s == 0:
                break
    return w


def calidad(c, rng, n=60, m=300):
    """Estabilidad del código, códigos distintos y distancia (variación total) entre los resultados imaginados y los reales."""
    M = c.mundo
    s = rng.choice(M.inicios, 3000)
    z = c.mirar(s, rng)
    pos = {int(e): i for i, e in enumerate(M.inicios)}
    vt, invent, premio = [], [], []
    for s0 in rng.choice(M.inicios, n):
        a = int(rng.integers(M.n_acc))
        S, r = muestras(c.P, c.mirar(s0, rng)[0], a, m)
        dm = np.array([(c.canon != x).sum(1).min() for x in S])
        im = np.bincount([real_de(c.canon, x) for x in S], minlength=len(c.canon)) / m
        re = np.zeros(len(c.canon))
        for k in range(3):
            re[pos[int(M.tri[s0, a, k])]] += M.P_RES[k]
        vt.append(np.abs(im - re).sum() / 2)
        invent.append((dm > 0).mean())
        premio.append(abs(r.mean() - (M.rec[s0, a] * M.P_RES).sum()))
    D = (c.canon[:, None] != c.canon[None]).sum(-1) + 99 * np.eye(len(c.canon), dtype=int)
    return {"estable": float((z == c.mirar(s, rng)).all(1).mean()), "unicos": len(np.unique(c.canon, axis=0)) / len(c.canon),
            "vecino_1": float((D.min(1) <= 1).mean()), "dist_vt": float(np.mean(vt)), "no_canonico": float(np.mean(invent)), "err_premio": float(np.mean(premio))}
