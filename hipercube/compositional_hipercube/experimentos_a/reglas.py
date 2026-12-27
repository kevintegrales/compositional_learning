"""La pieza que se compara: ¿este código ya se vio?

Una sola perilla, `r`: dos códigos son «el mismo» si al sumar cuántos niveles se separan en cada casilla da r o menos.
    r = None  nada      nunca reconoce
    r = 0     igual     identidad exacta (pieza 6 encendida)
    r >= 1    parecido  tolera hasta r niveles de diferencia
Todo lo demás (modelo, búsqueda, presupuesto) es idéntico.
"""
import numba as nb
import numpy as np


def nombre(r):
    return "nada" if r is None else "igual" if r == 0 else f"parecido {r}"


@nb.njit(cache=True)
def _cerca(M, n, c, r):
    """Primer índice de M[:n] a distancia mínima de c, si esa distancia es <= r; si no, -1."""
    mejor, donde = r + 1, -1
    for i in range(n):
        s = 0
        for j in range(c.shape[0]):
            s += abs(np.int64(M[i, j]) - np.int64(c[j]))     # sin signo la resta daría la vuelta
            if s >= mejor:
                break
        if s < mejor:
            mejor, donde = s, i
            if s == 0:
                break
    return donde


@nb.njit(cache=True)
def _clave(c):
    """Resumen de 63 bits del código. Con menos de un millón de códigos, un choque casual es despreciable (~1e-8)."""
    h = np.uint64(1469598103934665603)
    for x in c:
        h = (h ^ np.uint64(int(x) + 1)) * np.uint64(1099511628211)
        h ^= h >> np.uint64(29)
    return np.int64(h >> np.uint64(1))


@nb.njit(cache=True)
def _buscar(M, n, idx, c, r):
    if r < 0:
        return -1
    k = idx.get(_clave(c), -1)
    return k if k >= 0 or r == 0 else _cerca(M, n, c, r)


class Memoria:
    """Códigos vistos. `buscar` devuelve la posición del código reconocido o -1; `agregar` guarda uno nuevo."""

    def __init__(self, d, r, cupo=1024):
        self.r, self.n = -1 if r is None else r, 0
        self.M = np.zeros((cupo, d), np.uint8)
        self.idx = nb.typed.Dict.empty(nb.int64, nb.int64)

    def buscar(self, c):
        return _buscar(self.M, self.n, self.idx, c, self.r)

    def agregar(self, c):
        if self.n == len(self.M):
            self.M = np.concatenate([self.M, np.zeros_like(self.M)])
        self.M[self.n] = c
        k = _clave(c)
        if k not in self.idx:
            self.idx[k] = self.n
        self.n += 1
        return self.n - 1


@nb.njit(cache=True)
def _dif(x, y, tope):
    """Cuántas casillas difieren (deja de contar al pasar de `tope`). Es la distancia de A complejo: entre clases no hay «cerca» ni «lejos»."""
    s = 0
    for j in range(len(x)):
        if x[j] != y[j]:
            s += 1
            if s > tope:
                break
    return s


@nb.njit(cache=True)
def _cerca_dif(M, n, c, r):
    """Como `_cerca`, pero contando casillas distintas. r < 0 nunca reconoce."""
    mejor, donde = r + 1, -1
    for i in range(n):
        s = _dif(M[i], c, mejor - 1)
        if s < mejor:
            mejor, donde = s, i
            if s == 0:
                break
    return donde
