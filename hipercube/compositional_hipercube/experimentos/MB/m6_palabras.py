"""Modelo 6, Primeras palabras (110111): cortar habla continua donde las apuestas se separan."""
from comun import *
from collections import Counter
NS, DS, K = 12, 8, 16
def corte(x):  # umbral que mejor separa en dos grupos (Otsu)
    u = np.quantile(x, np.linspace(.02, .98, 97)); v = [(x <= t).mean() * (x > t).mean() * (x[x <= t].mean() - x[x > t].mean()) ** 2 if (x <= t).any() and (x > t).any() else 0 for t in u]
    return u[int(np.argmax(v))]
def correr(semilla, ruidos=(.2, .35, .5), palabras=180, pasos=3000, H=4):
    filas = []
    for ruido in ruidos:
        q = np.random.default_rng(semilla); P = q.standard_normal((NS, DS)); P /= np.linalg.norm(P, axis=1, keepdims=True) / 1.5
        W = q.permutation(NS).reshape(4, 3); u = [int(q.integers(4))]
        while len(u) < palabras: 
            w = int(q.integers(4)); 
            if w != u[-1]: u.append(w)
        sil = W[u].ravel(); fin = np.tile([0, 0, 1], palabras); X = P[sil] + ruido * q.standard_normal((len(sil), DS))
        # unidades: k-medias con inicio repartido, el mejor de 5
        mejor = None
        for r in range(5):
            C = [X[q.integers(len(X))]]
            for _ in range(K - 1): d = np.min([((X - c) ** 2).sum(1) for c in C], 0); C.append(X[q.choice(len(X), p=d / d.sum())])
            C = np.array(C)
            for _ in range(30):
                j = ((X[:, None] - C) ** 2).sum(-1).argmin(1); C = np.array([X[j == c].mean(0) if (j == c).any() else C[c] for c in range(K)])
            e = ((X - C[j]) ** 2).sum()
            if mejor is None or e < mejor[0]: mejor = (e, C, j)
        _, C, U = mejor; real = np.array([Counter(sil[U == c]).most_common(1)[0][0] if (U == c).any() else -1 for c in range(K)])
        pureza = float((real[U] == sil).mean())
        O = jnp.array(np.concatenate([np.eye(K)[U[1:-1]], np.eye(K)[U[:-2]]], 1)); Y = jnp.array(X[2:]); YU = jnp.array(U[2:]); k = jax.random.PRNGKey(semilla)
        def ent(h, clas):
            def f(p, kk, _):
                i = jax.random.randint(kk, (128,), 0, len(Y)); o = mlp(p, O[i])
                if clas: return -jnp.take_along_axis(jax.nn.log_softmax(o), YU[i][:, None], 1).mean()
                d = ((o.reshape(-1, h, DS) - Y[i][:, None]) ** 2).sum(-1); return (.9 * d.min(1) + .1 * d.mean(1)).mean()
            return np.array(mlp(entrenar(f, mlp_ini(k, [2 * K, 128, K if clas else h * DS]), jax.random.fold_in(k, 3), pasos), O))
        ap = ent(H, False).reshape(-1, H, DS); una = ent(1, False); lo = ent(1, True); lo = np.exp(lo - lo.max(1, keepdims=True)); lo /= lo.sum(1, keepdims=True)
        # cada apuesta pasa a su unidad más cercana; la señal es cuánto se separan esas unidades
        aj = C[((ap[:, :, None] - C) ** 2).sum(-1).argmin(-1)]; una_j = C[((una[:, None] - C) ** 2).sum(-1).argmin(-1)]
        sep = np.linalg.norm(aj[:, :, None] - aj[:, None], axis=-1).mean((1, 2))
        sorp = np.linalg.norm(una_j - C[U[2:]], axis=1); DC = np.linalg.norm(C[:, None] - C[None], axis=-1); sepc = np.einsum('ni,ij,nj->n', lo, DC, lo); entro = -(lo * np.log(lo + 1e-9)).sum(1)
        pb = np.zeros((K, K)); np.add.at(pb, (U[:-1], U[1:]), 1); pb /= np.maximum(pb.sum(1, keepdims=True), 1)
        ps = np.zeros((NS, NS)); np.add.at(ps, (sil[:-1], sil[1:]), 1); ps /= np.maximum(ps.sum(1, keepdims=True), 1)
        verd = {tuple(w) for w in W}
        def f1a(a, b): vp = (a & b).sum(); return 2 * vp / max(a.sum() + b.sum(), 1)
        def lexico(cor, exacta):  # cor[i]=1 si hay un corte antes de la sílaba i+2
            tr = []; ini = 0
            for i in range(len(cor)):
                if cor[i]: tr.append(tuple(U[ini:i + 2])); ini = i + 2
            peso = {}
            for t in tr:
                if len(t) > 5: continue
                if not exacta:
                    for v in peso:
                        if len(v) == len(t) and max(np.linalg.norm(C[a] - C[b]) for a, b in zip(v, t)) < 1.2: t = v; break
                for v in list(peso): peso[v] -= .02
                peso[t] = peso.get(t, 0) + 1
            hall = {tuple(real[list(t)]) for t, w in peso.items() if w >= 3}
            vp = len(hall & verd); return 2 * vp / max(len(hall) + 4, 1), vp / max(len(hall), 1), vp / 4
        lim = fin[1:-1].astype(bool)  # la sílaba i+1 cierra palabra
        for version, s, ex in [("110111", sep, True), ("110110", sep, False), ("110011_sorpresa", sorp, True), ("111111", sepc, True), ("111111_entropia", entro, True), ("ref_transiciones", -pb[U[1:-1], U[2:]], True), ("ref_silabas_dadas", -ps[sil[1:-1], sil[2:]], True)]:
            c = s > corte(s); a, b, d = lexico(c, ex)
            filas.append(dict(semilla=semilla, ruido=ruido, version=version, f1_vocabulario=float(a), precision=float(b), hallazgo=float(d), f1_cortes=float(f1a(c, lim)), pureza=pureza))
    return filas
if __name__ == "__main__": principal("m6", correr)
