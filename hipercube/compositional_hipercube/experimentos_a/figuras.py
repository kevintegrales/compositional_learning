"""Figuras de resultados para el documento, en español e inglés. Uso: python figuras.py [carpeta de salida]"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager

from comun import AQUI, RES

SAL = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI.parents[2] / "avance" / "21.12.26 - 27.12.26" / "ideas_a" / "figuras"
for f in ("/usr/share/texlive/texmf-dist/fonts/truetype/paratype/ptsans", "/usr/share/fonts"):
    for x in Path(f).rglob("PTS*F.ttf") if Path(f).exists() else []:
        font_manager.fontManager.addfont(x)
plt.rcParams.update({"font.family": ["PT Sans", "DejaVu Sans"], "font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8A929A",
                     "axes.labelcolor": "#22262B", "text.color": "#22262B", "xtick.color": "#66707A", "ytick.color": "#66707A", "axes.linewidth": .7, "pdf.fonttype": 42,
                     "axes.titlesize": 8.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.frameon": False, "axes.grid": True, "grid.color": "#ECEEEF", "axes.axisbelow": True})
COL = {"nada": "#8A929A", "igual": "#1F5F8B", "parecido 1": "#F0B070", "parecido 2": "#D9822B", "parecido 4": "#99520F", "parecido": "#D9822B", "red": "#6A5A94"}
MAR = {"nada": "s", "igual": "o", "parecido 1": "^", "parecido 2": "v", "parecido 4": "D", "parecido": "v", "red": "P"}
EN = {}


def T(es, en, lang):
    return es if lang == "es" else en


def nom(r, lang):
    return r if lang == "es" else r.replace("nada", "none").replace("igual", "equal").replace("parecido", "similar").replace("red", "network")


def medias(d, por, y, semilla="semilla"):
    """Media y error estándar entre semillas (cada semilla es un modelo distinto)."""
    m = d.groupby([*por, semilla])[y].mean().groupby(por)
    return m.mean(), m.sem()


def lineas(ax, d, x, y, regla, orden, lang, cat=False):
    m, e = medias(d, [regla, x], y)
    xs = sorted(d[x].unique())
    paso = .05 * (1 if cat else xs[1] - xs[0])      # un poco de separación: si no, las reglas que empatan se tapan
    for i, r in enumerate(orden):
        if r in m.index.get_level_values(0):
            v = m[r].reindex(xs)
            ax.errorbar((np.arange(len(xs)) if cat else np.array(xs)) + paso * (i - 2), v, e[r].reindex(xs), color=COL[r], marker=MAR[r], ms=3.6, lw=1.5, capsize=1.5, elinewidth=.8, label=nom(r, lang))
    if cat:
        ax.set_xticks(range(len(xs)), [f"{v:g}" for v in xs])


def pct(ax, tope=1.0):
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, 0))
    ax.set_ylim(-.02 * tope, 1.04 * tope)


def cerrar(fig, n, lang, h=None, l=None, cols=6):
    if lang == "es":       # coma decimal
        for a in fig.axes:
            if isinstance(a.yaxis.get_major_formatter(), matplotlib.ticker.ScalarFormatter):
                a.yaxis.set_major_formatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
            x = [t.get_text().replace(".", ",") for t in a.get_xticklabels()]
            if isinstance(a.xaxis.get_major_formatter(), matplotlib.ticker.FixedFormatter):
                a.set_xticks(a.get_xticks(), x)
    if h:
        fig.legend(h, l, loc="lower center", ncol=cols, fontsize=7.5, handlelength=1.6, columnspacing=1.3)
        fig.tight_layout(rect=(0, .08, 1, 1), w_pad=1.6)
    else:
        fig.tight_layout(w_pad=1.6)
    SAL.mkdir(parents=True, exist_ok=True)
    fig.savefig(SAL / (f"resumen_{lang}.pdf" if n == "umen" else f"res_idea{n}_{lang}.pdf"), transparent=True)
    plt.close(fig)


REG = ["nada", "igual", "parecido 1", "parecido 2", "parecido 4"]


def idea1(lang):
    d = pd.read_csv(RES / "idea1_reglas.csv")
    d = d[d.meta == "igual"]
    b = RES / "idea1_barrido.csv"
    fig, ax = plt.subplots(1, 4 if b.exists() else 2, figsize=(6.5, 2.35))
    for a, (w, t) in zip(ax, (("llaves", T("Llaves", "Keys", lang)), ("rompecabezas", T("Rompecabezas", "Puzzle", lang)))):
        lineas(a, d[d.mundo == w], "pasos", "exito", "visto", REG, lang)
        a.set(title=t, xlabel=T("pasos hasta la meta", "steps to the goal", lang))
        pct(a)
    ax[0].set_ylabel(T("planes que llegan de verdad", "plans that really arrive", lang))
    if b.exists():
        s = pd.concat([pd.read_csv(b), d[d.mundo == "llaves"]])
        s = s[s.meta == "igual"]
        base = s[s.exp == "reglas"]
        for a, q, t, x in ((ax[2], "n_trans", T("Llaves: pocos datos", "Keys: little data", lang), T("transiciones vistas", "transitions seen", lang)),
                           (ax[3], "ruido", T("Llaves: más ruido", "Keys: more noise", lang), T("ruido de la imagen", "image noise", lang))):
            lineas(a, pd.concat([s[s.exp == q], base[base.semilla < 3]]), q, "exito", "visto", REG, lang, cat=True)
            a.set(title=t, xlabel=x)
            if q == "n_trans":
                a.set_xticks(range(4), ["3k", "6k", "12k", "200k"])
            pct(a)
    cerrar(fig, 1, lang, *ax[0].get_legend_handles_labels())


def idea2(lang):
    d = pd.read_csv(RES / "idea1_reglas.csv")
    fig, ax = plt.subplots(1, 4, figsize=(6.5, 2.2), gridspec_kw={"width_ratios": [1, 1, 1, 1]})
    M = ["igual", "parecido 1", "parecido 2", "parecido 4"]
    d["falsa"] = ((d.hallo == 1) & (d.exito == 0)).astype(int)
    k = 0
    for w, t in (("llaves", T("Llaves", "Keys", lang)), ("rompecabezas", T("Rompec.", "Puzzle", lang))):
        for y, tt, mapa in (("exito", T("llega (%)", "arrives (%)", lang), "Blues"), ("falsa", T("cree llegar (%)", "false arrival (%)", lang), "Oranges")):
            g = d[d.mundo == w].pivot_table(index="visto", columns="meta", values=y).reindex(index=REG, columns=M)
            a = ax[k]
            a.imshow(g, cmap=mapa, vmin=0, vmax=1.15, aspect="auto")
            for i in range(5):
                for j in range(4):
                    a.text(j, i, f"{100 * g.iloc[i, j]:.0f}", ha="center", va="center", fontsize=7.5, color="white" if g.iloc[i, j] > .6 else "#22262B")
            a.set_title(f"{t}: {tt}", fontsize=7.5)
            a.set_xticks(range(4), [nom(x, lang).split()[-1] if " " in x else nom(x, lang) for x in M])
            a.set_yticks(range(5), [nom(x, lang) for x in REG] if k == 0 else [])
            a.grid(False), a.tick_params(length=0)
            a.set_xlabel(T("regla de la meta", "goal rule", lang))
            for s in a.spines.values():
                s.set_visible(False)
            k += 1
    ax[0].set_ylabel(T("regla de visitados", "visited rule", lang))
    cerrar(fig, 2, lang)


def idea3(lang):
    d = pd.read_csv(RES / "idea3_mapa.csv")
    b = d[d.ruido == .1]
    fig, ax = plt.subplots(1, 3, figsize=(6.5, 2.35))
    for a, s, t in ((ax[0], 0, T("Solo de día", "Day only", lang)), (ax[1], 1, T("Día y noche", "Day and night", lang))):
        lineas(a, b[b.sueno == s], "paseos", "exito", "regla", REG, lang, cat=True)
        a.set(title=t, xlabel=T("paseos vividos", "walks experienced", lang))
        pct(a)
    ax[0].set_ylabel(T("metas alcanzadas", "goals reached", lang))
    m = b[b.sueno == 1].drop_duplicates(["paseos", "semilla", "regla"]).copy()
    m = m[m.sonadas > 0]
    m["fallo"] = 1 - m.sonadas_bien / m.sonadas
    lineas(ax[2], m, "paseos", "fallo", "regla", REG, lang, cat=True)
    ax[2].set(title=T("Flechas soñadas falsas", "False dreamed arrows", lang), xlabel=T("paseos vividos", "walks experienced", lang))
    ax[2].yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, 0))
    ax[2].set_ylim(bottom=0)
    cerrar(fig, 3, lang, *ax[0].get_legend_handles_labels())


def idea4(lang):
    d = pd.read_csv(RES / "idea4_arbol.csv")
    c = d[d.planificador == "capas"]
    fig, ax = plt.subplots(1, 4, figsize=(6.5, 2.35), sharey=True)
    for a, u in zip(ax, sorted(c.ruido.unique())):
        lineas(a, c[c.ruido == u], "presupuesto", "costo", "regla", REG, lang, cat=True)
        e = c[c.ruido == u].groupby("semilla").estable.first().mean()
        a.set(title=T(f"Código estable: {100 * e:.0f} %", f"Stable code: {100 * e:.0f}%", lang), xlabel=T("predicciones", "predictions", lang))
        a.set_ylim(0)
    ax[0].set_ylabel(T("recompensa perdida (menos es mejor)", "reward lost (less is better)", lang), fontsize=7.5)
    cerrar(fig, 4, lang, *ax[0].get_legend_handles_labels())


def idea5(lang):
    d = pd.read_csv(RES / "idea5_curiosidad.csv")
    d = d.assign(estable=d.groupby("ruido").estable.transform("mean"))
    fig, ax = plt.subplots(1, 4, figsize=(6.5, 2.35), sharey=True)
    ks = [25, 50, 100, 150]
    for a, u in zip(ax, sorted(d.ruido.unique())):
        g = d[d.ruido == u]
        L = g.melt(id_vars=["semilla", "regla"], value_vars=[f"estados_{k}" for k in ks], var_name="k", value_name="n")
        L["k"] = L.k.str[8:].astype(int)
        lineas(a, L, "k", "n", "regla", REG, lang, cat=True)
        a.set(title=T(f"Código estable: {100 * g.estable.iloc[0]:.0f} %", f"Stable code: {100 * g.estable.iloc[0]:.0f}%", lang), xlabel=T("pasos reales", "real steps", lang))
        a.set_ylim(0)
    ax[0].set_ylabel(T("estados distintos visitados", "distinct states visited", lang))
    cerrar(fig, 5, lang, *ax[0].get_legend_handles_labels())


def idea6(lang):
    d = pd.read_csv(RES / "idea6_libreta.csv")
    fig, ax = plt.subplots(1, 4, figsize=(6.5, 2.35), sharey=True)
    for a, u in zip(ax, sorted(d.ruido.unique())):
        g = d[d.ruido == u]
        lineas(a, g, "suenos", "recompensa", "regla", REG + ["red"], lang, cat=True)
        a.axhline(g.optimo.mean(), color="#2E7350", lw=1, ls=":")
        a.set_xticks(range(g.suenos.nunique()), [f"{v // 1000}k" for v in sorted(g.suenos.unique())])
        e = g.groupby("semilla").estable.first().mean()
        a.set(title=T(f"Código estable: {100 * e:.0f} %", f"Stable code: {100 * e:.0f}%", lang), xlabel=T("sueños", "dreams", lang))
    ax[0].set_ylabel(T("recompensa real", "real reward", lang))
    cerrar(fig, 6, lang, *ax[0].get_legend_handles_labels())


def resumen(lang):
    """Las tres ideas de A complejo juntas: ¿quién gana según la estabilidad del código?"""
    from resumen import tablas
    fig, ax = plt.subplots(1, 3, figsize=(6.5, 2.2))
    tit = {4: T("4 · Árbol (recompensa)", "4 · Tree (reward)", lang), 5: T("5 · Curiosidad (estados)", "5 · Curiosity (states)", lang),
           6: T("6 · Libreta (recompensa)", "6 · Notebook (reward)", lang)}
    for a, (k, t) in zip(ax, tablas().items()):
        t = t.sort_values("estable", ascending=False)
        x = np.arange(len(t))
        a.axhline(0, color="#22262B", lw=.8)
        lo, hi = (t.dif - t.ic).min(), (t.dif + t.ic).max()
        m = .12 * (hi - lo)
        a.axhspan(0, hi + m, color=COL["igual"], alpha=.08, lw=0)
        a.axhspan(lo - m, 0, color=COL["parecido"], alpha=.10, lw=0)
        a.errorbar(x, t.dif, t.ic, color="#22262B", marker="o", ms=4, lw=0, elinewidth=1.2, capsize=2.5)
        a.set(title=tit[k], xlabel=T("estabilidad del código", "code stability", lang), ylim=(lo - m, hi + m), xlim=(-.5, len(t) - .5))
        a.set_xticks(x, [f"{100 * v:.0f}" + T(" %", "%", lang) for v in t.estable])
        a.grid(axis="x", visible=False)
    ax[0].set_ylabel(T("igual menos parecido 2", "equal minus similar 2", lang))
    ax[0].text(.97, .95, T("gana igual", "equal wins", lang), transform=ax[0].transAxes, ha="right", va="top", color=COL["igual"], weight="bold", fontsize=7.5)
    ax[0].text(.03, .05, T("gana parecido", "similar wins", lang), transform=ax[0].transAxes, color="#99520F", weight="bold", fontsize=7.5)
    cerrar(fig, "umen", lang)


def idea7(lang):
    d = pd.read_csv(RES / "idea7_partes.csv")
    d["r"] = np.where(d.clave == "completo", "completo", d.regla)
    d = d[~((d.clave == "completo") & (d.regla != "parecido"))]
    fig, ax = plt.subplots(1, 3, figsize=(6.5, 2.35))
    nomb = {"igual": T("partes, igual", "parts, equal", lang), "parecido 1": T("partes, parecido 1", "parts, similar 1", lang), "red": T("red que mira partes", "network on parts", lang),
            "completo": T("cuadro entero, parecido", "whole board, similar", lang)}
    c, mk = {**COL, "completo": "#8A929A"}, {**MAR, "completo": "s"}
    b = d[d.ruido == .2]
    for a, g, x, t, xl in ((ax[0], b[b.cajas == 2], "n", T("Pocas cajas (como al aprender)", "Few boxes (as in training)", lang), T("transiciones vistas", "transitions seen", lang)),
                           (ax[1], b[b.cajas == 12], "n", T("12 cajas (nunca visto)", "12 boxes (never seen)", lang), T("transiciones vistas", "transitions seen", lang)),
                           (ax[2], d[(d.n == 1000) & (d.cajas == 6)], "ruido", T("6 cajas: más ruido", "6 boxes: more noise", lang), T("ruido de la imagen", "image noise", lang))):
        m, e = medias(g, ["r", x], "tablero_ok")
        xs = sorted(g[x].unique())
        for r in nomb:
            a.errorbar(range(len(xs)), m[r].reindex(xs), e[r].reindex(xs), color=c[r], marker=mk[r], ms=3.6, lw=1.5, capsize=1.5, elinewidth=.8, label=nomb[r])
        a.set_xticks(range(len(xs)), [f"{v:g}" for v in xs])
        a.set(title=t, xlabel=xl)
        a.title.set_fontsize(8)
        pct(a)
    ax[0].set_ylabel(T("tableros predichos sin error", "boards predicted without error", lang))
    cerrar(fig, 7, lang, *ax[0].get_legend_handles_labels(), cols=4)


if __name__ == "__main__":
    for n, f in sorted((k, v) for k, v in globals().items() if k.startswith("idea") or k == "resumen"):
        for lang in ("es", "en"):
            try:
                f(lang)
                print(n, lang, "lista")
            except FileNotFoundError as e:
                print(n, "sin datos:", e.filename)
