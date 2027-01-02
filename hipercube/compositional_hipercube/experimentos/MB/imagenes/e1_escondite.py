"""Escondite nocturno. De día aprende UN paso mirando la pelota a la vista. De noche imagina recorridos largos detrás de la pantalla
y con ellos entrena una intuición que responde de un vistazo dónde reaparecerá. Cada pantalla desvía la pelota a una de cuatro esquinas."""
from base import *
PASOS, G, S, LIM, M = int(10000 * RAPIDO), 24, 6, 1.04, 256
NIVELES = {"4pasos": (4, 0), "8pasos": (8, 0), "4pasos_poco": (4, 2000), "4pasos_arco": (4, 0)}  # pasos ocultos, ejemplos del día (0: sin límite)
ARCO = len(sys.argv) > 2 and sys.argv[2].endswith("arco")  # en «arco» la pelota no va a una esquina sino a cualquier punto de un arco
ESQ = jnp.array([[1., 1.], [-1., 1.], [1., -1.], [-1., -1.]]); PROB = jnp.array([[.4, .1, .1, .4], [.1, .4, .4, .1], [.5, .3, .2, 0.]])
cols = jnp.linspace(-1.2, 1.2, 16)
def mundo(k, x, t):
    a, b = jax.random.split(k)
    if ARCO: w = t * 2 * jnp.pi / 3 + jax.random.uniform(a, x.shape[:-1], maxval=1.2 * jnp.pi); return .4 * x + .55 * jnp.stack([jnp.cos(w), jnp.sin(w)], -1) + .02 * jax.random.normal(b, x.shape)
    j = jax.random.categorical(a, jnp.log(PROB[t] + 1e-9)); return .4 * x + .55 * ESQ[j] + .02 * jax.random.normal(b, x.shape)
def foto(k, x):
    g = lambda u: jnp.exp(-((cols - u[..., None]) / .15) ** 2 / 2); im = g(x[..., 1])[..., :, None] * g(x[..., 0])[..., None, :]; return (im + .05 * jax.random.normal(k, im.shape)).reshape(*x.shape[:-1], 256)
def donde(im):
    m = jnp.maximum(im.reshape(*im.shape[:-1], 16, 16) - .25, 0); t = m.sum((-1, -2)) + 1e-6; return jnp.stack([(m.sum(-2) * cols).sum(-1) / t, (m.sum(-1) * cols).sum(-1) / t], -1)
ondas = lambda z: jnp.concatenate([z] + [jnp.sin(z * w) for w in (3., 6., 12.)] + [jnp.cos(z * w) for w in (3., 6., 12.)], -1)
celda = lambda u, n: jnp.clip(((u + LIM) / (2 * LIM) * n).astype(int), 0, n - 1)
centro = lambda i, n: (i + .5) / n * 2 * LIM - LIM
# Cada familia sabe dos cosas: su pérdida y cómo sortear respuestas. c: lo que recibe; y: dónde cayó de verdad.
def familia(tipo):
    nr = {"ramas16": 16, "ramas115": 115}.get(tipo, 0)
    def ini(k, nc):
        a, b = jax.random.split(k); p = {"a": mlp_ini(a, [nc, 256, 256, nr * 5 if nr else G * G])}
        if tipo == "fino": p["b"] = mlp_ini(b, [nc + 14, 256, 256, S * S])
        return p
    def partes(o): return o[..., :nr], o[..., nr:3 * nr].reshape(*o.shape[:-1], nr, 2), jnp.exp(jnp.clip(o[..., 3 * nr:].reshape(*o.shape[:-1], nr, 2), -5, 1))
    def perdida(p, c, y):
        o = mlp(p["a"], c)
        if nr: lp, m, s = partes(o); return -jax.nn.logsumexp(jax.nn.log_softmax(lp) - (((y[:, None] - m) / s) ** 2 / 2 + jnp.log(s)).sum(-1), -1).mean()
        i = celda(y, G); l = optax.softmax_cross_entropy_with_integer_labels(o, i[:, 0] * G + i[:, 1]).mean()
        if tipo == "fino": j = celda(y, G * S) - i * S; l += optax.softmax_cross_entropy_with_integer_labels(mlp(p["b"], jnp.concatenate([c, ondas(centro(i, G))], -1)), jnp.clip(j[:, 0], 0, S - 1) * S + jnp.clip(j[:, 1], 0, S - 1)).mean()
        return l
    def sortear(p, c, k):
        a, b, d = jax.random.split(k, 3); o = mlp(p["a"], c); f = jnp.arange(c.shape[0])
        if nr: lp, m, s = partes(o); j = jax.random.categorical(a, lp); return jnp.clip(m[f, j] + s[f, j] * jax.random.normal(b, (len(f), 2)), -LIM, LIM)
        if tipo == "promedio": w = jax.nn.softmax(o).reshape(-1, G, G); x = centro(jnp.arange(G), G); return jnp.stack([w.sum(2) @ x, w.sum(1) @ x], -1)
        j = jax.random.categorical(a, o); i = jnp.stack([j // G, j % G], -1); z = centro(i, G); u = jax.random.uniform(b, z.shape, minval=-1., maxval=1.) * LIM
        if tipo == "redondo": return z
        if tipo == "fino": j = jax.random.categorical(d, mlp(p["b"], jnp.concatenate([c, ondas(z)], -1))); return centro(i * S + jnp.stack([j // S, j % S], -1), G * S) + u / (G * S)
        return z + u / G
    return ini, perdida, sortear
VERS = [("101100_fino", "fino", 1.), ("101100_una", "una", 1.), ("101110", "redondo", 1.), ("100100_16", "ramas16", 1.), ("100100_115", "ramas115", 1.), ("101000", "promedio", 1.), ("001100_fino", "fino", 0.)]
ang = jnp.arange(16) * jnp.pi / 16; DIR = jnp.stack([jnp.cos(ang), jnp.sin(ang)]); g_ = jnp.linspace(-1, 1, 33); MANO = jnp.stack(jnp.meshgrid(g_, g_, indexing="ij"), -1).reshape(-1, 2)
def correr(semilla, nivel):
    OC, ND = NIVELES[nivel]; k0 = jax.random.PRNGKey(semilla); ka, kb, kc, kd, ke = jax.random.split(k0, 5)
    unif = lambda k, n: jax.random.uniform(k, (n, 2), minval=-1.05, maxval=1.05); uno = lambda t: jax.nn.one_hot(t, 3).reshape(*t.shape[:1], -1)
    def episodio(k, n, oc):  # recorrido real: foto inicial, pantallas y foto final
        a, b, c, d, e = jax.random.split(k, 5); x = unif(a, n); ts = jax.random.randint(b, (n, oc), 0, 3); f0 = foto(c, x)
        for i in range(oc): x = mundo(jax.random.fold_in(d, i), x, ts[:, i])
        return f0, ts, foto(e, x)
    N = ND or 200000; dia = episodio(ka, N, 1); largos = {"poco": episodio(kb, 2000, OC), "mucho": episodio(kc, 200000, OC)}; aes = {}
    for version, tipo, ruido in VERS:
        tiembla = lambda k, z: z + ruido * jax.random.uniform(k, z.shape, minval=-1., maxval=1.) / 31
        if ruido not in aes:
            def p_ae(p, k, _):
                a, b = jax.random.split(k); im = dia[0][jax.random.randint(a, (128,), 0, N)]; return ((mlp(p["d"], tiembla(b, jnp.tanh(mlp(p["e"], im)))) - im) ** 2).sum(-1).mean()
            q1, q2, q3 = jax.random.split(kd, 3); aes[ruido] = entrenar(p_ae, {"e": mlp_ini(q1, [256, 128, 128, 2]), "d": mlp_ini(q2, [2, 128, 128, 256])}, q3, PASOS)
        ae = aes[ruido]; cod = jax.jit(lambda im: jnp.tanh(mlp(ae["e"], im))); ini, perdida, sortear = familia(tipo); q1, q2, q3, q4 = jax.random.split(ke, 4)
        def aprende(k, z, c, y, nc):  # entrena una familia con pares ya codificados
            def f(p, k, _): a, b, d = jax.random.split(k, 3); i = jax.random.randint(a, (256,), 0, len(z)); return perdida(p, jnp.concatenate([ondas(tiembla(b, z[i])), c[i]], -1), tiembla(d, y[i]))
            return entrenar(f, ini(k, nc), jax.random.fold_in(k, 1), PASOS)
        z0 = cod(dia[0]); pd = aprende(q1, z0, uno(dia[1]), cod(dia[2]), 17)
        @jax.jit
        def cadena(k, z, ts):
            for i in range(ts.shape[1]): k, a = jax.random.split(k); z = sortear(pd, jnp.concatenate([ondas(z), jax.nn.one_hot(ts[:, i], 3)], -1), a)
            return z
        a, b, c = jax.random.split(q2, 3); zs = tiembla(a, z0[jax.random.randint(a, (200000,), 0, N)]); ts = jax.random.randint(b, (200000, OC), 0, 3)
        nc = 14 + 3 * OC; intu = {"noche": aprende(q3, zs, uno(ts), cadena(c, zs, ts), nc)}
        for v, (f0, t, f1) in largos.items(): intu["vivido_" + v] = aprende(q3, cod(f0), uno(t), cod(f1), nc)
        @jax.jit
        def juzga(k, x0, ts, nubes):  # nubes: respuestas de cada método (con decimales, ya dibujadas y medidas)
            a, b, c = jax.random.split(k, 3); x = jnp.tile(x0, (4096, 1)); sop = x0[None] * .4 ** max(OC - 4, 0); lps = jnp.zeros(1)
            for i in range(OC):
                x = mundo(jax.random.fold_in(a, i), x, jnp.full(4096, ts[i]))
                if i >= OC - 4: sop = (.4 * sop[:, None] + .55 * ESQ[None]).reshape(-1, 2); lps = (lps[:, None] + jnp.where(PROB[ts[i]] > 0, 0., 99.)).reshape(-1)
            lejos = lambda u: (((u[:, None] - sop) ** 2).sum(-1) ** .5 + lps).min(-1); lejos = (lambda u: (((u[:, None] - x) ** 2).sum(-1)).min(-1) ** .5) if ARCO else lejos; real = (((MANO[:, None] - x) ** 2).sum(-1) < .15 ** 2).mean(1)
            cand = jax.random.uniform(b, (400, 2), minval=-1., maxval=1.); malo = jax.random.choice(c, 400, (64,), p=(lejos(cand) > .11) + 1e-9); malo = cand[malo]; bueno = x[:64]; cuant = jnp.sort(x @ DIR, 0)[8::16]
            def nota(n):
                h = (((MANO[:, None] - n) ** 2).sum(-1) < .15 ** 2).mean(1) + 1e-3 * jnp.exp(-((MANO[:, None] - n) ** 2).sum(-1) / .1).mean(1); dens = lambda u: jnp.exp(-((u[:, None] - n) ** 2).sum(-1) / (2 * .05 ** 2)).mean(1) + 1e-9 * jax.random.uniform(c, (64,))
                d = jnp.sort(jnp.repeat(n, 256 // len(n), 0) @ DIR, 0); return jnp.array([jnp.abs(d - cuant).mean(), (lejos(n) > .11).mean(), real[h.argmax()] / real.max(), (dens(bueno)[:, None] > dens(malo)).mean()])
            return [nota(n) for n in nubes]
        ve = jax.jit(lambda z: donde(mlp(ae["d"], z))); tot = []; kq = jax.random.PRNGKey(semilla + 5000)
        @jax.jit
        def pregunta(k):
            a, b, c, d, e = jax.random.split(k, 5); x0 = jax.random.uniform(a, (2,), minval=-1., maxval=1.); ts = jax.random.randint(b, (OC,), 0, 3); z = jnp.tile(tiembla(d, cod(foto(c, x0[None]))), (M, 1)); T = jnp.tile(ts, (M, 1))
            n = ve(cadena(d, z, T)); cc = jnp.concatenate([ondas(z), uno(T)], -1); return jnp.array(juzga(e, x0, ts, [n[:1], n[:4], n[:16], n[:64], n] + [ve(sortear(p, cc, d)) for p in intu.values()]))
        r = np.array(jax.lax.map(pregunta, jax.random.split(kq, 200))).mean(0)
        cost = [1 * OC, 4 * OC, 16 * OC, 64 * OC, 256 * OC] + [1] * 3
        for nom, n, c_ in zip(["dia_1", "dia_4", "dia_16", "dia_64", "dia_256"] + list(intu), r, cost):
            guardar_fila("e1", dict(semilla=semilla, nivel=nivel, version=version, como=nom, distancia=float(n[0]), imposibles=float(n[1]), atrapa=float(n[2]), sorpresa=float(n[3]), predicciones=c_))
if __name__ == "__main__": principal_img(correr)
