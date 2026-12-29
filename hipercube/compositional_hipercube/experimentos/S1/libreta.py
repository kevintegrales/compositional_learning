"""S1, mitad 2: la libreta de A6, corregida con sueños o con recuerdos reales.   python libreta.py piloto|final"""
import sys
import time

import numpy as np

import esfuerzo as e
from comun import modelo
from idea6_libreta import sonar
from modelo_complejo import Congelado, calidad, entrenar, real_de, sembrar
from reglas import Memoria

SUENOS = (1000, 3000, 10_000, 30_000)     # el piloto llegó a 100.000
DECISIONES = 100 * 20      # la vida que sigue: 100 episodios de 20 pasos


def correr(t):
    from mundos import MUNDOS
    m, s0, n = MUNDOS["resbalon"](), t["semilla"], t["datos"]
    c = Congelado(modelo(entrenar, m, G=16, K=8, ruido=t["ruido"], semilla=s0, n_trans=n), m)
    q = calidad(c, np.random.default_rng(5))
    # las mismas transiciones con que se entrenó el modelo: `entrenar` hace estos tres sorteos antes que ningún otro
    g = np.random.default_rng(1000 + s0)
    s, A = g.choice(m.inicios, n), g.integers(0, m.n_acc, n)
    x, R = m.paso_r(s, A, g)
    rng = np.random.default_rng(300 + s0)
    Zs, Zx = c.mirar(s, rng), c.mirar(x, rng)
    mem = Memoria(c.G, 0)
    def fila(z):
        k = mem.buscar(z)
        return k if k >= 0 else mem.agregar(z)
    I, J = (np.array([fila(z) for z in Z]) for Z in (Zs, Zx))
    n0, nA, cupo = mem.n, m.n_acc, mem.n + max(SUENOS)
    optimo, filas = float(m.optimo(m.T)[0][m.T][m.partidas].mean()), []
    M, Q, N = np.zeros((9, c.G), np.uint8), np.zeros((9, nA)), np.zeros((9, nA), np.int64)       # compilar antes de medir segundos
    e.repasar(I, A, R, J * 0, np.zeros(0, np.int64), Q, N), e.sonar_anclado(c.P, M, Q, N, 1, 0, 1)
    sonar(c.P, c.canon, M, Q, N, np.zeros(9, np.int64), np.zeros(len(c.canon), np.bool_), 1, 0, 1, np.zeros(3, np.int64))
    versiones = ("repaso", "repaso, solo lo probado", "sueño", "sueño anclado", "mitad y mitad, anclado")
    for rep, version in ((i, v) for i in range(t["rep"]) for v in versiones):       # rep: mismo modelo y mismos datos, otra suerte al practicar
        sembrar(s0 + 1000 * rep)
        g = np.random.default_rng(700 + s0 + 1000 * rep)
        M, Q, N = np.zeros((cupo, c.G), np.uint8), np.zeros((cupo, nA)), np.zeros((cupo, nA), np.int64)
        M[:n0] = mem.M[:n0]
        real, visto = np.zeros(cupo, np.int64), np.zeros(len(c.canon), np.bool_)
        for i in range(n0):
            real[i] = real_de(c.canon, M[i])
            visto[real[i]] = True
        filas_, cuenta, seg = n0, np.zeros(3, np.int64), 0.0
        e.repasar(I, A, R, J, g.permutation(n), Q, N, "solo" in version)      # de día: una pasada por lo vivido, igual para todas

        def medir(nombre, N_, k=0, modo=0):
            pr, sin, gasto = e.jugar(m, c, M, Q, N, filas_, 0, t["episodios"], np.random.default_rng(900 + rep), k, modo)
            filas.append({"datos": n, "ruido": t["ruido"], "semilla": s0, "rep": rep, "version": nombre, "extra": N_, "recompensa": round(pr.mean(), 4),
                          "error": round(pr.std() / len(pr) ** .5, 4), "optimo": round(optimo, 4), "sin_fila": round(sin, 4), "filas_dia": n0, "filas": filas_,
                          "correcciones": N_, "predicciones": (0 if "repaso" in version else N_ // 2 if "mitad" in version else N_) + round(gasto * DECISIONES),
                          "segundos": round(seg, 4), "falsas": round(cuenta[1] / max(cuenta[0], 1), 4), **{a: round(b, 4) for a, b in q.items()}})
        if "repaso" in version:
            medir("nada extra" + version[6:], 0, 0, int("solo" in version))
        hechos = 0
        for total in SUENOS:
            r0 = time.perf_counter()
            while hechos < total:       # en tandas de 500, para que «mitad y mitad» alterne
                b = 250 if "mitad" in version else 500
                if "sueño" not in version:
                    e.repasar(I, A, R, J, g.integers(0, n, b), Q, N, "solo" in version)
                if "anclado" in version:
                    e.sonar_anclado(c.P, M, Q, N, n0, 0, b)
                elif "repaso" not in version:
                    filas_ = sonar(c.P, c.canon, M, Q, N, real, visto, filas_, 0, b, cuenta)
                hechos += 500
            assert N.sum() == n + total, "esta versión no hizo las correcciones que dice"
            seg += time.perf_counter() - r0
            medir(version, total, 0, int("solo" in version))
            k = total // (DECISIONES * nA)
            if "repaso" in version and k:
                medir(version + " + mirar", total, k, 2)
                medir(version + " + mirar huecos", total, k, 3)
    e.guardar_parte(t, filas)


if __name__ == "__main__":
    from libreta import correr
    pil = sys.argv[1] == "piloto"
    T = [dict(datos=n, ruido=0.2, semilla=s, episodios=1000 if pil else 2000, rep=1 if pil else 3) for n in (500, 2000, 8000, 32_000) for s in (range(5) if pil else range(20, 30))]
    e.por_partes(correr, T, f"libreta_{sys.argv[1]}")
