"""¿El ruido (pieza 1) ayuda a Escondite con pocos ejemplos? 100100 contra 000100, con 115 ramas y sin clasificar. python3 e4_ruido.py <archivo> <500|2000|10000> <semilla>"""
import e1_escondite as e; from base import *
e.NIVELES = {n: (4, int(n)) for n in ("500", "2000", "10000")}; e.VERS = [("100100", "ramas115", 1.), ("000100", "ramas115", 0.)]
g = e.guardar_fila; e.guardar_fila = lambda m, f: g("e4", f)
if __name__ == "__main__": principal_img(e.correr)
