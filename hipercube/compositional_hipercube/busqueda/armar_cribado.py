"""Reparte en lotes los candidatos con 3 o más enlaces con SEMILLAS y mezcla controles sin marcar.
Determinista (semilla fija). El orden es al azar: si el cribado se corta antes, lo hecho es una muestra aleatoria.
Controles: los artículos ya incluidos del corpus general que no son huérfanos.
Escribe cribado/nivel1/entrada_XX.jsonl (lo que ve el modelo) y cribado/nivel1/clave.csv (lo que no ve)."""
import csv
import gzip
import io
import json
import random
from collections import Counter
from pathlib import Path

from candidatos import AZAR, UMBRAL, juntar, leer_csv

BUS = Path(__file__).resolve().parent
TAM = 200


def main():
    sem, papers, _, _ = juntar(1)
    with gzip.open(BUS / "candidatos_nivel1.csv.gz") as g:
        cand = [r for r in csv.DictReader(io.TextIOWrapper(g, encoding="utf-8")) if int(r["n_semillas"]) >= UMBRAL]
    items = [("candidato", r["s2"], "", r["titulo"], papers[r["s2"]].get("abstract") or "") for r in cand]
    ctrl = [r for r in leer_csv(BUS / "procedencia.csv") if "general" in r["corpus"] and r["clase"] != "huérfano"]
    items += [("control", sem[r["paper_id"]]["paperId"], r["paper_id"], sem[r["paper_id"]]["title"],
               sem[r["paper_id"]].get("abstract") or "") for r in ctrl]
    items.sort(key=lambda x: x[1])
    random.Random(AZAR).shuffle(items)
    d = BUS / "cribado" / "nivel1"
    d.mkdir(parents=True, exist_ok=True)
    n_lotes = -(-len(items) // TAM)
    with open(d / "clave.csv", "w", newline="", encoding="utf-8") as fc:
        w = csv.writer(fc)
        w.writerow(["lote", "n", "origen", "s2", "paper_id", "titulo"])
        for b in range(n_lotes):
            with open(d / f"entrada_{b + 1:02d}.jsonl", "w", encoding="utf-8", newline="\n") as f:
                for i, (o, k, pid, t, ab) in enumerate(items[b * TAM:(b + 1) * TAM], 1):
                    f.write(json.dumps({"n": i, "titulo": t, "resumen": ab}, ensure_ascii=False) + "\n")
                    w.writerow([b + 1, i, o, k, pid, t])
    print(len(cand), "candidatos;", Counter(x[0] for x in items), "; lotes:", n_lotes, "; sin resumen:", sum(not x[4] for x in items),
          "; caracteres:", sum(len(x[3]) + len(x[4]) for x in items))


if __name__ == "__main__":
    main()
