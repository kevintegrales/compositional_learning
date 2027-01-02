"""Resume resultados/e*_final.csv: cifras para el PDF (pdf/cifras.tex) y diferencias pareadas. python3 tablas.py"""
import pandas as pd, numpy as np
from scipy.stats import t
L = lambda m: pd.read_csv(f"resultados/{m}_final.csv", dtype={"version": str})
e1 = L("e1").drop_duplicates(["nivel", "semilla", "version", "como"], keep="last"); e2 = L("e2").drop_duplicates(["nivel", "semilla", "version", "noche", "parejas"], keep="last")
def s1(n, v, c, m): d = e1[(e1.nivel == n) & (e1.version == v) & (e1.como == c)]; return d.set_index("semilla")[m]
def s2(n, v, c, m, p="nuevas"): d = e2[(e2.nivel == n) & (e2.version == v) & (e2.noche == c) & (e2.parejas == p)]; return d.set_index("semilla")[m]
def dif(a, b, e=100, k=0):
    x = (a - b).dropna() * e; n = len(x)
    if n < 3: return None, None, n
    return x.mean(), t.ppf(.975, n - 1) * x.std(ddof=1) / np.sqrt(n), n
def tx(a, b, e=100, k=0):
    m, h, n = dif(a, b, e, k)
    if m is None: return f"(n={n})"
    c = f"{m:+.{k}f} \\pm {h:.{k}f}".replace(".", "{,}"); return f"$\\boldsymbol{{{c}}}$" if abs(m) > h else f"${c}$"
def f(x, e=100, k=0): return f"{x.mean()*e:.{k}f}".replace(".", "{,}") if len(x) else "--"
N1 = {"4pasos": "4 pasos, esquinas", "8pasos": "8 pasos, esquinas", "4pasos_arco": "4 pasos, arco", "4pasos_poco": "4 pasos, pocos ejemplos"}; N2 = {"800": "800 imágenes", "3000": "3.000 imágenes", "sin_limite": "Sin límite"}
S = " \\sep\n"; o = []; F = "101100_fino"; R = "100100_115"
def mac(n, filas): o.append("\\newcommand{\\%s}{%s}" % (n, S.join(" & ".join(r) + " \\\\" for r in filas)))
mac("filasMano", [[t_] + [f(s1(n, F, c, "atrapa")) for c in ("dia_1", "dia_16", "dia_64", "dia_256", "noche", "vivido_poco", "vivido_mucho")] for n, t_ in N1.items()])
mac("filasManoDif", [[t_] + [tx(s1(n, F, "noche", "atrapa"), s1(n, F, c, "atrapa")) for c in ("dia_16", "dia_64", "dia_256", "vivido_poco")] for n, t_ in N1.items()])
mac("filasPiezaTres", [[t_, tx(s1(n, F, "noche", "atrapa"), s1(n, R, "noche", "atrapa"), 100, 1), tx(s1(n, F, "noche", "distancia"), s1(n, R, "noche", "distancia"), 1000, 1), tx(s1(n, F, "noche", "imposibles"), s1(n, R, "noche", "imposibles"), 100, 1)] for n, t_ in N1.items()])
V1 = {F: "Mira dos veces (\\bits{101100})", "101100_una": "Mira una vez (\\bits{101100})", "101110": "Redondea (\\bits{101110})", R: "115 ramas, sin clasificar (\\bits{100100})", "100100_16": "16 ramas (\\bits{100100})", "001100_fino": "Sin ruido (\\bits{001100})", "101000": "Una sola respuesta (\\bits{101000})"}
mac("filasVersiones", [[t_] + [f(pd.concat([s1(n, v, "noche", m) for n in N1]), e, k) for m, e, k in (("atrapa", 100, 0), ("distancia", 1, 3), ("imposibles", 100, 1), ("sorpresa", 100, 0))] for v, t_ in V1.items()])
Q = {"ninguna": "No duerme", "repaso": "Repasa fotos reales", "fiel": "Sueña recuerdos enteros", "mezcla": "\\textbf{Sueña mezclas}", "pega": "Ayuda humana: recorta y pega fotos"}
mac("filasCollage", [[t_] + [f(s2(n, "100100", q, m)) for n in N2 for m in ("reconoce", "completa_8")] for q, t_ in Q.items()])
def par(A, B): return [[t_] + [tx(s2(n, *A, m), s2(n, *B, m), 100, 1) for m in ("reconoce", "completa_8", "completa")] for n, t_ in N2.items()]
mac("filasMezclaRepaso", par(("100100", "mezcla"), ("100100", "repaso"))); mac("filasMezclaFiel", par(("100100", "mezcla"), ("100100", "fiel"))); mac("filasPiezaUno", par(("100100", "mezcla"), ("000100", "mezcla")))
V2 = {"100100": "Ruido bajo, 0,1 (\\bits{100100})", "100100_r3": "Ruido alto, 0,3 (\\bits{100100})", "100100_crece": "Crece: de borroso a nítido (\\bits{100100})", "000100": "Sin ruido (\\bits{000100})", "100000": "Una sola respuesta (\\bits{100000})"}
mac("filasRuido", [[t_] + [f(s2(n, v, "mezcla", m)) for n in N2 for m in ("sueno_valido", "reconoce", "completa_8")] for v, t_ in V2.items()])
c1 = e1[e1.version == "101000"].groupby("nivel").semilla.nunique(); c2 = e2[(e2.version == "100000") & (e2.noche == "pega")].groupby("nivel").semilla.nunique(); r = lambda c: f"{c.min()}" if c.min() == c.max() else f"entre {c.min()} y {c.max()}"
o.append("\\newcommand{\\semUno}{%s}\n\\newcommand{\\semDos}{%s}" % (r(c1), r(c2))); open("pdf/cifras.tex", "w").write("\n".join(o) + "\n"); print("\n".join(o)); print(c1.to_dict(), c2.to_dict())
