"""Valida la salida de un lote de cribado y la cruza con la clave y, si ya existe, con la revisión humana.
Uso: python busqueda/evaluar_lote.py 1"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parent / "cribado"
COD = {"si": {"S1", "S2"}, "duda": {"D1", "D2"}, "no": {"N1", "N2", "N3"}}


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in ca) / n ** 2
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def main():
    base = f"lote{int(sys.argv[1]):02d}"
    clave = list(csv.DictReader(open(D / f"{base}_clave.csv", encoding="utf-8")))
    sal = [json.loads(x) for x in open(D / f"{base}_salida.jsonl", encoding="utf-8") if x.strip()]
    assert [r["n"] for r in sal] == [int(c["n"]) for c in clave], "faltan filas, sobran o están desordenadas"
    malas = [r["n"] for r in sal if r["codigo"] not in COD.get(r["decision"], ())]
    print("filas:", len(sal), "| decisión y código incoherentes:", malas or "ninguna")
    print(f"{'origen':<12}{'si':>4}{'duda':>6}{'no':>4}")
    for o in ("ref", "cita", "cita_hub", "control_si", "control_no"):
        c = Counter(r["decision"] for r, k in zip(sal, clave) if k["origen"] == o)
        print(f"{o:<12}{c['si']:>4}{c['duda']:>6}{c['no']:>4}")
    print("códigos:", dict(Counter(r["codigo"] for r in sal)))
    for r, k in zip(sal, clave):
        if k["origen"] == "control_si" and r["decision"] != "si":
            print("  incluido conocido no marcado «si»:", r["n"], r["decision"], r["codigo"], k["titulo"][:70], "|", r["nota"])
    with open(D / f"{base}_revision_humana.csv", encoding="utf-8-sig") as f:
        hum = [(int(x["n"]), x["decision (si/duda/no)"].strip().lower().replace("í", "i")) for x in csv.DictReader(f)]
    hum = {n: d for n, d in hum if d in COD}
    if hum:
        par = [(hum[r["n"]], r["decision"]) for r in sal if r["n"] in hum]
        pasa = [(a != "no", b != "no") for a, b in par]
        print(f"humano y modelo: {len(par)} filas, acuerdo {sum(a == b for a, b in par)}, κ={kappa(*zip(*par)):.2f}, "
              f"κ pasa/no pasa={kappa(*zip(*pasa)):.2f}, humano pasa y modelo no: {sum(a and not b for a, b in pasa)}")
    else:
        print("revisión humana: todavía sin llenar")


if __name__ == "__main__":
    main()
