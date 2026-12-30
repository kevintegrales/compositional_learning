"""¿Mi búsqueda sin aplazar da lo mismo que la de la idea 8? Semilla 0, sin tocar semillas de comparación."""
from aplazar import *
from idea8_reconocer import buscar as vieja
from modelo_simple import Congelado, entrenar
from mundos import MUNDOS

for w, n, u in [CASOS[2], CASOS[6]]:
    m, t = MUNDOS[w](), {**BASE[w], "n_trans": n, "ruido": u, "semilla": 0}
    c = Congelado(modelo(entrenar, m, **{k: t[k] for k in ("d", "L", "ruido", "n_trans", "semilla", "parches")}))
    rng, mal, tot = np.random.default_rng(5), 0, 0
    for s0, sg, _ in tareas(m, 20, t["pasos"], rng):
        z0, zg = (codigos(c, m, np.array([x]), u, rng)[0] for x in (s0, sg))
        for r in (0, 1, 2):
            a = vieja(c.siguiente, m.n_acc, m.sig, s0, z0, zg, np.ones(t["d"]), r, 0, t["cupo"])
            p, x = buscar(c.siguiente, m.n_acc, m.sig, s0, z0, zg, r, t["cupo"])
            mal += (a[0], a[1], a[2]) != (p, x["usadas"], x["nodos"])
            tot += 1
    print(w, n, "búsquedas distintas:", mal, "de", tot)
