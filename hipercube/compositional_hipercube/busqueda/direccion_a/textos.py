"""Baja el texto de lo que pasó el cribado: arXiv y, si no está ahí, la copia abierta que indica Semantic Scholar. Reanudable.
No elude bloqueos: lo que no se puede bajar queda anotado en textos.csv."""
import csv
import json
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

A = Path(__file__).resolve().parent
sys.path.insert(0, str(A.parent))
import bajar_textos as B  # noqa: E402

UA = {"User-Agent": "literature-review-script/1.0"}


def s2(url, cuerpo=None):
    for i in range(8):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, cuerpo, {**UA, "Content-Type": "application/json"}), timeout=60))
        except Exception:
            time.sleep(4 * (i + 1))
    raise SystemExit("sin respuesta; vuelve a correr")


F = [r for r in csv.DictReader(open(A / "cribado.csv", encoding="utf-8")) if r["pasa"] == "si"]
reg = A / "textos.csv"
est = {r["s2"]: r for r in csv.DictReader(open(reg, encoding="utf-8"))} if reg.exists() else {}
falta = [r["s2"] for r in F if not r["arxiv"] and r["s2"] not in est]
url = {}
if falta:
    for p in s2("https://api.semanticscholar.org/graph/v1/paper/batch?fields=openAccessPdf,externalIds", json.dumps({"ids": falta}).encode()):
        if p:
            url[p["paperId"]] = (p.get("openAccessPdf") or {}).get("url") or ""
with tempfile.TemporaryDirectory() as t:
    for r in F:
        if r["s2"] in est and est[r["s2"]]["estado"] != "sin_respuesta":
            continue
        k = r["arxiv"].replace("/", "_") or "s2_" + r["s2"][:12]
        if B.ruta(k).exists():
            e = "ok"
        elif r["arxiv"]:
            e = B.bajar(r["arxiv"], t)
            time.sleep(3)
        elif url.get(r["s2"], "").startswith("http"):
            try:
                urllib.request.urlopen(urllib.request.Request(url[r["s2"]], headers=UA), timeout=20).close()
                e = B.bajar(k, t, url[r["s2"]])
            except Exception as x:
                e = "bloqueado_o_caido " + str(x)[:40]
        else:
            e = "sin_copia_abierta"
        est[r["s2"]] = {"s2": r["s2"], "clave": k, "titulo": r["titulo"], "estado": e, "url": url.get(r["s2"], "")}
        with open(reg, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["s2", "clave", "titulo", "estado", "url"], lineterminator="\n")
            w.writeheader()
            w.writerows(est.values())
print("listo", len(est), Counter(x["estado"].split()[0] for x in est.values()))
