"""Segundo intento para lo que quedó sin texto: OpenAlex indica si hay copia en arXiv u otro sitio accesible (título idéntico).
OpenReview exige una verificación humana para bajar PDF: no se intenta. Actualiza textos.csv."""
import csv
import json
import re
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

A = Path(__file__).resolve().parent
sys.path.insert(0, str(A.parent))
import bajar_textos as B  # noqa: E402

UA = {"User-Agent": "literature-review-script/1.0"}
SITIOS = ("arxiv.org", "ojs.aaai.org", "proceedings.mlr.press", "proceedings.neurips.cc", "www.ijcai.org", "rlj.cs.umass.edu", "aclanthology.org", "www.jmlr.org")
# copias oficiales encontradas a mano en el sitio de la revista
A_MANO = {"s2_0367b1f4541e": "https://rlj.cs.umass.edu/2024/papers/RLJ_RLC_2024_225.pdf"}
n = lambda t: re.sub(r"[^a-z0-9]+", "", t.lower())


def buscar(t):
    if t["clave"] in A_MANO:
        return [A_MANO[t["clave"]]]
    limpio = re.sub(r"[^\w\s-]", " ", t["titulo"])
    u = "https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": "title.search:" + limpio, "per-page": 5, "select": "title,locations"})
    for i in range(3):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=15))["results"]
            us = [l["pdf_url"] for w in r if n(w["title"] or "") == n(t["titulo"]) for l in w["locations"] if l.get("pdf_url")]
            return [x for x in us if any(s in x for s in SITIOS)]
        except Exception:
            time.sleep(2 * (i + 1))
    return []


T = list(csv.DictReader(open(A / "textos.csv", encoding="utf-8")))
F = [t for t in T if t["estado"] != "ok"]
with ThreadPoolExecutor(4) as ex:
    U = list(ex.map(buscar, F))
with tempfile.TemporaryDirectory() as tmp:
    for t, us in zip(F, U):
        for u in us[:1]:
            e = B.bajar(t["clave"], tmp, u.replace("http://", "https://").replace("//arxiv.org", "//export.arxiv.org"))
            print(e, t["clave"], t["titulo"][:80], u, flush=True)
            if e == "ok":
                t["estado"], t["url"] = e, u
            time.sleep(3)
with open(A / "textos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(T[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(T)
print(Counter(t["estado"].split()[0] for t in T))
