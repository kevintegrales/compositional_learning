"""Tablas de la comparación: medias y diferencia dentro de la misma semilla (IC 95 %, t)."""
import sys, os, numpy as np, pandas as pd
from scipy.stats import t
def tabla(d, medida, base, mas=True):
    p = d.pivot(index="semilla", columns="version", values=medida); print(f"\n## {medida} · n={len(p)}")
    for v in p.columns:
        x = p[base] - p[v]; m = x.mean(); e = t.ppf(.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)); mejor = "" if v == base else ("a favor" if (m > e) == mas and abs(m) > e else "en contra" if abs(m) > e else "no concluye")
        print(f"{v:22s} media {p[v].mean():.3f}" + ("" if v == base else f" | {base} menos este: {m:+.3f} ± {e:.3f} {mejor}"))
L = lambda n: pd.read_csv(f"resultados/{n}_final.csv", dtype={"version": str})
q = sys.argv[1:] or ["m1", "m2", "m3", "m4", "m5", "m6"]
for n in q:
    if not os.path.exists(f"resultados/{n}_final.csv"): continue
    d = L(n); print("\n=====", n)
    if n == "m1": [tabla(d, m, "101100", False) for m in ("distancia", "imposibles")]
    if n == "m2": [tabla(d, m, "100100_crece", m == "bien_formadas") for m in ("energia", "bien_formadas", "error_proporcion")]
    if n == "m3":
        tabla(d, "metas", "101011_intuicion"); tabla(d, "metas", "101011_dia"); tabla(d, "gasto", "101011_intuicion", False); print(d.groupby("version")[["un_paso", "codigos_distintos", "codigo_estable", "esfuerzo_dia"]].mean())
    if n == "m4":
        tabla(d[d.costo_rec == 25], "aciertos", "101111"); print(d.groupby(["version", "costo_rec"])[["aciertos", "dias_nivel1", "dias_nivel2", "dias_nivel3", "dias_nivel4", "dia_salto"]].mean())
        def orden(c):  # etapas en orden: nunca retrocede y pasa por al menos dos niveles antes del salto
            c = [int(x) for x in c.split()]; return all(b >= a for a, b in zip(c, c[1:])) and len({x for x in c if 0 < x < 10}) >= 2
        d["en_orden"] = d.curva.map(orden); print(d.groupby(["version", "costo_rec"]).en_orden.sum())
    if n == "m5":
        for i in (50, 100, 200, 400): print("\nintentos", i); tabla(d[d.intentos == i], "error", "110111", False)
    if n == "m6":
        for r in (.2, .35, .5): print("\nruido", r); tabla(d[d.ruido == r], "f1_vocabulario", "110111"); 
        tabla(d[d.ruido == .35], "f1_cortes", "110111"); print(d.groupby("ruido").pureza.mean())
if not sys.argv[1:] or "segunda" in q:
    L2 = lambda n: pd.read_csv(f"resultados/{n}_segunda.csv", dtype={"version": str})
    print("\n===== segunda vuelta (semillas 30-39)"); d = L2("m3"); tabla(d, "metas", "101011_intuicion"); tabla(d, "gasto", "101011_intuicion", False); e = d.esfuerzo_dia.max() and d[d.version == "101011_intuicion"].esfuerzo_dia.mean(); print("predicciones de la noche", e)
    d = L2("m4"); tabla(d, "aciertos", "101111"); print(d.groupby("version")[["dia_salto", "final"]].agg(["mean", "median"]), d[d.dia_salto > 40].groupby("version").size())
