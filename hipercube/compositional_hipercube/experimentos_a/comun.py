"""Utilidades compartidas: guardar modelos entrenados, correr en paralelo y resumir."""
import csv
import hashlib
import inspect
import json
import os
import pickle
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RES = AQUI / "resultados"
MOD = Path(os.environ.get("MODELOS_A", AQUI / "modelos"))   # no se versiona


def modelo(entrenar, mundo, **kw):
    """Entrena o recupera un modelo. El nombre del archivo depende de la configuración."""
    MOD.mkdir(exist_ok=True, parents=True)
    kw = {**{n: q.default for n, q in inspect.signature(entrenar).parameters.items() if q.default is not q.empty}, **kw}
    k = json.dumps([entrenar.__module__, mundo.nombre, kw], sort_keys=True, default=str)
    f = MOD / (hashlib.md5(k.encode()).hexdigest()[:12] + ".pkl")
    fuente = Path(inspect.getfile(entrenar)).stat().st_mtime
    if not f.exists() or f.stat().st_mtime < fuente:       # como make: si el código del modelo cambió, se entrena de nuevo
        m = entrenar(mundo, **kw)
        t = f.with_suffix(f".{os.getpid()}")
        t.write_bytes(pickle.dumps(m))
        t.replace(f)
    return pickle.loads(f.read_bytes())


def guardar(nombre, filas):
    RES.mkdir(exist_ok=True)
    with open(RES / nombre, "w", newline="") as f:
        w = csv.DictWriter(f, filas[0].keys())
        w.writeheader()
        w.writerows(filas)


def paralelo(f, trabajos, n=4):
    """Corre f(t) en n procesos de un hilo cada uno."""
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMBA_NUM_THREADS"):
        os.environ[v] = "1"
    os.environ["XLA_FLAGS"] = "--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
    import multiprocessing as mp
    n = int(os.environ.get("PROCESOS", n))
    with mp.get_context("spawn").Pool(n, maxtasksperchild=4) as p:
        for i, r in enumerate(p.imap_unordered(f, trabajos)):
            print(f"{i + 1}/{len(trabajos)}", flush=True)
            yield r
