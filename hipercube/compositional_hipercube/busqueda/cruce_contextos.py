"""Cruza cada combinación (vértice) con el contexto en que se usó. Determinista.
Entrada: contextos/etiquetas_{a,b}.csv (dos lectores independientes), las condiciones del corpus y las fichas nuevas.
Cuenta TRABAJOS distintos con una condición sin «?» en ese vértice. Un paper cuyo contexto no coincide entre lectores cuenta
en ambos: así un cruce solo aparece en 0 si ningún lector lo ve ahí."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from mapa_ampliado import correcciones

BUS = Path(__file__).resolve().parent
U = BUS.parent / "auditoria" / "hipercubos" / "orig_union_completo"
# mismo trabajo con dos registros: se cuenta una vez
MISMO = {"1710.02210": "1706.08090", "2107.14745": "2107.12265", "1806.09464": "1711.03067", "2212.05178": "1901.08817",
         "s2_ae1be5096615": "czech2021mcgs"}
ORDEN = ["modelos_mundo_control", "imagen_video", "lenguaje", "programas_simbolos", "exploracion_busqueda", "memoria_sueno",
         "trayectorias_series", "estimacion_supervisada", "audio_voz", "recomendacion_recuperacion", "representacion", "ciencia", "otro"]


def leer(r):
    with open(r, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def jl(patron):
    return [json.loads(x) for p in sorted((BUS / "lectura").glob(patron)) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def main():
    A, B = ({r["clave"]: r["contexto"] for r in leer(BUS / "contextos" / f"etiquetas_{x}.csv")} for x in "ab")
    n, ig = len(A), sum(A[k] == B[k] for k in A)
    ca, cb = Counter(A.values()), Counter(B.values())
    pe = sum(ca[c] * cb[c] for c in ca) / n ** 2
    print(f"coinciden {ig}/{n} ({ig / n:.0%}), kappa {(ig / n - pe) / (1 - pe):.2f}")
    cambio, _ = correcciones()
    usos = defaultdict(set)
    for r in leer(U / "condiciones.csv"):
        if "?" not in r["bits"]:
            usos[r["bits"]].add(r["paper_id"])
    for r in jl("verificacion/bits_resueltos.jsonl"):
        if "?" not in r["bits_despues"] and r["confianza"] == "alta":
            usos[r["bits_despues"]].add(r["paper_id"])
    for f in jl("fichas/*.jsonl"):
        for c in f.get("condiciones", []):
            b = cambio.get((f["clave"], c["bits"]), c["bits"])
            if b and "?" not in b:
                usos[b].add(f["clave"])
    nivel = {r["bits"]: r["nivel"] for r in leer(BUS / "lectura" / "mapa_vertices.csv")}
    dud = {r["bits"]: r["dudoso"] for r in leer(BUS.parent / "rubrica" / "vertices.csv")}
    tot = Counter()
    for k in {MISMO.get(k, k) for k in A}:
        for c in {A[k], B[k]} if k in A else set():
            tot[c] += 1
    filas = []
    for i in range(64):
        b = f"{i:06b}"
        t = {MISMO.get(p, p) for p in usos[b]}
        cnt = Counter(c for p in t if p in A for c in {A[p], B[p]})
        filas.append({"bits": b, "nivel": nivel[b], "dudoso": dud[b], "trabajos": len(t), **{c: cnt[c] for c in ORDEN}})
    with open(BUS / "contextos" / "cruce.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print("papers por contexto:", {c: tot[c] for c in ORDEN})
    for r in sorted((r for r in filas if r["dudoso"] == "no"), key=lambda r: r["trabajos"]):
        print(r["bits"], r["nivel"], r["trabajos"], {c: r[c] for c in ORDEN if r[c]})


if __name__ == "__main__":
    main()
