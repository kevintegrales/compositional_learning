"""A10 · Exploración con los datos ya corridos. Nada de esto estaba en el plan: no sirve para concluir.

    python explorar.py     escribe resultados/exploracion.txt
"""
import contextlib

from apostar import *

J = juego("final").sort_index()
m = pd.read_csv(RES / "final_medidas.csv").set_index([*SIT, "semilla"]).sort_index().loc[J.index]
b = pd.read_csv(RES / "final_apuestas.csv").set_index([*SIT, "semilla"]).apuesta.loc[J.index]
P = juego("piloto").sort_index()


def linea(nombre, d):
    x, h = intervalo(d.groupby("semilla").mean(), .95)
    print(f"  {nombre}: {x:+.4f} ± {h:.4f}")


def todo():
    for fam, (te, lam, fija) in ELEGIDO.items():
        q = J.index.get_level_values(0) == fam
        j, k, y = J[q], m[q], seguir(J[q], b[q])
        print(f"\n== {fam}")
        por = (y - j[fija]).groupby(SIT).mean()
        print(f"Situaciones en que la apuesta supera a la fija ({fija}): {(por > 1e-9).sum()}; iguales: {(por.abs() <= 1e-9).sum()}; peores: {(por < -1e-9).sum()}")
        x, h = intervalo(por, .95)
        print(f"Tratando cada situación como un dato: {x:+.4f} ± {h:.4f}")
        a, n = b[q].groupby(SIT).agg(lambda s: s.nunique()), len(por)
        print(f"Situaciones en que las diez semillas apuestan lo mismo: {(a == 1).sum()} de {n}")
        print("Las 12 fórmulas del piloto, en estos datos (valor promedio):")
        print(pd.DataFrame({t: {l: seguir(j, apuesta(k, t, l)).mean() for l in LAMBDAS} for t in ("uno", "muchos")}).round(4).to_string())
        # rival simple: sin medir el código, mirar solo el ruido del mundo y usar la mejor r del piloto con el ruido más cercano
        p = P[P.index.get_level_values(0) == fam]
        for claves in (["ruido"], ["ruido", "tam"], ["ruido", "tam", "n_trans"]):
            t = p.groupby(claves).mean()
            cl = np.array([np.atleast_1d(i) for i in t.index], float)
            pr = np.array([np.atleast_1d(i) for i in j.reset_index()[claves].to_numpy()], float)
            f = lambda z: np.stack([z[:, i] * 10 if c == "ruido" else np.log2(z[:, i]) for i, c in enumerate(claves)], 1)
            r = t.to_numpy().argmax(1)[((f(pr)[:, None] - f(cl)[None]) ** 2).sum(-1).argmin(1)]
            linea(f"apuesta menos «copiar la mejor r del piloto con {'+'.join(claves)} más parecido»", y - seguir(j, r))
        ig = seguir(j, b[q]) - j[0]
        linea("apuesta menos igual", ig)
    q = m.falla_siempre.notna()
    s = pd.DataFrame({"falla": m[q].falla_siempre, "igual": J[q][0], "pierde": J[q].max(axis=1) - seguir(J[q], b[q])})
    print("\n== falla_siempre (sin azar): correlación de Spearman entre modelos\n" + s.corr("spearman").round(2).to_string())


with open(RES / "exploracion.txt", "w") as f, contextlib.redirect_stdout(f):
    todo()
