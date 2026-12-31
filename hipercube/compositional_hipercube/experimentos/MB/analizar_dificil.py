"""Tablas de los mundos complejos: media y diferencia con la misma semilla (IC 95 %, t). Usa la última fila de cada versión."""
import pandas as pd, numpy as np, os
from scipy.stats import t
def leer(m, extra=[]):
    r = f"resultados/dificil/{m}_noche.csv"
    if not os.path.exists(r): return None
    return pd.read_csv(r, dtype={"version": str}).drop_duplicates(["nivel", "semilla", "version"] + extra, keep="last")
def dif(p, a, b):
    if a not in p or b not in p: return "falta"
    x = (p[a] - p[b]).dropna(); n = len(x)
    if n < 3: return f"n={n}"
    e = t.ppf(.975, n - 1) * x.std(ddof=1) / np.sqrt(n); return f"{x.mean():+.3f} ± {e:.3f} (n={n}){' *' if abs(x.mean()) > e else ''}"
def tabla(d, med, pares, tit):
    p = d.pivot(index="semilla", columns="version", values=med); print(f"\n## {tit} · {med}"); print("  ".join(f"{v} {p[v].mean():.3f}({p[v].count()})" for v in p))
    for a, b in pares: print(f"   {a} − {b}: {dif(p, a, b)}")
C = "101011_"; D = "100011_"
PARES = {"d3": [(C + "noche1", C + "dia"), (C + "noche1", D + "noche1"), (C + "noche10", D + "noche10"), (C + "dia", D + "dia"), (C + "noche10", C + "noche1"), (C + "noche3", C + "noche_unica"), (C + "noche1", "101010_noche1_parecido"), (C + "dia", "101010_parecido"), (C + "dia", "101010_sin_comparar"), (C + "noche1", C + "vivido"), (C + "noche1", C + "cuanto_falta"), (C + "noche1", D + "cuanto_falta"), (C + "noche1", C + "despierto1"), (C + "noche3", C + "despierto3"), (C + "noche10", C + "despierto10")],
         "d4": [("101111", v) for v in ("solo_suenos", "101110", "111111", "azar", "azar_mismo_esfuerzo")] + [("solo_suenos", "azar_mismo_esfuerzo")], "d6": [("110111", v) for v in ("110011_sorpresa", "110110", "111111", "ref_transiciones", "ref_silabas_dadas")],
         "d5": [("110111", v) for v in ("110011", "110110", "libreta_sola", "libreta_vecinos")], "d1": [("101100", v) for v in ("100100", "101000", "001100")], "d2": [("100100_crece", v) for v in ("100100_adulto", "100100_al_reves", "000100", "100000")]}
MED = {"d3": ["metas", "metas_nuevas", "gasto"], "d4": ["aciertos", "final", "en_orden"], "d6": ["f1_vocabulario"], "d1": ["distancia", "imposibles"], "d2": ["energia", "bien_formadas"]}
if __name__ == "__main__":
    for m in ("d3", "d4", "d6", "d5", "d1", "d2"):
        d = leer(m, ["intentos"] if m == "d5" else [])
        if d is None: continue
        print("\n=====", m)
        for n, e in d.groupby("nivel", sort=False):
            if m == "d5":
                for i, f in e.groupby("intentos"): tabla(f, "error", PARES[m], f"{n} {i} intentos")
            else:
                for med in MED[m]: tabla(e, med, PARES[m], n)
            if m == "d3": print("   un paso:", e[e.version.isin([C + "dia", D + "dia"])].groupby("version").un_paso.mean().round(3).to_dict(), "código estable", round(e.codigo_estable.mean(), 3))
