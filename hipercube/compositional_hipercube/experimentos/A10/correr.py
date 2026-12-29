"""A10 · Primero se mide el código, después se apuesta y recién entonces se planifica.

    python correr.py medir piloto|final    entrena los modelos y mide temblor y separación  -> resultados/<etapa>_medidas.csv
    python correr.py jugar piloto|final    planifica con las cinco tolerancias              -> resultados/<etapa>_juego.csv
Entre las dos va `apostar.py`, que solo lee las medidas. Guarda por partes y retoma donde quedó.
"""
import csv
import multiprocessing as mp
import os
import sys
import time

import numpy as np

import situaciones as S
from comun import modelo

CLAVES = ("familia", "mundo", "n_trans", "ruido", "tam", "nueva", "semilla")
EPISODIOS, TAREAS = 48, 60


def _fijar(cola):
    """Un núcleo por proceso. Las variables de entorno de `comun.paralelo` no bastan: JAX abre un hilo por núcleo y se estorban."""
    os.sched_setaffinity(0, {cola.get()})


def paralelo(f, trabajos):
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMBA_NUM_THREADS"):
        os.environ[v] = "1"
    c, nucleos = mp.get_context("spawn"), sorted(os.sched_getaffinity(0))
    cola = c.Queue()
    for k in nucleos:
        cola.put(k)
    with c.Pool(len(nucleos), _fijar, (cola,)) as p:
        for i, r in enumerate(p.imap_unordered(f, trabajos)):
            print(f"{i + 1}/{len(trabajos)}", flush=True)
            yield r


def cargar(t):
    m = S.MUNDOS[t["mundo"]]()
    if t["familia"] == "sin azar":
        from modelo_simple import Congelado, entrenar
        kw = dict(d=t["tam"], L=5, ruido=t["ruido"], n_trans=t["n_trans"], semilla=t["semilla"], parches=t["parches"])
        return m, Congelado(modelo(entrenar, m, **kw)), kw
    from modelo_complejo import Congelado, entrenar
    kw = dict(G=t["tam"], K=8, ruido=t["ruido"], n_trans=t["n_trans"], semilla=t["semilla"])
    return m, Congelado(modelo(entrenar, m, **kw), m), kw


def limpiar():
    if "jax" in sys.modules:
        sys.modules["jax"].clear_caches()      # si no, la memoria crece con cada modelo


def medir(t):
    """Usa solo lo que el agente ve (fotos, acciones) y su modelo; nunca el estado verdadero ni el resultado de planificar."""
    from idea8_reconocer import codigos, experiencia, pares
    t0 = time.time()
    m, c, kw = cargar(t)
    rng = np.random.default_rng(700 + t["semilla"])
    if t["familia"] == "sin azar":
        dif = lambda x, y: np.abs(x.astype(int) - y.astype(int))
        cod = lambda s: codigos(c, m, s, t["ruido"], rng)
        s, a, u = (x[:20_000] for x in experiencia(m, kw))
        zs, zu, zu2 = cod(s), cod(u), cod(u)
        e = pares(dif(c.siguiente(zs, a), zu2), dif(zu, zu2), dif(zs, zu), dif(zu, zu[rng.permutation(len(zu))]))
        # diagnóstico aparte (hallazgo de C1), no entra en la apuesta: pares código-acción vistos 3 veces o más en que el modelo falla siempre
        ig = (c.siguiente(zs, a) == zu).all(1)
        _, g = np.unique(np.c_[zs, a], axis=0, return_inverse=True)
        g = g.ravel()
        n, bien = np.bincount(g), np.bincount(g, ig)
        siempre = round(float((bien[n >= 3] == 0).mean()), 5) if (n >= 3).any() else ""
        # muchos pasos: imaginar un paseo real y comparar con lo que se vio en cada paso
        E, A = S.mundos.paseos(m, 500, 10, rng)
        z, muchos = cod(E[:, 0]), []
        for k in range(10):
            z = c.siguiente(z, A[:, k])
            muchos.append(dif(z, cod(E[:, k + 1])).sum(1))
    else:
        siempre = ""
        from modelo_complejo import muestrear, sembrar
        # la misma experiencia con que se entrenó: mismo generador y mismas primeras llamadas que `entrenar`
        r0 = np.random.default_rng(1000 + t["semilla"])
        s, a = r0.choice(m.inicios, t["n_trans"]), r0.integers(0, m.n_acc, t["n_trans"])
        u, _ = m.paso_r(s, a, r0)
        s, u = s[:20_000], u[:20_000]
        zs, zu, zu2 = c.mirar(s, rng), c.mirar(u, rng), c.mirar(u, rng)
        e = pares(zu != zu2, zu != zu2, zs != zu, zu != zu[rng.permutation(len(zu))])
        # muchos pasos: dos fotos del mismo momento, mismas acciones y misma suerte; ¿cuánto se separan?
        muchos = [[] for _ in range(5)]
        for i in range(1000):
            x, y = zu[i].copy(), zu2[i].copy()
            for k in range(5):
                b, g = int(rng.integers(m.n_acc)), int(rng.integers(2 ** 31))
                for v in (x, y):
                    sembrar(g)
                    w = np.empty(len(v), np.uint8)
                    muestrear(c.P, v.copy(), b, w)
                    v[:] = w
                muchos[k].append((x != y).sum())
    muchos = np.concatenate(muchos)
    limpiar()
    x, y, q = e[0].sum(1), e[1].sum(1), e[2]
    f = {k: t[k] for k in CLAVES}
    f |= {f"uno_{r}": round(float((x > r).mean()), 5) for r in S.REGLAS} | {f"muchos_{r}": round(float((muchos > r).mean()), 5) for r in S.REGLAS}
    f |= {f"junta_{r}": round(float(q[y <= r].sum()), 6) for r in S.REGLAS}
    return [{**f, "falla_siempre": siempre, "segundos": round(time.time() - t0, 1)}]


def jugar(t):
    t0 = time.time()
    m, c, _ = cargar(t)
    base, filas = {k: t[k] for k in CLAVES}, []
    if t["familia"] == "sin azar":
        from idea1_busqueda import buscar, tareas
        rng = np.random.default_rng(77 + t["semilla"])
        T = [(s0, sg, *(c.codigo(m.ver(np.array([x]), rng, t["ruido"]))[0] for x in (s0, sg))) for s0, sg, _ in tareas(m, t["n_tareas"], t["pasos"], rng)]
        for r in S.REGLAS:
            ok, est = [], []
            for s0, sg, z0, zg in T:
                plan, usadas, n, falsas, perdidas = buscar(c, m.sig, s0, z0, zg, r, t.get("meta", 0), t["cupo"])
                f = s0
                for x in plan or []:
                    f = int(m.sig[f, x])
                ok.append(plan is not None and f == sg)
                est.append((usadas, falsas, perdidas))
            e = np.array(est, float).mean(0)
            filas.append({**base, "r": r, "valor": round(float(np.mean(ok)), 5), "usadas": e[0].round(1), "falsas": e[1].round(2), "perdidas": e[2].round(2)})
    else:
        from idea4_arbol import B, T_EP, desplegar
        from modelo_complejo import sembrar
        V, Qo = m.optimo(T_EP)
        for r in S.REGLAS:
            rng = np.random.default_rng(100 + t["semilla"])
            sembrar(t["semilla"])
            C, est = [], []
            for ep in range(t["episodios"]):
                s, costo = int(m.partidas[ep % len(m.partidas)]), 0.0
                for k in range(T_EP, 0, -1):
                    x = desplegar(c.P, c.canon, c.mirar(s, rng)[0], m.n_acc, t["cupo"], r, B, k)
                    costo += V[k][s] - Qo[k][s, x[0]]
                    s = int(m.paso_r(np.array([s]), np.array([x[0]]), rng)[0][0])
                    est.append((x[7], x[5], x[6]))
                C.append(costo)
            e = np.array(est, float).mean(0)
            filas.append({**base, "r": r, "valor": round(-float(np.mean(C)), 5), "usadas": e[0].round(1), "falsas": e[1].round(2), "perdidas": e[2].round(2)})
    limpiar()
    for f in filas:
        f["segundos"] = round(time.time() - t0, 1)
    return filas


if __name__ == "__main__":
    que, etapa = sys.argv[1:3]
    casos, sem = (S.PILOTO, range(5)) if etapa == "piloto" else (S.FINAL, range(20, 30))
    f = S.AQUI / "resultados" / f"{etapa}_{'medidas' if que == 'medir' else 'juego'}.csv"
    hechos = {tuple(x[k] for k in CLAVES) for x in csv.DictReader(open(f))} if f.exists() else set()
    if que == "jugar" and etapa == "final" and not (S.AQUI / "resultados" / "final_apuestas.csv").exists():
        sys.exit("Primero las apuestas.")
    T = [{**x, "semilla": s, "episodios": EPISODIOS, "n_tareas": TAREAS} for s in sem for x in casos]
    T = [t for t in T if tuple(str(t[k]) for k in CLAVES) not in hechos]
    if len(sys.argv) > 3:
        T = T[:int(sys.argv[3])]
    for filas in paralelo(medir if que == "medir" else jugar, T):
        nuevo = not f.exists()
        with open(f, "a", newline="") as g:
            w = csv.DictWriter(g, filas[0].keys())
            if nuevo:
                w.writeheader()
            w.writerows(filas)
