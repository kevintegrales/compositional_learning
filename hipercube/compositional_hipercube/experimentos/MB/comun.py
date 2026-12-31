"""Piezas comunes: red pequeña, entrenamiento y guardado."""
import os
os.environ.setdefault("XLA_FLAGS", "--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1")
import csv, sys
import jax, jax.numpy as jnp, numpy as np, optax

def mlp_ini(k, tam):
    ks = jax.random.split(k, len(tam) - 1)
    return [(jax.random.normal(q, (a, b)) * np.sqrt(2 / a) * (.1 if i == len(tam) - 2 else 1), jnp.zeros(b))
            for i, (q, a, b) in enumerate(zip(ks, tam[:-1], tam[1:]))]

def mlp(p, x):
    for i, (w, b) in enumerate(p):
        x = x @ w + b
        if i < len(p) - 1: x = jax.nn.silu(x)
    return x

def entrenar(perdida, p, clave, pasos, lr=2e-3):
    """perdida(p, clave, avance en [0,1]). Mismo optimizador para todas las versiones."""
    op = optax.adam(optax.cosine_decay_schedule(lr, pasos, .02)); s = op.init(p)
    def paso(c, i):
        p, s = c
        g = jax.grad(perdida)(p, jax.random.fold_in(clave, i), i / pasos)
        u, s = op.update(g, s); return (optax.apply_updates(p, u), s), None
    return jax.jit(lambda p, s: jax.lax.scan(paso, (p, s), jnp.arange(pasos)))(p, s)[0][0]

def guardar(nombre, filas):
    os.makedirs("resultados", exist_ok=True); r = f"resultados/{nombre}.csv"
    nuevo = not os.path.exists(r)
    with open(r, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0])); 
        if nuevo: w.writeheader()
        w.writerows(filas)

def principal(nombre, correr):
    """python mN.py <archivo> <semilla> [<semilla> ...]"""
    for s in map(int, sys.argv[2:]):
        assert s < 100, "las semillas 100-149 están reservadas"
        f = correr(s); guardar(f"{nombre}_{sys.argv[1]}", f)
        for x in f: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in x.items()}, flush=True)
