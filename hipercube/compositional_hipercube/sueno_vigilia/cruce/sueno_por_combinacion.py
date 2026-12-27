"""Qué combinaciones de las seis piezas se usan mientras el sistema duerme.
Cuenta, en los 101 trabajos de sueño-vigilia, las condiciones cuya fase es «sueño» o «ambas». Determinista, sin LLM.
Uso: python3 sueno_vigilia/cruce/sueno_por_combinacion.py  ->  sueno_por_combinacion.csv
Límite: los papers que se agregaron después (citas, consultas dirigidas y búsqueda sobre A) no tienen la fase anotada y no entran aquí."""
import csv
import json
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
H = AQUI.parent.parent
J = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((AQUI.parent / "extraccion").glob("*.json"))]
leer = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
claros = [r["bits"] for r in leer(H / "busqueda" / "contextos" / "cruce.csv") if r["dudoso"] == "no"]
todo = {r["bits"]: r["trabajos"] for r in leer(H / "busqueda" / "contextos" / "cruce.csv")}
seguro, posible, ident = defaultdict(set), defaultdict(set), defaultdict(set)
for j in J:
    for c in j["condiciones"]:
        if c.get("fase") not in ("sueño", "ambas"):
            continue
        for v in claros:
            if all(x in ("?", y) for x, y in zip(c["bits"], v)):
                (posible if "?" in c["bits"] else seguro)[v].add(j["paper_id"])
        if c["bits"][5] == "1":
            ident[j["paper_id"]].add(c["locus"])
F = [{"bits": v, "trabajos_en_todo_el_mapa": todo[v], "en_el_sueno": len(seguro[v]), "quizas_en_el_sueno": len(posible[v] - seguro[v]), "papers": ";".join(sorted(seguro[v]))} for v in sorted(claros)]
with open(AQUI / "sueno_por_combinacion.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, F[0])
    w.writeheader()
    w.writerows(F)
print(f"{len(J)} trabajos; {sum(r['en_el_sueno'] > 0 for r in F)} de {len(F)} combinaciones claras se usan durmiendo")
print("Identidad exacta mientras duerme:", {k: sorted(v) for k, v in sorted(ident.items())})
