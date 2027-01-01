"""Búsqueda dirigida a las cinco celdas verdes. Reglas en PROTOCOLO.md; consultas en consultas.csv; semillas en semillas.csv.
Uso: python3 buscar.py --contar | --ejecutar | --citas | --agregar | --juntar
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


def citas():
    for s in leer("semillas.csv"):
        for lado, campo in (("references", "citedPaper"), ("citations", "citingPaper")):
            n = f"cita_{s['clave_s2'].split(':')[1].replace('.', '_')}_{lado}"
            if (CRUDO / f"{n}.json.gz").exists():
                continue
            d, off = [], 0
            while off is not None:
                r = pedir(f"{S2}/{s['clave_s2']}/{lado}?" + urllib.parse.urlencode({"fields": CAMPOS, "limit": 500, "offset": off}))
                d += [plano_s2(x[campo]) for x in r.get("data") or [] if x[campo].get("paperId")]
                off = r.get("next")
                time.sleep(1.5)
            guardar(n, f"{lado} de {s['clave_s2']}", d)


def agregar():
    """Vía independiente (independiente/*.jsonl) y trabajos previos (previos.csv): se completan con Semantic Scholar y se criban igual."""
    for n in ("programas", "imagen", "audio", "previos"):
        filas = leer("previos.csv") if n == "previos" else [json.loads(x) for x in open(AQUI / "independiente" / f"{n}.jsonl", encoding="utf-8")]
        ids = [("ARXIV:" + f["arxiv"]) if f["arxiv"] else ("DOI:" + f.get("doi", "")) if f.get("doi") else "" for f in filas]
        cuerpo = json.dumps({"ids": [i for i in ids if i]}).encode()
        r = iter(pedir(urllib.request.Request(f"{S2}/batch?fields={CAMPOS}", cuerpo, {"User-Agent": "literature-review-script/1.0", "Content-Type": "application/json"})))
        sal = []
        for f, i in zip(filas, ids):
            p = next(r) if i else None
            base = {"id": "", "titulo": f.get("titulo", ""), "resumen": "", "arxiv": f["arxiv"], "doi": f.get("doi", ""), "fecha": str(f.get("anio", "")),
                    "pdf": f.get("url", "") if f.get("url", "").endswith(".pdf") else ""}
            sal.append({**(plano_s2(p) if p else base), "celda": f.get("celda") or f["celda_posible"]})
        guardar("indep_" + n if n != "previos" else n, "lista", sal)


def norm(t):
    return re.sub(r"[^a-z0-9]+", "", t.lower())


def juntar():
    """Une por arXiv, DOI o título; deja candidatos.csv (versionado) y candidatos.jsonl con resúmenes (sin versionar)."""
    celda = {c["id"]: c["celda"] for c in leer("consultas.csv")}
    sem = {s["clave_s2"].split(":")[1].replace(".", "_"): s["celda"] for s in leer("semillas.csv")}
    grupos, indice = [], {}
    brutos = 0
    for ruta in sorted(CRUDO.glob("*.json.gz")):
        n = ruta.name[:-8]
        cel = None if n.startswith(("indep_", "previos")) else celda[n.split("_")[0]] if not n.startswith("cita_") else sem[n[5:].rsplit("_", 1)[0]]
        for p in json.load(gzip.open(ruta, "rt", encoding="utf-8")):
            brutos += 1
            if not p["titulo"] or p["fecha"] > CORTE:
                continue
            ks = [k for k in (p["arxiv"] and "a:" + p["arxiv"], p["doi"] and "d:" + p["doi"], "t:" + norm(p["titulo"])) if k]
            g = next((indice[k] for k in ks if k in indice), None)
            if g is None:
                g = {**p, "vias": set(), "celdas": set()}
                grupos.append(g)
            for c in ("resumen", "arxiv", "doi", "pdf"):
                g[c] = g[c] or p[c]
            g["vias"].add(n)
            g["celdas"].add(cel or p["celda"])
            for k in ks:
                indice.setdefault(k, g)
    grupos.sort(key=lambda g: norm(g["titulo"]))
    with open(AQUI / "candidatos.csv", "w", newline="", encoding="utf-8") as f, open(AQUI / "candidatos.jsonl", "w", encoding="utf-8") as j:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["n", "id", "arxiv", "doi", "fecha", "titulo", "celdas", "vias"])
        for i, g in enumerate(grupos, 1):
            w.writerow([i, g["id"], g["arxiv"], g["doi"], g["fecha"], g["titulo"], ";".join(sorted(g["celdas"])), ";".join(sorted(g["vias"]))])
            j.write(json.dumps({"n": i, **{k: g[k] for k in ("titulo", "resumen", "arxiv", "doi", "pdf")}, "celdas": sorted(g["celdas"])}, ensure_ascii=False) + "\n")
    print("brutos", brutos, "| únicos", len(grupos), "| sin resumen", sum(not g["resumen"] for g in grupos))


if __name__ == "__main__":
    {"--contar": contar, "--ejecutar": ejecutar, "--citas": citas, "--agregar": agregar, "--juntar": juntar}[sys.argv[1]]()
