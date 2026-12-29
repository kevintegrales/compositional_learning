"""Pasajes para decidir si un trabajo aprende dormido. Uso: python3 3_pasajes.py <n_pasajes> <clave>...  (sin claves: los que pasan el filtro)"""
import csv, re, sys
from importlib import import_module
from pathlib import Path
A = Path(__file__).resolve().parent
FUERTE = import_module("2_filtro").FUERTE
APR = re.compile(r"\b(?:train\w*|learn\w*|updat\w*|optimi[sz]\w*|polic\w+|augment\w*|replay|critic|q-value\w*|value function|solve\w*)\b", re.I)
REF = re.compile(r"arXiv preprint|In Proceedings|Conference on|Advances in|, (?:19|20)\d\d[a-z]?\.|pp\. \d")
PROPIO = re.compile(r"\b(?:we|our|algorithm|then)\b", re.I)


def pasajes(clave, n, ancho=130):
    t = re.sub(r"\s+", " ", (A / f"textos/{clave}.txt").read_text(errors="replace"))
    c = []
    for m in FUERTE.finditer(t):
        a, b = max(0, m.start() - ancho), m.end() + ancho
        s = t[a:b]
        w = m.group(0).lower()
        p = 2 * len(set(x.lower() for x in APR.findall(s))) + 2 * bool(PROPIO.search(s)) - 3 * (w == "dream" and t[m.end():m.end() + 2].lower() == "er") - 4 * bool(re.search(r"arXiv|Conference|Proceedings|Advances in", s)) - 2 * w.startswith("world") + 2 * bool(re.search("imagin|dyna|synth|simul|iteration|sleep|fantas|generated", w))
        c.append((p, a, b, s))
    c = [x for x in c if not REF.search(x[3])] or c
    c.sort(key=lambda x: -x[0])
    s = []
    for x in c:
        if all(x[1] > y[2] or x[2] < y[1] for y in s):
            s.append(x)
        if len(s) == n:
            break
    return t, sorted(s, key=lambda x: x[1])


if __name__ == "__main__":
    n = int(sys.argv[1])
    F = {r["clave"]: r for r in csv.DictReader(open(A / "datos/filtro.csv", encoding="utf-8"))}
    ks = sys.argv[2:] or [k for k, r in F.items() if r["grupo"] != "sueno" and int(r["n"]) > 0]
    for k in ks:
        t, s = pasajes(k, n)
        print(f"\n## {k} · {F[k]['titulo'][:90]} (n={F[k]['n']})")
        for x in s:
            print("-", x[3])
