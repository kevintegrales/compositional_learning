"""Modelo 2, Enfoque (100100): completar una cara; el ruido del código baja con la edad."""
from comun import *
D, PASOS = 16, 12000
P = jnp.array([[.6, .05, .25, .1], [.05, .6, .1, .25]])  # P(boca | cejas): sonrisa, triste, abierta, recta
yy, xx = jnp.mgrid[0:8, 0:16].astype(float)

def boca(tipo, cx, ancho, alto):
    u = (xx - cx) / ancho; dentro = jax.nn.sigmoid(6 * (1.05 - jnp.abs(u)) * ancho / 3)
    curva = jnp.stack([4 + alto * (1 - 2 * u ** 2), 4 - alto * (1 - 2 * u ** 2), yy * 0, yy * 0 + 4])[tipo]
    linea = jnp.exp(-((yy - curva) / .6) ** 2) * dentro
    r = jnp.sqrt((u * 1.6) ** 2 + ((yy - 4) / (alto + 1)) ** 2); aro = jnp.exp(-((r - 1) / .3) ** 2)
    return jnp.where(tipo == 2, aro, linea)
def arriba(ceja, cx, sep):
    ojos = sum(jnp.exp(-(((xx - cx - s * sep) / 1.) ** 2 + ((yy - 5) / 1.) ** 2)) for s in (-1, 1))
    inc = jnp.where(ceja == 0, 1., -1.) * .5
    cejas = sum(jnp.exp(-((yy - 2 - inc * s * (xx - cx - s * sep) / 1.5) / .5) ** 2) * (jnp.abs(xx - cx - s * sep) < 2) for s in (-1, 1))
    return ojos + cejas
def caras(k, ceja):
    n = ceja.shape[0]; a, b, c, d, e, f = jax.random.split(k, 6)
    cx = jax.random.uniform(a, (n,), minval=6.5, maxval=8.5); sep = jax.random.uniform(b, (n,), minval=2.5, maxval=3.5)
    t = jax.random.categorical(c, jnp.log(P[ceja])); an = jax.random.uniform(d, (n,), minval=2.5, maxval=4.5); al = jax.random.uniform(e, (n,), minval=1., maxval=2.)
    s = jax.vmap(arriba)(ceja, cx, sep).reshape(n, -1); i = jax.vmap(boca)(t, cx, an, al).reshape(n, -1)
    return s + .03 * jax.random.normal(f, s.shape), i, t
_g = jnp.stack(jnp.meshgrid(jnp.linspace(6.5, 8.5, 7), jnp.linspace(2.5, 4.5, 6), jnp.linspace(1, 2, 5), indexing="ij"), -1).reshape(-1, 3)
PLANT = jnp.stack([jax.vmap(lambda g: boca(t, *g))(_g).reshape(len(_g), -1) for t in range(4)])

def correr(semilla):
    k0 = jax.random.PRNGKey(semilla); filas = []
    for version, ini, fin, una in [("100100_crece", 1.0, .1, 0), ("100100_adulto", .1, .1, 0), ("000100", 0., 0., 0), ("100000", .1, .1, 1)]:
        ka, kb, kc, kd, ke = jax.random.split(k0, 5)
        p = {"e": mlp_ini(ka, [256, 128, D]), "d": mlp_ini(kb, [D, 128, 128]), "f": mlp_ini(kc, [128 + D + 3, 256, 256, D])}
        def flecha(p, z, s, t): return mlp(p["f"], jnp.concatenate([s, z, t[:, None], jnp.sin(3 * t)[:, None], jnp.cos(3 * t)[:, None]], -1))
        def perd(p, k, av):
            a, b, c, d, e = jax.random.split(k, 5); n = 128
            s, i, _ = caras(a, jax.random.randint(b, (n,), 0, 2))
            sig = fin + (ini - fin) * jnp.clip(1 - av / .6, 0, 1)
            z = jnp.tanh(mlp(p["e"], jnp.concatenate([s, i], 1))) + sig * jax.random.normal(c, (n, D))
            rec = ((mlp(p["d"], z) - i) ** 2).sum(-1).mean(); y = jax.lax.stop_gradient(z)
            if una: return rec + ((flecha(p, y * 0, s, jnp.zeros(n)) - y) ** 2).mean()
            r = jax.random.normal(d, y.shape); t = jax.random.uniform(e, (n,))
            return rec + ((flecha(p, (1 - t[:, None]) * r + t[:, None] * y, s, t) - (y - r)) ** 2).mean()
        p = entrenar(perd, p, kd, PASOS, 1e-3)
        @jax.jit
        def medir(k):
            sal = []
            for c in (0, 1):
                a, b, d = jax.random.split(jax.random.fold_in(k, c), 3); n = 512
                s, i, t = caras(a, jnp.full(n, c))
                if una: z = flecha(p, jnp.zeros((n, D)), s, jnp.zeros(n))
                else:
                    z = jax.random.normal(b, (n, D))
                    for q in range(40): z = z + flecha(p, z, s, jnp.full(n, (q + .5) / 40)) / 40
                g = mlp(p["d"], z); dist = lambda u, v: jnp.sqrt(((u[:, None] - v[None]) ** 2).sum(-1) + 1e-9)
                _, i2, _ = caras(d, jnp.full(n, c))
                en = 2 * dist(g, i).mean() - dist(g, g).mean() - dist(i, i2).mean()
                m = ((g[:, None, None] - PLANT[None]) ** 2).sum(-1).min(-1); tipo = m.argmin(-1); fr = jax.nn.one_hot(tipo, 4).mean(0)
                sal.append(jnp.array([en, (m.min(-1) < 1.5).mean(), jnp.abs(fr - P[c]).sum() / 2]))
            return jnp.stack(sal).mean(0)
        e, ok, tv = medir(jax.random.PRNGKey(semilla + 5000))
        filas.append(dict(semilla=semilla, version=version, energia=float(e), bien_formadas=float(ok), error_proporcion=float(tv)))
    return filas
if __name__ == "__main__": principal("m2", correr)
