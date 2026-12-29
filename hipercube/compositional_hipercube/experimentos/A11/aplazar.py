"""Idea A11 · Aplazar en vez de descartar (A simple).

La búsqueda en anchura de las ideas 1 y 8, con una segunda fila. Al llegar a un código nuevo:
    igual a uno anotado        se descarta
    a distancia 1..r de uno    es dudoso: pasa a la segunda fila
    más lejos                  es nuevo: primera fila
La segunda fila se abre de a un estado, el más antiguo, y solo cuando la primera está vacía.
Con `espera` finita, un dudoso también vuelve a la primera fila cuando la búsqueda ya avanzó `espera` pasos más que él.

Uso: python3 aplazar.py piloto [n_semillas] | final        Importa experimentos_a/ sin modificarlo.
"""
import csv
import os
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "experimentos_a"))
os.environ.setdefault("MODELOS_A", str(Path.home() / "modelos_a11"))      # no se versionan

import numba as nb
import numpy as np

from comun import modelo, paralelo
from idea1_busqueda import BASE, tareas
from idea8_reconocer import CASOS, Iman, codigos, experiencia
from reglas import _clave

NUNCA = 10 ** 6


@nb.njit(cache=True)
def _capa(Z, zg, padres, nA, C, idx, M, nm, r, p_azar, sig, real, padre, acc, nivel, vistos, n, cupo, nueva, dudosa, aplaza):
    """Procesa los hijos en orden. C: todos los códigos; M[:nm]: los aceptados, contra los que se mide el parecido."""
    usadas = falsas = perdidas = nn = nd = 0
    for i in range(len(Z)):
        if usadas >= cupo:
            break
        usadas += 1
        p, a = padres[i // nA], i % nA
        if np.all(Z[i] == zg):
            return i, usadas, n, nm, nn, nd, falsas, perdidas
        k = _clave(Z[i])
        s = sig[real[p], a]
        if k in idx:
            falsas += not vistos[s]
            continue
        if p_azar >= 0:
            duda = np.random.random() < p_azar
        else:
            duda = False
            for m in range(nm if r > 0 else 0):
                x = 0
                for j in range(Z.shape[1]):
                    x += abs(np.int64(M[m, j]) - np.int64(Z[i, j]))
                    if x > r:
                        break
                if x <= r:
                    duda = True
                    break
        if duda and not aplaza:             # tolerar: el dudoso se pierde
            falsas += not vistos[s]
            continue
        C[n], real[n], padre[n], acc[n], nivel[n] = Z[i], s, p, a, nivel[p] + 1
        idx[k] = n
        if duda:
            dudosa[nd] = n
            nd += 1
        else:
            perdidas += vistos[s]
            vistos[s] = True
            M[nm] = Z[i]
            nm += 1
            nueva[nn] = n
            nn += 1
        n += 1
    return -1, usadas, n, nm, nn, nd, falsas, perdidas


@nb.njit
def _semilla(s):
    np.random.seed(s)


def buscar(sigue, nA, sig, s0, z0, zg, r, cupo, aplaza=False, espera=NUNCA, p_azar=-1.0):
    """Devuelve el plan (o None) y medidas. `sig`, la tabla real, solo sirve para contar errores."""
    d = len(z0)
    C, M = np.zeros((cupo + 1, d), np.uint8), np.zeros((cupo + 1, d), np.uint8)
    real, padre, acc, nivel = np.zeros(cupo + 1, np.int64), np.full(cupo + 1, -1), np.full(cupo + 1, -1), np.zeros(cupo + 1, np.int64)
    nueva, dudosa = np.zeros(cupo + 1, np.int64), np.zeros(cupo + 1, np.int64)
    vistos, idx = np.zeros(len(sig), np.bool_), nb.typed.Dict.empty(nb.int64, nb.int64)
    C[0] = M[0] = z0
    real[0], vistos[s0], idx[_clave(z0)] = s0, True, 0
    n = nm = 1
    fila, cola, q = np.array([0]), [], 0            # primera fila; segunda fila y su primer pendiente
    usadas = falsas = perdidas = abiertos = utiles = 0
    apertura, plan = -1, None                       # predicciones gastadas al abrir por primera vez la segunda fila
    while usadas < cupo:
        fuera = []
        if len(fila):
            prof = nivel[fila[0]]
            while q < len(cola) and prof - nivel[cola[q]] >= espera:
                fuera.append(cola[q])
                q += 1
        elif q < len(cola):
            fuera = [cola[q]]
            q += 1
        if fuera:
            apertura = usadas if apertura < 0 else apertura
            abiertos += len(fuera)
            for x in fuera:                         # al abrirlo pasa a ser un aceptado más
                M[nm] = C[x]
                nm += 1
                utiles += not vistos[real[x]]       # el dudoso era de verdad un estado nuevo
                vistos[real[x]] = True
            fila = np.concatenate([fila, np.array(fuera)])
        if not len(fila):
            break
        capa = fila[:-(-(cupo - usadas) // nA)]
        t = len(capa) * nA
        Z = sigue(np.repeat(C[capa], nA, 0), np.tile(np.arange(nA), len(capa)), 8 if t <= 8 else 256 if t <= 256 else 4096)
        i, u, n, nm, nn, nd, f, e = _capa(Z, zg, capa, nA, C, idx, M, nm, r, p_azar, sig, real, padre, acc, nivel, vistos, n, cupo - usadas, nueva, dudosa, aplaza)
        usadas, falsas, perdidas = usadas + u, falsas + f, perdidas + e
        cola += dudosa[:nd].tolist()
        fila = nueva[:nn].copy()
        if i >= 0:
            p, plan = capa[i // nA], [i % nA]
            while padre[p] >= 0:
                plan.append(int(acc[p]))
                p = padre[p]
            plan = plan[::-1]
            break
    return plan, dict(usadas=usadas, nodos=n, falsas=falsas, perdidas=perdidas, aplazados=len(cola), abiertos=abiertos, utiles=utiles, apertura=apertura)


def correr(t):
    from modelo_simple import Congelado, entrenar
    from mundos import MUNDOS
    m = MUNDOS[t["mundo"]]()
    base = {k: t[k] for k in ("d", "L", "ruido", "n_trans", "semilla", "parches")}
    t0 = time.time()
    c, nA = Congelado(modelo(entrenar, m, **base)), m.n_acc
    prep = time.time() - t0
    rng = np.random.default_rng(77 + t["semilla"])
    s, _, u = experiencia(m, base)
    im = Iman(np.concatenate([codigos(c, m, x, t["ruido"], rng) for x in (s, u)]), t["L"], 1)
    con_iman = lambda z, a, tr: im(c.siguiente(z, a, tr))
    filas, tiempo = [], {}
    _semilla(t["semilla"])
    for i, (s0, sg, k) in enumerate(tareas(m, t["n_tareas"], t["pasos"], rng)):
        z0, zg = (codigos(c, m, np.array([x]), t["ruido"], rng) for x in (s0, sg))
        tasa = {}
        for regla in t["reglas"]:
            t1 = time.time()
            nom, r = regla.split()[0], int(regla.split()[1]) if " " in regla else 0
            b = lambda r, cupo, **kw: buscar(c.siguiente, nA, m.sig, s0, z0[0], zg[0], r, cupo, **kw)
            if nom in ("igual", "tolerar"):
                plan, x = b(r, t["cupo"])
            elif nom == "aplazar":
                plan, x = b(r, t["cupo"], aplaza=True)
                tasa[r] = x["aplazados"] / max(x["nodos"] - 1, 1)
            elif nom == "azar":                     # aplaza la misma proporción que `aplazar r` en esta misma tarea, pero sin mirar el parecido
                plan, x = b(0, t["cupo"], aplaza=True, p_azar=tasa[r])
            elif nom == "espera":                   # espera 2 4: tolerancia 2, espera de 4 pasos
                plan, x = b(r, t["cupo"], aplaza=True, espera=int(regla.split()[2]))
                tasa[regla] = x["aplazados"] / max(x["nodos"] - 1, 1)
            elif nom == "azar-espera":              # control de `espera r e`: misma proporción y misma espera, dudosos al azar
                plan, x = b(0, t["cupo"], aplaza=True, espera=int(regla.split()[2]), p_azar=tasa[regla.replace("azar-", "")])
            elif nom == "reintentar":               # tolerar; si se vacía la fila, empezar de nuevo con igual y lo que quede
                plan, x = b(r, t["cupo"])
                if plan is None and x["usadas"] < t["cupo"]:
                    g = x["usadas"]
                    plan, x = b(0, t["cupo"] - g)
                    x.update(usadas=x["usadas"] + g, apertura=g)
            elif nom == "iman":
                plan, x = buscar(con_iman, nA, m.sig, s0, im(z0)[0], im(zg)[0], 0, t["cupo"])
            tiempo[regla] = tiempo.get(regla, 0) + time.time() - t1
            f = s0
            for q in plan or []:
                f = int(m.sig[f, q])
            filas.append({"mundo": t["mundo"], "n_trans": t["n_trans"], "ruido": t["ruido"], "semilla": t["semilla"], "tarea": i, "pasos": k, "regla": regla,
                          "exito": int(plan is not None and f == sg), "hallo": int(plan is not None), "largo": len(plan or []), "cupo": t["cupo"], **x})
    print(t["mundo"], t["n_trans"], t["ruido"], t["semilla"], "modelo", round(prep), {k: round(v) for k, v in tiempo.items()}, flush=True)
    return filas


FIJAS = ["igual", "tolerar 1", "tolerar 2", "tolerar 4", "aplazar 1", "aplazar 2", "aplazar 4", "azar 2", "reintentar 2", "iman 1"]


def guardar(nombre, F):
    F = sorted(F, key=lambda f: (f["mundo"], f["n_trans"], f["ruido"], f["semilla"], f["tarea"]))
    with open(AQUI / "resultados" / nombre, "w", newline="") as g:
        w = csv.DictWriter(g, F[0].keys())
        w.writeheader()
        w.writerows(F)


if __name__ == "__main__":
    modo = sys.argv[1]
    if modo == "piloto":
        sem, nt, reglas = range(int(sys.argv[2]) if len(sys.argv) > 2 else 1), 60, FIJAS + ["espera 2 2", "espera 2 4"]
    elif modo == "final":
        sem, nt, reglas = range(20, 30), 60, FIJAS + ["espera 2 2", "espera 4 2", "azar-espera 2 2"]
    else:
        sys.exit(__doc__)
    T = [{**BASE[w], "n_trans": n, "ruido": u, "semilla": s, "n_tareas": nt, "reglas": reglas} for s in sem for w, n, u in CASOS]
    F, f = [], AQUI / "resultados" / f"{modo}.csv"
    if modo == "final" and f.exists():              # retomar una corrida cortada
        with open(f) as g:
            F = [{k: v if k in ("mundo", "regla") else float(v) if k == "ruido" else int(v) for k, v in x.items()} for x in csv.DictReader(g)]
        hechas = {(x["mundo"], x["n_trans"], x["ruido"], x["semilla"]) for x in F}
        T = [t for t in T if (t["mundo"], t["n_trans"], t["ruido"], t["semilla"]) not in hechas]
    for r in paralelo(correr, T):
        F += r
        guardar(f"{modo}.csv", F)
