"""Búsqueda corta sobre la dirección A: identidad exacta dentro de un modelo de mundo aprendido.
Tres fuentes; se criba TODO lo que traen, sin tope:
  1. Cinco consultas (consultas.csv) sobre título y resumen en Semantic Scholar, hasta la fecha de corte. Cubren todo su
     índice, así que incluyen lo que la búsqueda amplia guardó sin leer.
  2. Lo que citan y quién cita a los dos precedentes más cercanos (STRIPS-WM y Latplan).
  3. Los prioritarios de la búsqueda amplia que nunca se leyeron (sin texto o dejados por recorte).
Uso: python3 busqueda/direccion_a/buscar.py --contar | --ejecutar      Salida: candidatos.csv y crudo.json.gz (sin versionar)"""
import csv
import gzip
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import dirigidas as D  # noqa: E402

CORTE = "2026-12-26"
CERCANOS = {"STRIPS-WM": "2606.06832", "Latplan": "1705.00154"}
CAMPOS = "title,abstract,publicationDate,externalIds"


def consultas():
    with open(AQUI / "consultas.csv", encoding="utf-8") as f:
        return [(c, [[D.rx(t) for t in g] for g in D.grupos(c["consulta"])]) for c in csv.DictReader(f)]


def citas(ax, lado):
    sal, off = [], 0
    while True:
        u = f"https://api.semanticscholar.org/graph/v1/paper/arXiv:{ax}/{lado}?" + urllib.parse.urlencode({"fields": CAMPOS, "limit": 500, "offset": off})
        for i in range(8):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "literature-review-script/1.0"}), timeout=60))
                break
            except Exception:  # límite de pedidos: se espera y se repite
                time.sleep(5 * (i + 1))
        else:
            raise SystemExit("sin respuesta; vuelve a correr")
        sal += [x["citedPaper" if lado == "references" else "citingPaper"] for x in r.get("data") or []]
        if "next" not in r:
            return [p for p in sal if p.get("paperId")]
        off = r["next"]


def pendientes():
    leidos = {json.loads(x)["clave"] for f in (AQUI.parent / "lectura" / "fichas").glob("*.jsonl") for x in open(f, encoding="utf-8")}
    with open(AQUI.parent / "prioritarios.csv", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r["arxiv"].replace("/", "_") not in leidos and "s2_" + r["s2"][:12] not in leidos]


def resumenes(ids):
    req = urllib.request.Request("https://api.semanticscholar.org/graph/v1/paper/batch?fields=title,abstract", json.dumps({"ids": ids}).encode(),
                                 {"Content-Type": "application/json", "User-Agent": "literature-review-script/1.0"})
    for i in range(8):
        try:
            return {p["paperId"]: p.get("abstract") or "" for p in json.load(urllib.request.urlopen(req, timeout=60)) if p}
        except Exception:  # límite de pedidos: se espera y se repite
            time.sleep(5 * (i + 1))
    raise SystemExit("sin respuesta; vuelve a correr")


def main(modo):
    cs = consultas()
    if modo == "--contar":
        for c, _ in cs:
            print(c["id"], D.pedir({"query": c["consulta"], "publicationDateOrYear": f":{CORTE}", "fields": "title"})["total"], flush=True)
            time.sleep(1.5)
        return
    ruta = AQUI / "crudo.json.gz"
    crudo = json.load(gzip.open(ruta, "rt", encoding="utf-8")) if ruta.exists() else {}
    for c, _ in cs:
        if c["id"] not in crudo:
            p, d = {"query": c["consulta"], "publicationDateOrYear": f":{CORTE}", "sort": "paperId", "fields": CAMPOS}, []
            while True:
                r = D.pedir(p)
                d += r.get("data") or []
                if not r.get("token"):
                    break
                p["token"] = r["token"]
                time.sleep(1.5)
            crudo[c["id"]] = d
    for n, ax in CERCANOS.items():
        for lado in ("references", "citations"):
            if f"{n}:{lado}" not in crudo:
                crudo[f"{n}:{lado}"] = citas(ax, lado)
                time.sleep(1.5)
    if "pendientes" not in crudo:
        crudo["pendientes"] = resumenes([r["s2"] for r in pendientes()])
    with gzip.open(ruta, "wt", encoding="utf-8") as f:
        json.dump(crudo, f, ensure_ascii=False)

    P, via = {}, {}
    for k, d in crudo.items():
        if k == "pendientes":
            continue
        for p in d:
            P.setdefault(p["paperId"], (p["title"], p.get("abstract") or "", (p.get("externalIds") or {}).get("ArXiv") or ""))
            via.setdefault(p["paperId"], set()).add(k)
    for r in pendientes():
        P.setdefault(r["s2"], (r["titulo"], crudo["pendientes"].get(r["s2"], ""), r["arxiv"]))
        via.setdefault(r["s2"], set()).add("pendiente")
    with open(AQUI / "candidatos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["s2", "arxiv", "titulo", "vias"])
        for k in sorted(P):
            w.writerow([k, P[k][2], P[k][0], ";".join(sorted(via[k]))])
    with gzip.open(AQUI / "resumenes.json.gz", "wt", encoding="utf-8") as f:
        json.dump(P, f, ensure_ascii=False)
    print({k: len(d) for k, d in crudo.items()})
    print("candidatos únicos", len(P), "| sin resumen", sum(not x[1] for x in P.values()))


if __name__ == "__main__":
    main(sys.argv[1])
