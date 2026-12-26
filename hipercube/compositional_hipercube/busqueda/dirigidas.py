"""Búsquedas dirigidas (PROTOCOLO.md, paso 7) con las consultas booleanas de consultas_dirigidas.csv.

    python busqueda/dirigidas.py --probar     # sin conexión: valida la sintaxis y cuenta aciertos en lo ya descargado
    python busqueda/dirigidas.py --ejecutar   # Semantic Scholar; solo consultas con estado «aprobada»

Sintaxis (búsqueda masiva de Semantic Scholar, sobre título y resumen): + es «y», | es «o», "..." es frase, * es prefijo.
La búsqueda masiva no ordena por relevancia: entrega todo lo que cumple, ordenado por paperId. Se guarda la lista completa.
Si una consulta pasa de TOPE resultados se criban los primeros TOPE por paperId: ese identificador es un hash, así que
equivale a una muestra al azar que cualquiera puede repetir.
"""
import argparse
import csv
import gzip
import json
import re
import sys
import urllib.parse
from datetime import date
from pathlib import Path

BUS = Path(__file__).resolve().parent
API = "https://api.semanticscholar.org/graph/v1/paper/search/bulk"
CORTE = "2026-12-26"  # solo artículos publicados hasta esta fecha
TOPE = 40


def consultas():
    with open(BUS / "consultas_dirigidas.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def grupos(consulta):
    """'(a | "b c") + d*' -> [[a, "b c"], [d*]]. Falla si la consulta usa algo fuera de esa forma."""
    out = []
    for g in consulta.split(" + "):
        g = g.strip()
        if g.startswith("(") != g.endswith(")"):
            raise ValueError(f"paréntesis: {g}")
        alt = [t.strip() for t in g.strip("()").split(" | ")]
        for t in alt:
            if not re.fullmatch(r'"[A-Za-z0-9 ]+"|[A-Za-z0-9]+\*?', t):
                raise ValueError(f"término: {t}")
        out.append(alt)
    return out


def patron(alternativas):
    """Aproxima las variantes de sufijo del buscador: plural, -d, -s, -ing. No es idéntico a él."""
    ps = []
    for t in alternativas:
        pal = t.strip('"*').lower().split()
        ps.append(r"[\s\-]+".join(map(re.escape, pal)) + (r"\w*" if t.endswith("*") else r"(?:s|es|d|ed|ing)?"))
    return re.compile(r"\b(?:" + "|".join(ps) + r")\b")


def locales():
    """s2 -> (título, resumen o ''). Usa los resúmenes de crudo/ si están; si no, solo títulos."""
    with gzip.open(BUS / "candidatos_nivel1.csv.gz", "rt", encoding="utf-8") as g:
        d = {r["s2"]: (r["titulo"], "") for r in csv.DictReader(g)}
    for ruta in (BUS / "crudo").glob("nivel*/*.json"):
        x = json.loads(ruta.read_text(encoding="utf-8"))
        for p in (x.values() if isinstance(x, dict) else x):
            if isinstance(p, dict) and p.get("paperId"):
                d[p["paperId"]] = (p.get("title") or "", p.get("abstract") or "")
    if not any(a for _, a in d.values()):  # sin crudo/, los títulos de la base sirven de control
        with open(BUS / "base.csv", encoding="utf-8") as f:
            d.update({r["paper_id"]: (r["titulo"], "") for r in csv.DictReader(f)})
    return d


def probar(detalle):
    d = locales()
    print(f"{len(d)} artículos, {sum(bool(a) for _, a in d.values())} con resumen")
    for q in consultas():
        ps = [patron(g) for g in grupos(q["consulta"])]
        textos = [(t, f"{t}. {a}".lower()) for t, a in d.values()]
        hit = [t for t, x in textos if all(p.search(x) for p in ps)]
        print(f"{q['id']}: {len(hit)}", "| por grupo:", *[sum(bool(p.search(x)) for _, x in textos) for p in ps])
        for t in hit[:detalle]:
            print("    ", t)


def ejecutar():
    from recolectar import CAMPOS, pedir
    qs = [q for q in consultas() if q["estado"] == "aprobada"]
    if not qs:
        sys.exit("Ninguna consulta está marcada como «aprobada»: no se busca nada.")
    dir_ = BUS / "crudo" / "dirigidas"
    dir_.mkdir(parents=True, exist_ok=True)
    filas = []
    for q in qs:
        grupos(q["consulta"])
        ruta = dir_ / f"{q['id']}.json"
        if ruta.exists():
            r = json.loads(ruta.read_text(encoding="utf-8"))
        else:
            r, tok = {"fecha": date.today().isoformat(), "consulta": q["consulta"], "data": []}, None
            while True:
                p = {"query": q["consulta"], "fields": CAMPOS, "sort": "paperId", "publicationDateOrYear": f":{CORTE}"}
                x = pedir(f"{API}?{urllib.parse.urlencode(p | ({'token': tok} if tok else {}))}")
                if x is None:
                    sys.exit(f"{q['id']}: el buscador respondió 404; no se guarda como lista vacía.")
                r["data"] += x.get("data") or []
                tok = x.get("token")
                if not tok:
                    break
            ruta.write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
        orden = sorted(r["data"], key=lambda x: x["paperId"])
        print(q["id"], "total:", len(orden), "| a cribar:", min(TOPE, len(orden)))
        filas += [[q["id"], r["fecha"], i, x["paperId"], (x.get("externalIds") or {}).get("ArXiv", ""), x["title"],
                   "sí" if i <= TOPE else "no"] for i, x in enumerate(orden, 1)]
    with open(BUS / "resultados_dirigidas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["consulta", "fecha", "orden", "s2", "arxiv", "titulo", "a_cribar"])
        w.writerows(filas)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--probar", action="store_true")
    g.add_argument("--ejecutar", action="store_true")
    ap.add_argument("--detalle", type=int, default=0, help="títulos que se muestran por consulta")
    a = ap.parse_args()
    probar(a.detalle) if a.probar else ejecutar()
