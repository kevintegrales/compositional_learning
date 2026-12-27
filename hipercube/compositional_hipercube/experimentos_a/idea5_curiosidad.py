"""Idea 5 · Curiosidad que cuenta.

El agente explora sin premio: imagina unos pasos con el modelo y prefiere los futuros que ha visitado poco. ¿Cuándo dos códigos cuentan
como el mismo lugar? El bono de un estado imaginado es 1/raíz(1 + visitas), y las visitas se leen de lo que el agente vio de verdad:
    nada        sin bono: camina al azar
    igual       visitas de códigos idénticos (#Exploration, pero con el código aprendido)
    parecido r  suma las visitas de todos los códigos a r casillas o menos
    vecinos     referencia sin umbral: parecido gradual con los 10 recuerdos más cercanos (como NGU)
Modelo, planificador, futuros imaginados por decisión y número de pasos son los mismos en todas las reglas.
"""
import sys

import numba as nb
import numpy as np

from comun import guardar, modelo, paralelo
from modelo_complejo import Congelado, calidad, entrenar, muestrear, sembrar
from reglas import _dif, nombre

PASOS, FUTUROS, LARGO, GAMMA = 150, 96, 6, 0.9


@nb.njit(cache=True)
def _bono(M, cta, n, c, r):
    """r >= 0: umbral. r = -2: parecido gradual con los 10 vecinos más cercanos."""
    G = len(c)
    if r >= 0:
        v = 0
        for i in range(n):
            if _dif(M[i], c, r) <= r:
                v += cta[i]
        return 1 / np.sqrt(1.0 + v)
    h = np.zeros(G + 1, np.int64)                    # cuántas visitas hay a cada distancia
    for i in range(n):
        h[_dif(M[i], c, G)] += cta[i]
    k, s = 10, 0.0
    for d in range(G + 1):
        q = min(k, h[d])
        s += q * 0.1 / (d + 0.1)
        k -= q
    return 1 / np.sqrt(1.0 + s)


@nb.njit(cache=True)
def decidir(P, z0, nA, M, cta, n, r):
    """Imagina FUTUROS caminos al azar, puntúa sus estados con el bono y promedia por primera acción (toma el mejor cuarto de cada una)."""
    G = len(z0)
    nf = FUTUROS // nA
    pt, z, y = np.zeros((nA, nf)), np.empty(G, np.uint8), np.empty(G, np.uint8)
    for a0 in range(nA):
        for j in range(nf):
            z[:], a, g = z0, a0, 1.0
            for _ in range(LARGO):
                muestrear(P, z, a, y)
                if r != -1:
                    pt[a0, j] += g * _bono(M, cta, n, y, r)
                z[:] = y
                a, g = np.random.randint(nA), g * GAMMA
    v = np.array([np.sort(pt[a])[-(nf // 4):].mean() for a in range(nA)]) + 1e-9 * np.random.random(nA)
    return np.argmax(v)


def correr(t):
    from mundos import MUNDOS
    m = MUNDOS["resbalon"]()
    c = Congelado(modelo(entrenar, m, G=t["G"], K=t["K"], ruido=t["ruido"], semilla=t["semilla"]), m)
    q = calidad(c, np.random.default_rng(5))
    lejos = 4                                         # la moneda c, la más lejana al inicio
    filas = []
    for r in t["reglas"]:
        rng = np.random.default_rng(200 + t["semilla"])
        sembrar(t["semilla"])
        rr = -1 if r is None else -2 if r == "vecinos" else r
        for ep in range(t["episodios"]):
            s, M, cta, n = m.inicio, np.zeros((PASOS + 1, c.G), np.uint8), np.zeros(PASOS + 1, np.int64), 0
            vistos, casillas, curva, tc, repes, rec_ok = {s}, {m.casilla[s]}, {}, PASOS + 1, 0, 0
            for i in range(1, PASOS + 1):
                z = c.mirar(s, rng)[0]
                k = np.flatnonzero((M[:n] == z).all(1))
                if len(k):
                    cta[k[0]] += 1
                else:
                    M[n], cta[n], n = z, 1, n + 1
                a = decidir(c.P, z, m.n_acc, M, cta, n, rr)
                s = int(m.paso(np.array([s]), np.array([a]), rng)[0])
                if s in vistos:                       # volvió a un estado conocido: ¿la regla lo habría reconocido?
                    repes += 1
                    x = c.mirar(s, rng)[0]
                    rec_ok += bool(rr >= 0 and ((M[:n] != x).sum(1) <= rr).any())
                vistos.add(s), casillas.add(m.casilla[s])
                if m.monedas[s] & lejos and tc > PASOS:
                    tc = i
                if i in (25, 50, 100, 150):
                    curva[f"estados_{i}"] = len(vistos)
            filas.append({**{k: t[k] for k in ("G", "K", "ruido", "semilla")}, "regla": r if r == "vecinos" else nombre(r), "episodio": ep, **curva,
                          "casillas": len(casillas), "paso_moneda_c": tc, "moneda_c": int(tc <= PASOS), "codigos_guardados": n,
                          "reconoce_repetido": round(rec_ok / max(repes, 1), 4), **{k: round(v, 4) for k, v in q.items()}})
    return filas


if __name__ == "__main__":
    from idea5_curiosidad import correr      # así numba guarda sus compilados con el nombre del módulo y no con «__main__»
    pr = "prueba" in sys.argv
    T = [dict(G=16, K=8, ruido=u, semilla=s, reglas=[None, 0, 1, 2, 4, "vecinos"], episodios=2 if pr else 15)
         for s in range(1 if pr else 5) for u in ((0.3, 0.4) if pr else (0.2, 0.3, 0.35, 0.4))]
    guardar("idea5_prueba.csv" if pr else "idea5_curiosidad.csv", [f for r in paralelo(correr, T, n=1 if pr else 2) for f in r])
