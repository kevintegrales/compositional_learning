"""Escribe pdf/tablas_dificil.tex con las cifras de la noche, para que ninguna se copie a mano. Uso: python3 tablas_pdf.py"""
import numpy as np
from scipy.stats import t
from analizar_dificil import leer
D = {m: leer(m, ["intentos"] if m == "d5" else []) for m in ("d1", "d2", "d3", "d4", "d5", "d6")}
D["d5"] = D["d5"][D["d5"].intentos == 300]
def P(m, n, med): d = D[m]; return d[d.nivel == n].pivot(index="semilla", columns="version", values=med)
def f(x, e): return f"{x*e:.{0 if e == 100 else 3}f}".replace(".", "{,}")
def df(p, a, b, e=100):
    x = (p[a] - p[b]).dropna() * e; h = t.ppf(.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)); k = 0 if e == 100 else 3
    s = f"${x.mean():+.{k}f} \\pm {h:.{k}f}$".replace(".", "{,}"); return f"\\textbf{{{s}}}".replace("$", "$\\boldsymbol{", 1).replace("$}", "}$}") if abs(x.mean()) > h else s
def sem(ps): c = [len(p) for p in ps]; return f"{min(c)}" if min(c) == max(c) else f"entre {min(c)} y {max(c)}"
o = []; A = "101011_"; B = "100011_"
R = {"h5": "5 discos (243)", "h6": "6 discos (729)", "h6r": "6 discos, fotos ruidosas", "h7": "7 discos (2.187)", "p8": "Rompecabezas (181.440)"}
r = {n: P("d3", n, "metas") for n in R}
o.append("\\newcommand{\\semRecetas}{%s}" % sem(r.values()))
o.append("\\newcommand{\\filasRecetas}{%s}" % " \\sep\n".join(" & ".join([R[n]] + [f(p[v].mean(), 100) for v in (A+"dia", A+"noche1", A+"noche10", B+"noche1", B+"cuanto_falta", A+"despierto10")]) + r" \\" for n, p in r.items()))
o.append("\\newcommand{\\filasRecetasDif}{%s}" % " \\sep\n".join(" & ".join([R[n].split(" (")[0]] + [df(p, a, b) for a, b in ((A+"noche1", A+"dia"), (A+"noche1", B+"noche1"), (A+"noche1", A+"cuanto_falta"), (A+"noche10", A+"despierto10"))]) + r" \\" for n, p in r.items()))
C = {"n10": "10 palabras", "n20": "20 palabras", "n20e": "20, oyendo mal", "n30": "30 palabras"}; c = {n: P("d4", n, "aciertos") for n in C}
o.append("\\newcommand{\\semContar}{%s}" % sem(c.values()))
o.append("\\newcommand{\\filasContar}{%s}" % " \\sep\n".join(" & ".join([C[n]] + [f(p[v].mean(), 100) for v in ("101111", "solo_suenos", "azar_mismo_esfuerzo")] + [df(p, "solo_suenos", "101111"), df(p, "solo_suenos", "azar_mismo_esfuerzo")]) + r" \\" for n, p in c.items()))
O = [("6. Primeras palabras", "d6", "f1_vocabulario", 100, "110111", [("r20", "ruido medio"), ("r30", "ruido alto")], [("110110", "Reconocer trozos parecidos"), ("111111", "Clasificar"), ("110011_sorpresa", "Una apuesta")]),
     ("5. Balbuceo", "d5", "error", 1, "110111", [("6d", "oído limpio"), ("6d_ruido", "oído ruidoso")], [("110011", "Una apuesta"), ("libreta_sola", "Libreta sola")]),
     ("1. Escondite", "d1", "imposibles", 100, "101100", [("2d_3", "3 pasos ocultos"), ("2d_6", "6 pasos ocultos")], [("100100", "Ramas sin clasificar")]),
     ("2. Enfoque", "d2", "bien_formadas", 100, "100100_crece", [("8bocas", "datos sin límite"), ("8bocas_600", "600 ejemplos")], [("100100_adulto", "Nítido desde el inicio"), ("100100_al_reves", "Orden inverso")])]
L = []; ns = []
for tit, m, med, e, v, niv, riv in O:
    for i, (n, d) in enumerate(niv):
        p = P(m, n, med); ns.append(p)
        for j, (w, nom) in enumerate(riv): L.append(((" \\sep\n" if L and i == j == 0 else "\n")) + " & ".join([tit if i == j == 0 else "", d if j == 0 else "", f(p[v].mean(), e) if j == 0 else "", nom, f(p[w].mean(), e), df(p, v, w, e)]) + r" \\")
o.append("\\newcommand{\\semOtros}{%s}" % sem(ns)); o.append("\\newcommand{\\filasOtros}{%s}" % "".join(L))
open("pdf/tablas_dificil.tex", "w").write("\n".join(o).replace("+", "+") + "\n"); print("\n".join(o))
