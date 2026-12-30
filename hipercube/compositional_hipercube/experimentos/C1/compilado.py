import numba as nb
import numpy as np
import banco
from modelo_complejo import muestrear


@nb.njit(cache=True)
def sortear(P, Z, A):
    Y, R = np.empty(Z.shape, np.uint8), np.empty(len(Z), np.float32)
    for i in range(len(Z)):
        R[i] = muestrear(P, Z[i], A[i], Y[i])
    return Y, R
