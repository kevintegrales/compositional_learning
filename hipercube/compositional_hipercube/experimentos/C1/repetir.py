"""Prueba 4: ¿el banco repite a los modelos originales?

    simple    100010/100011 frente a modelo_simple, en Llaves, con la búsqueda de la idea 1. Medida: metas alcanzadas.
    complejo  111110/111111 frente a modelo_complejo, en Resbalón con azar, con planear.py para los dos. Medida: costo por episodio.
Los dos modelos de cada par reciben las mismas tareas, la misma búsqueda y el mismo presupuesto.

    python3 repetir.py piloto     semillas 0-4
    python3 repetir.py final      semillas 20-29
"""
import sys

import numpy as np

from banco import AQUI, MUNDOS, Banco, entrenar
from correr import escribir, paralelo


class ComoSimple:
    """El banco visto como el `Congelado` de A simple: códigos enteros."""

    def __init__(self, b, rng):
        self.b, self.rng, self.d, self.n_acc = b, rng, b.d, b.n_acc
        self.ent = lambda z: np.round((z + 1) * (b.L - 1) / 2).astype(np.uint8)

    def codigo(self, x):
        return self.ent(self.b.codigo(x, self.rng))

    def siguiente(self, c, a):
        return self.ent(self.b.siguiente(np.float32(c) * 2 / (self.b.L - 1) - 1, a, self.rng)[0])


class ComoBanco:
    """A complejo visto como un Banco, para usar el mismo planificador."""
    ramas = True

    def __init__(self, c, semilla):
        from modelo_complejo import sembrar
        sembrar(semilla)
        self.c, self.d, self.L, self.n_acc = c, c.G, 2 * c.G, c.n_acc

    def codigo(self, x, rng):
        return self.c.codigo(x).astype(np.float32)

    def siguiente(self, z, a, rng):
        return _sortear(self.c.P, z.astype(np.uint8), a)


def _sortear(P, Z, A):
    from compilado import sortear
    Y, R = sortear(P, Z, np.asarray(A, np.int64))
    return Y.astype(np.float32), R


def simple(s):
    from comun import modelo
    from idea1_busqueda import BASE, buscar, tareas
    from modelo_simple import Congelado, entrenar as original
    b, m = BASE["llaves"], MUNDOS["llaves"]()
    kw = {k: b[k] for k in ("d", "L", "ruido", "n_trans")}
    viejo = Congelado(modelo(original, m, parches=1, semilla=s, **kw))
    nuevo = ComoSimple(Banco(entrenar("100010", m, semilla=s, **kw)), np.random.default_rng(s))
    filas = []
    for quien, c in (("original", viejo), ("banco", nuevo)):
        rng = np.random.default_rng(77 + s)
        e = rng.choice(m.inicios, 3000)
        a, z = rng.integers(0, m.n_acc, 3000), c.codigo(m.ver(e, rng, b["ruido"]))
        estable = (z == c.codigo(m.ver(e, rng, b["ruido"]))).all(1).mean()
        acierto = (c.siguiente(z, a) == c.codigo(m.ver(m.paso(e, a), rng, b["ruido"]))).all(1).mean()
        T = tareas(m, 60, b["pasos"], np.random.default_rng(500 + s))
        obs = [[c.codigo(m.ver(np.array([x]), rng, b["ruido"]))[0] for x in t[:2]] for t in T]
        for pieza6, rv in ((0, None), (1, 0)):
            ex = []
            for (s0, sg, _), (z0, zg) in zip(T, obs):
                plan = buscar(c, m.sig, s0, z0, zg, rv, 2, b["cupo"])[0]
                f = s0
                for x in plan or []:
                    f = int(m.sig[f, x])
                ex.append(plan is not None and f == sg)
            filas.append(dict(par="simple", semilla=s, modelo=quien, identidad=pieza6, medida="metas", valor=np.mean(ex), estable=estable, un_paso=acierto))
    return filas


def complejo(s, presup=800, episodios=240, ruido=0.2):
    from comun import modelo
    from medir import imaginar
    from modelo_complejo import Congelado, entrenar as original
    from planear import jugar
    m = MUNDOS["resbalon"]()
    viejo = ComoBanco(Congelado(modelo(original, m, G=16, K=8, ruido=ruido, semilla=s), m), s)
    viejo.m = {"bits": "111110"}
    nuevo = Banco(entrenar("111110", m, semilla=s, ruido=ruido))
    filas = []
    for quien, c in (("original", viejo), ("banco", nuevo)):
        q = imaginar(c, m, s, ruido=ruido)
        for pieza6 in (0, 1):
            j = jugar(c, m, presup, episodios, semilla=s, identidad=bool(pieza6), ruido=ruido)
            filas.append(dict(par="complejo", semilla=s, modelo=quien, identidad=pieza6, medida="costo", valor=j["costo"], estable=q["estable"], un_paso=q["dist_1"]))
    return filas


def tarea(t):
    return {"simple": simple, "complejo": complejo}[t[0]](t[1])


if __name__ == "__main__":
    from repetir import tarea as f
    modo = sys.argv[1]
    S = range(5) if modo == "piloto" else range(20, 30)
    escribir(f"repetir_{modo}.csv", [x for r in paralelo(f, [(p, s) for s in S for p in ("simple", "complejo")]) for x in r])
