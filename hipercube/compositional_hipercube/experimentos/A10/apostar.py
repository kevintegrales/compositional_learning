"""A10 · Las apuestas y su evaluación.

    python apostar.py ajustar    con el piloto: prueba 2 temblores x 6 valores de λ por familia
    python apostar.py apostar    lee solo final_medidas.csv y escribe final_apuestas.csv (se sube antes de planificar)
    python apostar.py evaluar    compara las apuestas ya subidas con los rivales
"""
import sys

import numpy as np
import pandas as pd
from scipy.stats import t as student

from situaciones import AQUI, REGLAS

RES, SIT = AQUI / "resultados", ["familia", "mundo", "n_trans", "ruido", "tam", "nueva"]
LAMBDAS = (1, 3, 10, 30, 100, 300)
CERCA = {"sin azar": 0.02, "con azar": 0.05}          # cuánto se puede perder y aún contar como acierto
ELEGIDO = {"sin azar": ("muchos", 30, 1), "con azar": ("uno", 10, 0)}      # familia -> (temblor, λ, rival fijo). Cerrado con el piloto


def apuesta(m, temblor, lam):
    """La r que minimiza P(temblor > r) + λ P(separación <= r); si empatan, la más estricta."""
    c = np.stack([m[f"{temblor}_{r}"] + lam * m[f"junta_{r}"] for r in REGLAS], 1)
    return np.argmin(c.round(9), 1)


def juego(etapa):
    """Una fila por situación y semilla, una columna por tolerancia. Más es mejor en las dos familias."""
    return pd.read_csv(RES / f"{etapa}_juego.csv").pivot_table(index=[*SIT, "semilla"], columns="r", values="valor")


def seguir(J, b):
    return pd.Series(J.to_numpy()[np.arange(len(J)), b], J.index)


def ajustar():
    m = pd.read_csv(RES / "piloto_medidas.csv").set_index([*SIT, "semilla"]).sort_index()
    J = juego("piloto").sort_index()
    m = m.loc[J.index]
    for fam in CERCA:
        q = J.index.get_level_values(0) == fam
        if not q.any():
            continue
        j, k = J[q], m[q]
        print(f"\n== {fam}: {len(j)} modelos\npromedio por tolerancia\n{j.mean().round(4).to_string()}\nmejor por situación: {j.groupby(SIT).mean().max(axis=1).mean():.4f}")
        V = {(te, l): seguir(j, apuesta(k, te, l)) for te in ("uno", "muchos") for l in LAMBDAS}
        print(pd.DataFrame([{"temblor": a, "λ": l, "valor": v.mean()} for (a, l), v in V.items()]).pivot(index="λ", columns="temblor", values="valor").round(4))
        # dejar fuera una situación: se elige con las demás y se apuesta en ella
        D, F, S = pd.DataFrame(V), j, j.groupby(SIT, sort=False).ngroup()
        a = np.mean([D[S == s][D[S != s].mean().idxmax()].mean() - F[S == s][F[S != s].mean().idxmax()].mean() for s in S.unique()])
        print(f"dejando fuera una situación, apuesta menos fija: {a:+.4f}")
        g = max(V, key=lambda x: V[x].mean())
        print("elegida", g, "fija", j.mean().idxmax())
        t = j.groupby(SIT, sort=False).mean().round(3)
        t["apuestas"] = [" ".join(map(str, x)) for _, x in pd.Series(apuesta(k, *g), j.index).groupby(SIT, sort=False)]
        print(t.droplevel(0).to_string())


def apostar():
    m = pd.read_csv(RES / "final_medidas.csv")
    m["apuesta"] = 0
    for fam, (te, l, _) in ELEGIDO.items():
        q = m.familia == fam
        m.loc[q, "apuesta"] = apuesta(m[q], te, l)
    m[[*SIT, "semilla", "apuesta"]].sort_values([*SIT, "semilla"]).to_csv(RES / "final_apuestas.csv", index=False)
    print(m.groupby(SIT, sort=False).apuesta.apply(lambda x: " ".join(map(str, x))).to_string())


def intervalo(x, nivel=.975):
    return x.mean(), student.ppf(1 - (1 - nivel) / 2, len(x) - 1) * x.std(ddof=1) / len(x) ** .5


def evaluar():
    J, filas = juego("final").sort_index(), []
    b = pd.read_csv(RES / "final_apuestas.csv").set_index([*SIT, "semilla"]).apuesta.loc[J.index]
    for fam, (_, _, fija) in ELEGIDO.items():
        for parte in ("todas", "ya vistas", "nuevas"):
            q = (J.index.get_level_values(0) == fam) & (parte == "todas" or J.index.get_level_values("nueva") == (parte == "nuevas"))
            if not q.any():
                continue
            j, y = J[q], seguir(J[q], b[q])
            R = {"apuesta": y, "igual": j[0], "fija del piloto": j[fija], "fija mirando": j[j.mean().idxmax()], "al azar": j.mean(axis=1)}
            tope = j.groupby(SIT).mean().max(axis=1)
            for n, v in R.items():
                d, h = intervalo((y - v).groupby("semilla").mean())
                w = v.groupby(SIT).mean()
                filas.append({"familia": fam, "situaciones": parte, "quien": n, "regla": {"fija del piloto": fija, "fija mirando": j.mean().idxmax(), "igual": 0}.get(n, ""),
                              "valor": round(v.mean(), 4), "pierde": round((tope - w).mean(), 4), "aciertos": int((tope - w <= CERCA[fam] + 1e-9).sum()),
                              "de": len(tope), "apuesta_menos_este": round(d, 4), "margen": round(h, 4)})
    r = pd.DataFrame(filas)
    r.to_csv(RES / "final_resumen.csv", index=False)
    print(r.to_string(index=False))


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    {"ajustar": ajustar, "apostar": apostar, "evaluar": evaluar}[sys.argv[1]]()
