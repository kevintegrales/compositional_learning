"""Collage, segunda vuelta: ¿cómo lograr que cada mitad del código guarde UNA figura? Mismo mundo que e2_collage.py.
Formas de aprender de día: «nada» (como antes), «siestas» (desde temprano, mezcla mitades y exige
poder volver a leerlas), «reparto» (las mitades no pintan los mismos puntos y cada una pone al menos un quinto de la tinta) y «reparto_siestas». Cada una con ruido (100100) y sin ruido (000100)."""
import e2_collage as E
from e2_collage import *
DIAS = os.environ.get("FORMAS", "nada siestas reparto reparto_siestas").split()
W_PISA, W_SIESTA = float(os.environ.get("WP", .2)), float(os.environ.get("WS", 3.)); W_REP = float(os.environ.get("WR", 50.)); SOLO_DIA = bool(os.environ.get("SOLO_DIA"))
def correr(semilla, nivel):
    ND = NIVELES[nivel]; k0 = jax.random.PRNGKey(semilla); k1, k2, k3, k4, k5 = jax.random.split(k0, 5); fijo = jax.lax.stop_gradient
    N = ND or 60000; ti = jax.random.randint(k1, (N,), 0, NF); td = (ti + jax.random.randint(k2, (N,), 0, 2)) % NF; X, _, _ = escena(k3, ti, td)
    cod = lambda p, x: jnp.tanh(mlp(p["e"], x)); partes = lambda p, z: (mlp(p["i"], z[..., :D]), mlp(p["d"], z[..., D:])); dib = lambda p, z: sum(partes(p, z))
    flecha = lambda p, z, c, t: mlp(p["f"], jnp.concatenate([c, z, t[:, None], jnp.sin(3 * t)[:, None], jnp.cos(3 * t)[:, None]], -1))
    junta = lambda z1, z2: jnp.concatenate([z1[:, :D], z2[:, D:]], 1); L0 = jnp.zeros(2048, bool); n_ = 2048
    for version, r in (("100100", .1), ("000100", 0.)):
        for forma in DIAS:
            ks = jax.random.split(k4, 5); p0 = {"e": mlp_ini(ks[0], [M, 384, 256, 2 * D]), "i": mlp_ini(ks[1], [D, 256, M]), "d": mlp_ini(ks[2], [D, 256, M]), "f": mlp_ini(ks[3], [2 * M + 2 * D + 3, 512, 512, 2 * D])}
            def completa(p, k, x, z, w=1.):
                a, b, c = jax.random.split(k, 3); n = len(x); m, _ = tapa(a, n); cond = jnp.concatenate([x * (1 - m), m], 1); y = fijo(z); q = jax.random.normal(b, y.shape); t = jax.random.uniform(c, (n,))
                return (w * ((flecha(p, (1 - t[:, None]) * q + t[:, None] * y, cond, t) - (y - q)) ** 2).mean(-1)).mean()
            def dia(p, k, av, n=128):
                a, b, c, d, e, f = jax.random.split(k, 6); s_ = "siestas" in forma and n == 128; n = 64 if s_ else n  # la siesta ocupa la mitad del esfuerzo
                x = X[jax.random.randint(a, (n,), 0, N)]; z = cod(p, x); z = z + r * jax.random.normal(b, z.shape); g, h = partes(p, z); l = ((g + h - x) ** 2).sum(-1).mean() + 10 * completa(p, c, x, z)
                if "reparto" in forma: a_, b_ = (g ** 2).sum(-1), (h ** 2).sum(-1); l += W_PISA * (jnp.abs(g) * jnp.abs(h)).sum(-1).mean() + W_REP * jnp.maximum(.2 - jnp.minimum(a_, b_) / (a_ + b_ + 1e-3), 0).mean()
                if s_:
                    w = jnp.clip(av / .1, 0, 1); z0 = fijo(cod(p, x)); y = junta(z0, jnp.roll(z0, 1, 0)) + r * jax.random.normal(d, z0.shape); s = dib(p, y) + .03 * jax.random.normal(e, x.shape); l += w * W_SIESTA * ((cod(p, s) - jnp.clip(y, -1, 1)) ** 2).sum(-1).mean()
                return l
            pd = entrenar(dia, p0, k5, PASOS, 1e-3)
            q = jax.random.PRNGKey(semilla + 5000); q1, q2, q3, _, _ = jax.random.split(q, 5)
            i1, i2 = jax.random.randint(q1, (n_,), 0, N), jax.random.randint(q2, (n_,), 0, N); su = dib(pd, junta(cod(pd, X[i1]), cod(pd, X[i2]))); (t1, d1), (t2, d2) = cual(su, L0), cual(su, ~L0); valido = float(((d1 < 4) & (d2 < 4)).mean())
            # separa: entre recuerdos con las cuatro figuras distintas de a pares, ¿el sueño trae la izquierda de uno y la derecha del otro? 0 si una mitad guarda todo
            otro = (ti[i1] != ti[i2]) & (td[i1] != td[i2]); bien = (d1 < 4) & (d2 < 4); separa = float(max((bien & otro & (t1 == ti[u]) & (t2 == td[v])).sum() / otro.sum() for u, v in ((i1, i2), (i2, i1))))
            def noche(tipo):
                if tipo == "ninguna": return pd
                def perd(p, k, av):
                    a, b, c, d, e, f, g = jax.random.split(k, 7); l = dia(p, a, 1., 64); n = 64
                    if tipo == "repaso": return l + dia(p, b, 1., 64)
                    y = junta(cod(pd, X[jax.random.randint(b, (n,), 0, N)]), cod(pd, X[jax.random.randint(c, (n,), 0, N)])); y = y + r * jax.random.normal(d, y.shape); s = fijo(dib(pd, y)) + .03 * jax.random.normal(e, (n, M)); w = jnp.ones(n)
                    if tipo == "mezcla_filtro":  # ¿el dibujo, leído y vuelto a dibujar, sigue igual? Se queda con la mitad más fiel
                        er = ((dib(pd, cod(pd, s)) - s) ** 2).sum(-1); w = 2. * (er <= jnp.median(er))
                    return l + 10 * (w * ((cod(p, s) - jnp.clip(y, -1, 1)) ** 2).sum(-1)).mean() + 10 * completa(p, g, s, y, w)
                return entrenar(perd, pd, jax.random.fold_in(k5, 9), PASOS, 1e-3)
            for tipo in ["ninguna"] if SOLO_DIA else ["ninguna", "mezcla"] + (["repaso"] if forma in ("nada", "reparto_siestas") else []) + (["mezcla_filtro"] if forma == "nada" else []):
                p = noche(tipo)
                @jax.jit
                def medir(p, k):
                    a, b, c, d, e = jax.random.split(k, 5); i = jax.random.randint(a, (n_,), 0, NF); j = (i + jax.random.randint(b, (n_,), 2, NF)) % NF; x, xi, xd = escena(c, i, j); R = dib(p, cod(p, x)); t1, _ = cual(R, L0); t2, _ = cual(R, ~L0)
                    m, lado = tapa(d, n_); cond = jnp.concatenate([x * (1 - m), m], 1)
                    def idea(k):
                        z = jax.random.normal(k, (n_, 2 * D))
                        for u in range(25): z = z + flecha(p, z, cond, jnp.full(n_, (u + .5) / 25)) / 25
                        return cual(dib(p, z), lado)[0] == jnp.where(lado, j, i)
                    ac = jax.lax.map(idea, jax.random.split(e, 8)); return ((t1 == i) & (t2 == j)).mean(), ((R - xi - xd) ** 2).sum(-1).mean(), ac.mean(), ac.any(0).mean()
                v = [float(u) for u in medir(p, q3)]
                guardar_fila("e3", dict(semilla=semilla, nivel=nivel, version=version, forma=forma, noche=tipo, reconoce=v[0], error=v[1], completa=v[2], completa_8=v[3], sueno_valido=valido, separa=separa))
if __name__ == "__main__": principal_img(correr)
