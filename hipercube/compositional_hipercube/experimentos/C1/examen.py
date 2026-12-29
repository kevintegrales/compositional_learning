"""Pruebas 1 y 2.

Examen a ciegas: `adivinar` recibe un modelo sin su etiqueta, lo trata como caja negra y dice qué piezas tiene prendidas mirando solo
cómo se comporta. Después se compara con la etiqueta.

Solo lo suyo: en los 48 pares que difieren en una pieza, se comparan las huellas de datos, lotes, pesos iniciales y codificador.

    python3 examen.py [semilla ...]      por defecto, la 0; necesita los modelos de cubo.py
"""
import sys

import numpy as np

from banco import CLARAS, MUNDOS, PIEZAS, Banco, entrenar
from correr import escribir, paralelo


def adivinar(c, m, perdida, entra, planificar, rng):
    """c: el modelo; perdida(salida deseada) y entra(código): sus dos partes internas que no se ven desde afuera; planificar: su búsqueda."""
    s = np.repeat(rng.choice(m.inicios, 40), 50)
    z = c.codigo(m.ver(s, None, 0), rng)
    zz = z.reshape(40, 50, -1)
    niveles = len(np.unique(np.round(z, 5)))
    # 5: ¿lo que se propaga cae en pocos valores fijos?
    y, _ = c.siguiente(z, rng.integers(0, c.n_acc, len(z)), rng)
    p5 = len(np.unique(np.round(y, 5))) <= 64
    # 1: ¿cuántos bits caben por casilla? Con valores fijos, log2 de cuántos hay. Si no, rango útil sobre el ancho del temblor al repetir
    # la misma imagen; sin temblor no hay límite.
    ancho = float((zz.max(1) - zz.min(1)).max())
    bits = np.log2(niveles) if niveles <= 64 else np.inf if ancho < 1e-6 else np.log2(1 + 2 / ancho)
    p1 = bits <= 16
    # 2: ¿la red recibe el nivel 0 igual de lejos del 1 que del último?
    v = np.linspace(-1, 1, c.L)
    e = np.stack([np.asarray(entra(np.full((1, c.d), x, np.float32)))[0] for x in v[[0, 1, -1]]])
    p2 = abs(np.linalg.norm(e[0] - e[1]) - np.linalg.norm(e[0] - e[2])) < 1e-3
    # 3: se mueve la respuesta deseada entre dos casilleros vecinos. El error cuadrático es una parábola: su segunda diferencia vale 2h^2.
    # La entropía cruzada es una recta: vale 0
    h = 0.3 * (v[1] - v[0])
    q = np.array([perdida(v[0] + 0.5 * (v[1] - v[0]) + k * h) for k in (-1, 0, 1)])
    p3 = abs(q[0] - 2 * q[1] + q[2]) < h ** 2
    # 4: repetir el mismo paso muchas veces, ¿da grupos separados? Se mira si las respuestas se alejan más de lo que explica el temblor
    lejos = 0.0
    for i in range(40):
        for a in range(c.n_acc):
            w, _ = c.siguiente(np.repeat(zz[i, :1], 100, 0), np.full(100, a), rng)
            lejos = max(lejos, float(np.abs(w - w[0]).max()))
    p4 = lejos > 2.5 * ancho + 1e-6
    # 6: ¿el planificador junta códigos exactamente iguales? Se le da un mundo de juguete donde todo vuelve al mismo código
    p6 = planificar() > 0
    return "".join("01"[bool(p)] for p in (p1, p2, p3, p4, p5, p6)), {"bits_por_casilla": bits, "separacion_4": lejos, "ancho": ancho}


class Juguete:
    """Un modelo cuyas predicciones son siempre el mismo código: la búsqueda que junta iguales no puede crecer."""
    ramas, d, L, n_acc = True, 4, 8, 4

    def siguiente(self, z, a, rng):
        return np.zeros_like(z), np.zeros(len(z), np.float32)


def rendir(semilla):
    from planear import decidir
    m, filas, H = MUNDOS["resbalon"](), [], {}
    for bits in CLARAS:
        M = entrenar(bits, m, semilla=semilla)
        c = Banco(M)
        rng = np.random.default_rng(40 + semilla)
        # con varias alternativas la pérdida mezcla varias curvas; se igualan para ver la forma de una sola
        c.m["din"] = {**M["din"], "alt": np.repeat(M["din"]["alt"][:1], M["M"], 0), "pi": 0 * M["din"]["pi"]}
        x0 = c.codigo(m.ver(m.inicios[:1], None, 0), rng)

        def perdida(v):      # la pérdida con que se entrenó: el valor deseado de una casilla se mueve y el resto queda fijo
            y = x0.copy()
            y[0, 0] = v
            return c.perdida(x0, np.zeros(1, int), x0, np.zeros((1, len(M["valores"])), np.float32), y)
        plan = lambda: decidir(Juguete(), np.zeros((1, 4), np.float32), 100, 3, rng, c.identidad)[1][2]
        dice, extra = adivinar(c, m, perdida, c.entra, plan, rng)
        H[bits] = {**M["huellas"], "parametros": M["parametros"]}
        filas.append({"semilla": semilla, "bits": bits, "adivinado": dice, "bien": int(dice == bits), **extra, "parametros": M["parametros"],
                      "seg_dinamica": M["seg_din"]})
    pares = []
    for a in CLARAS:
        for i in range(6):
            o = a[:i] + "1" + a[i + 1:]
            if a[i] == "0" and o in CLARAS:
                dif = [k for k in ("mundo", "datos_ver", "lotes", "inicio", "codificador", "codigos") if H[a][k] != H[o][k]]
                pares.append({"semilla": semilla, "de": a, "a": o, "pieza": PIEZAS[i], "distinto": " ".join(dif) or "nada",
                              "parametros_de_mas": H[o]["parametros"] - H[a]["parametros"]})
    return filas, pares


if __name__ == "__main__":
    from examen import rendir as f
    R = list(paralelo(f, [int(x) for x in sys.argv[1:]] or [0]))
    escribir("examen.csv", [x for r in R for x in r[0]])
    escribir("solo_lo_suyo.csv", [x for r in R for x in r[1]])
    F, P = [x for r in R for x in r[0]], [x for r in R for x in r[1]]
    print("aciertos", sum(x["bien"] for x in F), "de", len(F))
    for q in PIEZAS:
        print(q, len([x for x in P if x["pieza"] == q]), {(x["distinto"], x["parametros_de_mas"]) for x in P if x["pieza"] == q})
