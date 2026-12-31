"""Balbuceo en mundos difíciles: boca de seis medidas, sonido de tres, 1000 gestos y diez vocales."""
from comun import *
from comun_dificil import *
NIVELES = {"6d": (1000, .02), "6d_ruido": (1000, .08)}
def boca(a):  # mandíbula, lengua atrás-adelante, lengua alto, labios, laringe, velo
    m, l, h, r, g, v = [a[..., i] for i in range(6)]; w = jnp.cos(2 * jnp.pi * l)
    return jnp.stack([.15 + .7 * m * (1 - .5 * h) + .1 * v, .5 + .4 * w * (1 - .6 * r) * (1 - .3 * g), .5 + .35 * jnp.sin(2 * jnp.pi * h) * (1 - .4 * m) - .15 * r + .1 * g], -1)
bocaj = jax.jit(boca); VOC = np.array(bocaj(jnp.array(np.random.default_rng(2024).random((10, 6)))))
def kmedias(X, C, it=20):
    for _ in range(it):
        j = ((X ** 2).sum(1)[:, None] + (C ** 2).sum(1) - 2 * X @ C.T).argmin(1); O = np.eye(len(C))[j]; n = O.sum(0); C = np.where(n[:, None] > 0, O.T @ X / np.maximum(n, 1)[:, None], C)
    return C
def correr(semilla, nivel, intentos=(100, 300, 1000, 3000), cada=20, pasos=200, H=6):
    KR, rs = NIVELES[nivel]; k0 = jax.random.PRNGKey(semilla); red = jax.jit(lambda p, s: jax.nn.sigmoid(mlp(p, (s - .5) * 4).reshape(*s.shape[:-1], -1, 6))); op = optax.adam(2e-3)
    @jax.jit
    def dormir(p, o, S, A, w, k):
        def paso(c, i):
            p, o = c; j = jax.random.categorical(jax.random.fold_in(k, i), jnp.log(w + 1e-9), shape=(64,))
            def f(p): d = ((red(p, S[j]) - A[j][:, None]) ** 2).sum(-1); return (.95 * d.min(1) + .05 * d.mean(1)).mean()
            u, o = op.update(jax.grad(f)(p), o); return (optax.apply_updates(p, u), o), None
        return jax.lax.scan(paso, (p, o), jnp.arange(pasos))[0]
    for version in ["110111", "110011", "110110", "libreta_sola", "libreta_vecinos", "gesto_ideal"]:
        q = np.random.default_rng(semilla); X = q.random((8000, 6)); R = kmedias(X, X[:KR]); Rs = np.array(bocaj(R)); p = mlp_ini(k0, [3, 256, 256, 6 * (1 if version == "110011" else H)]); o = op.init(p)
        suma = np.zeros((KR, 3)); n = np.zeros(KR); qs = np.random.default_rng(semilla + 1); meta = lambda m, g: VOC[g.integers(10, size=m)] + .05 * g.standard_normal((m, 3)); prueba = meta(300, np.random.default_rng(semilla + 777))
        def oido(c):
            if version in ("110110", "libreta_vecinos"):  # imagina por parecido con los gestos ya probados
                v = n > 0; w = np.exp(-((R[c][:, None] - R[v][None]) ** 2).sum(-1) / (2 * .2 ** 2)); t = w.sum(1); return (w @ (suma[v] / n[v][:, None])) / np.maximum(t, 1e-9)[:, None], t > .3
            return suma[c] / np.maximum(n[c], 1)[:, None], n[c] > 0
        def elegir(s, c, est, sabe, explorar):
            e = np.where(sabe, np.linalg.norm(est - s, axis=1), np.inf)
            if explorar and e.min() > .06 and (~sabe).any(): return c[np.flatnonzero(~sabe)[0]]
            return c[e.argmin()] if np.isfinite(e.min()) else c[0]
        cerca = lambda G: ((G[..., None, :] - R) ** 2).sum(-1).argmin(-1); sola = version.startswith("libreta")
        def evaluar():
            if version == "gesto_ideal": return np.linalg.norm(Rs[None] - prueba[:, None], axis=-1).min(1).mean()
            if sola: c = np.flatnonzero(n > 0) if version == "libreta_sola" else np.arange(KR); e, b = oido(c); g = [elegir(s, c, e, b, False) for s in prueba]
            else:
                C = cerca(np.array(red(p, jnp.array(prueba)))); g = []
                for i, s in enumerate(prueba): e, b = oido(C[i]); g.append(elegir(s, C[i], e, b, False))
            return np.linalg.norm(Rs[g] - prueba, axis=1).mean()
        for t in range(1, max(intentos) + 1):
            if version != "gesto_ideal":
                if t <= 40 or sola: g = int(q.integers(KR))
                else: s = meta(1, qs)[0]; c = cerca(np.array(red(p, jnp.array(s)))); e, b = oido(c); g = int(elegir(s, c, e, b, True))
                suma[g] += Rs[g] + rs * q.standard_normal(3); n[g] += 1
                if t % cada == 0 and not sola: p, o = dormir(p, o, jnp.array(suma / np.maximum(n, 1)[:, None]), jnp.array(R), jnp.array((n > 0) * 1.), jax.random.fold_in(k0, t))
            if t in intentos: guardar_fila("d5", dict(semilla=semilla, nivel=nivel, version=version, intentos=t, error=float(evaluar()), gestos_probados=int((n > 0).sum())))
if __name__ == "__main__": principal_dificil(correr)
