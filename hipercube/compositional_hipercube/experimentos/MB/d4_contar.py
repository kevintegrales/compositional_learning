"""Contar en mundos difíciles: hasta 30 palabras, muchas recursiones posibles («lo que digo para n-a, más b»), más error al oír y un rival al azar con el mismo esfuerzo."""
from comun import *
from comun_dificil import *
from functools import partial
RI, MAXR, ALFA = 5, 5, .1; TMAX = MAXR + 1
NIVELES = {"n10": (10, .05, 3), "n20": (20, .05, 6), "n30": (30, .05, 8), "n20e": (20, .25, 6)}
def correr(semilla, nivel, dias=120, por_dia=10, caj=5, pasos_noche=60, rec=25., nd=25, nsue=300):
    N, err, AB = NIVELES[nivel]
    REG = [(i, w) for i in range(1, RI + 1) for w in range(1, N + 1)]; FIN = ["nose"] + [("rec", a, b) for a in range(1, AB + 1) for b in range(1, AB + 1)] + [("siempre", w) for w in range(1, N + 1)]; REC = {NR0 for NR0 in range(len(REG) + 1, len(REG) + 1 + AB * AB)}; NR = len(REG); V = NR + len(FIN)
    memo = {}
    def sig(prog):
        if prog in memo: return memo[prog]
        f = [0] * (N + 1); e = FIN[prog[-1] - NR]
        for n in range(1, N + 1):
            r = [REG[t][1] for t in prog[:-1] if REG[t][0] == n]
            if r: f[n] = r[0]
            elif e == "nose": f[n] = 0
            elif e[0] == "siempre": f[n] = e[1]
            else: _, a, b = e; f[n] = f[n - a] + b if n - a >= 1 and f[n - a] and f[n - a] + b <= N else 0
        memo[prog] = tuple(f[1:]); return memo[prog]
    costo = lambda z: np.log(V) * len(z) + (rec if z[-1] in REC else 0)
    def ajuste(f, C):
        P = np.full((N, N), ALFA / N); f = np.array(f); P[f == 0] = 1 / N; i = np.flatnonzero(f); P[i, f[i] - 1] += 1 - ALFA; return float((C * np.log(P)).sum())
    FREC = 1 / np.arange(1, N + 1) ** 2; FREC /= FREC.sum()
    def oir(q, f, m):
        ns = q.choice(N, m, p=FREC); f = np.array(f)[ns]; w = np.where((f > 0) & (q.random(m) > err), f, q.integers(1, N + 1, m)); C = np.zeros((N, N)); np.add.at(C, (ns, w - 1), 1); return C
    def previo(q):
        p = []
        while len(p) < MAXR and q.random() < .6:
            t = int(q.integers(NR))
            if REG[t][0] not in [REG[x][0] for x in p]: p.append(t)
        return tuple(sorted(p)) + (NR + int(q.integers(len(FIN))),)
    HACE = np.zeros((V, N + 4))
    for t, (i, w) in enumerate(REG): HACE[t, i - 1] = w / N
    for t, e in enumerate(FIN):
        if e == "nose": HACE[NR + t, N] = 1
        elif e[0] == "siempre": HACE[NR + t, :N] = e[1] / N; HACE[NR + t, N + 1] = 1
        else: HACE[NR + t, N + 2] = e[1] / AB; HACE[NR + t, N + 3] = e[2] / AB
    HACE = jnp.array(HACE * 3); DIM = HACE.shape[1]; verdad = tuple(range(1, N + 1))
    def red(p, C, parc, pos, libre):
        E = p["v"] if libre else HACE; x = jnp.where(parc[..., None] >= 0, E[parc], 0.).reshape(*parc.shape[:-1], -1)
        c = jnp.concatenate([(C / (C.sum(-1, keepdims=True) + 1)).reshape(*C.shape[:-2], -1), jnp.log1p(C.sum(-1))], -1)
        return mlp(p["r"], jnp.concatenate([c, x, jax.nn.one_hot(pos, TMAX)], -1))
    op = optax.adam(1e-3)
    @partial(jax.jit, static_argnums=6)
    def noche(p, o, C, parc, pos, y, libre):
        def paso(c, d):
            p, o = c; g = jax.grad(lambda p: -jnp.take_along_axis(jax.nn.log_softmax(red(p, d[0], d[1], d[2], libre)), d[3][:, None], 1).mean())(p)
            u, o = op.update(g, o); return (optax.apply_updates(p, u), o), None
        return jax.lax.scan(paso, (p, o), (C, parc, pos, y))[0]
    @partial(jax.jit, static_argnums=(3, 4))
    def proponer(p, C, k, libre, n):
        parc = -jnp.ones((n, TMAX), int); fin = jnp.zeros(n, bool)
        for i in range(TMAX):
            l = red(p, jnp.broadcast_to(C, (n, N, N)), parc, jnp.full(n, i), libre)
            if i == TMAX - 1: l = jnp.where(jnp.arange(V) < NR, -1e9, l)
            t = jax.random.categorical(jax.random.fold_in(k, i), l); parc = parc.at[:, i].set(jnp.where(fin, -1, t)); fin = fin | (t >= NR)
        return parc
    for version in ["101111", "solo_suenos", "101110", "111111", "azar", "azar_mismo_esfuerzo"]:
        q = np.random.default_rng(semilla); qd = np.random.default_rng(semilla + 9000); libre = version == "111111"; azar = version.startswith("azar")
        ka, kb = jax.random.split(jax.random.PRNGKey(semilla)); p = {"r": mlp_ini(ka, [N * N + N + TMAX * DIM + TMAX, 256, 256, V]), "v": jax.random.normal(kb, (V, DIM)) * float(HACE.std())}
        o = op.init(p); C = np.zeros((N, N)); cajon = []; ac = []; et = []
        for d in range(dias):
            C = C + oir(qd, verdad, por_dia); ne = nd + (caj if version == "101110" else nsue if version == "azar_mismo_esfuerzo" else 0)
            nuevos = [previo(q) for _ in range(ne)] if azar else [tuple(int(t) for t in x if t >= 0) for x in np.array(proponer(p, jnp.array(C), jax.random.PRNGKey(semilla * 1000 + d), libre, ne))]
            nuevos = [tuple(sorted(z[:-1])) + z[-1:] for z in nuevos]; cand = list(dict.fromkeys(nuevos + ([] if version == "101110" else cajon)))
            pt = {z: ajuste(sig(z), C) - costo(z) for z in cand}; cajon = sorted(cand, key=lambda z: -pt[z])[:caj]
            f = sig(cajon[0]); bien = [f[n] == n + 1 for n in range(N)]; ac.append(np.mean(bien)); et.append(next((n for n in range(N) if not bien[n]), N))
            if azar: continue
            CC, PP, SS, YY = [], [], [], []
            for s in [previo(q) for _ in range(nsue)]:
                c = oir(q, sig(s), int(q.integers(5, 601))); CC += [c] * len(s); PP += [list(s[:i]) + [-1] * (TMAX - i) for i in range(len(s))]; SS += range(len(s)); YY += s
            if d and version != "solo_suenos":
                for z in cajon[:3]:
                    for _ in range(8): CC += [C] * len(z); PP += [list(z[:i]) + [-1] * (TMAX - i) for i in range(len(z))]; SS += range(len(z)); YY += z
            i = q.integers(0, len(YY), pasos_noche * 64); f4 = lambda v: np.array(v, np.float32 if v is CC else np.int32)[i].reshape(pasos_noche, 64, *np.shape(v[0]))
            p, o = noche(p, o, f4(CC), f4(PP), f4(SS), f4(YY), libre)
        orden = all(b >= a for a, b in zip(et, et[1:])) and len({x for x in et if 0 < x < N}) >= 2
        guardar_fila("d4", dict(semilla=semilla, nivel=nivel, version=version, aciertos=float(np.mean(ac)), final=float(ac[-1]), dia_salto=next((d + 1 for d, e in enumerate(et) if e == N), 99), en_orden=int(orden), curva=" ".join(map(str, et))))
if __name__ == "__main__": principal_dificil(correr)
