"""Modelo 1, Escondite (101100): ¿dónde puede reaparecer una pelota tapada?"""
from comun import *
L, K, PASOS, OCULTOS = 32, 64, 6000, 3
PROB = jnp.array([.25, .5, .75])

def mundo(k, x, t):
    a, b = jax.random.split(k)
    lado = jnp.where(jax.random.uniform(a, x.shape) < PROB[t], 1., -1.)
    return .4 * x + .55 * lado + .02 * jax.random.normal(b, x.shape)

cols = jnp.linspace(-1.2, 1.2, 16)
def foto(k, x):
    im = jnp.exp(-((cols - x[..., None]) / .15) ** 2 / 2)[..., None, :] * jnp.exp(-((jnp.linspace(-1.2, 1.2, 16)) / .15) ** 2 / 2)[:, None]
    return (im + .05 * jax.random.normal(k, im.shape)).reshape(*x.shape, 256)

def donde(im):  # lee la posición dibujada
    c = jnp.maximum(im.reshape(*im.shape[:-1], 16, 16)[..., 6:10, :].sum(-2) - .4, 0)
    return (c * cols).sum(-1) / (c.sum(-1) + 1e-6)

centros = (jnp.arange(K) + .5) / K * 2 - 1
def correr(semilla):
    k0 = jax.random.PRNGKey(semilla); filas = []
    def cod(p, k, x, ruido):
        z = jnp.tanh(mlp(p["e"], x))[..., 0]
        return z + ruido * jax.random.uniform(k, z.shape, minval=-1., maxval=1.) / (L - 1)
    for version, ruido, tipo in [("101100", 1., "hist"), ("100100", 1., "ramas"), ("101000", 1., "prom"), ("001100", 0., "hist")]:
        ka, kb, kc, kd = jax.random.split(k0, 4)
        ae = {"e": mlp_ini(ka, [256, 64, 64, 1]), "d": mlp_ini(kb, [1, 64, 64, 256])}
        def p_ae(p, k, _):
            a, b, c, d = jax.random.split(k, 4); x = jax.random.uniform(a, (128,), minval=-1.05, maxval=1.05)
            z = cod(p, c, foto(b, x), ruido); return ((mlp(p["d"], z[:, None]) - foto(d, x)) ** 2).sum(-1).mean()
        ae = entrenar(p_ae, ae, kc, PASOS)
        def logit(p, z, t): return mlp(p, jnp.concatenate([z[..., None], jnp.sin(z[..., None] * jnp.array([3., 6., 12.])), jax.nn.one_hot(t, 3)], -1))
        def p_din(p, k, _):
            a, b, c, d, e, g, h = jax.random.split(k, 7)
            x = jax.random.uniform(a, (256,), minval=-1.05, maxval=1.05); t = jax.random.randint(b, (256,), 0, 3)
            z = cod(ae, d, foto(c, x), ruido); y = cod(ae, g, foto(e, mundo(h, x, t)), ruido)
            o = logit(p, z, t)
            if tipo == "ramas":  # 8 ramas que castigan distancia (mezcla de gaussianas)
                lp, m, s = o[:, :8], o[:, 8:16], jnp.exp(jnp.clip(o[:, 16:24], -5, 1))
                return -jax.nn.logsumexp(jax.nn.log_softmax(lp) - ((y[:, None] - m) / s) ** 2 / 2 - jnp.log(s), -1).mean()
            meta = jax.nn.softmax(-((y[:, None] - centros) * K / 2 / .75) ** 2 / 2)
            return -(meta * jax.nn.log_softmax(o)).sum(-1).mean()
        din = entrenar(p_din, mlp_ini(kd, [7, 128, 128, 64]), jax.random.fold_in(kd, 1), PASOS)
        @jax.jit
        def nube(k):
            a, b, c = jax.random.split(k, 3); n, m = 200, 256
            x0 = jax.random.uniform(a, (n,), minval=-1., maxval=1.); ts = jax.random.randint(b, (OCULTOS, n), 0, 3)
            z = jnp.repeat(cod(ae, c, foto(b, x0), ruido)[:, None], m, 1); x = jnp.repeat(x0[:, None], m, 1); sop = x0[:, None]
            for i in range(OCULTOS):
                k1, k2, k3 = jax.random.split(jax.random.fold_in(k, i), 3); t = jnp.repeat(ts[i][:, None], m, 1); o = logit(din, z, t)
                if tipo == "ramas":
                    j = jax.random.categorical(k1, o[..., :8])[..., None]
                    z = (jnp.take_along_axis(o[..., 8:16], j, -1) + jnp.exp(jnp.clip(jnp.take_along_axis(o[..., 16:24], j, -1), -5, 1)) * jax.random.normal(k2, j.shape))[..., 0]
                elif tipo == "prom": z = (jax.nn.softmax(o) * centros).sum(-1)
                else: z = centros[jax.random.categorical(k1, o)] + jax.random.uniform(k2, z.shape, minval=-1., maxval=1.) / K
                z = jnp.clip(z, -1.03, 1.03); x = mundo(k3, x, t); sop = jnp.concatenate([.4 * sop + .55, .4 * sop - .55], 1)
            xi = donde(mlp(ae["d"], z[..., None]))
            return jnp.abs(jnp.sort(xi, 1) - jnp.sort(x, 1)).mean(), (jnp.abs(xi[..., None] - sop[:, None]).min(-1) > .08).mean(), (jnp.abs(x[..., None] - sop[:, None]).min(-1) > .08).mean()
        w, imp, piso = nube(jax.random.PRNGKey(semilla + 5000))
        xs = jnp.linspace(-1, 1, 200); r = donde(mlp(ae["d"], cod(ae, k0, foto(k0, xs), 0.)[:, None]))
        filas.append(dict(semilla=semilla, version=version, distancia=float(w), imposibles=float(imp), imposibles_real=float(piso), error_vision=float(jnp.abs(r - xs).mean())))
    return filas
if __name__ == "__main__": principal("m1", correr)
