"""Enfoque en mundos difíciles: caras de 24x24, ocho bocas, cuatro cejas, y con pocos ejemplos."""
from comun import *
from comun_dificil import *
D, PASOS, A = 32, 20000, 24
NIVELES = {"8bocas": 0, "8bocas_600": 600}
P = jnp.array([[.3, .0, .2, .1, .2, .0, .1, .1], [.0, .3, .1, .2, .0, .2, .1, .1], [.1, .1, .1, .1, .1, .1, .3, .1], [.05, .05, .3, .3, .05, .05, .05, .15]])
yy, xx = jnp.mgrid[0:12, 0:A].astype(float)
def boca(t, cx, an, al):  # sonrisa, triste, abierta, recta, media sonrisa, media triste, ondulada, dientes
    u = (xx - cx) / an; den = jax.nn.sigmoid(6 * (1.05 - jnp.abs(u)) * an / 3); c = 1 - 2 * u ** 2
    cur = jnp.stack([6 + al * c, 6 - al * c, yy * 0, yy * 0 + 6, 6 - al * u, 6 + al * u, 6 + al * jnp.sin(4 * u), yy * 0])[t]
    lin = jnp.exp(-((yy - cur) / .7) ** 2) * den; r = jnp.sqrt((u * 1.5) ** 2 + ((yy - 6) / (al + 1.3)) ** 2); aro = jnp.exp(-((r - 1) / .28) ** 2)
    die = jnp.exp(-((jnp.abs(yy - 6) - al * .8 - .6) / .6) ** 2) * den
    return jnp.where(t == 2, aro, jnp.where(t == 7, die, lin))
def arriba(ce, cx, sep):
    ojos = sum(jnp.exp(-(((xx - cx - s * sep) / 1.4) ** 2 + ((yy - 8) / 1.4) ** 2)) for s in (-1, 1)); inc = jnp.array([.6, -.6, 0., 0.])[ce]; alt = jnp.array([3., 3., 1.5, 4.5])[ce]
    return ojos + sum(jnp.exp(-((yy - alt - inc * s * (xx - cx - s * sep)) / .6) ** 2) * (jnp.abs(xx - cx - s * sep) < 3) for s in (-1, 1))
def caras(k, ce):
    n = ce.shape[0]; a, b, c, d, e, f = jax.random.split(k, 6); U = lambda k, l, h: jax.random.uniform(k, (n,), minval=l, maxval=h)
    cx = U(a, 10., 13.); t = jax.random.categorical(c, jnp.log(P[ce] + 1e-9)); s = jax.vmap(arriba)(ce, cx, U(b, 3.5, 5.)).reshape(n, -1)
    return s + .03 * jax.random.normal(f, s.shape), jax.vmap(boca)(t, cx, U(d, 4., 6.5), U(e, 1.2, 2.6)).reshape(n, -1), t
_g = jnp.stack(jnp.meshgrid(jnp.linspace(10, 13, 9), jnp.linspace(4, 6.5, 6), jnp.linspace(1.2, 2.6, 6), indexing="ij"), -1).reshape(-1, 3)
PLANT = jnp.stack([jax.vmap(lambda g: boca(t, *g))(_g).reshape(len(_g), -1) for t in range(8)]); M = A * 12
def correr(semilla, nivel):
    ND = NIVELES[nivel]; k0 = jax.random.PRNGKey(semilla)
    if ND: kk = jax.random.split(jax.random.fold_in(k0, 77)); S0, I0, _ = caras(kk[0], jax.random.randint(kk[1], (ND,), 0, 4))
    for version, ini, fin, una in [("100100_crece", 1., .1, 0), ("100100_adulto", .1, .1, 0), ("100100_al_reves", .1, 1., 0), ("000100", 0., 0., 0), ("100000", .1, .1, 1)]:
        ka, kb, kc, kd = jax.random.split(k0, 4); p = {"e": mlp_ini(ka, [2 * M, 256, D]), "d": mlp_ini(kb, [D, 256, M]), "f": mlp_ini(kc, [M + D + 3, 384, 384, D])}
        flecha = lambda p, z, s, t: mlp(p["f"], jnp.concatenate([s, z, t[:, None], jnp.sin(3 * t)[:, None], jnp.cos(3 * t)[:, None]], -1))
        def perd(p, k, av):
            a, b, c, d, e = jax.random.split(k, 5); n = 128
            if ND: j = jax.random.randint(a, (n,), 0, ND); s, i = S0[j], I0[j]
            else: s, i, _ = caras(a, jax.random.randint(b, (n,), 0, 4))
            # crece: de borroso a nítido. Al revés: nítido, borroso a la mitad y nítido al final, con igual ruido total
            f = jnp.clip(1 - av / .6, 0, 1) if version != "100100_al_reves" else jnp.where(av < .6, av / .6, 0.)
            sg = min(ini, fin) + abs(ini - fin) * f; z = jnp.tanh(mlp(p["e"], jnp.concatenate([s, i], 1))) + sg * jax.random.normal(c, (n, D))
            rec = ((mlp(p["d"], z) - i) ** 2).sum(-1).mean(); y = jax.lax.stop_gradient(z)
            if una: return rec + ((flecha(p, y * 0, s, jnp.zeros(n)) - y) ** 2).mean()
            r = jax.random.normal(d, y.shape); t = jax.random.uniform(e, (n,)); return rec + ((flecha(p, (1 - t[:, None]) * r + t[:, None] * y, s, t) - (y - r)) ** 2).mean()
        p = entrenar(perd, p, kd, PASOS, 1e-3)
        @jax.jit
        def medir(p, k, c):
            a, b, d = jax.random.split(jax.random.fold_in(k, c), 3); n = 512; s, i, t = caras(a, jnp.full(n, c))
            if una: z = flecha(p, jnp.zeros((n, D)), s, jnp.zeros(n))
            else:
                z = jax.random.normal(b, (n, D))
                for q in range(40): z = z + flecha(p, z, s, jnp.full(n, (q + .5) / 40)) / 40
            g = mlp(p["d"], z); d2 = lambda u, v: jnp.maximum((u ** 2).sum(-1)[:, None] + (v ** 2).sum(-1) - 2 * u @ v.T, 0); dist = lambda u, v: jnp.sqrt(d2(u, v) + 1e-9)
            _, i2, _ = caras(d, jnp.full(n, c)); en = 2 * dist(g, i).mean() - dist(g, g).mean() - dist(i, i2).mean()
            m = d2(g, PLANT.reshape(-1, M)).reshape(n, 8, -1).min(-1); fr = jax.nn.one_hot(m.argmin(-1), 8).mean(0); return jnp.array([en, (m.min(-1) < 2.5).mean(), jnp.abs(fr - P[c]).sum() / 2])
        e, ok, tv = np.mean([np.array(medir(p, jax.random.PRNGKey(semilla + 5000), c)) for c in range(4)], 0)
        guardar_fila("d2", dict(semilla=semilla, nivel=nivel, version=version, energia=float(e), bien_formadas=float(ok), error_proporcion=float(tv)))
if __name__ == "__main__": principal_dificil(correr)
