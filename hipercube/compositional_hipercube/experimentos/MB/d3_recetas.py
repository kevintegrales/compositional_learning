"""Recetas en mundos difíciles: Hanoi de 5, 6 y 7 discos, fotos muy ruidosas y el rompecabezas de 8 piezas.
Metas reservadas (20 % de las posiciones) que la intuición nunca vio como meta; una o tres noches."""
from comun import *
from comun_dificil import *
from collections import Counter
import heapq, itertools
L = 5
PESO = .6  # cuánto pesa lo ya caminado frente a lo que falta, en el rival con distancia estimada
NIVELES = {"h5": ("h", 5, .2, 16), "h6": ("h", 6, .2, 16), "h7": ("h", 7, .2, 16), "h6r": ("h", 6, .35, 16), "p8": ("p", 8, .2, 24)}
def hanoi(ND):
    EST = np.array(np.unravel_index(np.arange(3 ** ND), (3,) * ND)).T; pot = 3 ** np.arange(ND - 1, -1, -1); PARES = [(a, b) for a in range(3) for b in range(3) if a != b]
    def mover(e, a, b):
        e = list(e); A = [d for d in range(ND) if e[d] == a]; B = [d for d in range(ND) if e[d] == b]
        if A and (not B or A[0] < B[0]): e[A[0]] = b
        return int(np.dot(e, pot))
    an = 2 * ND + 1
    def dib(e):
        im = np.zeros((ND, 3 * an))
        for p in range(3):
            for h, d in enumerate(sorted([d for d in range(ND) if e[d] == p], reverse=True)): im[ND - 1 - h, p * an + ND - d - 1: p * an + ND + d + 2] = 1
        return im.ravel()
    return np.array([[mover(e, a, b) for a, b in PARES] for e in EST]), np.array([dib(e) for e in EST], np.uint8)
def puzzle():
    P = np.array(list(itertools.permutations(range(9))), np.int8)
    inv = np.zeros(len(P), int); H = [np.zeros(len(P), int)]
    for i in range(9):
        for j in range(i + 1, 9): inv += (P[:, i] > P[:, j]) & (P[:, i] > 0) & (P[:, j] > 0)
    P = P[inv % 2 == 0]; pot = 9 ** np.arange(9); cla = P @ pot; o = np.argsort(cla); P, cla = P[o], cla[o]
    hueco = (P == 0).argmax(1); f, c = hueco // 3, hueco % 3; S = []
    for df, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        f2, c2 = f + df, c + dc; ok = (f2 >= 0) & (f2 < 3) & (c2 >= 0) & (c2 < 3); h2 = np.where(ok, f2 * 3 + c2, hueco)
        Q = P.copy(); i = np.arange(len(P)); Q[i, hueco] = P[i, h2]; Q[i, h2] = 0; S.append(np.searchsorted(cla, Q @ pot))
    q = np.random.default_rng(0); G = np.zeros((9, 16), np.uint8)
    for d in range(1, 9): G[d, q.permutation(16)[:8]] = 1
    return np.array(S).T, G[P].reshape(len(P), -1)

def correr(semilla, nivel, presupuesto=800, ntareas=100):
    tipo, ND, ruido, D = NIVELES[nivel]; SIG, I = hanoi(ND) if tipo == "h" else puzzle()
    NE, NA = SIG.shape; IMG = jnp.array(I); NI = I.shape[1]; k0 = jax.random.PRNGKey(semilla); rng = np.random.default_rng(semilla)
    reservada = np.random.default_rng(semilla + 31).random(NE) < .2
    muestra = np.arange(NE) if NE < 1000 else rng.choice(NE, 1000, replace=False)
    ka, kb, kc, kd = jax.random.split(k0, 4); an = 256 if tipo == "h" else 512; dur = 1 if nivel == "h5" else 2
    foto = lambda k, s: IMG[s].astype(float) + ruido * jax.random.normal(k, (*s.shape, NI))
    suave = lambda p, x: jnp.tanh(mlp(p["e"], x)); red = lambda z: jnp.round((z + 1) / 2 * (L - 1)) / (L - 1) * 2 - 1
    def p_ae(p, k, av):
        a, b, c, d = jax.random.split(k, 4); s = jax.random.randint(a, (128,), 0, NE)
        z = suave(p, foto(b, s)); q = z + jax.lax.stop_gradient(red(z) - z)
        borde = jnp.maximum(jnp.abs(z - jax.lax.stop_gradient(red(z))) - .08, 0).sum(-1).mean(); z2 = suave(p, foto(d, s))
        return ((mlp(p["d"], q) - foto(c, s)) ** 2).sum(-1).mean() + (av > .4) * (2 * borde + 4 * ((z - z2) ** 2).sum(-1).mean())
    ae = entrenar(p_ae, {"e": mlp_ini(ka, [NI, an, an, D]), "d": mlp_ini(kb, [D, an, NI])}, kc, 12000 * dur, 1e-3)
    codigo = jax.jit(lambda k, s: jnp.round((suave(ae, foto(k, s)) + 1) / 2 * (L - 1)).astype(int))
    todos = np.array(codigo(jax.random.PRNGKey(semilla + 99), jnp.repeat(jnp.array(muestra), 20))).reshape(len(muestra), 20, D)
    moda = [Counter(map(tuple, x.tolist())).most_common(1)[0][0] for x in todos]
    estable = float((todos == np.array(moda)[:, None]).all(-1).mean()); distintos = len(set(moda)) / len(moda)
    sig = jnp.array(SIG); ent1 = lambda z: z / (L - 1) * 2 - 1
    def ent_din(ce):
        def f(p, k, _):
            a, b, c, d = jax.random.split(k, 4); s = jax.random.randint(a, (256,), 0, NE); ac = jax.random.randint(d, (256,), 0, NA); y = codigo(c, sig[s, ac])
            o = mlp(p, jnp.concatenate([ent1(codigo(b, s)), jax.nn.one_hot(ac, NA)], -1)).reshape(-1, D, L)
            if ce: return -jnp.take_along_axis(jax.nn.log_softmax(o), y[..., None], -1).sum(1).mean()
            return ((o.sum(-1) - ent1(y)) ** 2).sum(-1).mean() * 4
        return entrenar(f, mlp_ini(kd, [D + NA, an, an, D * L]), jax.random.fold_in(kd, 7), 8000 * dur)
    def tabla(p, ce):
        @jax.jit
        def f(z):
            o = mlp(p, jnp.concatenate([jnp.tile(ent1(z), (NA, 1)), jnp.eye(NA)], -1)).reshape(-1, D, L)
            return o.argmax(-1) if ce else jnp.clip(jnp.round((o.sum(-1) + 1) / 2 * (L - 1)), 0, L - 1).astype(int)
        memo = {}
        def g(z):
            if z not in memo: memo[z] = [tuple(x) for x in np.array(f(np.array(z))).tolist()]
            return memo[z]
        return g
    cerca = lambda u, v: sum(abs(a - b) for a, b in zip(u, v)) <= 1
    def buscar(g, ini, meta, modo, guia, arbol, tope):
        igual = modo == "igual"; es = (lambda y: y == meta) if igual else (lambda y: cerca(y, meta))
        if es(ini): return [], 0
        costo = getattr(guia, "q", False); cola = [(0., 0, ini, ())]; vistos = {ini}; V = np.zeros((tope + 12, D), np.int8); V[0] = ini; nv = 1; gasto = 0; n = 1; i = 0
        while (cola if guia else i < len(cola)) and gasto < tope:
            if guia: c, _, z, r = heapq.heappop(cola)
            else: c, _, z, r = cola[i]; i += 1
            lp = guia(z, meta) if guia else None
            for a, y in enumerate(g(z)):
                gasto += 1
                if es(y): return list(r) + [a], gasto
                if modo != "nada":
                    if y in vistos or (modo == "parecido" and (np.abs(V[:nv] - np.array(y, np.int8)).sum(1) <= 1).any()): continue
                    vistos.add(y); V[nv] = y; nv += 1
                e = ((PESO * (len(r) + 1) + lp[a] if costo else c - lp[a]) if guia else 0, n, y, r + (a,)); n += 1
                if guia: heapq.heappush(cola, e)
                else: cola.append(e)
                if arbol is not None: arbol.append((ini, y, r + (a,)))
        return None, gasto
    def dia(g, modo, sem, guia=None, arbol=None, extra=0, nt=ntareas):
        q = np.random.default_rng(sem); bien = []; gasto = 0; nueva = []
        for j in range(nt):
            s = int(q.integers(NE)); libre = q.random() < .5
            while True:  # la mitad de las metas de prueba son posiciones reservadas
                if tipo == "h": m = int(q.integers(NE))
                else:
                    m = s; ant = -1  # camina sin devolverse entre 8 y 24 pasos
                    for _ in range(int(q.integers(8, 25))): op_ = [int(x) for x in SIG[m] if x != m and x != ant]; ant, m = m, op_[q.integers(len(op_))]
                if m != s and (arbol is not None or reservada[m] != libre): break
            zs, zm = np.array(codigo(jax.random.PRNGKey(sem * 1000 + j), jnp.array([s, m]))).tolist()
            r, c = buscar(g, tuple(zs), tuple(zm), modo, guia, arbol, int(presupuesto + extra)); gasto += c; u = s
            for a in r or []: u = SIG[u, a]
            bien.append(r is not None and u == m); nueva.append(not libre)
        bien, nueva = np.array(bien), np.array(nueva)
        return dict(metas=bien.mean(), metas_nuevas=bien[nueva].mean() if nueva.any() else 0., metas_conocidas=bien[~nueva].mean() if (~nueva).any() else 0., gasto=gasto / nt)
    g, gm = tabla(ent_din(True), True), tabla(ent_din(False), False)
    # aciertos de un paso: código predicho igual al código más común de la posición siguiente
    ms = muestra[:300]; sg = np.array(codigo(jax.random.PRNGKey(5), jnp.repeat(sig[ms].ravel(), 9))).reshape(-1, 9, D); md = {int(s): moda[i] for i, s in enumerate(muestra)}
    msg = [Counter(map(tuple, x.tolist())).most_common(1)[0][0] for x in sg]
    acierto = lambda g: float(np.mean([g(md[int(s)])[a] == msg[i * NA + a] for i, s in enumerate(ms) for a in range(NA)]))
    com = dict(semilla=semilla, nivel=nivel, codigo_estable=estable, codigos_distintos=distintos); ex = semilla + 500; pasos = {g: acierto(g), gm: acierto(gm)}
    def anota(version, h, r, esf=0.): guardar_fila("d3", dict(com, version=version, **{k: float(v) for k, v in r.items()}, un_paso=pasos[h], esfuerzo_noche=float(esf)))
    ent = lambda z, m: jnp.concatenate([ent1(z), ent1(m)], -1); fg = jax.jit(lambda p, z, m: jax.nn.log_softmax(mlp(p, ent(z, m))))
    es_res = {}
    def de_red(p):
        mem = {}
        def guia(z, m):
            if (z, m) not in mem: mem[z, m] = np.array(fg(p, np.array(z), np.array(m))).tolist()
            return mem[z, m]
        return guia
    op = optax.adam(1e-3)
    @jax.jit
    def tramo(p, o, Z, M, A, n, k):
        def paso(c, i):
            p, o = c; j = jax.random.randint(jax.random.fold_in(k, i), (256,), 0, n)
            gr = jax.grad(lambda p: -jnp.take_along_axis(jax.nn.log_softmax(mlp(p, ent(Z[j], M[j]))), A[j][:, None], 1).mean())(p)
            u, o = op.update(gr, o); return (optax.apply_updates(p, u), o), None
        return jax.lax.scan(paso, (p, o), jnp.arange(6000))[0]
    MAXF = 600000
    def dormir(est, Z, M, A, k, veces=1):
        n = min(len(A), MAXF); i = rng.permutation(len(A))[:n]; z0 = np.zeros((MAXF, D), np.int8); m0 = z0.copy(); a0 = np.zeros(MAXF, np.int32)
        z0[:n], m0[:n], a0[:n] = np.array(Z, np.int8)[i], np.array(M, np.int8)[i], np.array(A)[i]; p, o = est
        for v in range(veces): p, o = tramo(p, o, z0, m0, a0, n, jax.random.fold_in(kd, 100 * k + v))
        return p, o
    # reservadas: se quitan de los datos de noche las metas cuyo código más común pertenece a una posición reservada
    cod_res = set()
    rr = np.flatnonzero(reservada)
    for t in range(3):
        for b in range(0, len(rr), 4096): cod_res.update(map(tuple, np.array(codigo(jax.random.PRNGKey(17 + t + 10 * b), jnp.array(rr[b:b + 4096]))).tolist()))
    def desplegar(g, arbol):
        arbol = [x for x in arbol if x[1] not in cod_res]; Z, M, A = [], [], []
        for h in rng.permutation(len(arbol))[:20000]:
            z, meta, r = arbol[h]
            for a in r: Z.append(z); M.append(meta); A.append(a); z = g(z)[a]
        return Z, M, A
    def despiertos(e1, e3, e10):
        for v, e in ((1, e1), (3, e3), (10, e10)): anota(f"101011_despierto{v}", g, dia(g, "igual", ex, extra=e / ntareas))
    # si una corrida anterior ya midió todo menos los despiertos, solo se calculan esos (redes iguales: misma semilla)
    r_ = f"resultados/dificil/d3_{sys.argv[1]}.csv"
    if os.path.exists(r_):
        previas = {f["version"]: f for f in csv.DictReader(open(r_)) if f["semilla"] == str(semilla) and f["nivel"] == nivel}
        if "101011_vivido" in previas:
            c = dia(g, "igual", ex); assert abs(c["metas"] - float(previas["101011_dia"]["metas"])) < 1e-9 and abs(c["gasto"] - float(previas["101011_dia"]["gasto"])) < 1e-6, "no reproduce la corrida anterior"
            return despiertos(*(float(previas[f"101011_noche{n}"]["esfuerzo_noche"]) for n in (1, 3, 10)))
    def inicio(): p = mlp_ini(jax.random.fold_in(kd, 9), [2 * D, an, an, NA]); return p, op.init(p)
    anota("101011_dia", g, dia(g, "igual", ex)); anota("101010_parecido", g, dia(g, "parecido", ex)); anota("101010_sin_comparar", g, dia(g, "nada", ex)); anota("100011_dia", gm, dia(gm, "igual", ex))
    for nombre, h in (("101011", g), ("100011", gm)):  # diez días con sus noches
        est = inicio(); arbol = []; esf = 0.; guia = None
        for n in range(10):
            a = []; r = dia(h, "igual", semilla * 10 + 700 + n, guia, a); esf += r["gasto"] * ntareas; arbol += a
            est = dormir(est, *desplegar(h, arbol), n); guia = de_red(est[0])
            if n in (0, 2, 9): anota(f"{nombre}_noche{n + 1}", h, dia(h, "igual", ex, guia), esf)
            if n == 0 and nombre == "101011": anota("101010_noche1_parecido", g, dia(g, "parecido", ex, guia), esf); esf1 = esf
            if n == 2 and nombre == "101011": esf3 = esf
        if nombre == "101011": esf10 = esf
    arbol = []; e = 0.  # los mismos tres días seguidos y una sola noche larga
    for n in range(3): e += dia(g, "igual", semilla * 10 + 700 + n, None, arbol)["gasto"] * ntareas
    est = dormir(inicio(), *desplegar(g, arbol), 5, 3); anota("101011_noche_unica", g, dia(g, "igual", ex, de_red(est[0])), e)
    # rival al estilo de DeepCubeAI: con los mismos caminos imaginados aprende cuánto falta (Q) y busca con camino + lo que falta
    @jax.jit
    def tramo_q(p, pb, o, Z, M, A, Y, F, n, k):
        def paso(c, i):
            p, pb, o = c; j = jax.random.randint(jax.random.fold_in(k, i), (256,), 0, n)
            y = 1 + jnp.where(F[j], 0., jnp.maximum(mlp(pb, ent(Y[j], M[j])).min(-1), 0) * 10); y = jax.lax.stop_gradient(jnp.minimum(y, 200.) / 10)
            gr = jax.grad(lambda p: ((jnp.take_along_axis(mlp(p, ent(Z[j], M[j])), A[j][:, None], 1)[:, 0] - y) ** 2).mean())(p)
            u, o = op.update(gr, o); p = optax.apply_updates(p, u); pb = jax.tree.map(lambda a, b: .995 * a + .005 * b, pb, p); return (p, pb, o), None
        return jax.lax.scan(paso, (p, pb, o), jnp.arange(6000))[0]
    fq = jax.jit(lambda p, z, m: mlp(p, ent(z, m)) * 10)
    for nombre, h in (("101011", g), ("100011", gm)):
        arbol = []; dia(h, "igual", semilla * 10 + 700, None, arbol); Z, M, A = desplegar(h, arbol); i = rng.permutation(len(A))[:MAXF]; Z, M, A = [Z[t] for t in i], [M[t] for t in i], [A[t] for t in i]
        # todas las acciones, no solo la del camino: la mitad se cambia por una al azar
        A = [int(rng.integers(NA)) if rng.random() < .5 else a for a in A]; Y = [h(z)[a] for z, a in zip(Z, A)]; F = [y == m for y, m in zip(Y, M)]
        rel = lambda v, t: np.resize(np.array(v, t), (MAXF,) + np.shape(v[0])); D5 = [rel(Z, np.int8), rel(M, np.int8), rel(A, np.int32), rel(Y, np.int8), rel(F, bool)]
        p, o = inicio(); pb = p
        for v in range(3): p, pb, o = tramo_q(p, pb, o, *D5, min(len(A), MAXF), jax.random.fold_in(kd, 900 + v))
        mq = {}
        def guia(z, m, p=p, mq=mq):
            if (z, m) not in mq: mq[z, m] = np.array(fq(p, np.array(z), np.array(m))).tolist()
            return mq[z, m]
        guia.q = True; anota(f"{nombre}_cuanto_falta", h, dia(h, "igual", ex, guia), esf1)
    # aprende de caminatas reales en vez de caminos imaginados, con igual cantidad de pasos que la primera noche
    Z, M, A = [], [], []; q = np.random.default_rng(semilla + 41)
    for c in range(int(esf1) // 50):
        s = [int(q.integers(NE))]; ac = []
        for _ in range(50): a = int(q.integers(NA)); ac.append(a); s.append(int(SIG[s[-1], a]))
        z = [tuple(x) for x in np.array(codigo(jax.random.PRNGKey(c + 7000), jnp.array(s))).tolist()]
        for i in range(50):
            for _ in range(8):
                j = int(q.integers(i + 1, min(i + 26, 51)))
                if not reservada[s[j]] and s[j] != s[i]: Z.append(z[i]); M.append(z[j]); A.append(ac[i])
    est = dormir(inicio(), Z, M, A, 7); anota("101011_vivido", g, dia(g, "igual", ex, de_red(est[0])), esf1)
    despiertos(esf1, esf3, esf10)
if __name__ == "__main__": principal_dificil(correr)
