"""Guardado fila por fila y entrada común: python3 dN.py <archivo> <nivel> <semilla>"""
import csv, os, sys, fcntl, time
def guardar_fila(modelo, fila):
    os.makedirs("resultados/dificil", exist_ok=True); r = f"resultados/dificil/{modelo}_{sys.argv[1]}.csv"
    with open(r, "a", newline="") as f:
        fcntl.flock(f, fcntl.LOCK_EX); f.seek(0, 2); w = csv.DictWriter(f, fieldnames=list(fila))
        if f.tell() == 0: w.writeheader()
        w.writerow(fila); f.flush(); fcntl.flock(f, fcntl.LOCK_UN)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in fila.items() if k != "curva"}, flush=True)
def principal_dificil(correr):
    s = int(sys.argv[3]); assert s < 100, "las semillas 100-149 están reservadas"
    t = time.time(); correr(s, sys.argv[2]); print("listo", sys.argv[1:], round(time.time() - t), "s", flush=True)
