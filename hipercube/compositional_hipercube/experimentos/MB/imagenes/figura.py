"""Curva de Escondite: qué tan buena es la mano según cuántos recorridos imagina. python3 figura.py -> pdf/curva.pdf"""
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "sans-serif", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
d = pd.read_csv("resultados/e1_final.csv", dtype={"version": str}).drop_duplicates(["nivel", "semilla", "version", "como"], keep="last"); d = d[d.version == "101100_fino"]
N = {"4pasos": "4 pasos, esquinas", "8pasos": "8 pasos, esquinas", "4pasos_arco": "4 pasos, arco", "4pasos_poco": "4 pasos, pocos ejemplos"}
fig, ax = plt.subplots(1, 4, figsize=(6.6, 2.05), sharey=True); K = [1, 4, 16, 64, 256]
for a, (n, t) in zip(ax, N.items()):
    q = d[d.nivel == n].pivot(index="semilla", columns="como", values="atrapa") * 100; D = [f"dia_{k}" for k in K]
    for _, f in q.iterrows(): a.plot(K, f[D], color="#B5B3A8", lw=.6)
    a.plot(K, q[D].mean(), color="#555555", lw=1.8, marker="o", ms=3.5, label="De día, imaginando recorridos")
    a.axhline(q.noche.mean(), color="#2A78D6", lw=1.8, label="Intuición de la noche, de un vistazo")
    a.set_xscale("log", base=4); a.set_xticks(K); a.set_xticklabels([str(k) for k in K]); a.minorticks_off(); a.set_title(t, fontsize=8); a.grid(axis="y", color="#E6E6E6", lw=.6); a.set_axisbelow(True); a.set_ylim(30, 100)
ax[0].set_ylabel("Atrapa (100 = ideal)"); fig.supxlabel("Recorridos imaginados antes de decidir", fontsize=8, y=.13)
h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=2, frameon=False, fontsize=8, bbox_to_anchor=(.5, -.03)); plt.tight_layout(pad=.4, rect=(0, .12, 1, 1)); plt.savefig("pdf/curva.pdf")
