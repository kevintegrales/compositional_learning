"""Junta las salidas del cribado de un nivel, las valida y las cruza con la clave.
Uso: python busqueda/evaluar_nivel.py CARPETA_DE_SALIDAS   (salidaXX_Y.jsonl)
Escribe cribado/nivel1/decisiones.csv con los lotes completos y válidos."""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

D = Path(__file__).resolve().parent / "cribado" / "nivel1"
COD = {"si": {"S1", "S2"}, "duda": {"D1", "D2", "D3"}, "no": {"N1", "N2", "N3"}}


def main():
    clave = defaultdict(list)
    for r in csv.DictReader(open(D / "clave.csv", encoding="utf-8")):
        clave[int(r["lote"])].append(r)
    filas = []
    for b, ks in clave.items():
        partes = sorted(Path(sys.argv[1]).glob(f"salida{b:02d}_*.jsonl"))
        if not partes:
            continue
        sal, mal = [], 0
        for p in partes:
            for x in p.read_text(encoding="utf-8").splitlines():
                if x.strip():
                    try:
                        sal.append(json.loads(x))
                    except json.JSONDecodeError:
                        mal += 1
        ok = not mal and [r["n"] for r in sal] == [int(k["n"]) for k in ks]
        inco = [r["n"] for r in sal if r["codigo"] not in COD.get(r["decision"], ())]
        c = Counter(r["decision"] for r in sal)
        print(f"lote {b:02d}: {'válido' if ok and not inco else 'REVISAR'} si={c['si']} duda={c['duda']} no={c['no']}", inco or "")
        if ok and not inco:
            filas += [{**k, "decision": r["decision"], "codigo": r["codigo"], "piezas": r.get("piezas", ""), "nota": r.get("nota", "")}
                      for r, k in zip(sal, ks)]
    with open(D / "decisiones.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    for o in ("candidato", "control"):
        x = [r for r in filas if r["origen"] == o]
        print(o, len(x), dict(Counter(r["decision"] for r in x)), dict(sorted(Counter(r["codigo"] for r in x).items())))
    for r in filas:
        if r["origen"] == "control" and r["decision"] == "no":
            print("  control descartado:", r["paper_id"], r["codigo"], r["nota"])


if __name__ == "__main__":
    main()
