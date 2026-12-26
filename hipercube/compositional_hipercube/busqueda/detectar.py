"""Detecta en el texto completo pasajes donde se COMPARAN las dos caras de una misma pieza. Determinista.
Un pasaje cuenta si, en una ventana corta, aparecen el lado 1 y el lado 0 de la pieza y además una señal de comparación
(«vs», «instead of», «replace», «ablation», «w/o», «compared»...). Trabaja sobre el texto comprimido (terminos.py), así que
no le afectan los cortes de palabra ni los guiones.

Uso:
    python busqueda/detectar.py --calibrar     # con los artículos ya codificados (auditoria/papers)
    python busqueda/detectar.py                # sobre busqueda/textos -> deteccion_nivel1.csv
"""
import csv
import re
import sys
from bisect import bisect_left
from collections import Counter
from pathlib import Path

from terminos import comprimir

BUS = Path(__file__).resolve().parent
RAIZ = BUS.parent
VENTANA = 220  # caracteres comprimidos: unas 40 palabras

CERCA = 60     # los dos lados casi juntos (una fila de tabla, un título) cuentan aunque no haya palabra de contraste

DISC = (r"discrete(?!ly|time|event|math|cosine)|discreti[sz]|quanti[sz](?!ative)|vqvae|vqgan|codebook|categorical|onehot|finitescalar|"
        r"lookupfree|hardassign|hardquanti|hardround|hardcode|symbolic")
CONT = (r"continuous(?!ly|time|control|integr|learn|deploy|improv)|nonquanti|unquanti|withoutquanti|noquanti|withoutvq|novq|gaussianlatent|"
        r"klvae|klreg|kltoken|realvalued|nondiscrete|withoutdiscret|withoutcodebook|softassign|softquanti|softcode|softrelax|rawpixel|"
        r"removingthequanti|removequanti|removingquanti|unnormali[sz]edfeature")
# pieza -> (raíces lado 1, siglas lado 1, raíces lado 0, siglas lado 0). Las siglas se buscan como palabra completa.
PARES = {
    "1_capacidad": (r"spars(?:e|ity)|bottleneck|topk|ksparse|noiseinject|informationregulari|informationconstraint|capacityconstraint|fuzzytiling", r"VIB|FTA|SAE",
                    r"dense(?!ly|net|depth|predict|caption|reward|correspond)|withoutsparsity|withoutbottleneck|nobottleneck|nosparsity|noconstraint|unconstrained|"
                    r"withoutnoise|standardautoenc|denoisingautoenc|noregulari[sz]|relu(?=[a-z]{0,12}(?:activ|baselin|network))", r""),
    "2_geometria": (r"onehot|multihot|softmaxprob|simplicial|gumbel|prototype|categoricalvariable", r"SimNorm",
                    r"codevector|codebookvector|codebookembed|integerlabel|scalarcode|labelencod|densevector|continuous(?:vector|embed|latent|represent)|"
                    r"quanti[sz]edvector|quanti[sz]edembed|vectorquanti|l2normali", r"MSE|VQ"),
    "3_perdida": (r"crossentrop|twohot|hlgauss|histogramloss|classification(?:loss|objective|branch|head|based|model|network|approach|and|vs|versus|instead|over|rather)|"
                  r"categoricalloss|asclassification|byclassification|viaclassification|ordinalregression|discreteregression|softmaxloss", r"CE|BCE|C51|HL",
                  r"meansquare|squarederror|l2loss|l1loss|l2regress|l1regress|euclideanloss|regression(?!asclass|viaclass|byclass)|smoothl1|huber|cosine(?:loss|simil)|"
                  r"meanabsolute|absoluteerror", r"MSE|MAE|L1|L2"),
    "4_modos": (r"stochastic(?!gradient|ity)|mixture|multimodal|multiplehypoth|multiplemode|diffusion(?:head|loss|pred|model)|flowmatching|samplingfrom|sampledfrom|"
                r"probabilistic|particle|multiplefuture|winnertakesall", r"MDN|GMM|WTA|MoG",
                r"determinist|unimodal|singlemode|singlegaussian|pointestimate|pointpredict|singlehypoth|singlepredict|singlesuccessor|onemode|argmax|modeaverag|k1(?=[a-z])", r""),
    "5_redondeo": (DISC, r"VQ|FSQ|LFQ|RVQ", CONT, r"KL-VAE|VAE"),
    "6_identidad": (r"exactmatch|hash|countbased|visitcount|transposition|dedup|duplicate|memoi[sz]|librarylearn|statemerg|cellrepresent|graphsearch", r"",
                    r"withouthash|withoutcount|withoutmemo|withoutlibrary|nolibrary|withouttransposition|withoutdedup|withoutmerg|nohash|treesearch|montecarlotree|"
                    r"nearestneighbo|similaritybased|densitymodel|pseudocount|withoutexplor", r""),
}
CONTRASTE = (r"versus|insteadof|ratherthan|replac(?:e|ed|ing)|substitut|ablat|comparedto|comparedwith|comparison|wecompare|incontrastto|variant|"
             r"outperform|alternativeto|asopposedto|withandwithout|counterpart|switchingfrom")


def _sigla(x):
    return re.compile(rf"(?<![A-Za-z0-9])(?:{x})(?![A-Za-z0-9])") if x else None


RX = {k: (re.compile(a), _sigla(b), re.compile(c), _sigla(d)) for k, (a, b, c, d) in PARES.items()}
RXC = re.compile(CONTRASTE)
VS = re.compile(r"(?<![A-Za-z])(?:vs\.?|w/o|w/)(?![A-Za-z])")
REFS = re.compile(r"\n\s*(?:\d+\.?\s*)?(?:R\s?EFERENCES|References|Bibliography|BIBLIOGRAPHY)\s*\n")


def cuerpo(t):
    """Quita la bibliografía, pero conserva los apéndices que vienen después (donde suele haber ablaciones)."""
    m = None
    for m in REFS.finditer(t):
        pass
    if not m or m.start() < 0.25 * len(t):
        return t
    resto = t[m.end():]
    ap = re.search(r"\n\s*(?:Appendix|APPENDIX|A\s?PPENDIX|Supplementary|SUPPLEMENTARY|A\.?\s+[A-Z][A-Za-z]+)[^\n]{0,80}\n", resto)
    return t[:m.start()] + ("\n" + resto[ap.start():] if ap else "")


def cerca(pos, a, b):
    i = bisect_left(pos, a)
    return i < len(pos) and pos[i] <= b


def pasajes(texto):
    """pieza -> lista de (inicio, fin) en el texto original, sin solaparse."""
    c, orig = comprimir(texto)
    marcas = [m.start() for m in RXC.finditer(c)]
    marcas = sorted(marcas + [bisect_left(orig, m.start()) for m in VS.finditer(texto)])
    out = {}

    def lugares(rx, sg):
        p = [m.start() for m in rx.finditer(c)]
        return sorted(p + [bisect_left(orig, m.start()) for m in sg.finditer(texto)]) if sg else p

    for k, (r1, s1, r0, s0) in RX.items():
        uno, cero = lugares(r1, s1), lugares(r0, s0)
        hall, ult = [], -1
        juntos = [x for x in uno if cerca(cero, x - CERCA, x + CERCA)]
        for x in sorted(marcas + juntos):
            a, b = x - VENTANA, x + VENTANA
            if x > ult and cerca(uno, a, b) and cerca(cero, a, b):
                hall.append((orig[max(0, a)], orig[min(len(orig) - 1, b)] + 1))
                ult = x + VENTANA
        if hall:
            out[k] = hall
    return out


def puntaje(p):
    """Pasajes de la pieza con más pasajes: un artículo que compara una pieza suele volver sobre ella."""
    return max((len(v) for v in p.values()), default=0)


def leer(r):
    return cuerpo(r.read_text(encoding="utf-8", errors="replace"))


def calibrar():
    with open(RAIZ / "hipercubo" / "contrastes.csv", encoding="utf-8-sig") as f:
        con = list(csv.DictReader(f))
    with open(BUS / "procedencia.csv", encoding="utf-8") as f:
        proc = {r["paper_id"]: r for r in csv.DictReader(f)}
    sin_bit = {r["paper_id"] for r in csv.DictReader(open(RAIZ / "sueno_vigilia/corpus/corpus_sv.csv", encoding="utf-8-sig"))
               if r["incluido"] == "sí" and r["incluido_a"] == "no"}
    pos = {r["paper_id"] for r in con if r["eje"] == "piezas" and r["bits_cambian"].strip()}
    limp = {r["paper_id"] for r in con if r["limpia"].strip().lower() in ("sí", "si", "true", "1")}
    P = {}
    for f in (RAIZ / "auditoria" / "papers").glob("*.txt"):
        P[f.stem] = puntaje(pasajes(leer(f)))
    grupos = {"comparan una pieza": [k for k in pos if k in P], "con ablación limpia": [k for k in limp if k in P],
              "sin comparación de piezas": [k for k in sin_bit if k in P and k not in pos and "general" not in proc[k]["corpus"]]}
    print("umbral  " + "  ".join(f"{g} ({len(v)})" for g, v in grupos.items()))
    for u in range(1, 9):
        print(f"{u:>6}  " + "  ".join(f"{sum(P[k] >= u for k in v):>4} = {sum(P[k] >= u for k in v) / len(v):.0%}" for v in grupos.values()))
    print("perdidos con umbral 1:", [k for k in grupos["comparan una pieza"] if P[k] < 1])
    print("perdidos con umbral 2:", [k for k in grupos["comparan una pieza"] if P[k] == 1])


def main():
    if "--calibrar" in sys.argv:
        return calibrar()
    with open(BUS / "textos_nivel1.csv", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    out = []
    for r in filas:
        ruta = BUS / "textos" / (r["arxiv"].replace("/", "_") + ".txt")
        if not r["arxiv"] or not ruta.exists():
            continue
        p = pasajes(leer(ruta))
        out.append({"s2": r["s2"], "arxiv": r["arxiv"], "codigo": r["codigo"], "titulo": r["titulo"], "puntaje": puntaje(p),
                    **{k: len(p.get(k, [])) for k in PARES}})
    out.sort(key=lambda r: (-r["puntaje"], r["s2"]))
    with open(BUS / "deteccion_nivel1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "textos; puntaje:", dict(sorted(Counter(min(r["puntaje"], 10) for r in out).items())))


if __name__ == "__main__":
    main()
