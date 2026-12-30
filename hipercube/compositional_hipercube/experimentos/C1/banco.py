"""El banco: un solo modelo de mundo con seis interruptores. Las piezas son las de rubrica/rubrica.md, en este orden:

    1 capacidad · 2 geometría · 3 pérdida · 4 modos · 5 redondeo · 6 identidad

    from banco import Banco, entrenar
    b = Banco(entrenar("101110", mundo, semilla=0))
    z = b.codigo(imagenes, rng);  z2, premio = b.siguiente(z, acciones, rng)

Todas las combinaciones usan las mismas redes, los mismos datos, los mismos lotes y los mismos pesos iniciales. Las piezas 1 y 5 tocan
el codificador; 2, 3 y 4, solo la dinámica; 6 no toca el modelo: la usa el planificador (planear.py).
"""
import hashlib
import json
import os
import pickle
import sys
from functools import partial
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.append(str(AQUI.parents[1] / "experimentos_a"))

import jax
import jax.numpy as jnp
import numpy as np

from modelo_simple import _ajustar, capas, red
from mundos import MUNDOS, Resbalon

PIEZAS = ("capacidad", "geometria", "perdida", "modos", "redondeo", "identidad")
CODIGO = "84879797be1b166a227cdae8c449a2f6"      # versión de los modelos guardados; cambiarla (por cualquier texto) si se toca el entrenamiento
MOD = Path(os.environ.get("MODELOS_C1", AQUI / "modelos"))      # no se versiona


class ResbalonFijo(Resbalon):
    """Resbalón sin azar: mismo dibujo, mismas monedas y trampas, pero cada paso sale como se pidió."""
    nombre, P_RES = "resbalon_fijo", np.array([1.0, 0.0, 0.0])


MUNDOS = {**MUNDOS, "resbalon_fijo": ResbalonFijo}


def revisar(bits):
    """Acepta solo las 24 combinaciones claras de la rúbrica y explica por qué rechaza las demás."""
    if len(bits) != 6 or set(bits) - {"0", "1"}:
        raise ValueError(f"{bits}: se esperan seis ceros o unos")
    b = [int(x) for x in bits]
    if b[4] and not b[0]:
        raise ValueError(f"{bits}: redondear a pocos niveles ya limita la capacidad; la pieza 1 no se puede apagar con la 5 prendida")
    if b[1] and not b[4]:
        raise ValueError(f"{bits}: marcar una opción exige haber elegido un nivel; la pieza 2 necesita la 5")
    if b[5] and not b[4]:
        raise ValueError(f"{bits}: dos números continuos casi nunca son exactamente iguales; la pieza 6 necesita la 5")
    return b


CLARAS = []
for _i in range(64):
    try:
        revisar(f"{_i:06b}")
        CLARAS.append(f"{_i:06b}")
    except ValueError:
        pass


# ---------- las piezas ----------

def redondear(y, L):
    """Al nivel más cercano entre L repartidos en [-1, 1], con gradiente recto. Con L impar es el de modelo_simple."""
    m, s = (L - 1) / 2, 0.0 if L % 2 else 0.5
    q = (jnp.round(y * m - s) + s) / m
    return y + jax.lax.stop_gradient(q - y)


def canal(y, llave, b1, b5, L):
    """Lo que sale del codificador o de la dinámica pasa por aquí. Ruido uniforme de ancho 2/(L-1) sobre un número en [-1, 1]:
    a lo sumo log2(L) bits, lo mismo que L niveles."""
    if b5:
        return redondear(y, L)
    if b1:
        return y + jax.random.uniform(llave, y.shape, minval=-1.0, maxval=1.0) / (L - 1)
    return y


def entrada(z, b2, L):
    """Cómo recibe el código la red siguiente. Las dos formas tienen d*L números, para que la red sea del mismo tamaño."""
    if b2:
        x = jax.nn.one_hot(jnp.round((z + 1) * (L - 1) / 2).astype(int), L)
    else:
        x = jnp.repeat(z[..., None], L, -1) / np.sqrt(L)
    return x.reshape(*z.shape[:-1], -1)


def casilleros(y, L):
    """Un número como probabilidades sobre los L niveles. Si es justo un nivel, queda todo en él; si no, se reparte entre sus dos vecinos."""
    u = (jnp.clip(y, -1, 1) + 1) * (L - 1) / 2
    return jnp.maximum(0, 1 - jnp.abs(u[..., None] - jnp.arange(L)))


def _norma(h):
    return jax.nn.relu((h - h.mean(-1, keepdims=True)) / jnp.sqrt(h.var(-1, keepdims=True) + 1e-4))


def _tronco(p, x, M):
    """Devuelve la salida (n, M, d, L) y el peso de cada alternativa (n, M). M = 1 usa solo la primera."""
    for w, b in p["tronco"]:
        h = _norma(x @ w + b)
        x = x + h if x.shape[-1] == h.shape[-1] else h
    h = x[:, None] + _norma((x @ p["W"])[:, None] + p["alt"][:M])
    o = h @ p["sal"][0] + p["sal"][1]
    return o, jax.nn.log_softmax((x @ p["pi"])[:, :M])


def _numero(o, b3, L):
    """De la salida de la red a un número por casilla."""
    if b3:
        return (jax.nn.softmax(o) * jnp.linspace(-1, 1, L)).sum(-1)
    return o.sum(-1) / np.sqrt(L)


def perdida_estado(p, x, y, b3, M, d, L):
    """-log de la mezcla. Con una alternativa queda exactamente el error cuadrático (pieza 3 apagada) o la entropía cruzada (prendida)."""
    o, pi = _tronco(p, x, M)
    o = o.reshape(len(x), M, d, L)
    if b3:
        e, t = -(casilleros(y, L)[:, None] * jax.nn.log_softmax(o)).sum((-1, -2)), 1.0
    else:
        e, t = ((_numero(o, 0, L) - y[:, None]) ** 2).sum(-1), 2.0 / (L - 1) ** 2      # t = 2 sigma^2, sigma = media separación entre niveles
    return -t * jax.nn.logsumexp(pi - e / t, -1).mean()


def objetivo(y, b3, b5, L, semilla):
    """Lo que la dinámica debe acertar. Si se clasifica sin redondear, el número cae entre dos casilleros y se sortea uno: en promedio es el
    mismo número. Repartirlo entre los dos (lo habitual) anulaba la pieza 4: la mezcla siempre terminaba usando una sola alternativa."""
    if b5 or not b3:
        return y
    u = (np.clip(y, -1, 1) + 1) * (L - 1) / 2
    return np.float32(np.floor(u + np.random.default_rng(6000 + semilla).random(u.shape)) * 2 / (L - 1) - 1)


def perdida_total(bits, M, d, L, nA):
    """Lo que se minimiza al entrenar la dinámica: estado siguiente más premio."""
    _, b2, b3, b4, _, _ = revisar(bits)

    def f(p, z, a, y, r, obj):
        x = entrada(z, b2, L)
        est = perdida_estado(p, jnp.concatenate([x, jax.nn.one_hot(a, nA)], -1), obj, b3, M if b4 else 1, d, L)
        return est - jnp.mean(jnp.sum(r * jax.nn.log_softmax(_premio(p, x, entrada(y, b2, L))), -1))
    return f


def _premio(p, x, x2):
    return red(p["premio"], jnp.concatenate([x, x2], -1))


# ---------- entrenar ----------

def _guardado(partes, hacer):
    MOD.mkdir(parents=True, exist_ok=True)
    k = json.dumps([CODIGO, partes], sort_keys=True)
    f = MOD / (hashlib.md5(k.encode()).hexdigest()[:16] + ".pkl")
    if not f.exists():
        t = f.with_suffix(f".{os.getpid()}")
        t.write_bytes(pickle.dumps(hacer()))
        t.replace(f)
    return pickle.loads(f.read_bytes())


def huella(x):
    return hashlib.md5(b"".join(np.asarray(a).tobytes() for a in jax.tree.leaves(x))).hexdigest()[:10]


def datos(mundo, n_trans, semilla):
    from mundos import transiciones
    rng = np.random.default_rng(1000 + semilla)
    if hasattr(mundo, "paso_r"):
        s, a = rng.choice(mundo.inicios, n_trans), rng.integers(0, mundo.n_acc, n_trans)
        t, r = mundo.paso_r(s, a, rng)
    else:
        s, a, t = transiciones(mundo, n_trans, rng)
        r = np.zeros(n_trans, np.float32)
    return s, a, t, r, rng


def _codificador(b1, b5, mundo, d, L, ruido, n_trans, semilla, ancho, pasos, tasa, borde):
    s, _, _, _, rng = datos(mundo, n_trans, semilla)
    n_pix = mundo.ver(np.array([0]), rng, 0).shape[-1]
    a, b, _ = jax.random.split(jax.random.PRNGKey(semilla), 3)
    p = {"enc": capas(a, [n_pix, ancho, ancho, d]), "dec": capas(b, [d, ancho, ancho, n_pix])}
    e = rng.choice(s, 30_000)
    X, X2 = mundo.ver(e, rng, ruido), mundo.ver(e, rng, ruido)
    err = lambda u, v: jnp.mean(jnp.sum((u - v) ** 2, -1))

    def perdida(borde, q, x, x2, *k):
        y = jnp.tanh(red(q["enc"], x))
        z = canal(y, jax.random.wrap_key_data(k[0][0]) if k else None, b1, b5, L)
        return err(red(q["dec"], z), x2) + (borde * err(y, jax.lax.stop_gradient(redondear(y, L))) if b5 else 0.0)
    extra = (np.random.default_rng(5000 + semilla).integers(0, 2 ** 32, (30_000, 2), dtype=np.uint32),) if b1 and not b5 else ()
    for w in borde:       # primero dibujar bien; después alejarse de los bordes entre niveles (al revés, el código se empobrece)
        p, l = _ajustar(partial(perdida, w), p, pasos // len(borde), tasa, 128, (X, X2, *extra), rng)
    return {"p": jax.device_get(p), "perdida": l, "datos": huella((X, X2))}


def entrenar(bits, mundo, d=32, L=8, M=8, ruido=0.2, n_trans=200_000, semilla=0, ancho=256, ancho_din=256, pasos_ver=16_000, pasos_din=12_000,
             tasa=1e-3, borde=(0.0, 10.0)):
    """El último interruptor no se usa al entrenar: '101110' y '101111' devuelven el mismo modelo."""
    b1, b2, b3, b4, b5, _ = revisar(bits)
    kw = dict(d=d, L=L, ruido=ruido, n_trans=n_trans, semilla=semilla, ancho=ancho)
    kv = dict(pasos=pasos_ver, tasa=tasa, borde=borde)
    ver = _guardado(["ver", b1, b5, mundo.nombre, kw, kv], lambda: _codificador(b1, b5, mundo, **kw, **kv))

    def hacer():
        import time
        s, a, t, r, _ = datos(mundo, n_trans, semilla)
        rng = np.random.default_rng(2000 + semilla)
        cod = _codigo(ver["p"]["enc"], b1, b5, L)
        codt = lambda s: np.concatenate([cod(mundo.ver(s[i:i + 5000], rng, ruido), rng) for i in range(0, len(s), 5000)])
        z, z2 = codt(s), codt(t)
        nA, H, D = mundo.n_acc, ancho_din, d * L
        valores = np.unique(mundo.rec) if hasattr(mundo, "rec") else np.zeros(1, np.float32)
        k = jax.random.split(jax.random.PRNGKey(7000 + semilla), 7)
        n = lambda k, *f, e: jax.random.normal(k, f) * np.sqrt(2 / e)
        p = {"tronco": capas(k[0], [D + nA, H, H, H]), "W": n(k[1], H, H, e=H), "alt": jax.random.normal(k[2], (M, H)),
             "sal": (n(k[3], H, D, e=H), jnp.zeros(D)), "pi": n(k[4], H, M, e=H) * 0.1, "premio": capas(k[5], [2 * D, 64, len(valores)])}
        ini = huella(p)
        rk = (r[:, None] == valores[None]).astype(np.float32)

        lotes = np.random.default_rng(3000 + semilla)
        t0 = time.process_time()
        p, l = _ajustar(perdida_total(bits, M, d, L, nA), p, pasos_din, tasa, 256, (z, a, z2, rk, objetivo(z2, b3, b5, L, semilla)), lotes)
        usados = sum(np.size(x) for x in jax.tree.leaves(p)) - (0 if b4 else (M - 1) * H + H * M)
        return {"din": jax.device_get(p), "valores": valores.astype(np.float32), "perdida_din": l, "seg_din": time.process_time() - t0,
                "huellas": {"mundo": huella((s, a, t, r)), "codigos": huella((z, z2)), "inicio": ini, "lotes": huella(lotes.integers(0, 2 ** 31, 4))},
                "parametros": usados}
    din = _guardado(["din", b1, b2, b3, b4, b5, mundo.nombre, kw, kv, dict(M=M, H=ancho_din, pasos=pasos_din), *(["sorteo"] if b3 and not b5 else [])], hacer)
    return {**din, "enc": ver["p"]["enc"], "perdida_ver": ver["perdida"], "bits": bits, "d": d, "L": L, "M": M, "n_acc": mundo.n_acc, "ruido": ruido,
            "mundo": mundo.nombre, "semilla": semilla, "huellas": {**din["huellas"], "codificador": huella(ver["p"]), "datos_ver": ver["datos"]}}


# ---------- usar ----------

def _exacto(z, b5, L):
    """Con redondeo, cada nivel es siempre el mismo número, bit a bit."""
    return jnp.linspace(-1, 1, L)[jnp.round((z + 1) * (L - 1) / 2).astype(int)] if b5 else z


def _codigo(enc, b1, b5, L):
    f = jax.jit(lambda x, k: _exacto(canal(jnp.tanh(red(enc, x)), k, b1, b5, L), b5, L))
    return lambda x, rng: np.asarray(f(x, jax.random.PRNGKey(int(rng.integers(2 ** 31)))), np.float32)


class Banco:
    """El modelo ya entrenado. Los códigos son números en [-1, 1] (o un poco más allá si hay ruido)."""

    def __init__(self, m):
        self.m, self.bits, self.d, self.L, self.n_acc = m, m["bits"], m["d"], m["L"], m["n_acc"]
        b1, b2, b3, b4, b5, self.identidad = revisar(m["bits"])
        self.ramas = bool(b4)
        L, d, nA, n_alt, val = self.L, self.d, self.n_acc, m["M"] if b4 else 1, m["valores"]
        self.entra = lambda z: entrada(z, b2, L)                              # lo que recibe la red siguiente
        self.perdida = lambda *x: float(perdida_total(self.bits, m["M"], d, L, nA)(m["din"], *x))
        self.codigo = _codigo(m["enc"], b1, b5, L)

        @jax.jit
        def paso(p, z, a, llave):
            k1, k2 = jax.random.split(llave)
            x = self.entra(z)
            o, pi = _tronco(p, jnp.concatenate([x, jax.nn.one_hot(a, nA)], -1), n_alt)
            j = jax.random.categorical(k1, pi) if b4 else jnp.zeros(len(z), int)
            o = o.reshape(len(z), n_alt, d, L)[jnp.arange(len(z)), j]
            if b3 and b5:
                y = jnp.linspace(-1, 1, L)[o.argmax(-1)]
            else:
                y = canal(jnp.clip(_numero(o, b3, L), -1, 1), k2, b1, b5, L)
            y = _exacto(y, b5, L)
            return y, jax.nn.softmax(_premio(p, x, self.entra(y))) @ val
        self._paso, self._p = paso, jax.device_put(m["din"])

    def siguiente(self, z, a, rng, trozo=4096):
        """Predice por trozos de tamaño fijo, para compilar una sola vez (trozos chicos y grandes)."""
        Z, R, i = [], [], 0
        while i < len(z):
            t = trozo if len(z) - i > 512 else 512
            zz, aa = z[i:i + t], a[i:i + t]
            f = t - len(zz)
            y, r = self._paso(self._p, np.pad(zz, ((0, f), (0, 0))), np.pad(aa, (0, f)), jax.random.PRNGKey(int(rng.integers(2 ** 31))))
            Z.append(np.asarray(y, np.float32)[:t - f]), R.append(np.asarray(r)[:t - f])
            i += t
        return np.concatenate(Z), np.concatenate(R)
