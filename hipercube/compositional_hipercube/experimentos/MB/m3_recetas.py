"""Modelo 3, Recetas (101011): Torre de Hanoi desde fotos; busca de dia, junta instrucciones de noche."""
from comun import *
from collections import Counter
import heapq
ND, D, L = 5, 16, 5
SEGUNDA = sys.argv[1:2] == ['segunda']
EST = np.array(np.unravel_index(np.arange(3 ** ND), (3,) * ND)).T  # disco 0 = el más chico
IND = {tuple(e): i for i, e in enumerate(EST)}
PARES = [(a, b) for a in range(3) for b in range(3) if a != b]
def mover(e, a, b):
    e = list(e); A = [d for d in range(ND) if e[d] == a]; B = [d for d in range(ND) if e[d] == b]
    if A and (not B or A[0] < B[0]): e[A[0]] = b
    return tuple(e)
SIG = np.array([[IND[mover(e, a, b)] for a, b in PARES] for e in EST])
def dibujar(e):
    im = np.zeros((ND, 3 * 11))
    for p in range(3):
        for h, d in enumerate(sorted([d for d in range(ND) if e[d] == p], reverse=True)):
            im[ND - 1 - h, p * 11 + 5 - d - 1: p * 11 + 5 + d + 2] = 1
    return im.ravel()
IMG = jnp.array(np.array([dibujar(e) for e in EST])); NI = IMG.shape[1]
NIV = jnp.linspace(-1, 1, L)
DIST = np.full((len(EST),) * 2, 99)
for s in range(len(EST)):
    DIST[s, s] = 0; q = [s]
    for u in q:
        for v in SIG[u]:
            if DIST[s, v] == 99: DIST[s, v] = DIST[s, u] + 1; q.append(v)

def correr(semilla, presupuesto=800, noches=3, ntareas=100, nuevas=4):
    k0 = jax.random.PRNGKey(semilla); rng = np.random.default_rng(semilla); filas = []
    ka, kb, kc, kd = jax.random.split(k0, 4)
    foto = lambda k, s: IMG[s] + .2 * jax.random.normal(k, (*s.shape, NI))
    suave = lambda p, x: jnp.tanh(mlp(p["e"], x)); red = lambda z: jnp.round((z + 1) / 2 * (L - 1)) / (L - 1) * 2 - 1
    def p_ae(p, k, av):
        a, b, c, d = jax.random.split(k, 4); s = jax.random.randint(a, (128,), 0, len(EST))
        z = suave(p, foto(b, s)); q = z + jax.lax.stop_gradient(red(z) - z)
        borde = jnp.maximum(jnp.abs(z - jax.lax.stop_gradient(red(z))) - .08, 0).sum(-1).mean()
        z2 = suave(p, foto(d, s))
        return ((mlp(p["d"], q) - foto(c, s)) ** 2).sum(-1).mean() + (av > .4) * (2 * borde + 4 * ((z - z2) ** 2).sum(-1).mean())
    ae = entrenar(p_ae, {"e": mlp_ini(ka, [NI, 256, 256, D]), "d": mlp_ini(kb, [D, 256, NI])}, kc, 12000, 1e-3)
    codigo = jax.jit(lambda k, s: jnp.round((suave(ae, foto(k, s)) + 1) / 2 * (L - 1)).astype(int))
    todos = codigo(jax.random.PRNGKey(semilla + 99), jnp.repeat(jnp.arange(len(EST)), 20)).reshape(len(EST), 20, D)
    moda = np.array([Counter(map(tuple, np.array(x))).most_common(1)[0][0] for x in todos])
    estable = float((np.array(todos) == moda[:, None]).all(-1).mean()); distintos = len({tuple(x) for x in moda}) / len(EST)
    def ent_din(ce, trans, k, pasos):
        """trans(k, n) -> estado, instruccion, estado siguiente (se mira una foto) o código soñado"""
        def f(p, k, _):
            a, b, c = jax.random.split(k, 3); s, ac, s2 = trans(a, 256)
            x = codigo(b, s) / (L - 1) * 2 - 1; y = codigo(c, s2) if s2.ndim == 1 else s2
            o = mlp(p, jnp.concatenate([x, jax.nn.one_hot(ac, NA)], -1)).reshape(-1, D, L)
            if ce: return -jnp.take_along_axis(jax.nn.log_softmax(o), y[..., None], -1).sum(1).mean()
            return ((o.sum(-1) - (y / (L - 1) * 2 - 1)) ** 2).sum(-1).mean() * 4
        return entrenar(f, mlp_ini(k, [D + NA, 256, 256, D * L]), jax.random.fold_in(k, 7), pasos)
    NA = 6 + noches * nuevas; sig = jnp.array(SIG)
    def base(k, n):
        a, b = jax.random.split(k); s = jax.random.randint(a, (n,), 0, len(EST)); ac = jax.random.randint(b, (n,), 0, 6); return s, ac, sig[s, ac]
    def tabla(p, ce):
        def f(z, a):
            o = mlp(p, jnp.concatenate([z / (L - 1) * 2 - 1, jax.nn.one_hot(a, NA)], -1)).reshape(-1, D, L)
            return o.argmax(-1) if ce else jnp.clip(jnp.round((o.sum(-1) + 1) / 2 * (L - 1)), 0, L - 1).astype(int)
        f = jax.jit(f); memo = {}
        def g(z, na):  # todas las instrucciones desde un código
            if z not in memo: memo[z] = [tuple(x) for x in np.array(f(jnp.tile(jnp.array(z), (NA, 1)), jnp.arange(NA)))]
            return memo[z][:na]
        return g
    def buscar(g, ini, meta, na, modo, guia=None, arbol=None, extra=0, memoria=True):
        tope = presupuesto + extra
        cerca = lambda u, v: sum(abs(a - b) for a, b in zip(u, v)) <= 1
        if ini == meta: return [], 0
        if guia is not None:  # primero lo que la intuición cree más probable
            cola = [(0., 0, ini, [])]; cerrados = set(); gasto = 0; n = 1
            while cola and gasto < tope:
                c, _, z, r = heapq.heappop(cola)
                if memoria and z in cerrados: continue
                cerrados.add(z); lp = guia(z, meta)
                for a, y in enumerate(g(z, na)):
                    gasto += 1
                    if (y == meta) if memoria else cerca(y, meta): return r + [a], gasto
                    if not memoria or y not in cerrados: heapq.heappush(cola, (c - lp[a], n, y, r + [a])); n += 1
            return None, gasto
        cola = [(ini, [])]; vistos = {ini}; gasto = 0; i = 0
        while i < len(cola) and gasto < tope:
            z, r = cola[i]; i += 1
            for a, y in enumerate(g(z, na)):
                gasto += 1
                if (y == meta) if modo == "igual" else cerca(y, meta): return r + [a], gasto
                if modo == "igual":
                    if y in vistos: continue
                    vistos.add(y)
                elif modo == "parecido":
                    if any(cerca(y, v) for v in vistos): continue
                    vistos.add(y)
                cola.append((y, r + [a]))
                if arbol is not None: arbol.append((ini, y, r + [a]))
        return None, gasto
    def expandir(r, mac): return [q for a in r for q in ([a] if a < 6 else expandir(mac[a - 6], mac))]
    def dia(g, na, modo, mac, sem, guia=None, arbol=None, extra=0, memoria=True):
        q = np.random.default_rng(sem); bien = 0; gasto = 0; rec = []
        for j in range(ntareas):
            s, m = q.integers(0, len(EST), 2); zs, zm = np.array(codigo(jax.random.PRNGKey(sem * 1000 + j), jnp.array([s, m])))
            r, c = buscar(g, tuple(map(int, zs)), tuple(map(int, zm)), na, modo, guia, arbol, extra, memoria); gasto += c
            if r is None: continue
            u = s
            for a in expandir(r, mac): u = SIG[u, a]
            if u == m: bien += 1; rec.append(r)
        return bien / ntareas, gasto / ntareas, rec
    pce = ent_din(True, base, kd, 6000); pms = ent_din(False, base, kd, 6000)
    def acierto(g): return float(np.mean([g(tuple(map(int, moda[s])), 6)[a] == tuple(moda[SIG[s, a]]) for s in range(len(EST)) for a in range(6)]))
    g = tabla(pce, True); gm = tabla(pms, False)
    com = dict(semilla=semilla, codigo_estable=estable, codigos_distintos=distintos)
    ex = semilla + 500
    for version, h, modo in [("101011_dia", g, "igual"), ("101010_sin_comparar", g, "nada"), ("101010_parecido", g, "parecido"), ("100011", gm, "igual")]:
        b, c, _ = dia(h, 6, modo, [], ex); filas.append(dict(com, version=version, metas=b, gasto=c, un_paso=acierto(h)))
    for version in () if SEGUNDA else ("101011_noche", "101011_noche_azar"):
        mac = []; gg = g; q = np.random.default_rng(semilla + 7)
        for n in range(noches):
            _, _, rec = dia(gg, 6 + len(mac), "igual", mac, semilla * 10 + 700 + n)
            cu = Counter((a, b) for r in rec for a, b in zip(r[:-1], r[1:]))
            orden = [x for x, _ in cu.most_common()] if version == "101011_noche" else [tuple(q.integers(0, 6 + len(mac), 2)) for _ in range(200)]
            ya = {tuple(expandir(m, mac)) for m in mac}; add = 0
            for m in orden:
                e = tuple(expandir(m, mac))
                if add < nuevas and e not in ya: ya.add(e); mac = mac + [m]; add += 1
            # de noche sueña cada instrucción nueva encadenando el predictor, y aprende a dar ese salto de una vez
            def lleva(z, r):
                for a in r: z = g(z, 6)[a]
                return z
            T = np.array([[lleva(tuple(map(int, moda[s])), [a] if a < 6 else expandir(mac[a - 6], mac)) for a in range(6 + len(mac))] for s in range(len(EST))]); T = jnp.array(T)
            def tr(k, nn, T=T):
                a, b = jax.random.split(k); s = jax.random.randint(a, (nn,), 0, len(EST)); ac = jax.random.randint(b, (nn,), 0, T.shape[1]); return s, ac, T[s, ac]
            gg = tabla(ent_din(True, tr, jax.random.fold_in(kd, n), 6000), True)
        b, c, _ = dia(gg, 6 + len(mac), "igual", mac, ex); filas.append(dict(com, version=version, metas=b, gasto=c, un_paso=acierto(gg)))
    # otra noche: repasa los árboles que imaginó de día y aprende qué instrucción conviene primero
    for version in ("101011_intuicion",):
        arbol = []; esf = 0
        _, c, _ = dia(g, 6, "igual", [], semilla * 10 + 700, None, arbol); esf = c * ntareas
        Z, M, A = [], [], []; sel = rng.permutation(len(arbol))[:20000]
        for h in sel:
            z, meta, r = arbol[h]
            for a in r: Z.append(z); M.append(meta); A.append(a); z = g(z, 6)[a]
        Z, M, A = (jnp.array(np.array(v)) for v in (Z, M, A)); n = len(A)
        ent = lambda z, m: jnp.concatenate([z / (L - 1) * 2 - 1, m / (L - 1) * 2 - 1], -1)
        def pg(p, k, _):
            i = jax.random.randint(k, (256,), 0, n); return -jnp.take_along_axis(jax.nn.log_softmax(mlp(p, ent(Z[i], M[i]))), A[i][:, None], 1).mean()
        pgu = entrenar(pg, mlp_ini(kd, [2 * D, 256, 256, 6]), jax.random.fold_in(kd, 9), 6000)
        fg = jax.jit(lambda z, m: jax.nn.log_softmax(mlp(pgu, ent(z, m)))); mem = {}
        def guia(z, m):
            if (z, m) not in mem: mem[z, m] = np.array(fg(jnp.array(z), jnp.array(m)))
            return mem[z, m]
        b, c, _ = dia(g, 6, "igual", [], ex, guia); filas.append(dict(com, version=version, metas=b, gasto=c, un_paso=acierto(g), esfuerzo_dia=esf))
        if SEGUNDA:  # la misma intuición sin recordar por dónde pasó y con meta parecida
            b, c, _ = dia(g, 6, "igual", [], ex, guia, memoria=False); filas.append(dict(com, version="101010_intuicion", metas=b, gasto=c, un_paso=acierto(g)))
        # despierto: no aprende de noche, pero recibe en cada tarea las predicciones que costó la noche
        b, c, _ = dia(g, 6, 'igual', [], ex, extra=esf / ntareas); filas.append(dict(com, version='101011_despierto', metas=b, gasto=c, un_paso=acierto(g)))
    for f in filas: f.setdefault("esfuerzo_dia", 0.)
    return filas
if __name__ == "__main__": principal("m3", correr)
