"""Baja textos a textos/ (sin versionar). Uso: python3 textos.py clave=arxiv ...   o   python3 textos.py < lista (clave y arxiv o enlace por línea)."""
import json, re, subprocess, sys, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
T = Path(__file__).resolve().parent / "textos"; T.mkdir(exist_ok=True)
B = "https://storage.googleapis.com/"
def leer(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "literature-review-script/1.0"}), timeout=40).read()
def bajar(p):
    k, a = p; f = T / f"{k}.txt"
    if f.exists() and f.stat().st_size > 3000: return k, "ok"
    try:
        n = []
        if re.fullmatch(r"\d{4}\.\d{4,5}", a):
            n = [i["name"] for i in json.loads(leer(f"{B}storage/v1/b/arxiv-dataset/o?prefix=arxiv/arxiv/pdf/{a[:4]}/{a}v&fields=items(name)")).get("items", [])]
        pdf = leer(a if a.startswith("http") else (B + "arxiv-dataset/" + max(n, key=lambda x: int(re.search(r"v(\d+)\.pdf", x).group(1)))) if n else f"https://arxiv.org/pdf/{a}")
        with tempfile.NamedTemporaryFile(suffix=".pdf") as t:
            t.write(pdf); t.flush(); subprocess.run(["pdftotext", t.name, str(f)], check=True, capture_output=True)
        return k, "ok" if f.stat().st_size > 3000 else "sin_texto"
    except Exception as e: return k, "error " + type(e).__name__ + " " + str(e)[:60]
if __name__ == "__main__":
    L = [tuple(x.split("=", 1)) for x in sys.argv[1:]] or [tuple(l.split()[:2]) for l in sys.stdin if len(l.split()) > 1]
    with ThreadPoolExecutor(8) as ex: R = list(ex.map(bajar, L))
    print(sum(e == "ok" for _, e in R), "ok;", [r for r in R if r[1] != "ok"])
