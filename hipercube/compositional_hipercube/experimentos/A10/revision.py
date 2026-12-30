"""A10 · Comprobación de la revisión escéptica. No corre nada nuevo: usa los CSV de A10 y los de las 12 situaciones del revisor.

    python revision.py     escribe resultados/revision.txt
"""
import contextlib

from scipy.interpolate import RegularGridInterpolator

from apostar import *

K = [*SIT, "semilla"]
P = juego("piloto").xs("con azar", drop_level=False).groupby(["ruido", "tam"]).mean()
G = P.loc[pd.MultiIndex.from_product([(.2, .3, .4), (8, 16, 32)])].to_numpy().reshape(3, 3, 5)
TABLA = RegularGridInterpolator(((.2, .3, .4), (3, 4, 5)), G)


def tabla(j):
    """La r ganadora del piloto, interpolando ruido y log2 del tamaño; fuera de la tabla se usa el borde."""
    ru, ta = (j.index.get_level_values(k).to_numpy(float) for k in ("ruido", "tam"))
    return TABLA(np.c_[ru.clip(.2, .4), np.log2(ta).clip(3, 5)]).argmax(1)


def informe(nombre, j, b):
    y, sit = seguir(j, b), j.groupby(SIT).mean()
    top = sit.max(axis=1)
    falta = {"apuesta": top - y.groupby(SIT).mean(), "igual": top - sit[0], "tolerar 1": top - sit[1]}
    print(f"\n== {nombre}: {len(top)} situaciones, {j.index.get_level_values('semilla').nunique()} semillas")
    for n, v in (("igual", j[0]), ("tolerar 1", j[1]), ("tabla interpolada", seguir(j, tabla(j)))):
        (x, h), (_, g) = intervalo((y - v).groupby("semilla").mean(), .95), intervalo((y - v).groupby(SIT).mean(), .95)
        print(f"  apuesta menos {n}: {x:+.4f} ± {h:.4f} entre semillas, ± {g:.4f} entre situaciones")
    for c in (.02, .03, .05):
        print(f"  a {c} o menos de la mejor: " + ", ".join(f"{n} {(v <= c + 1e-9).sum()}" for n, v in falta.items()))


def todo():
    J = juego("final").sort_index().xs("con azar", drop_level=False)
    b = pd.read_csv(RES / "final_apuestas.csv").set_index(K).apuesta.loc[J.index].to_numpy()
    n = J.index.get_level_values
    informe("A10", J, b)
    informe("A10, ruido 0,35 o 0,4", J[n("ruido") >= .35], b[n("ruido") >= .35])
    informe("A10, ruido 0,3 o menos", J[n("ruido") < .35], b[n("ruido") < .35])
    R = juego("revisor").sort_index()
    m = pd.read_csv(RES / "revisor_medidas.csv").set_index(K).loc[R.index]
    c, n = apuesta(m, "uno", 10), R.index.get_level_values
    informe("Revisor", R, c)
    for q, e in ((n("n_trans") == 200_000, "200.000 datos"), (n("n_trans") == 3000, "3.000 datos"), (n("ruido") > .4, "ruido 0,44"), (n("ruido") < .3, "ruido 0,24 o 0,26")):
        informe(f"Revisor, {e} (exploración)", R[q], c[q])
    t = R.groupby(SIT).mean()
    t["apuesta"], t["apuestas"] = seguir(R, c).groupby(SIT).mean(), pd.Series(c, R.index).groupby(SIT).apply(lambda s: "".join(map(str, s)))
    print("\n" + t.droplevel(0).round(3).to_string())
    print(m.groupby(SIT)[["uno_0", "uno_1", "uno_4", "junta_1", "junta_4"]].mean().droplevel(0).round(3).to_string())


with open(RES / "revision.txt", "w") as f, contextlib.redirect_stdout(f), pd.option_context("display.width", 200):
    todo()
