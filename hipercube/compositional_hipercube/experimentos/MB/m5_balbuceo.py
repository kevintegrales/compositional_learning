"""Modelo 5, Balbuceo (110111): del sonido al gesto, con varias apuestas y una libreta por gesto."""
from comun import *
KR = 125
def boca(a):  # mandíbula, lengua, labios en [0,1] -> dos medidas del sonido; lengua t y 1-t suenan igual
    m, l, r = a[..., 0], a[..., 1], a[..., 2]
    return jnp.stack([.15 + .7 * m, .5 + .4 * jnp.cos(2 * jnp.pi * l) * (1 - .6 * r)], -1)
VOC = jnp.array([[.3, .8], [.45, .65], [.8, .5], [.45, .3], [.3, .15]])  # i e a o u
def kmedias(X, C, it=20):
    for _ in range(it):
        j = ((X[:, None] - C[None]) ** 2).sum(-1).argmin(1); O = np.eye(len(C))[j]; n = O.sum(0)
        C = np.where(n[:, None] > 0, O.T @ X / np.maximum(n, 1)[:, None], C)
    return C
def correr(semilla, intentos=(50, 100, 200, 400), cada=10, pasos=150, H=6):
    filas = []; k0 = jax.random.PRNGKey(semilla)
    def red(p, s): return jax.nn.sigmoid(mlp(p, (s - .5) * 4).reshape(*s.shape[:-1], -1, 3))
    op = optax.adam(3e-3)
    def dormir(p, o, S, A, w, k):
        def paso(c, i):
            p, o = c; j = jax.random.categorical(jax.random.fold_in(k, i), jnp.log(w + 1e-9), shape=(64,))
            def f(p):
                d = ((red(p, S[j]) - A[j][:, None]) ** 2).sum(-1); return (.95 * d.min(1) + .05 * d.mean(1)).mean()
            u, o = op.update(jax.grad(f)(p), o); return (optax.apply_updates(p, u), o), None
        return jax.lax.scan(paso, (p, o), jnp.arange(pasos))[0]
    dormir = jax.jit(dormir); red = jax.jit(red); bocaj = jax.jit(boca)
    for version in ["110111", "110011", "110110", "libreta_sola", "gesto_ideal"]:
        q = np.random.default_rng(semilla); X = q.random((1500, 3)); R = kmedias(X, X[:KR]); Rs = np.array(bocaj(R))
        h = 1 if version == "110011" else H; p = mlp_ini(k0, [2, 128, 128, 3 * h]); o = op.init(p)
        suma = np.zeros((KR, 2)); n = np.zeros(KR); qs = np.random.default_rng(semilla + 1)
        meta = lambda m, g: np.array(VOC)[g.integers(5, size=m)] + .05 * g.standard_normal((m, 2))
        prueba = meta(300, np.random.default_rng(semilla + 777))
        # sin libreta exacta, imagina cada gesto por parecido con los ya probados
        def oido(c):
            if version == "110110":
                v = n > 0; w = np.exp(-((R[c][:, None] - R[v][None]) ** 2).sum(-1) / (2 * .12 ** 2)); t = w.sum(1)
                return (w @ (suma[v] / n[v][:, None])) / np.maximum(t, 1e-9)[:, None], t > .3
            return suma[c] / np.maximum(n[c], 1)[:, None], n[c] > 0
        def elegir(s, cand, explorar):
            est, sabe = oido(cand); e = np.where(sabe, np.linalg.norm(est - s, axis=1), np.inf)
            if explorar and (e.min() > .06) and (~sabe).any(): return cand[np.flatnonzero(~sabe)[0]]
            return cand[e.argmin()] if np.isfinite(e.min()) else cand[0]
        cerca = lambda G: ((G[..., None, :] - R) ** 2).sum(-1).argmin(-1)
        def evaluar():
            if version == "gesto_ideal": return np.linalg.norm(Rs[None] - prueba[:, None], axis=-1).min(1).mean()
            if version == "libreta_sola": c = [elegir(s, np.flatnonzero(n > 0), False) for s in prueba]
            else: C = cerca(np.array(red(p, jnp.array(prueba)))); c = [elegir(s, C[i], False) for i, s in enumerate(prueba)]
            return np.linalg.norm(Rs[c] - prueba, axis=1).mean()
        for t in range(1, max(intentos) + 1):
            if version != "gesto_ideal":
                if t <= 20 or version == "libreta_sola": g = int(q.integers(KR))
                else: s = meta(1, qs)[0]; g = int(elegir(s, cerca(np.array(red(p, jnp.array(s)))), True))
                suma[g] += Rs[g] + .02 * q.standard_normal(2); n[g] += 1
                if t % cada == 0 and version != "libreta_sola":
                    p, o = dormir(p, o, jnp.array(suma / np.maximum(n, 1)[:, None]), jnp.array(R), jnp.array((n > 0) * 1.), jax.random.fold_in(k0, t))
            if t in intentos: filas.append(dict(semilla=semilla, version=version, intentos=t, error=float(evaluar()), gestos_probados=int((n > 0).sum())))
    return filas
if __name__ == "__main__": principal("m5", correr)
