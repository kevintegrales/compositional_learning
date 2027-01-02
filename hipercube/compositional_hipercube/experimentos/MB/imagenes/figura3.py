"""pdf/separa.pdf: cada punto es un modelo; eje x, separa; eje y, completa tras soñar mezclas. python3 figura3.py"""
import pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
d = pd.read_csv("resultados/e3_final.csv", dtype={"version": str}).drop_duplicates(["nivel", "semilla", "version", "forma", "noche"], keep="last"); d = d[d.noche == "mezcla"]
fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5), sharex=True, sharey=True)
for a, (n, t) in zip(ax, {"800": "800 imágenes", "3000": "3.000 imágenes", "sin_limite": "Sin límite"}.items()):
    for v, c, m, l in (("100100", "#1f5fa8", "o", "Con ruido"), ("000100", "#d9822b", "^", "Sin ruido")):
        x = d[(d.nivel == n) & (d.version == v)]; a.scatter(x.separa * 100, x.completa_8 * 100, s=15, c=c, marker=m, alpha=.7, lw=0, label=l)
    a.set_title(t, fontsize=9); a.set_xlabel("Separa (%)"); a.grid(alpha=.2)
ax[0].set_ylabel("Completa (%)"); ax[0].legend(fontsize=7.5, loc="lower right", frameon=False); fig.tight_layout(); fig.savefig("pdf/separa.pdf")
c = ["version", "forma", "nivel"]; z = d.copy(); z[["separa", "completa_8"]] -= d.groupby(c)[["separa", "completa_8"]].transform("mean")
print("dentro de la misma receta", z.groupby("nivel")[["separa", "completa_8"]].corr().iloc[::2, 1].round(2).to_dict()); print("todos", d.groupby("nivel")[["separa", "completa_8"]].corr().iloc[::2, 1].round(2).to_dict())
d["g"] = pd.cut(d.separa, [-1, .2, .8, 1.1], labels=["<20", "20-80", ">80"]); print((d.groupby(["nivel", "g"], observed=True).completa_8.agg(["mean", "count"])).round(3))
