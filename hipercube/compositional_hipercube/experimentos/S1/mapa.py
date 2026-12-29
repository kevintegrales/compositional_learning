"""S1, mitad 1: el mapa de A3, soñado de noche o completado despierto con las mismas predicciones.   python mapa.py piloto|final"""
import sys
import time

import numpy as np

import esfuerzo as e
from comun import modelo
from idea1_busqueda import buscar, tareas
from idea3_mapa import camino, cercano, construir

VECES = (1,)      # el piloto midió también repartos fijos P/M con M = 3, 10, 30, 100 y 300; salen de estas mismas filas


def correr(t):
    from modelo_simple import Congelado, entrenar
    from mundos import MUNDOS
    m = MUNDOS["llaves"]()
    md = modelo(entrenar, m, d=32, ruido=0.1, semilla=t["semilla"], tray=(t["paseos"], 8), pasos_ver=4000, pasos_din=4000)
    c, (S, A) = Congelado(md), md["paseos"]
    rng = np.random.default_rng(55 + t["semilla"])
    Z = c.codigo(m.ver(S.ravel(), rng, 0.1)).reshape(*S.shape, -1)
    T = tareas(m, t["n_tareas"], [4, 8, 12, 16, 20], rng)
    Z0, Zg = (c.codigo(m.ver(np.array([x[i] for x in T]), rng, 0.1)) for i in (0, 1))
    mem, fl, _, _ = construir(c, m, S, A, Z, t["r"], 0)
    nA = m.n_acc
    r0 = time.perf_counter()
    D = e.destinos(c, mem, fl)
    seg_sueno, P = time.perf_counter() - r0, len(D)
    media = {q for q, x in zip(D, np.random.default_rng(t["semilla"]).permutation(P)) if x < P // 2}
    noche, noche2 = e.sonar_mapa(fl, D), e.sonar_mapa(fl, D, media)
    D2 = {q: v for q, v in D.items() if q not in noche2}
    filas = []

    def anotar(version, veces, i, plan, usadas, total, seg):
        f = T[i][0]
        for a in plan or []:
            f = int(m.sig[f, a])
        filas.append({"paseos": t["paseos"], "semilla": t["semilla"], "version": version, "veces": veces, "tarea": i, "pasos": T[i][2],
                      "exito": int(plan is not None and f == T[i][1]), "hallo": int(plan is not None), "largo": len(plan or []), "usadas": usadas,
                      "P": P, "tope_por_meta": total, "segundos": round(seg, 5)})
    for i in range(len(T)):
        u, v = cercano(mem, Z0[i]), cercano(mem, Zg[i])
        r0 = time.perf_counter()
        vivido = camino(fl, nA, u, v)
        anotar("nada extra", 0, i, vivido, 0, 0, time.perf_counter() - r0)
        r0 = time.perf_counter()
        plan = camino(noche, nA, u, v)
        anotar("sueño", 0, i, plan, 0, 0, time.perf_counter() - r0)
        if t["piloto"]:
            anotar("sueño, primero lo vivido", 0, i, vivido if vivido is not None else plan, 0, 0, 0)
        for orden in ("meta", "cerca") if t["piloto"] else ("meta",):
            r0 = time.perf_counter()
            plan, k = e.pensar(mem, fl, D, nA, u, v, P, orden)
            seg = time.perf_counter() - r0
            for M in VECES:
                anotar("despierto" if orden == "meta" else "despierto, orden cerca", M, i, plan if k <= P // M else None, min(k, P // M), P // M, seg)
        plan, k = e.pensar(mem, noche2, D2, nA, u, v, P - P // 2)
        for M in VECES:
            b = (P - P // 2) // M
            anotar("mitad y mitad", M, i, plan if k <= b else None, min(k, b), b, 0)
        if t["piloto"] and i < 60:      # sin mapa: buscar solo con el modelo, con P predicciones en cada meta
            plan, k, *_ = buscar(c, m.sig, T[i][0], Z0[i], Zg[i], 0, 0, P)
            anotar("solo modelo, sin mapa", 1, i, plan, k, P, 0)
    for f in filas:
        f["segundos_sueno"] = round(seg_sueno, 4)
    e.guardar_parte(t, filas)


if __name__ == "__main__":
    pil = sys.argv[1] == "piloto"
    T = [dict(paseos=n, semilla=s, r=0, n_tareas=100 if pil else 300, piloto=pil) for s in (range(5) if pil else range(20, 30)) for n in (400, 800, 1600)]
    e.por_partes(correr, T, f"mapa_{sys.argv[1]}")
