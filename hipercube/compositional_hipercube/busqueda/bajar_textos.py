"""Etapa de texto completo: baja de arXiv el PDF de cada artículo de prioritarios.csv, extrae el texto con
pdftotext y borra el PDF. Una sola conexión y 3 s entre pedidos, como pide arXiv. Se puede cortar y reanudar.
No elude bloqueos: lo que no se puede bajar queda anotado en textos.csv.

Uso: python busqueda/bajar_textos.py [--max N | --abiertas]
Los textos quedan en busqueda/textos/<arxiv>.txt (no van en git)."""
import argparse
import csv
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

BUS = Path(__file__).resolve().parent
TXT = BUS / "textos"
PAUSA = 3.0


def lista():
    with open(BUS / "prioritarios.csv", encoding="utf-8") as f:
        return sorted(csv.DictReader(f), key=lambda x: (x["codigo"], x["s2"]))


def ruta(ax):
    return TXT / (ax.replace("/", "_") + ".txt")


def bajar(ax, tmp, url=None):
    req = urllib.request.Request(url or f"https://export.arxiv.org/pdf/{ax}", headers={"User-Agent": "literature-review-script/1.0"})
    for intento in range(4):
        try:
            datos = urllib.request.urlopen(req, timeout=60).read()
            break
        except urllib.error.HTTPError as e:
            if e.code in (403, 404, 410):
                return f"http_{e.code}"
            time.sleep(30 * (intento + 1))
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
            time.sleep(15 * (intento + 1))
    else:
        return "sin_respuesta"
    if datos[:4] != b"%PDF":
        return "no_es_pdf"
    pdf, sal = Path(tmp) / "x.pdf", Path(tmp) / "x.txt"
    pdf.write_bytes(datos)
    try:
        subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), str(sal)], check=False, capture_output=True, timeout=120)
    except subprocess.TimeoutExpired:
        return "error_extraccion"
    t = sal.read_text(encoding="utf-8", errors="replace") if sal.exists() else ""
    sal.unlink(missing_ok=True)
    if len(t) < 5000:
        return "texto_insuficiente"
    ruta(ax).write_text(t, encoding="utf-8")
    return "ok"


def abiertas():
    """Artículos sin versión en arXiv con copia abierta según Semantic Scholar (copias_abiertas.csv)."""
    with open(BUS / "copias_abiertas.csv", encoding="utf-8") as f, tempfile.TemporaryDirectory() as tmp:
        for r in csv.DictReader(f):
            k = "s2_" + r["s2"][:12]
            if not ruta(k).exists():
                print(bajar(k, tmp, r["url"]), r["titulo"][:80], flush=True)
                time.sleep(PAUSA)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--abiertas", action="store_true")
    ap.add_argument("--max", type=int, default=10 ** 9)
    a = ap.parse_args()
    TXT.mkdir(exist_ok=True)
    if a.abiertas:
        return abiertas()
    reg = BUS / "textos.csv"
    est = {}
    if reg.exists():
        est = {r["s2"]: r["estado"] for r in csv.DictReader(open(reg, encoding="utf-8"))}
    filas, hechos, seguidos = lista(), 0, 0
    try:
        with tempfile.TemporaryDirectory() as tmp:
            for x in filas:
                if not x["arxiv"]:
                    est[x["s2"]] = "sin_arxiv"
                elif ruta(x["arxiv"]).exists():
                    est[x["s2"]] = "ok"
                elif est.get(x["s2"]) in (None, "pendiente", "sin_respuesta") and hechos < a.max:
                    t0 = time.time()
                    est[x["s2"]] = bajar(x["arxiv"], tmp)
                    hechos += 1
                    seguidos = seguidos + 1 if est[x["s2"]] in ("sin_respuesta", "http_403") else 0
                    if seguidos >= 5:
                        print("cinco fallos seguidos: me detengo para no insistir", flush=True)
                        break
                    if hechos % 50 == 0:
                        print(hechos, dict(Counter(est.values())), flush=True)
                    time.sleep(max(0, PAUSA - (time.time() - t0)))
    finally:
        with open(reg, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["s2", "arxiv", "codigo", "titulo", "estado"])
            w.writerows([x["s2"], x["arxiv"], x["codigo"], x["titulo"], est.get(x["s2"], "pendiente")] for x in filas)
        print("total", len(filas), dict(Counter(est.get(x["s2"], "pendiente") for x in filas)), flush=True)


if __name__ == "__main__":
    main()
