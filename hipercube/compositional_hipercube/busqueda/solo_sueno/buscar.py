"""Búsqueda de trabajos de sueño-vigilia. Reglas en PROTOCOLO.md. Copia de celdas_verdes/buscar.py, sin citas ni vía independiente.
Uso: python3 buscar.py --contar | --ejecutar
Las respuestas crudas quedan en crudo/ (sin versionar); registro.csv guarda fecha, total y huella de cada una."""
import csv
import gzip
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CRUDO = AQUI / "crudo"
CORTE = "2026-12-31"
S2 = "https://api.semanticscholar.org/graph/v1/paper"
OA = "https://api.openalex.org/works"
CAMPOS = "title,abstract,year,publicationDate,externalIds,openAccessPdf"


def leer(n):
    with open(AQUI / n, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pedir(url):
    u = url if isinstance(url, urllib.request.Request) else urllib.request.Request(url, headers={"User-Agent": "literature-review-script/1.0"})
    for i in range(10):
        try:
            return json.load(urllib.request.urlopen(u, timeout=90))
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            pass
        time.sleep(4 * (i + 1))
    raise SystemExit("sin respuesta: " + u.full_url[:120])


def url_s2(q, **k):
    return S2 + "/search/bulk?" + urllib.parse.urlencode({"query": q, "publicationDateOrYear": f":{CORTE}", "sort": "paperId", **k})


def url_oa(q, **k):
    """La misma condición en la sintaxis de OpenAlex. Una palabra sola va igual; OpenAlex también reduce a raíz."""
    b = q.replace(" + ", " AND ").replace(" | ", " OR ")
    return OA + "?" + urllib.parse.urlencode({"filter": f"title_and_abstract.search:{b},to_publication_date:{CORTE}", **k})


def contar():
    for c in leer("consultas.csv"):
        s = pedir(url_s2(c["consulta"], fields="title"))["total"]
        time.sleep(1.5)
        try:
            o = pedir(url_oa(c["consulta"], **{"per-page": 1, "select": "id"}))["meta"]["count"]
        except urllib.error.HTTPError as e:
            o = f"error {e.code}"
        print(c["id"], c["celda"], "S2", s, "OpenAlex", o, flush=True)
        time.sleep(1.5)


def resumen_oa(inv):
    return " ".join(p for _, p in sorted((i, p) for p, l in (inv or {}).items() for i in l))


def plano_oa(w):
    ax = ""
    for u in [(l.get("landing_page_url") or "") for l in w.get("locations") or []]:
        m = re.search(r"arxiv\.org/abs/([^v\s]+)", u)
        ax = ax or (m.group(1) if m else "")
    return {"id": w["id"].rsplit("/", 1)[1], "titulo": w.get("title") or "", "resumen": resumen_oa(w.get("abstract_inverted_index")), "arxiv": ax,
            "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower(), "fecha": w.get("publication_date") or "",
            "pdf": (w.get("best_oa_location") or {}).get("pdf_url") or ""}


def plano_s2(p):
    e = p.get("externalIds") or {}
    return {"id": p["paperId"], "titulo": p.get("title") or "", "resumen": p.get("abstract") or "", "arxiv": e.get("ArXiv") or "",
            "doi": (e.get("DOI") or "").lower(), "fecha": p.get("publicationDate") or str(p.get("year") or ""),
            "pdf": (p.get("openAccessPdf") or {}).get("url") or ""}


def guardar(nombre, consulta, datos):
    CRUDO.mkdir(exist_ok=True)
    b = json.dumps(datos, ensure_ascii=False, sort_keys=True).encode()
    with gzip.GzipFile(CRUDO / f"{nombre}.json.gz", "wb", mtime=0) as f:
        f.write(b)
    nuevo = not (AQUI / "registro.csv").exists()
    with open(AQUI / "registro.csv", "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        if nuevo:
            w.writerow(["nombre", "consulta", "fecha_utc", "resultados", "sha256"])
        w.writerow([nombre, consulta, time.strftime("%Y-%m-%d %H:%M", time.gmtime()), len(datos), hashlib.sha256(b).hexdigest()])
    print(nombre, len(datos), flush=True)


def ejecutar():
    for c in leer("consultas.csv"):
        if not (CRUDO / f"{c['id']}_s2.json.gz").exists():
            d, tok = [], None
            while True:
                r = pedir(url_s2(c["consulta"], fields=CAMPOS, **({"token": tok} if tok else {})))
                d += [plano_s2(p) for p in r.get("data") or []]
                tok = r.get("token")
                time.sleep(1.5)
                if not tok:
                    break
            guardar(f"{c['id']}_s2", c["consulta"], d)
        if not (CRUDO / f"{c['id']}_oa.json.gz").exists():
            d, pag = [], 1  # sin clave, OpenAlex permite page=1, 2, 3… pero no cursor
            while True:
                r = pedir(url_oa(c["consulta"], **{"per-page": 200, "page": pag}))
                d += [plano_oa(w) for w in r["results"]]
                if pag * 200 >= r["meta"]["count"]:
                    break
                pag += 1
                time.sleep(1)
            guardar(f"{c['id']}_oa", c["consulta"], d)


if __name__ == "__main__":
    contar() if "--contar" in sys.argv else ejecutar()
