"""Escondite en mundos difíciles: la pelota se mueve en dos dimensiones y se desvía a esquinas según la pantalla."""
from comun import *
from comun_dificil import *
PASOS, G = 10000, 24
NIVELES = {"2d_3": 3, "2d_6": 6}
ESQ = jnp.array([[1., 1.], [-1., 1.], [1., -1.], [-1., -1.]])
PROB = jnp.array([[.4, .1, .1, .4], [.1, .4, .4, .1], [.5, .3, .2, 0.]])
cols = jnp.linspace(-1.2, 1.2, 16)
def mundo(k, x, t):
    a, b = jax.random.split(k); j = jax.random.categorical(a, jnp.log(PROB[t] + 1e-9)); return .4 * x + .55 * ESQ[j] + .02 * jax.random.normal(b, x.shape)
def foto(k, x):
    g = lambda u: jnp.exp(-((cols - u[..., None]) / .15) ** 2 / 2)
    im = g(x[..., 1])[..., :, None] * g(x[..., 0])[..., None, :]; return (im + .05 * jax.random.normal(k, im.shape)).reshape(*x.shape[:-1], 256)
def donde(im):
    m = jnp.maximum(im.reshape(*im.shape[:-1], 16, 16) - .25, 0); t = m.sum((-1, -2)) + 1e-6
    return jnp.stack([(m.sum(-2) * cols).sum(-1) / t, (m.sum(-1) * cols).sum(-1) / t], -1)
cen = (jnp.arange(G) + .5) / G * 2 - 1; CEN = jnp.stack(jnp.meshgrid(cen, cen, indexing="ij"), -1).reshape(-1, 2)
ang = jnp.arange(16) * jnp.pi / 16; DIR = jnp.stack([jnp.cos(ang), jnp.sin(ang)])
def correr(semilla, nivel):
    OC = NIVELES[nivel]; k0 = jax.random.PRNGKey(semilla)
    for version, ruido, tipo in [("101100", 1., "hist"), ("100100", 1., "ramas"), ("101000", 1., "prom"), ("001100", 0., "hist")]:
        ka, kb, kc, kd = jax.random.split(k0, 4)
        def cod(p, k, x): z = jnp.tanh(mlp(p["e"], x)); return z + ruido * jax.random.uniform(k, z.shape, minval=-1., maxval=1.) / 31
        def p_ae(p, k, _):
            a, b, c, d, e = jax.random.split(k, 5); x = jax.random.uniform(a, (128, 2), minval=-1.05, maxval=1.05); im = foto(b, x); z0 = jnp.tanh(mlp(p["e"], im))
            z = z0 + ruido * jax.random.uniform(c, z0.shape, minval=-1., maxval=1.) / 31; return ((mlp(p["d"], z) - foto(d, x)) ** 2).sum(-1).mean()
        ae = entrenar(p_ae, {"e": mlp_ini(ka, [256, 128, 128, 2]), "d": mlp_ini(kb, [2, 128, 128, 256])}, kc, PASOS)
        logit = lambda p, z, t: mlp(p, jnp.concatenate([z] + [jnp.sin(z * w) for w in (3., 6., 12.)] + [jax.nn.one_hot(t, 3)], -1))
        def partes(o): o = o[..., :80]; return o[..., :16], o[..., 16:48].reshape(*o.shape[:-1], 16, 2), jnp.exp(jnp.clip(o[..., 48:80].reshape(*o.shape[:-1], 16, 2), -5, 1))
        def p_din(p, k, _):
            a, b, c, d, e, g, h = jax.random.split(k, 7); x = jax.random.uniform(a, (256, 2), minval=-1.05, maxval=1.05); t = jax.random.randint(b, (256,), 0, 3)
            z = cod(ae, d, foto(c, x)); y = cod(ae, g, foto(e, mundo(h, x, t))); o = logit(p, z, t)
            if tipo == "ramas": lp, m, s = partes(o); return -jax.nn.logsumexp(jax.nn.log_softmax(lp) - (((y[:, None] - m) / s) ** 2 / 2 + jnp.log(s)).sum(-1), -1).mean()
            meta = jax.nn.softmax(-(((y[:, None] - CEN) * G / 2 / .75) ** 2).sum(-1) / 2); return -(meta * jax.nn.log_softmax(o)).sum(-1).mean()
        din = entrenar(p_din, mlp_ini(kd, [11, 256, 256, G * G]), jax.random.fold_in(kd, 1), PASOS)
        @jax.jit
        def nube(k):
            m = 256; a, b, c = jax.random.split(k, 3); x0 = jax.random.uniform(a, (2,), minval=-1., maxval=1.); ts = jax.random.randint(b, (OC,), 0, 3)
            z = jnp.tile(cod(ae, c, foto(b, x0)), (m, 1)); x = jnp.tile(x0, (m, 1)); sop = x0[None] * .4 ** max(OC - 4, 0); lps = jnp.zeros(1)
            for i in range(OC):
                k1, k2, k3 = jax.random.split(jax.random.fold_in(k, i), 3); t = jnp.full(m, ts[i]); o = logit(din, z, t)
                if tipo == "ramas": lp, mu, s = partes(o); j = jax.random.categorical(k1, lp); f = jnp.arange(m); z = mu[f, j] + s[f, j] * jax.random.normal(k2, (m, 2))
                elif tipo == "prom": z = jax.nn.softmax(o) @ CEN
                else: z = CEN[jax.random.categorical(k1, o)] + jax.random.uniform(k2, z.shape, minval=-1., maxval=1.) / G
                z = jnp.clip(z, -1.03, 1.03); x = mundo(k3, x, t)
                if i >= OC - 4: sop = (.4 * sop[:, None] + .55 * ESQ[None]).reshape(-1, 2); lps = (lps[:, None] + jnp.where(PROB[ts[i]] > 0, 0., 99.)).reshape(-1)
            xi = donde(mlp(ae["d"], z)); w = jnp.abs(jnp.sort(xi @ DIR, 0) - jnp.sort(x @ DIR, 0)).mean()
            imp = lambda u: (((u[:, None] - sop) ** 2).sum(-1) ** .5 + lps).min(-1) > .11
            return w, imp(xi).mean(), imp(x).mean()
        w, i, r = jax.lax.map(nube, jax.random.split(jax.random.PRNGKey(semilla + 5000), 200)); xs = jax.random.uniform(k0, (500, 2), minval=-1., maxval=1.)
        v = donde(mlp(ae["d"], jnp.tanh(mlp(ae["e"], foto(k0, xs))))); vis = jnp.linalg.norm(v - xs, axis=-1).mean()
        guardar_fila("d1", dict(semilla=semilla, nivel=nivel, version=version, distancia=float(w.mean()), imposibles=float(i.mean()), imposibles_real=float(r.mean()), error_vision=float(vis)))
if __name__ == "__main__": principal_dificil(correr)
