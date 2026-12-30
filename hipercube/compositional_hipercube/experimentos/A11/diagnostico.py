"""Exploración, fuera del plan (aviso de C1): ¿falla siempre alguna acción? Solo Llaves, que tiene 640 estados.
Desde el código sin ruido de cada estado y con cada acción, ¿la predicción es exacta? Informa el acierto y la acción que más falla."""
import csv

from aplazar import *
from modelo_simple import Congelado, entrenar
from mundos import MUNDOS

if __name__ == "__main__":
    F, m = [], MUNDOS["llaves"]()
    S = np.arange(len(m.sig))
    z = None
    for w, n, u in [c for c in CASOS if c[0] == "llaves"]:
        for s in range(20, 30):
            c = Congelado(modelo(entrenar, m, **{k: v for k, v in {**BASE[w], "n_trans": n, "ruido": u, "semilla": s}.items() if k in ("d", "L", "ruido", "n_trans", "semilla", "parches")}))
            z = c.codigo(m.imgs)
            ok = np.stack([(c.siguiente(z, np.full(len(S), a)) == z[m.sig[:, a]]).all(1) for a in range(m.n_acc)], 1)
            F.append({"n_trans": n, "ruido": u, "semilla": s, "acierto": round(ok.mean(), 4), "peor_accion": round(ok.mean(0).min(), 4), "codigos_distintos": len(np.unique(z, axis=0))})
    with open(AQUI / "resultados" / "diagnostico.csv", "w", newline="") as g:
        w = csv.DictWriter(g, F[0].keys())
        w.writeheader()
        w.writerows(F)
