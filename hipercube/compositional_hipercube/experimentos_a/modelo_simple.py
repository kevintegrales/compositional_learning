"""Modelo de mundo para A simple, código 100010: compacto, se entrega como vector, regresión, una sola predicción y redondeo.

codificador: imagen -> d números -> cada uno se redondea a uno de L niveles (FSQ)
dinámica:    código + acción -> siguiente código (también redondeado)
Primero aprende a ver (codificador y decodificador) y después a predecir (dinámica), como Latplan. Se entrena una vez y queda
congelado. Ninguna regla de identidad interviene en el entrenamiento.
"""
from functools import partial

import jax
import jax.numpy as jnp
import numpy as np
import optax


def capas(llave, tam):
    ks = jax.random.split(llave, len(tam) - 1)
    return [(jax.random.normal(k, (a, b)) * np.sqrt(2 / a), jnp.zeros(b)) for k, a, b in zip(ks, tam[:-1], tam[1:])]


def red(p, x):
    for w, b in p[:-1]:
        h = x @ w + b
        h = jax.nn.relu((h - h.mean(-1, keepdims=True)) / jnp.sqrt(h.var(-1, keepdims=True) + 1e-4))
        x = x + h if x.shape[-1] == h.shape[-1] else h
    return x @ p[-1][0] + p[-1][1]


def redondear(y, L):
    """y en (-1, 1) -> nivel entero en 0..L-1, con gradiente recto. Devuelve el vector en [-1, 1]."""
    m = (L - 1) / 2
    q = jnp.round(y * m) / m
    return y + jax.lax.stop_gradient(q - y)


def iniciar(llave, n_pix, n_acc, d, ancho=256, parches=1):
    """parches > 1: la imagen se corta en ese número de trozos iguales y cada uno se codifica por separado con la misma red."""
    a, b, c = jax.random.split(llave, 3)
    return {"enc": capas(a, [n_pix // parches, ancho, ancho, d // parches]), "dec": capas(b, [d // parches, ancho, ancho, n_pix // parches]),
            "din": capas(c, [d + n_acc, 2 * ancho, 2 * ancho, 2 * ancho, d])}


def _por_parches(p, x):
    """Aplica la red a cada parche. Con un solo parche es la red normal."""
    n = p[0][0].shape[0]
    y = red(p, x.reshape(*x.shape[:-1], -1, n))
    return y.reshape(*x.shape[:-1], -1)


def crudo(p, x):
    return jnp.tanh(_por_parches(p["enc"], x))


def dibujar(p, z):
    return _por_parches(p["dec"], z)


def codificar(p, x, L):
    return redondear(crudo(p, x), L)


def predecir(p, z, a, L, n_acc):
    y = red(p["din"], jnp.concatenate([z, jax.nn.one_hot(a, n_acc)], -1))      # sin tanh: si no, cuesta llegar a los niveles extremos
    return redondear(jnp.clip(y, -1, 1), L), y


def _err(a, b):
    return jnp.mean(jnp.sum((a - b) ** 2, -1))


def perdida_ver(p, X, X2, L, redondeo=True, borde=1.0):
    """X y X2 son dos tomas ruidosas de la misma escena: con una se dibuja la otra, así el código guarda la escena y no el ruido.
    Además, quedar lejos del borde de redondeo (así el ruido no cambia el código)."""
    y = crudo(p, X)
    Z = redondear(y, L) if redondeo else y
    return _err(dibujar(p, Z), X2) + borde * _err(y, jax.lax.stop_gradient(redondear(y, L)))


def _ajustar(perdida, p, pasos, tasa, lote, datos, rng, tramo=100):
    """Adam sobre lotes al azar de `datos` (tupla de arreglos). Compila tramos de 100 pasos."""
    opt = optax.chain(optax.clip_by_global_norm(1.0), optax.adamw(optax.cosine_decay_schedule(tasa, pasos, 0.02), weight_decay=1e-4))
    datos = tuple(jnp.asarray(x) for x in datos)

    @jax.jit
    def correr(p, est, J, datos):
        def paso(c, j):
            p, est = c
            l, g = jax.value_and_grad(perdida)(p, *(x[j] for x in datos))
            u, est = opt.update(g, est, p)
            return (optax.apply_updates(p, u), est), l
        (p, est), l = jax.lax.scan(paso, (p, est), J)
        return p, est, l.mean()

    est = opt.init(p)
    for _ in range(0, pasos, tramo):
        p, est, l = correr(p, est, rng.integers(0, len(datos[0]), (tramo, lote)), datos)
    return p, float(l)


def entrenar(mundo, d=16, L=5, ruido=0.1, n_trans=200_000, semilla=0, ancho=256, parches=1, borde=1.0, tray=None, pasos_ver=6000,
             pasos_din=6000, tasa=1e-3, redondeo=True):
    """n_trans: cuántas transiciones se observaron. Menos transiciones = modelo con más errores.
    tray: (n, largo) para entrenar solo con n paseos cortos; en ese caso el modelo guarda también esa experiencia."""
    from mundos import paseos, transiciones
    rng = np.random.default_rng(1000 + semilla)
    n_pix = mundo.ver(np.array([0]), rng, 0).shape[-1]
    p = iniciar(jax.random.PRNGKey(semilla), n_pix, mundo.n_acc, d, ancho, parches)
    if tray:
        S, A = paseos(mundo, *tray, rng)
        s, a, t = S[:, :-1].ravel(), A.ravel(), S[:, 1:].ravel()
    else:
        S, A = None, None
        s, a, t = transiciones(mundo, n_trans, rng)
    ver = {k: p[k] for k in ("enc", "dec")}
    e = rng.choice(s, 30_000)
    X, X2 = mundo.ver(e, rng, ruido), mundo.ver(e, rng, ruido)
    ver, l1 = _ajustar(lambda q, x, y: perdida_ver(q, x, y, L, redondeo, borde), ver, pasos_ver, tasa, 128, (X, X2), rng)
    cod = jax.jit(lambda x: codificar(ver, x, L) if redondeo else crudo(ver, x))
    codt = lambda s: np.concatenate([np.asarray(cod(mundo.ver(s[i:i + 5000], rng, ruido))) for i in range(0, len(s), 5000)])
    if not pasos_din:       # solo hace falta el codificador
        return {"p": jax.device_get({**ver, "din": p["din"]}), "d": d, "L": L, "n_acc": mundo.n_acc, "mundo": mundo.nombre, "ruido": ruido, "perdidas": (l1, 0)}
    din, l2 = _ajustar(lambda q, z, a, y: _err(predecir({"din": q}, z, a, L, mundo.n_acc)[1], y), p["din"], pasos_din, tasa, 256,
                       (codt(s), a, codt(t)), rng)
    return {"p": jax.device_get({**ver, "din": din}), "d": d, "L": L, "n_acc": mundo.n_acc, "mundo": mundo.nombre, "ruido": ruido, "perdidas": (l1, l2), "paseos": (S, A)}


class Congelado:
    """El modelo ya entrenado, visto como dos funciones que devuelven códigos enteros (uint8)."""

    def __init__(self, m):
        self.L, self.d, self.n_acc = m["L"], m["d"], m["n_acc"]
        p, L, n = m["p"], m["L"], m["n_acc"]
        k = (L - 1) / 2
        ent = lambda z: jnp.round((z + 1) * k).astype(jnp.uint8)
        self._enc = jax.jit(lambda x: ent(codificar(p, x, L)))
        self._din = jax.jit(lambda c, a: ent(predecir(p, c / k - 1.0, a, L, n)[0]))

    def codigo(self, x):
        return np.asarray(self._enc(x))

    def siguiente(self, c, a, trozo=4096):
        """Predice por trozos de tamaño fijo, para compilar una sola vez."""
        n, out = len(c), []
        for i in range(0, n, trozo):
            cc, aa = c[i:i + trozo], a[i:i + trozo]
            f = trozo - len(cc)
            if f:
                cc, aa = np.pad(cc, ((0, f), (0, 0))), np.pad(aa, (0, f))
            out.append(np.asarray(self._din(cc, aa))[:trozo - f])
        return np.concatenate(out) if out else np.zeros((0, self.d), np.uint8)
