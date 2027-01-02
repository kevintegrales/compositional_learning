"""Collage nocturno. Escenas con una figura a la izquierda y otra a la derecha. De día solo se ven 16 de las 64 parejas.
De noche el modelo combina mitades de dos recuerdos, dibuja la escena que nunca vio y aprende a reconocerla y a completarla."""
from base import *
A, D, NF = 24, 12, 8; M = A * A; PASOS = int(10000 * RAPIDO)
NIVELES = {"800": 800, "3000": 3000, "sin_limite": 0}  # imágenes que ve de día
yy, xx = jnp.mgrid[0:A, 0:A].astype(float)
def figura(t, cx, cy, r):
    u, v = xx - cx, yy - cy; s = lambda d: jax.nn.sigmoid(-4 * d); R = jnp.sqrt(u ** 2 + v ** 2 + 1e-6); q = jnp.maximum(jnp.abs(u), jnp.abs(v)); g = .6
    tri = jnp.maximum(v - r * .8, jnp.abs(u) * 1.2 - (v + r) * .6)
    F = [s(R - r), s(jnp.abs(R - r) - g), s(q - r * .9), s(jnp.abs(q - r * .9) - g), s(jnp.maximum(jnp.minimum(jnp.abs(u), jnp.abs(v)) - g, q - r)), s(jnp.maximum(jnp.minimum(jnp.abs(u - v), jnp.abs(u + v)) / 1.41 - g, q - r * .9)), s(tri), s(jnp.maximum(jnp.abs(v) - g * 1.6, jnp.abs(u) - r))]
    return jnp.stack(F)[t]  # disco, aro, cuadrado, marco, cruz, equis, triángulo, barra
def escena(k, ti, td, ruido=.03):
    n = len(ti); U = lambda i, a, b: jax.random.uniform(jax.random.fold_in(k, i), (n,), minval=a, maxval=b); f = jax.vmap(figura)
    i = f(ti, U(0, 5., 7.), U(1, 8., 16.), U(2, 3., 4.)).reshape(n, -1); d = f(td, U(3, 17., 19.), U(4, 8., 16.), U(5, 3., 4.)).reshape(n, -1)
    return i + d + ruido * jax.random.normal(jax.random.fold_in(k, 6), (n, M)), i, d
def tapa(k, n):  # tapa la mitad de abajo o de arriba de un lado; lo tapado queda en 0 y se avisa dónde
    a, b = jax.random.split(k); lado = jax.random.bernoulli(a, .5, (n,)); arr = jax.random.bernoulli(b, .5, (n,))
    return jax.vmap(lambda l, s: (jnp.where(l, xx >= 12, xx < 12) & jnp.where(s, yy < 12, yy >= 12)).astype(float).reshape(-1))(lado, arr), lado
IZQ = (xx < 12).astype(float).reshape(-1)
_g = jnp.stack(jnp.meshgrid(jnp.linspace(5, 7, 4), jnp.linspace(8, 16, 13), jnp.linspace(3, 4, 3), indexing="ij"), -1).reshape(-1, 3)
PL = jnp.stack([jax.vmap(lambda g: figura(t, *g))(_g).reshape(len(_g), -1) for t in range(NF)])  # plantillas del lado izquierdo; las del derecho son las mismas corridas 12
def cual(img, lado):  # figura más parecida en un lado y a qué distancia queda
    v = img.reshape(-1, A, A); v = jnp.where(lado[:, None, None], jnp.roll(v, -12, 2), v)[:, :, :12].reshape(len(img), -1); p = PL.reshape(-1, A, A)[:, :, :12].reshape(NF * len(_g), -1)
    d = jnp.maximum((v ** 2).sum(-1)[:, None] + (p ** 2).sum(-1) - 2 * v @ p.T, 0).reshape(len(img), NF, -1).min(-1); return d.argmin(-1), d.min(-1)
# versión: (nombre, ruido al empezar, ruido al final, una sola respuesta)
VERS = [("100100", .1, .1, 0), ("000100", 0., 0., 0), ("100100_r3", .3, .3, 0), ("100100_crece", 1., .1, 0), ("100000", .1, .1, 1)]
NOCHES = ["ninguna", "repaso", "fiel", "mezcla", "pega"]
def correr(semilla, nivel):
    ND = NIVELES[nivel]; k0 = jax.random.PRNGKey(semilla); k1, k2, k3, k4, k5 = jax.random.split(k0, 5)
    N = ND or 60000; ti = jax.random.randint(k1, (N,), 0, NF); td = (ti + jax.random.randint(k2, (N,), 0, 2)) % NF; X, _, _ = escena(k3, ti, td)
    for version, r0, r1, una in VERS:
        ks = jax.random.split(k4, 5); p0 = {"e": mlp_ini(ks[0], [M, 384, 256, 2 * D]), "i": mlp_ini(ks[1], [D, 256, M]), "d": mlp_ini(ks[2], [D, 256, M]), "f": mlp_ini(ks[3], [2 * M + 2 * D + 3, 512, 512, 2 * D])}
        cod = lambda p, x: jnp.tanh(mlp(p["e"], x)); dib = lambda p, z: mlp(p["i"], z[..., :D]) + mlp(p["d"], z[..., D:])
        flecha = lambda p, z, c, t: mlp(p["f"], jnp.concatenate([c, z, t[:, None], jnp.sin(3 * t)[:, None], jnp.cos(3 * t)[:, None]], -1))
        def completa(p, k, x, z):  # aprender a pasar de la escena tapada a su código
            a, b, c = jax.random.split(k, 3); n = len(x); m, _ = tapa(a, n); cond = jnp.concatenate([x * (1 - m), m], 1); y = jax.lax.stop_gradient(z)
            if una: return ((flecha(p, y * 0, cond, jnp.zeros(n)) - y) ** 2).mean()
            r = jax.random.normal(b, y.shape); t = jax.random.uniform(c, (n,)); return ((flecha(p, (1 - t[:, None]) * r + t[:, None] * y, cond, t) - (y - r)) ** 2).mean()
        def dia(p, k, av, n=128, sg=None):
            a, b, c = jax.random.split(k, 3); x = X[jax.random.randint(a, (n,), 0, N)]; sg = r1 + (r0 - r1) * jnp.clip(1 - av / .6, 0, 1) if sg is None else sg
            z = cod(p, x); z = z + sg * jax.random.normal(b, z.shape); return ((dib(p, z) - x) ** 2).sum(-1).mean() + 10 * completa(p, c, x, z)
        pd = entrenar(dia, p0, k5, PASOS, 1e-3)
        def noche(tipo):
            if tipo == "ninguna": return pd
            fijo = jax.lax.stop_gradient
            def perd(p, k, av):
                a, b, c, d, e, f, g = jax.random.split(k, 7); l = dia(p, a, 1., 64, r1); n = 64
                if tipo == "repaso": return l + dia(p, b, 1., 64, r1)
                x1, x2 = X[jax.random.randint(b, (n,), 0, N)], X[jax.random.randint(c, (n,), 0, N)]
                if tipo == "pega": s = x1 * IZQ + x2 * (1 - IZQ); z = cod(p, s); z = z + r1 * jax.random.normal(d, z.shape); return l + ((dib(p, z) - s) ** 2).sum(-1).mean() + 10 * completa(p, g, s, z)
                z1, z2 = cod(pd, x1), cod(pd, x2); z = jnp.concatenate([z1[:, :D], (z1 if tipo == "fiel" else z2)[:, D:]], 1); z = z + r1 * jax.random.normal(d, z.shape)
                s = fijo(dib(pd, z)) + .03 * jax.random.normal(e, (n, M))  # el sueño: lo dibuja la red tal como quedó al final del día
                return l + 10 * ((cod(p, s) - jnp.clip(z, -1, 1)) ** 2).sum(-1).mean() + 10 * completa(p, g, s, z)
            return entrenar(perd, pd, jax.random.fold_in(k5, 9), PASOS, 1e-3)
        # ¿los sueños mezclados son escenas posibles? se mide antes de dormir
        q = jax.random.PRNGKey(semilla + 5000); q1, q2, q3, q4, q5 = jax.random.split(q, 5); n = 2048
        za, zb = cod(pd, X[jax.random.randint(q1, (n,), 0, N)]), cod(pd, X[jax.random.randint(q2, (n,), 0, N)]); su = dib(pd, jnp.concatenate([za[:, :D], zb[:, D:]], 1)); L0 = jnp.zeros(n, bool); valido = float(((cual(su, L0)[1] < 4) & (cual(su, ~L0)[1] < 4)).mean())
        for tipo in NOCHES:
            p = noche(tipo)
            for parejas in ("vistas", "nuevas"):
                @jax.jit
                def medir(p, k):
                    a, b, c, d, e = jax.random.split(k, 5); i = jax.random.randint(a, (n,), 0, NF); j = (i + (jax.random.randint(b, (n,), 0, 2) if parejas == "vistas" else jax.random.randint(b, (n,), 2, NF))) % NF
                    x, xi, xd = escena(c, i, j); r = dib(p, cod(p, x)); ti_, di = cual(r, L0); td_, dd = cual(r, ~L0); rec = ((ti_ == i) & (td_ == j)).mean(); err = ((r - xi - xd) ** 2).sum(-1).mean()
                    m, lado = tapa(d, n); cond = jnp.concatenate([x * (1 - m), m], 1); K = 1 if una else 8
                    def una_idea(k):
                        if una: z = flecha(p, jnp.zeros((n, 2 * D)), cond, jnp.zeros(n))
                        else:
                            z = jax.random.normal(k, (n, 2 * D))
                            for q in range(25): z = z + flecha(p, z, cond, jnp.full(n, (q + .5) / 25)) / 25
                        g = dib(p, z); t_, d_ = cual(g, lado); ot, _ = cual(g, ~lado); return t_ == jnp.where(lado, j, i), d_ < 4, ot == jnp.where(lado, i, j), (((g - xi - xd) * (1 - m)) ** 2).sum(-1)
                    ac, bf, ot, vis = jax.lax.map(una_idea, jax.random.split(e, K)); return rec, err, ac.mean(), ac.any(0).mean(), bf.mean(), ot.mean(), vis.mean()
                v = [float(u) for u in medir(p, q3)]
                guardar_fila("e2", dict(semilla=semilla, nivel=nivel, version=version, noche=tipo, parejas=parejas, reconoce=v[0], error=v[1], completa=v[2], completa_8=v[3], bien_formada=v[4], otra_figura=v[5], error_visible=v[6], sueno_valido=valido))
if __name__ == "__main__": principal_img(correr)
