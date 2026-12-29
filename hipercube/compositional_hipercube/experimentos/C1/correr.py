"""Utilidades: correr en paralelo y guardar tablas en resultados/."""
import csv
import multiprocessing as mp
import os

import banco
RES = banco.AQUI / "resultados"



def paralelo(f, trabajos, n=int(os.environ.get("PROCESOS", 4))):
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMBA_NUM_THREADS"):
        os.environ[v] = "1"
    os.environ["XLA_FLAGS"] = "--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
    os.environ.setdefault("MODELOS_A", str(banco.MOD / "originales"))      # no escribir dentro de experimentos_a
    with mp.get_context("spawn").Pool(n) as p:
        for i, r in enumerate(p.imap_unordered(f, trabajos)):
            print(f"{i + 1}/{len(trabajos)}", flush=True)
            yield r


def escribir(nombre, filas):
    filas = sorted(filas, key=lambda x: [str(v).zfill(6) for v in list(x.values())[:4]])
    with open(RES / nombre, "w", newline="") as a:
        w = csv.DictWriter(a, filas[0].keys())
        w.writeheader()
        w.writerows({k: f"{v:.5g}" if isinstance(v, float) else v for k, v in x.items()} for x in filas)
