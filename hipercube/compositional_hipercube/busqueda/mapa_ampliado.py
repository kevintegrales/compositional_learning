"""Mapa tras la ampliación. Determinista. No toca el hipercubo entregado: escribe lectura/mapa_vertices.csv y lectura/mapa_aristas.csv.
Niveles de un vértice:
  firme          ya lo era en la unión de los dos corpus
  firme_revisado lo usa un artículo nuevo o un bit resuelto, confirmado por el segundo revisor (o con confianza alta)
  provisional    solo lo dice un lector (condición sin «?»), o un bit resuelto con confianza media
  sin_firme      nadie lo usa sin dudas en lo revisado
Una arista cuenta como limpia si ya lo era o si el segundo revisor la juzgó limpia."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

BUS = Path(__file__).resolve().parent
RAIZ = BUS.parent
L = BUS / "lectura"
U = RAIZ / "auditoria" / "hipercubos" / "orig_union_completo"


def leer(r):
    with open(r, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def jl(patron):
    return [json.loads(x) for p in sorted(L.glob(patron)) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def main():
    firme = {r["bits"] for r in leer(U / "vertices_cobertura.csv") if r["evidencia"] == "firme"}
    rev, prov = defaultdict(set), defaultdict(set)
    for j in jl("verificacion/juicio_*.jsonl"):
        for b in (j["bits_a"], j["bits_b"]):
            if "?" not in b and j["veredicto"] == "limpia":
                rev[b].add(j["id"].split("#")[0])
    for r in jl("verificacion/bits_resueltos.jsonl"):
        if "?" not in r["bits_despues"]:
            (rev if r["confianza"] == "alta" else prov)[r["bits_despues"]].add(r["paper_id"])
    for f in jl("fichas/*.jsonl"):
        for c in f.get("condiciones", []):
            if "?" not in c["bits"]:
                prov[c["bits"]].add(f["clave"])
    ar = defaultdict(lambda: {"antes": 0, "nuevas": [], "res": Counter()})
    for r in leer(U / "contrastes.csv"):
        if r["limpia"] == "sí":
            ar[r["arista"]]["antes"] += 1
    for j in jl("verificacion/juicio_*.jsonl"):
        if j["veredicto"] == "limpia":
            a, b = sorted((j["bits_a"], j["bits_b"]))
            x = ar[f"{a}-{b}"]
            x["nuevas"].append(j["id"].split("#")[0])
            g = j["resultado"]
            alto = j["bits_a"] if g.startswith("a mejor") else j["bits_b"] if g.startswith("b mejor") else None
            x["res"]["con la pieza" if alto == b else "sin la pieza" if alto else "empate o mixto"] += 1
    V = []
    for i in range(64):
        b = f"{i:06b}"
        n = "firme" if b in firme else "firme_revisado" if b in rev else "provisional" if b in prov else "sin_firme"
        vec = [b[:k] + str(1 - int(b[k])) + b[k + 1:] for k in range(6)]
        V.append({"bits": b, "nivel": n, "revisados": ";".join(sorted(rev[b])), "n_provisional": len(prov[b]), "provisionales": ";".join(sorted(prov[b])),
                  "vecinos_firmes": sum(v in firme or v in rev for v in vec)})
    with open(L / "mapa_vertices.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(V[0]))
        w.writeheader()
        w.writerows(V)
    with open(L / "mapa_aristas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["arista", "pieza", "limpias_antes", "limpias_nuevas", "papers_nuevos", "resultado_nuevas"])
        for k, x in sorted(ar.items()):
            a, b = k.split("-")
            w.writerow([k, next(i + 1 for i in range(6) if a[i] != b[i]), x["antes"], len(x["nuevas"]), ";".join(sorted(set(x["nuevas"]))),
                        "; ".join(f"{r}: {n}" for r, n in x["res"].items())])
    print(Counter(v["nivel"] for v in V))
    for n in ("firme_revisado", "provisional", "sin_firme"):
        print(n, [(v["bits"], v["n_provisional"], v["vecinos_firmes"]) for v in V if v["nivel"] == n])
    print((L / "mapa_aristas.csv").read_text())


if __name__ == "__main__":
    main()
