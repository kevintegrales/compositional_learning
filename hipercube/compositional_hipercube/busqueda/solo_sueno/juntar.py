"""Junta y deduplica crudo/ -> candidatos.csv y candidatos.jsonl (este con resúmenes, sin versionar)."""
import csv, gzip, json, re
from pathlib import Path
A = Path(__file__).resolve().parent
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
U, ix, tot = [], {}, 0
for f in sorted((A / "crudo").glob("*.gz")):
    for p in json.load(gzip.open(f)):
        tot += 1
        ks = [x for x in (p["arxiv"] and "a" + re.sub(r"v\d+$", "", p["arxiv"]), p["doi"] and "d" + p["doi"], len(norm(p["titulo"])) > 12 and "t" + norm(p["titulo"])) if x]
        u = next((ix[k] for k in ks if k in ix), None)
        if u is None:
            u = {**p, "vias": set()}; U.append(u)
        u["vias"].add(f.name.split(".")[0])
        for c in ("arxiv", "doi", "resumen", "pdf"):
            u[c] = u[c] or p[c]
        for k in ks: ix[k] = u
with open(A / "candidatos.jsonl", "w") as o, open(A / "candidatos.csv", "w", newline="", encoding="utf-8") as c:
    w = csv.writer(c, lineterminator="\n"); w.writerow("n id arxiv doi fecha titulo vias".split())
    for n, u in enumerate(U, 1):
        u["n"] = n; u["vias"] = ";".join(sorted(u["vias"])); o.write(json.dumps(u, ensure_ascii=False) + "\n")
        w.writerow([n, u["id"], u["arxiv"], u["doi"], u["fecha"], " ".join(u["titulo"].split()), u["vias"]])
print(tot, "registros;", len(U), "distintos")
