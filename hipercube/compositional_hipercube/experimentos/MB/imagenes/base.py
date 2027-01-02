"""Entrada común de las pruebas de imágenes: python3 eN.py <archivo> <nivel> <semilla> [pasos]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from comun import *
import fcntl, time
RAPIDO = float(sys.argv[4]) if len(sys.argv) > 4 else 1.
def guardar_fila(modelo, fila):
    os.makedirs("resultados", exist_ok=True)
    with open(f"resultados/{modelo}_{sys.argv[1]}.csv", "a", newline="") as f:
        fcntl.flock(f, fcntl.LOCK_EX); f.seek(0, 2); w = csv.DictWriter(f, fieldnames=list(fila))
        if f.tell() == 0: w.writeheader()
        w.writerow(fila); f.flush(); fcntl.flock(f, fcntl.LOCK_UN)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in fila.items()}, flush=True)
def principal_img(correr):
    s = int(sys.argv[3]); assert s < 100, "las semillas 100-149 están reservadas"
    t = time.time(); correr(s, sys.argv[2]); print("listo", sys.argv[1:], round(time.time() - t), "s", flush=True)
