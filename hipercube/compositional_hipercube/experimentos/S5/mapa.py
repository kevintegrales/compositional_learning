"""S5 · Botar los sueños malos, en el mapa de recuerdos (A simple, mundo Llaves).

De día se cose un mapa con la regla «igual». De noche se imaginan acciones que faltan y un filtro decide si el sueño se guarda. Lo único que
cambia es el filtro. Un sueño aceptado que cae en un código conocido agrega una flecha; si cae en uno nuevo, agrega también el lugar, y
desde ahí se puede seguir soñando. Todas las noches gastan como máximo B predicciones.
    ninguno     se guarda todo
    igual       solo si el código ya está en el mapa
    cerca       solo si hay un código a r o menos (r lo elige sola la experiencia)
    voto        solo si tres dinámicas predicen el mismo código (no mira el mapa); `voto pagado` gasta tres predicciones por sueño
    azar:<f>    control: acepta al azar la misma fracción que aceptó el filtro <f>
    oraculo     techo: conoce el mundo y acepta solo los sueños verdaderos
Aparte del filtro está el «pegado»: si hay un lugar conocido a r o menos, la flecha va a ese lugar en vez de abrir uno nuevo. La tolerancia
automática del experimento central es `cerca + pegar`: filtra y pega a la vez. Por eso cada filtro se corre también con el pegado fijo.
    despierto   sin noche: predice las flechas que faltan al buscar cada camino (`reparte`: B gastadas de verdad entre todas las tareas; `regala`: B en cada una)
"""
import os
import sys
from collections import deque
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "experimentos_a"))
from comun import modelo, paralelo          # noqa: E402
from idea1_busqueda import tareas           # noqa: E402
from idea3_mapa import camino, cercano      # noqa: E402
from idea8_reconocer import pares, tolerancia  # noqa: E402
from reglas import Memoria, _cerca          # noqa: E402

RES = AQUI / "resultados"
# (filtro, ¿pega?); «igual» no cambia al pegar, porque lo que acepta ya es idéntico
BRAZOS = [("ninguno", 0), ("igual", 0), ("cerca", 0), ("voto", 0), ("voto pagado", 0), ("oraculo", 0),
          ("ninguno", 1), ("cerca", 1), ("voto", 1), ("oraculo", 1)]


def dinamicas(mundo, tray, d=32, L=5, ruido=0.1, semilla=0, pasos_ver=4000, pasos_din=4000, cuantas=2):
    """Las dinámicas extra del voto: mismos paseos y mismos pasos que la primera, pero otra partida."""
    import jax
    import jax.numpy as jnp
    from modelo_simple import Congelado, _ajustar, _err, entrenar, iniciar, predecir
    m = modelo(entrenar, mundo, d=d, ruido=ruido, semilla=semilla, tray=tray, pasos_ver=pasos_ver, pasos_din=pasos_din)
    c, (S, A) = Congelado(m), m["paseos"]
    s, a, t = S[:, :-1].ravel(), A.ravel(), S[:, 1:].ravel()
    out = []
    for k in range(cuantas):
        rng = np.random.default_rng(7000 + 10 * semilla + k)
        v = lambda x: (c.codigo(mundo.ver(x, rng, ruido)) / ((L - 1) / 2) - 1.0).astype(np.float32)
        p = iniciar(jax.random.PRNGKey(900 + 10 * semilla + k), 18 * 18, mundo.n_acc, d)["din"]
        p, _ = _ajustar(lambda q, z, a, y: _err(predecir({"din": q}, z, a, L, mundo.n_acc)[1], y), p, pasos_din, 1e-3, 256, (v(s), a, v(t)), rng)
        out.append({**m, "p": {**m["p"], "din": jax.device_get(p)}, "paseos": None})
    return out


class Verdad:
    """Solo para medir (y para el oráculo): a qué estado real corresponde un código."""

    def __init__(self, c, m):
        self.canon, self.memo = c.codigo(m.imgs).astype(np.int16), {}

    def __call__(self, z):
        k = z.tobytes()
        if k not in self.memo:
            self.memo[k] = int(np.abs(self.canon - z).sum(1).argmin())
        return self.memo[k]


def de_dia(d, S, A, Z):
    """El mapa cosido con «igual». Devuelve códigos, flechas y estado real típico de cada nodo."""
    mem, votos, real = Memoria(d, 0), {}, []

    def nodo(z, s):
        k = mem.buscar(z)
        if k < 0:
            k = mem.agregar(z)
            real.append({})
        real[k][s] = real[k].get(s, 0) + 1
        return k
    for i in range(len(S)):
        u = nodo(Z[i, 0], S[i, 0])
        for t in range(A.shape[1]):
            v = nodo(Z[i, t + 1], S[i, t + 1])
            w = votos.setdefault((u, int(A[i, t])), {})
            w[v] = w.get(v, 0) + 1
            u = v
    return mem, {q: max(w, key=w.get) for q, w in votos.items()}, [max(x, key=x.get) for x in real]


def copia(mem):
    n = Memoria(mem.M.shape[1], 0, len(mem.M))
    n.M[:], n.n, n.idx = mem.M, mem.n, mem.idx.copy()
    return n


def noche(filtro, pegar, dia, cs, m, verdad, B, r, rng, p=None):
    """Gasta hasta B predicciones. Devuelve el mapa y las cuentas."""
    mem, fl, real = copia(dia[0]), dict(dia[1]), list(dia[2])
    nd, costo = mem.n, 3 if filtro == "voto pagado" else 1
    faltan = [(u, a) for u in range(nd) for a in range(m.n_acc) if (u, a) not in fl]
    cola = deque(faltan[i] for i in rng.permutation(len(faltan)))      # primero los lugares vividos, en desorden; después los soñados
    q = dict(usadas=0, suenos=0, aceptados=0, falsos=0, falsos_acep=0, buenos_botados=0, nuevos_vistos=0, estados_nuevos=0)
    conocidos = set(real)
    while cola and q["usadas"] + costo <= B:
        n = min(len(cola), (B - q["usadas"]) // costo, 1024)
        lote = [cola.popleft() for _ in range(n)]
        U, C = np.array(lote).T
        P = [c.siguiente(mem.M[U], C, 1024) for c in (cs if filtro.startswith("voto") else cs[:1])]
        q["usadas"] += n * costo
        q["suenos"] += n
        acuerdo = np.all([(x == P[0]).all(1) for x in P], 0)
        for i, (u, a) in enumerate(lote):
            z = P[0][i]
            v, rz = mem.buscar(z), verdad(z)
            bueno = rz == m.sig[real[u], a]
            w = int(_cerca(mem.M, mem.n, z, r)) if v < 0 and r else v      # el más cercano a r o menos
            ok = {"ninguno": True, "igual": v >= 0, "cerca": w >= 0, "voto": acuerdo[i], "voto pagado": acuerdo[i], "oraculo": bueno}[filtro] if p is None else rng.random() < p
            q["falsos"] += not bueno
            q["aceptados"] += ok
            q["falsos_acep"] += ok and not bueno
            q["buenos_botados"] += bueno and not ok
            q["nuevos_vistos"] += v < 0
            v = w if pegar else v
            if not ok:
                continue
            if v < 0:
                v = mem.agregar(z)
                real.append(rz)
                if bueno and rz not in conocidos:
                    conocidos.add(rz)
                    q["estados_nuevos"] += 1
                cola.extend((v, b) for b in range(m.n_acc))
            if v != u:
                fl[u, a] = v
    return mem, fl, q


def despierto(dia, c, nA, u, v, B, abierto, r=0):
    """Busca de u a v en el mapa de día y predice las flechas que faltan. `abierto`: acepta también lugares nuevos. r > 0: además pega."""
    mem, fl = copia(dia[0]) if abierto else dia[0], dia[1]
    padre, capa, usadas = {u: None}, [u], 0
    while capa and v not in padre:
        F = [(x, a) for x in capa for a in range(nA) if (x, a) not in fl][:B - usadas]
        usadas += len(F)
        pred = dict(zip(F, c.siguiente(mem.M[[x for x, _ in F]], np.array([a for _, a in F]), 256))) if F else {}
        nueva = []
        for x in capa:
            for a in range(nA):
                y = fl.get((x, a))
                if y is None and (x, a) in pred:
                    y = mem.buscar(pred[x, a])
                    if y < 0 and r:
                        y = int(_cerca(mem.M, mem.n, pred[x, a], r))
                    if y < 0:
                        y = mem.agregar(pred[x, a]) if abierto else None
                if y is not None and y not in padre:
                    padre[y] = (x, a)
                    nueva.append(y)
        capa = nueva
    if v not in padre:
        return None, usadas
    plan = []
    while padre[v]:
        v, a = padre[v]
        plan.append(a)
    return plan[::-1], usadas


def preparar(t):
    from modelo_simple import Congelado, entrenar
    from mundos import MUNDOS, paseos
    m, tray = MUNDOS["llaves"](), (t["modelo"], 8)
    md = modelo(entrenar, m, d=32, ruido=0.1, semilla=t["semilla"], tray=tray, pasos_ver=4000, pasos_din=4000)
    cs = [Congelado(md)] + [Congelado(x) for x in modelo(dinamicas, m, tray=tray, semilla=t["semilla"])]
    S, A = md["paseos"]
    if t["paseos"] > t["modelo"]:        # más recuerdos que los que vio el modelo: un modelo malo con un mapa bueno
        S2, A2 = paseos(m, t["paseos"] - t["modelo"], 8, np.random.default_rng(4000 + t["semilla"]))
        S, A = np.concatenate([S, S2]), np.concatenate([A, A2])
    return m, cs, S[:t["paseos"]], A[:t["paseos"]]


def correr(t):
    m, cs, S, A = preparar(t)
    c, s = cs[0], t["semilla"]
    rng = np.random.default_rng(55 + s)
    foto = lambda x: c.codigo(m.ver(x, rng, 0.1))
    Z = foto(S.ravel()).reshape(*S.shape, -1)
    T = tareas(m, t["tareas"], [4, 8, 12, 16, 20], rng)
    Z0, Zg = (foto(np.array([x[i] for x in T])) for i in (0, 1))
    # tolerancia automática: dos fotos del mismo momento, y el antes y el después de cada paso
    x, y, a = S[:, :-1].ravel(), S[:, 1:].ravel(), A.ravel()
    zx, zy, zy2 = foto(x), foto(y), foto(y)
    dif = lambda p, q: np.abs(p.astype(int) - q.astype(int))
    r_libre = tolerancia(*pares(dif(c.siguiente(zx, a), zy2), dif(zy, zy2), dif(zx, zy), dif(zy, zy[rng.permutation(len(zy))])))
    r = min(r_libre, 2)
    s1, a1 = rng.choice(m.inicios, 3000), rng.integers(0, m.n_acc, 3000)      # calidad del modelo contra el mundo (solo para informar)
    acierto = float((c.siguiente(foto(s1), a1) == foto(m.sig[s1, a1])).all(1).mean())
    verdad, dia = Verdad(c, m), de_dia(c.d, S, A, Z)
    filas = []

    def medir(filtro, B, mem, fl, q, planes=None):
        exito = np.zeros(len(T))
        for i, (s0, sg, _) in enumerate(T):
            plan = planes[i] if planes else camino(fl, m.n_acc, cercano(mem, Z0[i]), cercano(mem, Zg[i]))
            f = s0
            for b in plan or []:
                f = int(m.sig[f, b])
            exito[i] = plan is not None and f == sg
        ks = np.array([x[2] for x in T])
        filas.append({"paseos": t["paseos"], "modelo": t["modelo"], "semilla": s, "B": B, "filtro": filtro, "exito": round(exito.mean(), 4),
                      **{f"exito_{k}": round(exito[ks == k].mean(), 4) for k in (4, 8, 12, 16, 20)}, "nodos": mem.n, "nodos_dia": dia[0].n,
                      "estados_dia": len(set(S.ravel())), "flechas": len(fl), "acierto": round(acierto, 4), "r_auto": r, "r_libre": r_libre, **q})

    cero = dict(usadas=0, suenos=0, aceptados=0, falsos=0, falsos_acep=0, buenos_botados=0, nuevos_vistos=0, estados_nuevos=0)
    medir("sin noche", 0, dia[0], dia[1], cero)
    for B in t["B"]:
        for k, (f, g) in enumerate(BRAZOS):
            nom = f + " + pegar" * g
            mem, fl, q = noche(f, g, dia, cs, m, verdad, B, r, np.random.default_rng(10 * s))
            medir(nom, B, mem, fl, q)
            if f in ("igual", "cerca", "voto"):
                for j in range(t["sorteos"]):
                    medir(f"azar:{nom}", B, *noche("ninguno", g, dia, cs, m, verdad, B, r, np.random.default_rng([s, k, j]), p=q["aceptados"] / max(q["suenos"], 1)))
        if t["despierto"] and B == t["B"][0]:
            for nom in ("reparte", "regala"):
                for ab, g in ((False, 0), (True, 0), (True, 1)):
                    pensar = lambda b: [despierto(dia, c, m.n_acc, cercano(dia[0], Z0[i]), cercano(dia[0], Zg[i]), b, ab, g * r) for i in range(len(T))]
                    b = B
                    if nom == "reparte":          # el tope por meta con que todas juntas gastan de verdad B (idea de S1)
                        lo, b = B // len(T), 2 * B // len(T)
                        while b < B and sum(x[1] for x in pensar(b)) < B:
                            lo, b = b, 2 * b
                        for _ in range(4):
                            q = (lo + b) // 2
                            lo, b = (q, b) if sum(x[1] for x in pensar(q)) < B else (lo, q)
                        b = min(b, B)
                    R = pensar(b)
                    medir(f"despierto {nom}: {'ninguno' if ab else 'igual'}{' + pegar' if g else ''}", B, dia[0], dia[1], {**cero, "usadas": sum(x[1] for x in R)}, [x[0] for x in R])
    return filas


def guardar(nombre, F):
    import pandas as pd
    RES.mkdir(exist_ok=True)
    pd.DataFrame(F).sort_values(["paseos", "modelo", "semilla", "B"], kind="stable").to_csv(RES / nombre, index=False)


# (paseos del mapa, paseos que vio el modelo)
CASOS = [(800, 200), (800, 400), (200, 200), (400, 400), (800, 800), (1600, 1600), (800, 1600)]

if __name__ == "__main__":
    from mapa import correr, guardar
    modo = sys.argv[1]
    if modo == "piloto":
        T = [dict(paseos=n, modelo=k, semilla=s, tareas=100, sorteos=2, B=[3000, 9000], despierto=n == k) for s in range(int(sys.argv[2])) for n, k in CASOS]
    else:                                   # final A B: semillas de A a B-1; retoma lo que falte
        T = [dict(paseos=n, modelo=k, semilla=s, tareas=100, sorteos=3, B=[3000, 9000], despierto=n == k) for s in range(int(sys.argv[2]), int(sys.argv[3])) for n, k in CASOS]
    F, f = [], RES / f"mapa_{modo}.csv"
    if modo == "final" and f.exists():
        import pandas as pd
        F = pd.read_csv(f).to_dict("records")
        ya = {(x["paseos"], x["modelo"], x["semilla"]) for x in F}
        T = [t for t in T if (t["paseos"], t["modelo"], t["semilla"]) not in ya]
    for r in paralelo(correr, T):
        F += r
        guardar(f"mapa_{modo}.csv", F)
