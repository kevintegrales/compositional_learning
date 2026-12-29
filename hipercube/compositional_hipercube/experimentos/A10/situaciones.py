"""Mundos y situaciones de A10. Los dos mapas nuevos usan las mismas piezas que los originales, con otra distribución."""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "experimentos_a"))

import mundos  # noqa: E402

LLAVES_2 = """
#########
#.a#..#.#
#..1..2b#
#..#..#.#
####3####
#..#..#.#
#c.4...d#
#..#..#.#
#########""".strip().split("\n")

RESBALON_2 = """
########
#a...xS#
#.##...#
#...#x.#
#x#...b#
#..x.#.#
#.#..c.#
########""".strip().split("\n")


class Llaves2(mundos.Llaves):
    nombre = "llaves2"

    def __init__(self):
        viejo, mundos.LLAVES = mundos.LLAVES, LLAVES_2
        super().__init__()
        mundos.LLAVES = viejo


class Resbalon2(mundos.Resbalon):
    nombre = "resbalon2"

    def __init__(self):
        viejo, mundos.RESBALON = mundos.RESBALON, RESBALON_2
        super().__init__()
        mundos.RESBALON = viejo


MUNDOS = {**mundos.MUNDOS, "llaves2": Llaves2, "resbalon2": Resbalon2}
REGLAS = (0, 1, 2, 3, 4)


def simple(mundo, n_trans, ruido, tam, nueva=0):
    rom = mundo == "rompecabezas"
    return dict(familia="sin azar", mundo=mundo, n_trans=n_trans, ruido=ruido, tam=tam, nueva=nueva, parches=9 if rom else 1,
                cupo=20_000 if rom else 4000, pasos=[4, 6, 8, 10, 12, 14] if rom else [5, 10, 15, 20, 25, 30])


def complejo(mundo, n_trans, ruido, tam, nueva=0):
    return dict(familia="con azar", mundo=mundo, n_trans=n_trans, ruido=ruido, tam=tam, nueva=nueva, cupo=800)


# Piloto: aquí se ajusta la fórmula.
PILOTO = [simple("llaves", n, u, 32) for n, u in ((3000, .1), (6000, .1), (12_000, .1), (200_000, .1), (200_000, .15), (200_000, .2))]
PILOTO += [simple("llaves", 6000, .1, 64), simple("llaves", 200_000, .1, 16), simple("rompecabezas", 10_000, .1, 27), simple("rompecabezas", 200_000, .1, 27)]
PILOTO += [complejo("resbalon", 200_000, u, g) for g in (8, 16, 32) for u in (.2, .3, .4)]
PILOTO += [complejo("resbalon", 20_000, u, 16) for u in (.2, .4)]

# Comparación. nueva=1: situación que el piloto no vio (otro mapa u otros valores).
FINAL = [simple("llaves", 3000, .1, 32), simple("llaves", 6000, .1, 32), simple("llaves", 200_000, .1, 32), simple("llaves", 200_000, .2, 32),
         simple("llaves", 200_000, .1, 16), simple("rompecabezas", 10_000, .1, 27)]
FINAL += [simple("llaves", 4500, .1, 32, 1), simple("llaves", 6000, .15, 32, 1), simple("llaves", 200_000, .1, 24, 1), simple("rompecabezas", 20_000, .1, 27, 1)]
FINAL += [simple("llaves2", n, u, 32, 1) for n, u in ((3000, .1), (6000, .1), (200_000, .1), (200_000, .2))]
FINAL += [complejo("resbalon", 200_000, u, g) for g, u in ((8, .2), (8, .4), (16, .2), (16, .3), (16, .4), (32, .2), (32, .3), (32, .4))]
FINAL += [complejo("resbalon", 20_000, .4, 16)]
FINAL += [complejo("resbalon", n, u, g, 1) for n, u, g in ((200_000, .25, 12), (200_000, .35, 12), (200_000, .35, 24), (5000, .3, 16))]
FINAL += [complejo("resbalon2", n, u, g, 1) for n, u, g in ((200_000, .3, 8), (200_000, .2, 16), (200_000, .3, 16), (200_000, .35, 16), (200_000, .4, 16), (200_000, .3, 32), (20_000, .35, 16))]
