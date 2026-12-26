"""Etapa 2 del protocolo. Determinista, sin modelos de lenguaje.
  1. Procedencia: qué artículos de la base se alcanzan por citas desde las semillas (procedencia.csv).
  2. Candidatos nuevos con al menos UMBRAL enlaces de cita con la base verificada (candidatos_nivel1.csv.gz).

Base verificada = semillas + incluidos alcanzables desde ellas por una cadena de citas entre artículos de la base.
Enlace = el candidato cita a un artículo de la base o es citado por él.

Uso:
    python busqueda/candidatos.py --nivel 1
    python busqueda/candidatos.py --nivel 1 --lote 2     # además arma un lote de prueba de 100
"""
import argparse
import csv
import gzip
import io
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BUS = RAIZ / "busqueda"
ARXIV = re.compile(r"(\d{4}\.\d{4,5})")
UMBRAL = 3
AZAR = 20261226


def norm(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def conocidos():
    """Todo lo ya revisado en los dos corpus, incluido o no."""
    ax, tit = {}, {}
    for ruta in ("corpus/corpus.csv", "sueno_vigilia/corpus/corpus_sv.csv"):
        for r in leer_csv(RAIZ / ruta):
            m = ARXIV.search(r["enlace"])
            if m:
                ax.setdefault(m[1], r)
            tit.setdefault(norm(r["titulo"]), r)
    return ax, tit


def juntar(nivel):
    """semillas resueltas, datos de cada artículo visto, y sus enlaces: s2 -> {(tipo, paper_id de la base)}."""
    dir_ = BUS / "crudo" / f"nivel{nivel}"
    sem = json.loads((dir_ / "semillas.json").read_text(encoding="utf-8"))
    base = {r["paper_id"] for r in leer_csv(BUS / "base.csv")}
    sem = {k: v for k, v in sem.items() if k in base}
    papers, vias, faltan = {}, defaultdict(set), []
    for pid, s in sem.items():
        for tipo, via in (("references", "ref"), ("citations", "cita")):
            ruta = dir_ / f"{s['paperId']}_{tipo}.json"
            if not ruta.exists():
                faltan.append((pid, tipo))
                continue
            for p in json.loads(ruta.read_text(encoding="utf-8")):
                if p.get("paperId") and p.get("title"):
                    papers[p["paperId"]] = p
                    vias[p["paperId"]].add((via, pid))
    return sem, papers, vias, faltan


def procedencia(sem, papers, vias):
    """paper_id -> (clase, distancia a la semilla más cercana, n de semillas enlazadas, n de la base enlazada)."""
    base = leer_csv(BUS / "base.csv")
    por_s2 = {s["paperId"]: k for k, s in sem.items()}
    # respaldo por arXiv y título: Semantic Scholar a veces tiene dos fichas del mismo artículo
    por_ax = {m[1]: r["paper_id"] for r in base if (m := ARXIV.search(r["enlace"]))}
    por_ti = {norm(r["titulo"]): r["paper_id"] for r in base}
    por_ti.update({norm(s["title"]): k for k, s in sem.items()})
    vec = defaultdict(set)
    for k, enl in vias.items():
        pid = por_s2.get(k) or por_ax.get((papers[k].get("externalIds") or {}).get("ArXiv")) or por_ti.get(norm(papers[k]["title"]))
        for _, otro in enl if pid else ():
            if otro != pid:
                vec[pid].add(otro)
                vec[otro].add(pid)
    ruta = BUS / "enlaces_texto.csv"  # respaldo: bibliografías que Semantic Scholar no entrega
    for r in leer_csv(ruta) if ruta.exists() else ():
        vec[r["cita"]].add(r["citado"])
        vec[r["citado"]].add(r["cita"])
    semillas = {r["paper_id"] for r in base if r["rol"] == "semilla"}
    dist, frente = {k: 0 for k in semillas}, set(semillas)
    while frente:
        d = dist[next(iter(frente))] + 1
        frente = {b for a in frente for b in vec[a]} - set(dist)
        dist.update({k: d for k in frente})
    out = {}
    for r in base:
        k = r["paper_id"]
        clase = "semilla" if k in semillas else "conectado" if k in dist else "huérfano"
        out[k] = {**r, "clase": clase, "distancia": dist.get(k, ""), "n_semillas": len(vec[k] & semillas), "n_base": len(vec[k])}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nivel", type=int, default=1)
    ap.add_argument("--lote", type=int)
    a = ap.parse_args()
    sem, papers, vias, faltan = juntar(a.nivel)
    proc = procedencia(sem, papers, vias)
    dir_ = BUS / "crudo" / f"nivel{a.nivel}"
    for k, r in proc.items():
        s = sem.get(k)
        ruta = dir_ / f"{s['paperId']}_references.json" if s else None
        r["refs_disponibles"] = "sí" if ruta and ruta.exists() and ruta.stat().st_size > 2 else "no"
    with open(BUS / "procedencia.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(next(iter(proc.values()))))
        w.writeheader()
        w.writerows(proc.values())
    verif = {k for k, r in proc.items() if r["clase"] != "huérfano"}
    semillas = {k for k, r in proc.items() if r["clase"] == "semilla"}

    ax, tit = conocidos()
    ids_sem = {s["paperId"] for s in sem.values()}
    cuenta, vistos, ya = Counter(), {}, {}
    for k, p in sorted(papers.items()):
        enl = {x for x in vias[k] if x[1] in verif}
        if not enl:
            continue
        arx = (p.get("externalIds") or {}).get("ArXiv")
        con = ax.get(arx) or tit.get(norm(p["title"]))
        cuenta["únicos por identificador"] += 1
        if k in ids_sem or con:
            cuenta["ya revisados antes"] += 1
            if con:
                ya[k] = con
            continue
        n = norm(p["title"])
        if n in vistos:
            cuenta["duplicados por título"] += 1
            vistos[n]["_v"] |= enl
            continue
        vistos[n] = {"s2": k, "arxiv": arx or "", "titulo": p["title"], "fecha": p.get("publicationDate") or p.get("year") or "",
                     "citas": p.get("citationCount"), "abstract": p.get("abstract") or "", "_v": set(enl)}
    filas = []
    for r in vistos.values():
        v = r.pop("_v")
        r["vias"] = ";".join(sorted({t for t, _ in v}))
        r["n_semillas"] = len({s for _, s in v} & semillas)
        r["n_base"] = len({s for _, s in v})
        r["estado"] = "cribar" if r["n_base"] >= UMBRAL else "bajo_umbral"
        cuenta[r["estado"]] += 1
        filas.append(r)
    filas.sort(key=lambda r: (-r["n_base"], r["s2"]))
    cols = ["s2", "arxiv", "titulo", "fecha", "citas", "vias", "n_semillas", "n_base", "estado"]
    # comprimido y con mtime fijo: el mismo contenido produce el mismo archivo
    with open(BUS / f"candidatos_nivel{a.nivel}.csv.gz", "wb") as raw, gzip.GzipFile("", "wb", fileobj=raw, mtime=0) as g:
        t = io.TextIOWrapper(g, encoding="utf-8", newline="")
        w = csv.DictWriter(t, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)
        t.flush()
    crib = [r for r in filas if r["estado"] == "cribar"]
    L = [f"# Resumen del nivel {a.nivel}", "", "## Procedencia de la base", "",
         "| Corpus | semilla | conectado | huérfano |", "|---|---:|---:|---:|"]
    for c in ("general", "sueno_vigilia", "general+sueno_vigilia", "ninguno"):
        t = Counter(r["clase"] for r in proc.values() if r["corpus"] == c)
        L.append(f"| {c} | {t['semilla']} | {t['conectado']} | {t['huérfano']} |")
    for k in proc:
        if k not in sem:
            L.append(f"- sin ficha en Semantic Scholar: {k}")
    L += ["", "Huérfanos: " + "; ".join(f"{k} ({r['corpus']}, {r['grupo']}, refs {r['refs_disponibles']})"
                                       for k, r in proc.items() if r["clase"] == "huérfano"),
          "", "## Candidatos", ""] + [f"- {k}: {v}" for k, v in cuenta.items()]
    L += [f"- por cribar, sin resumen: {sum(not r['abstract'] for r in crib)}", f"- descargas que faltan: {faltan or 'ninguna'}",
          "", "## Sensibilidad del umbral", "",
          "Conocidos = incluidos que no son semilla. El recuento de la base excluye al propio artículo.", "",
          "| Umbral | nuevos, contando semillas | conocidos recuperados | nuevos, contando la base | conocidos recuperados |",
          "|---:|---:|---:|---:|---:|"]
    noS = [r for r in proc.values() if r["clase"] != "semilla"]
    for u in range(1, 6):
        L.append(f"| {u} | {sum(r['n_semillas'] >= u for r in filas)} | {sum(r['n_semillas'] >= u for r in noS)} de {len(noS)} "
                 f"| {sum(r['n_base'] >= u for r in filas)} | {sum(r['n_base'] >= u for r in noS)} de {len(noS)} |")
    txt = "\n".join(L) + "\n"
    (BUS / f"resumen_nivel{a.nivel}.md").write_text(txt, encoding="utf-8")
    print(txt)
    if a.lote:
        armar_lote(a.lote, crib, sem, ya, papers)


def armar_lote(n, crib, sem, ya, papers):
    """75 candidatos al azar (25 por tramo de enlaces: 3, 4-5, 6 o más) + 15 incluidos y 10 excluidos ya conocidos, mezclados y sin marcar."""
    rng = random.Random(AZAR + n)
    grupos = {"n3": [], "n4_5": [], "n6_mas": []}
    for r in crib:
        if r["abstract"]:
            grupos["n3" if r["n_base"] == 3 else "n4_5" if r["n_base"] <= 5 else "n6_mas"].append(r)
    items = [(g, r["s2"], r["titulo"], r["abstract"]) for g, rs in grupos.items()
             for r in rng.sample(sorted(rs, key=lambda r: r["s2"]), 25)]
    si = sorted((s["paperId"], s["title"], s["abstract"]) for s in sem.values() if s.get("abstract"))
    no = sorted((k, papers[k]["title"], papers[k]["abstract"]) for k, c in ya.items()
                if c["incluido"] == "no" and "nivel" not in c and papers[k].get("abstract"))
    items += [("control_si", *x) for x in rng.sample(si, 15)] + [("control_no", *x) for x in rng.sample(no, min(10, len(no)))]
    rng.shuffle(items)
    d = BUS / "cribado"
    base = f"lote{n:02d}"
    with open(d / f"{base}_entrada.jsonl", "w", encoding="utf-8") as f:
        for i, (_, _, t, ab) in enumerate(items, 1):
            f.write(json.dumps({"n": i, "titulo": t, "resumen": ab}, ensure_ascii=False) + "\n")
    with open(d / f"{base}_clave.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["n", "origen", "s2", "titulo"])
        w.writerows([i, o, k, t] for i, (o, k, t, _) in enumerate(items, 1))
    with open(d / f"{base}_revision_humana.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["n", "titulo", "resumen", "decision (si/duda/no)", "comentario"])
        w.writerows([i, t, ab, "", ""] for i, (_, _, t, ab) in enumerate(items, 1))
    print(base, Counter(o for o, *_ in items), "caracteres:", sum(len(t) + len(b) for _, _, t, b in items))


if __name__ == "__main__":
    main()
