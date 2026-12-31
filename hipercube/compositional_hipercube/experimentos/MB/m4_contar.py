"""Modelo 4, Contar (101111): aprender qué significan las palabras de número escribiendo programas."""
from comun import *
N, RI, MAXR = 10, 5, 5            # cantidades y palabras 1..10; reglas para 1..5; hasta 5 reglas
REG = [(i, w) for i in range(1, RI + 1) for w in range(1, N + 1)]
FIN = ["nose", "suc", "suc2"] + [("siempre", w) for w in range(1, N + 1)]
V = len(REG) + len(FIN); TMAX = MAXR + 1
def significado(prog):
    """tabla: palabra que dice para 1..10 (0 = no sé)"""
    f = [0] * (N + 1)
    for n in range(1, N + 1):
        r = [REG[t][1] for t in prog[:-1] if REG[t][0] == n]; e = FIN[prog[-1] - len(REG)]
        if r: f[n] = r[0]
        elif e == "nose": f[n] = 0
        elif isinstance(e, tuple): f[n] = e[1]
        else:
            s = 1 if e == "suc" else 2; f[n] = f[n - s] + s if n - s >= 1 and f[n - s] and f[n - s] + s <= N else 0
    return tuple(f[1:])
COSTO_REC = 25.
def costo(prog, rec):  # más largo = menos probable; la recursión paga aparte
    return np.log(V) * len(prog) + (rec if FIN[prog[-1] - len(REG)] in ("suc", "suc2") else 0)
ALFA = .1
def ajuste(f, C):  # C[n-1,w-1] = veces que oyó w viendo n
    P = np.full((N, N), ALFA / N)
    for n, w in enumerate(f):
        if w: P[n, w - 1] += 1 - ALFA
        else: P[n] = 1 / N
    return float((C * np.log(P)).sum())
FREC = 1 / np.arange(1, N + 1) ** 2; FREC /= FREC.sum()
def oir(q, f, m, err=.05):
    C = np.zeros((N, N)); ns = q.choice(N, m, p=FREC)
    for n in ns:
        w = f[n] if f[n] and q.random() > err else q.integers(1, N + 1); C[n, w - 1] += 1
    return C
def previo(q):
    p = []
    while len(p) < MAXR and q.random() < .6:
        t = int(q.integers(len(REG)))
        if REG[t][0] not in [REG[x][0] for x in p]: p.append(t)
    return tuple(sorted(p)) + (len(REG) + int(q.integers(3) if q.random() < .7 else q.integers(3, len(FIN))),)
# descripción fija de qué hace cada pieza: la métrica impuesta
HACE = np.zeros((V, N + 4))
for t, (i, w) in enumerate(REG): HACE[t, i - 1] = w / N
for t, e in enumerate(FIN):
    if isinstance(e, tuple): HACE[len(REG) + t, :N] = e[1] / N
    HACE[len(REG) + t, N + min(t, 3)] = 1
HACE = jnp.array(HACE * 3)
DIM = HACE.shape[1]

def correr(semilla, dias=40, por_dia=10, eval_dia=25, caj=5, pasos_noche=60, rec=COSTO_REC, versiones=None):
    filas = []; verdad = tuple(range(1, N + 1))
    def red(p, C, parc, pos, libre):
        E = p["v"] if libre else HACE
        x = jnp.where(parc[..., None] >= 0, E[parc], 0.).reshape(*parc.shape[:-1], -1)
        c = jnp.concatenate([(C / (C.sum(-1, keepdims=True) + 1)).reshape(*C.shape[:-2], -1), jnp.log1p(C.sum(-1))], -1)
        return mlp(p["r"], jnp.concatenate([c, x, jax.nn.one_hot(pos, TMAX)], -1))
    from functools import partial
    op = optax.adam(1e-3)
    @partial(jax.jit, static_argnums=6)
    def noche(p, o, C, parc, pos, y, libre):
        def paso(c, d):
            p, o = c
            g = jax.grad(lambda p: -jnp.take_along_axis(jax.nn.log_softmax(red(p, d[0], d[1], d[2], libre)), d[3][:, None], 1).mean())(p)
            u, o = op.update(g, o); return (optax.apply_updates(p, u), o), None
        return jax.lax.scan(paso, (p, o), (C, parc, pos, y))[0]
    @partial(jax.jit, static_argnums=(3, 4))
    def proponer(p, C, k, libre, n):
        parc = -jnp.ones((n, TMAX), int); fin = jnp.zeros(n, bool)
        for i in range(TMAX):
            l = red(p, jnp.broadcast_to(C, (n, N, N)), parc, jnp.full(n, i), libre)
            if i == TMAX - 1: l = jnp.where(jnp.arange(V) < len(REG), -1e9, l)
            t = jax.random.categorical(jax.random.fold_in(k, i), l); parc = parc.at[:, i].set(jnp.where(fin, -1, t)); fin = fin | (t >= len(REG))
        return parc
    memo = {}
    def sig(z):
        if z not in memo: memo[z] = significado(z)
        return memo[z]
    for version in versiones or ["101111", "101110", "111111", "azar"]:
        q = np.random.default_rng(semilla); qd = np.random.default_rng(semilla + 9000); libre = version == "111111"
        k = jax.random.PRNGKey(semilla); ka, kb = jax.random.split(k)
        p = {"r": mlp_ini(ka, [N * N + N + TMAX * DIM + TMAX, 256, 256, V]), "v": jax.random.normal(kb, (V, DIM)) * float(HACE.std())}
        o = op.init(p); C = np.zeros((N, N)); cajon = []; ac = []; et = []
        for d in range(dias):
            C = C + oir(qd, verdad, por_dia); ne = eval_dia + (caj if version == "101110" else 0)
            if version == "azar": nuevos = [previo(q) for _ in range(ne)]
            else: nuevos = [tuple(int(t) for t in x if t >= 0) for x in np.array(proponer(p, jnp.array(C), jax.random.PRNGKey(semilla * 1000 + d), libre, ne))]
            nuevos = [tuple(sorted(z[:-1])) + z[-1:] for z in nuevos]
            cand = list(dict.fromkeys(nuevos + ([] if version == "101110" else cajon)))  # sin idénticos
            pt = {z: ajuste(sig(z), C) - costo(z, rec) for z in cand}
            cajon = sorted(cand, key=lambda z: -pt[z])[:caj]
            f = sig(cajon[0]); bien = [f[n] == n + 1 for n in range(N)]; ac.append(np.mean(bien))
            nivel = next((n for n in range(N) if not bien[n]), N); et.append(nivel)
            if version != "azar":
                tot = pasos_noche * 64; CC, PP, SS, YY = [], [], [], []
                suen = [previo(q) for _ in range(300 if version != 'solo_repaso' else 0)]
                for s in suen:
                    c = oir(q, sig(s), int(q.integers(5, 401)))
                    CC += [c] * len(s); PP += [list(s[:i]) + [-1] * (TMAX - i) for i in range(len(s))]; SS += range(len(s)); YY += s
                if d and version != 'solo_suenos':  # repaso: los programas del día con los datos reales
                    for z in cajon[:3]:
                        for _ in range(8): CC += [C] * len(z); PP += [list(z[:i]) + [-1] * (TMAX - i) for i in range(len(z))]; SS += range(len(z)); YY += z
                if not YY: continue
                i = q.integers(0, len(YY), tot); f4 = lambda v: jnp.array(np.array(v)[i].reshape(pasos_noche, 64, *np.array(v).shape[1:]))
                p, o = noche(p, o, f4(CC), f4(PP), f4(SS), f4(YY), libre)
        fila = dict(semilla=semilla, version=version, costo_rec=rec, aciertos=float(np.mean(ac)), final=float(ac[-1]))
        for n in (1, 2, 3, 4): fila[f"dias_nivel{n}"] = sum(e == n for e in et)
        fila["dias_todos"] = sum(e == N for e in et); fila["dia_salto"] = next((d + 1 for d, e in enumerate(et) if e == N), 99); fila["curva"] = " ".join(map(str, et))
        filas.append(fila)
    return filas
def todo(s):
    if sys.argv[1] == 'segunda': return correr(s, versiones=['101111', 'solo_suenos', 'solo_repaso', '101110', 'azar'])
    return [f for rec in (25., 8., 0.) for f in correr(s, rec=rec, versiones=None if rec == 25. else ["101111"])]
if __name__ == "__main__": principal("m4", todo)
