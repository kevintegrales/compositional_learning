"""Arma la lista de trabajos y baja sus textos desde la copia pública de arXiv en Google Cloud (última versión disponible).
Los textos quedan en textos/ y no se suben. Uso: python3 1_textos.py  ->  datos/universo.csv"""
import csv, glob, json, re, subprocess, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

A = Path(__file__).resolve().parent
H = A.parent.parent
T = A / "textos"
T.mkdir(exist_ok=True)
jl = lambda p: [json.loads(x) for q in sorted(glob.glob(str(H / p))) for x in open(q, encoding="utf-8") if x.strip()]
js = lambda p: [json.load(open(q, encoding="utf-8")) for q in sorted(glob.glob(str(H / p)))]
ARX = re.compile(r"(\d{4}\.\d{4,5})")


def universo():
    U = {}
    for g, p in (("sueno", "sueno_vigilia/extraccion/*.json"), ("general", "extraccion/*.json")):
        for j in js(p):
            m = re.search(r"arxiv\.org/(?:abs|pdf|html)/" + ARX.pattern, j.get("enlace", ""))
            U.setdefault(j["paper_id"], dict(clave=j["paper_id"], grupo=g, arxiv=m.group(1) if m else "", titulo=j["titulo"]))
    ya = {u["arxiv"] for u in U.values() if u["arxiv"]}
    tit = {r["clave"]: r["titulo"] for r in csv.DictReader(open(H / "busqueda/lectura/resumen.csv", encoding="utf-8-sig"))}
    tit |= {r["clave"]: r["titulo"] for r in csv.DictReader(open(H / "busqueda/direccion_a/textos.csv", encoding="utf-8-sig"))}
    for g, p in (("ampliacion", "busqueda/lectura/fichas/*.jsonl"), ("direccion_a", "busqueda/direccion_a/fichas_*.jsonl")):
        for r in jl(p):
            k = r["clave"]
            m = ARX.fullmatch(k)
            if k in U or k in ya:
                continue
            U[k] = dict(clave=k, grupo=g, arxiv=k if m else "", titulo=tit.get(k, ""))
    return list(U.values())


def bajar(u):
    f = T / f"{u['clave']}.txt"
    if f.exists() and f.stat().st_size > 3000:
        return "ok"
    if not u["arxiv"]:
        return "sin_arxiv"
    a = u["arxiv"]
    b = "https://storage.googleapis.com/"
    try:
        r = json.load(urllib.request.urlopen(f"{b}storage/v1/b/arxiv-dataset/o?prefix=arxiv/arxiv/pdf/{a[:4]}/{a}v&fields=items(name)", timeout=60))
        n = [i["name"] for i in r.get("items", [])]
        if not n:
            return "no_esta"
        n = max(n, key=lambda x: int(re.search(r"v(\d+)\.pdf", x).group(1)))
        with tempfile.NamedTemporaryFile(suffix=".pdf") as t:
            t.write(urllib.request.urlopen(f"{b}arxiv-dataset/{n}", timeout=120).read())
            t.flush()
            subprocess.run(["pdftotext", t.name, str(f)], check=True, capture_output=True)
        return "ok" if f.stat().st_size > 3000 else "sin_texto"
    except Exception as e:
        return "error_" + type(e).__name__


if __name__ == "__main__":
    U = universo()
    with ThreadPoolExecutor(8) as ex:
        for u, e in zip(U, ex.map(bajar, U)):
            u["texto"] = e
    with open(A / "datos/universo.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(U[0]))
        w.writeheader()
        w.writerows(U)
    from collections import Counter
    print(len(U), Counter((u["grupo"], u["texto"]) for u in U))
