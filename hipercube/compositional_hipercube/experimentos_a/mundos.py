"""Mundos pequeños con imágenes. Cada estado es un entero, así que siempre se sabe si dos estados son de verdad el mismo.

El agente nunca ve ese entero: solo ve la imagen (con ruido). El entero se usa para medir errores, no para decidir.
"""
import numpy as np


def _dibujos(n, lado, semilla):
    """n dibujos binarios de lado x lado, todos distintos en al menos un tercio de los píxeles."""
    rng, out = np.random.default_rng(semilla), []
    while len(out) < n:
        d = rng.integers(0, 2, (lado, lado)).astype(np.float32)
        if all(np.abs(d - e).sum() >= lado * lado / 3 for e in out):
            out.append(d)
    return np.stack(out)


class Tabla:
    """Mundo definido por tablas: `sig[s, a]` (siguiente estado) e `imgs[s]` (imagen sin ruido)."""
    nombre, n_acc = "", 0

    def ver(self, s, rng, ruido):
        x = self.imgs[s]
        return x + ruido * rng.standard_normal(x.shape, dtype=np.float32) if ruido else x

    def paso(self, s, a, rng=None):
        return self.sig[s, a]

    def distancias(self, s0):
        """Pasos mínimos reales desde s0 a cada estado (-1 si no se llega)."""
        d = np.full(len(self.sig), -1, np.int32)
        d[s0], capa, k = 0, np.array([s0]), 0
        while len(capa):
            k += 1
            v = np.unique(self.sig[capa].ravel())
            capa = v[d[v] < 0]
            d[capa] = k
        return d


LLAVES = """
#########
#..a#...#
#...1..b#
#...#...#
##3###2##
#...#...#
#c..4..d#
#...#...#
#########""".strip().split("\n")


class Llaves(Tabla):
    """Cuatro piezas, cuatro palancas (a-d) y cuatro puertas (1-4). Cada palanca abre y cierra su puerta.

    Dos estados que solo difieren en una palanca se ven casi iguales, pero permiten planes muy distintos.
    """
    nombre, n_acc = "llaves", 5   # arriba, abajo, izquierda, derecha, usar palanca

    def __init__(self):
        g = [list(f) for f in LLAVES]
        libres = [(i, j) for i in range(9) for j in range(9) if g[i][j] != "#"]
        idx = {c: k for k, c in enumerate(libres)}
        P, B = len(libres), 16
        pal = {c: "abcd".index(g[c[0]][c[1]]) for c in libres if g[c[0]][c[1]] in "abcd"}
        pue = {c: "1234".index(g[c[0]][c[1]]) for c in libres if g[c[0]][c[1]] in "1234"}
        self.sig = np.zeros((P * B, 5), np.int32)
        # 2x2 píxeles por casilla: piso, muro, palanca apagada/encendida, puerta cerrada/abierta, agente
        dib = np.array([[0, 0, 0, 0], [1, 1, 1, 1], [1, 0, 0, 0], [0, 0, 0, 1], [1, 1, 0, 0], [0, 0, 1, 1], [0, 1, 1, 0]], np.float32).reshape(-1, 2, 2)
        self.imgs = np.zeros((P * B, 18 * 18), np.float32)
        for (i, j), p in idx.items():
            for b in range(B):
                s = p * B + b
                for a, (di, dj) in enumerate([(-1, 0), (1, 0), (0, -1), (0, 1)]):
                    c = (i + di, j + dj)
                    ok = c in idx and not (c in pue and not b >> pue[c] & 1)
                    self.sig[s, a] = (idx[c] if ok else p) * B + b
                self.sig[s, 4] = p * B + (b ^ (1 << pal[(i, j)]) if (i, j) in pal else b)
                im = np.zeros((9, 9), int)
                for x in range(9):
                    for y in range(9):
                        if g[x][y] == "#":
                            im[x, y] = 1
                for c, k in pal.items():
                    im[c] = 2 + (b >> k & 1)
                for c, k in pue.items():
                    im[c] = 4 + (b >> k & 1)
                lienzo = dib[im]
                lienzo[i, j] = lienzo[i, j] + 2 * dib[6]     # el agente brilla más que el resto
                self.imgs[s] = lienzo.transpose(0, 2, 1, 3).reshape(-1)
        self.inicios = np.arange(P * B)


class Rompecabezas(Tabla):
    """El rompecabezas de ocho fichas: 181.440 estados alcanzables."""
    nombre, n_acc = "rompecabezas", 4

    def __init__(self):
        meta = tuple(range(9))
        idx, orden, sig, k = {meta: 0}, [meta], [], 0
        while k < len(orden):
            t = orden[k]
            h = t.index(0)
            f = []
            for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                i, j = h // 3 + di, h % 3 + dj
                u = t
                if 0 <= i < 3 and 0 <= j < 3:
                    u = list(t)
                    u[h], u[3 * i + j] = u[3 * i + j], 0
                    u = tuple(u)
                    if u not in idx:
                        idx[u] = len(orden)
                        orden.append(u)
                f.append(idx[u])
            sig.append(f)
            k += 1
        self.sig = np.array(sig, np.int32)
        self.fichas = np.array(orden, np.int8)
        self.dib = _dibujos(9, 3, 2)
        self.dib[0] = 0
        self.inicios = np.arange(len(orden))

    def ver(self, s, rng, ruido):
        s = np.atleast_1d(s)
        x = self.dib[self.fichas[s]].reshape(len(s), -1)      # 9 casillas de 3x3 píxeles, una tras otra
        return x + ruido * rng.standard_normal(x.shape, dtype=np.float32) if ruido else x


RESBALON = """
########
#S..#.b#
#.#x...#
#..x.#.#
#a#....#
#..x#xc#
#......#
########""".strip().split("\n")


class Resbalon(Tabla):
    """Mundo con azar y recompensa: treinta y pico casillas, tres monedas que se recogen una vez (a, b valen 1; c vale 3) y trampas (x, -1).

    Con probabilidad 0,8 el paso sale como se pidió y con 0,1 a cada lado. `tri[s, a]` guarda los tres resultados posibles; `sig`, el previsto.
    """
    nombre, n_acc, P_RES, T = "resbalon", 4, np.array([0.8, 0.1, 0.1]), 20

    def __init__(self):
        g = RESBALON
        libres = [(i, j) for i in range(8) for j in range(8) if g[i][j] != "#"]
        idx = {c: k for k, c in enumerate(libres)}
        P, letra = len(libres), {c: g[c[0]][c[1]] for c in libres}
        dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        lados = [(2, 3), (2, 3), (0, 1), (0, 1)]
        self.casilla = np.repeat(np.arange(P), 8)
        self.monedas = np.tile(np.arange(8), P)
        self.tri, self.rec = np.zeros((P * 8, 4, 3), np.int32), np.zeros((P * 8, 4, 3), np.float32)
        # 2x2 píxeles por casilla: piso, muro, moneda, trampa; el agente y las monedas brillan más
        dib = np.array([[0, 0, 0, 0], [1, 1, 1, 1], [2, 0, 0, 2], [0, 0, 1, 1]], np.float32).reshape(-1, 2, 2)
        self.imgs = np.zeros((P * 8, 256), np.float32)
        for c, p in idx.items():
            for b in range(8):
                s = p * 8 + b
                for a in range(4):
                    for k, e in enumerate((a, *lados[a])):
                        q = (c[0] + dirs[e][0], c[1] + dirs[e][1])
                        q = q if q in idx else c
                        l, b2, r = letra[q], b, 0.0
                        if l in "abc" and not b >> "abc".index(l) & 1:
                            b2, r = b | 1 << "abc".index(l), 3.0 if l == "c" else 1.0
                        elif l == "x":
                            r = -1.0
                        self.tri[s, a, k], self.rec[s, a, k] = idx[q] * 8 + b2, r
                im = np.array([[1 if x == "#" else 3 if x == "x" else 2 if x in "abc" and not b >> "abc".index(x) & 1 else 0 for x in f] for f in g])
                lienzo = dib[im]
                lienzo[c] = 0.5 * lienzo[c] + 2 * np.array([[1, 1], [1, 0]], np.float32)
                self.imgs[s] = lienzo.transpose(0, 2, 1, 3).reshape(-1)
        self.sig = self.tri[:, :, 0]
        self.inicio = idx[next(c for c in libres if letra[c] == "S")] * 8
        # estados que de verdad se pueden alcanzar desde el inicio
        ver, pila = {self.inicio}, [self.inicio]
        while pila:
            for t in np.unique(self.tri[pila.pop()]):
                if int(t) not in ver:
                    ver.add(int(t))
                    pila.append(int(t))
        self.inicios = np.array(sorted(ver))
        # los episodios parten en una casilla al azar sin trampa, con las tres monedas por recoger
        self.partidas = np.array([s for s in self.inicios if s % 8 == 0 and letra[libres[s // 8]] in ".S"])

    def optimo(self, T):
        """V[k, s]: lo máximo que se puede ganar en promedio con k pasos por delante; Qk[k, s, a]: lo mismo si el primer paso es a."""
        V, Q = [np.zeros(len(self.sig))], [None]
        for _ in range(T):
            Q.append(((self.rec + V[-1][self.tri]) * self.P_RES).sum(-1))
            V.append(Q[-1].max(1))
        return V, Q

    def paso(self, s, a, rng=None):
        return self.paso_r(s, a, rng)[0]

    def paso_r(self, s, a, rng):
        """Siguiente estado y recompensa, con azar."""
        k = rng.choice(3, np.shape(s), p=self.P_RES)
        return self.tri[s, a, k], self.rec[s, a, k]


MUNDOS = {"llaves": Llaves, "rompecabezas": Rompecabezas, "resbalon": Resbalon}


def paseos(m, n, largo, rng):
    """n paseos al azar desde estados al azar: estados (n, largo+1) y acciones (n, largo)."""
    s = rng.choice(m.inicios, n)
    S, A = [s], rng.integers(0, m.n_acc, (n, largo))
    for t in range(largo):
        S.append(m.paso(S[-1], A[:, t], rng))
    return np.stack(S, 1), A


def transiciones(m, n, rng):
    """n transiciones reales desde estados al azar: estado, acción, estado siguiente."""
    s, a = rng.choice(m.inicios, n), rng.integers(0, m.n_acc, n)
    return s, a, m.paso(s, a, rng)
