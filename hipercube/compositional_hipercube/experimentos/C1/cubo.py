"""Prueba 3: ¿entrenan las 24 sin fallar? Resbalón con azar y sin azar, semillas de ajuste.

    python3 cubo.py            semillas 0-4
Comparar unas piezas con otras es la pregunta de C2; aquí solo se mira que todas funcionen y cuánto cuestan.
"""
import time

from correr import escribir, paralelo


def una(t):
    import numpy as np
    from banco import MUNDOS, Banco, entrenar
    from medir import imaginar
    from planear import jugar
    mundo, bits, s = t
    m = MUNDOS[mundo]()
    M = entrenar(bits, m, semilla=s)
    c = Banco(M)
    t0 = time.process_time()
    q = imaginar(c, m, s)
    j = jugar(c, m, episodios=60, semilla=s)
    ok = np.isfinite(M["perdida_ver"]) and np.isfinite(M["perdida_din"]) and q["dist_1"] < q["dist_quieto"]
    return {"mundo": mundo, "bits": bits, "semilla": s, "entrena": int(ok), "parametros": M["parametros"], "seg_dinamica": M["seg_din"],
            "seg_usar": time.process_time() - t0, "perdida_ver": M["perdida_ver"], "perdida_din": M["perdida_din"], **q, **j}


if __name__ == "__main__":
    from banco import CLARAS
    from cubo import una as f
    # primero uno de cada codificador y dinámica; los que solo cambian la pieza 6 comparten modelo, así que van al final
    T = sorted(((w, b, s) for s in range(5) for w in ("resbalon", "resbalon_fijo") for b in CLARAS), key=lambda t: (t[2], t[1][5], t[1][:5]))
    F = []
    for r in paralelo(f, T):
        F.append(r)
        if len(F) % 24 == 0:
            escribir("cubo.csv", F)
    escribir("cubo.csv", F)
    print("fallan:", [(x["mundo"], x["bits"], x["semilla"]) for x in F if not x["entrena"]])
