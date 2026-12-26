"""Lotes de cribado de las búsquedas dirigidas. Determinista. Mezcla sin marcar, como controles, los artículos ya conocidos y ya
cribados que las propias consultas volvieron a traer. Escribe cribado/dirigidas/entrada_XX.jsonl y clave.csv.
Con --evaluar junta salidas/salidaXX.jsonl en decisiones.csv."""
import csv
import gzip
import json
import random
import sys
from collections import Counter
from pathlib import Path

BUS = Path(__file__).resolve().parent
D = BUS / "cribado" / "dirigidas"
TAM = 100
COD = {"si": {"S1", "S2"}, "duda": {"D1", "D2", "D3"}, "no": {"N1", "N2", "N3"}}


def armar():
    with gzip.open(BUS / "dirigidas_resultados.csv.gz", "rt", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    crudo = {}
    for p in (BUS / "crudo" / "dirigidas").glob("*.json"):
        crudo.update({x["paperId"]: x for x in json.loads(p.read_text(encoding="utf-8"))["datos"]})
    items = {}
    for r in filas:
        o = {"por_cribar": "candidato", "ya_conocido": "control_conocido"}.get(r["estado"]) or (
            "control_" + r["estado"] if r["estado"].startswith("cribado_") else None)
        if o:
            items.setdefault(r["s2"], (o, r["consulta"], r["s2"], r["paper_id"], r["titulo"]))
    rng = random.Random(20261226)
    todos = sorted(items.values(), key=lambda x: x[2])
    otros = [x for x in todos if x[0].startswith("control_cribado")]
    elegidos = [x for x in todos if not x[0].startswith("control_cribado")] + rng.sample(otros, min(30, len(otros)))
    rng.shuffle(elegidos)
    D.mkdir(parents=True, exist_ok=True)
    with open(D / "clave.csv", "w", newline="", encoding="utf-8") as fc:
        w = csv.writer(fc)
        w.writerow("lote n origen consulta s2 paper_id titulo".split())
        for b in range(0, len(elegidos), TAM):
            with open(D / f"entrada_{b // TAM + 1:02d}.jsonl", "w", encoding="utf-8") as f:
                for i, x in enumerate(elegidos[b:b + TAM], 1):
                    f.write(json.dumps({"n": i, "titulo": x[4], "resumen": crudo[x[2]].get("abstract") or ""}, ensure_ascii=False) + "\n")
                    w.writerow([b // TAM + 1, i, *x])
    print(Counter(x[0] for x in elegidos), "sin resumen:", sum(not crudo[x[2]].get("abstract") for x in elegidos))


def evaluar():
    with open(D / "clave.csv", encoding="utf-8") as f:
        ks = list(csv.DictReader(f))
    out = []
    for b in sorted({int(k["lote"]) for k in ks}):
        k = [x for x in ks if int(x["lote"]) == b]
        sal = [json.loads(x) for x in (D / "salidas" / f"salida{b:02d}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        if [s["n"] for s in sal] != [int(x["n"]) for x in k] or any(s["codigo"] not in COD.get(s["decision"], ()) for s in sal):
            sys.exit(f"lote {b}: numeración o códigos inválidos")
        out += [{**x, **{c: s.get(c, "") for c in ("decision", "codigo", "piezas", "nota")}} for x, s in zip(k, sal)]
    with open(D / "decisiones.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    for o in sorted({r["origen"] for r in out}):
        print(o, dict(Counter(r["decision"] for r in out if r["origen"] == o)))
    for q in sorted({r["consulta"] for r in out}):
        print(q, dict(Counter(r["codigo"] for r in out if r["consulta"] == q and r["origen"] == "candidato")))


if __name__ == "__main__":
    evaluar() if "--evaluar" in sys.argv else armar()
