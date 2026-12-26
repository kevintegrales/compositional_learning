"""Etapa 1 del protocolo (busqueda/PROTOCOLO.md): baja referencias y citantes de las semillas desde
Semantic Scholar. No usa modelos de lenguaje ni filtra: solo guarda las respuestas crudas en
busqueda/crudo/nivel<N>/ (no va en git) y anota lo que no se pudo bajar. Se puede reanudar: lo que ya
está en crudo/ no se vuelve a pedir.

Uso (desde la raíz de compositional_hipercube):
    python busqueda/recolectar.py --nivel 1
"""
import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
API = "https://api.semanticscholar.org/graph/v1/paper"
CAMPOS = "title,abstract,year,publicationDate,venue,externalIds,citationCount"
ARXIV = re.compile(r"(\d{4}\.\d{4,5})")
LIMITE_API = 10000  # la API no entrega citantes más allá de este desplazamiento


def norm(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def pedir(url, cuerpo=None, intentos=9):
    """GET o POST con espera creciente ante 429/5xx. None si es 404."""
    for i in range(intentos):
        try:
            datos = json.dumps(cuerpo).encode() if cuerpo else None
            req = urllib.request.Request(url, datos, {"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=60))
            time.sleep(1.1)
            return r
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code not in (429, 500, 502, 503, 504):
                raise RuntimeError(f"HTTP {e.code}: {e.read()[:200]}")
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError):
            pass
        time.sleep(min(3 * (i + 1), 20))
    raise RuntimeError(f"sin respuesta tras {intentos} intentos: {url[:120]}")


def semillas_nivel1():
    """Semillas e incluidos de los dos corpus (busqueda/base.csv, generado por base.py)."""
    with open(RAIZ / "busqueda" / "base.csv", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def guardar(ruta, obj):
    ruta.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


def resolver(filas, dir_):
    """paper_id del corpus -> registro de Semantic Scholar (por arXiv; si no hay, por título exacto)."""
    ruta = dir_ / "semillas.json"
    res = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}
    con = [r for r in filas if ARXIV.search(r["enlace"]) and r["paper_id"] not in res]
    if con:
        ids = ["arXiv:" + ARXIV.search(r["enlace"])[1] for r in con]
        for r, x in zip(con, pedir(f"{API}/batch?fields={CAMPOS},referenceCount", {"ids": ids})):
            if x:
                res[r["paper_id"]] = x
        guardar(ruta, res)
    for r in filas:
        if r["paper_id"] in res:
            continue
        q = urllib.parse.urlencode({"query": r["titulo"], "fields": CAMPOS + ",referenceCount"})
        try:
            x = pedir(f"{API}/search/match?{q}")
        except RuntimeError as e:
            print("  sin respuesta al resolver:", r["paper_id"], e, flush=True)
            continue
        x = x["data"][0] if x and x.get("data") else None
        if x and norm(x["title"]) == norm(r["titulo"]):
            res[r["paper_id"]] = x
            guardar(ruta, res)
        else:
            print("  sin resolver:", r["paper_id"], "| lo más parecido:", x and x["title"], flush=True)
    return res


def aristas(sid, tipo, dir_):
    """Baja todas las páginas de /references o /citations de un paper."""
    ruta = dir_ / f"{sid}_{tipo}.json"
    if ruta.exists():
        return json.loads(ruta.read_text(encoding="utf-8"))
    clave = "citedPaper" if tipo == "references" else "citingPaper"
    out, off = [], 0
    while off is not None and off < LIMITE_API:
        lim = min(1000, LIMITE_API - 1 - off)
        if lim <= 0:
            break
        pag = dir_ / f"_pag_{sid}_{tipo}_{off}.json"  # página ya bajada: un fallo no obliga a empezar de cero
        d = json.loads(pag.read_text(encoding="utf-8")) if pag.exists() else pedir(
            f"{API}/{sid}/{tipo}?fields={CAMPOS}&limit={lim}&offset={off}")
        guardar(pag, d)
        out += [x[clave] for x in (d or {}).get("data") or [] if x.get(clave)]
        off = (d or {}).get("next")
    guardar(ruta, out)
    for pag in dir_.glob(f"_pag_{sid}_{tipo}_*.json"):
        pag.unlink()
    return out


def por_lotes(res, dir_):
    """Atajo contra el límite de uso: pide juntas las listas cortas. Solo guarda las que llegan completas."""
    for tipo, cuenta, tope, tam in (("references", "referenceCount", 400, 10), ("citations", "citationCount", 200, 10)):
        falta = [s for s in res.values() if (s.get(cuenta) or 0) <= tope
                 and not (dir_ / f"{s['paperId']}_{tipo}.json").exists()]
        campos = "paperId," + ",".join(f"{tipo}.{c}" for c in CAMPOS.split(","))
        for i in range(0, len(falta), tam):
            grupo = falta[i:i + tam]
            try:
                r = pedir(f"{API}/batch?fields={campos}", {"ids": [s["paperId"] for s in grupo]})
            except RuntimeError as e:
                print("  lote", tipo, i, e, flush=True)
                continue
            for s, x in zip(grupo, r):
                lista = (x or {}).get(tipo) or []
                if len(lista) >= (s.get(cuenta) or 0):
                    guardar(dir_ / f"{s['paperId']}_{tipo}.json", lista)
            print(f"lote {tipo} {i + len(grupo)}/{len(falta)}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nivel", type=int, default=1)
    ap.add_argument("--semillas", help="CSV con paper_id,titulo,enlace (niveles 2 en adelante)")
    a = ap.parse_args()
    if a.nivel > 1 and not a.semillas:
        sys.exit("Los niveles 2 en adelante necesitan --semillas")
    filas = (list(csv.DictReader(open(a.semillas, encoding="utf-8-sig"))) if a.semillas
             else semillas_nivel1())
    dir_ = RAIZ / "busqueda" / "crudo" / f"nivel{a.nivel}"
    dir_.mkdir(parents=True, exist_ok=True)
    res = resolver(filas, dir_)
    print(f"semillas: {len(filas)}, resueltas: {len(res)}", flush=True)
    por_lotes(res, dir_)
    resumen, fallos = [], 0
    # de menos a más citados, para que lo pesado quede al final
    for i, (pid, s) in enumerate(sorted(res.items(), key=lambda x: (x[1]["citationCount"], x[0])), 1):
        fila = {"paper_id": pid, "s2": s["paperId"], "citas_s2": s["citationCount"],
                "refs_s2": s.get("referenceCount"), "fecha": date.today().isoformat()}
        for tipo in ("references", "citations"):
            try:
                fila[tipo] = len(aristas(s["paperId"], tipo, dir_))
            except RuntimeError as e:
                fila[tipo], fallos = "ERROR", fallos + 1
                print("  ", pid, tipo, e, flush=True)
        resumen.append(fila)
        print(f"{i}/{len(res)} {pid} refs={fila['references']} citantes={fila['citations']}", flush=True)
    with open(RAIZ / "busqueda" / f"recoleccion_nivel{a.nivel}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(resumen[0]))
        w.writeheader()
        w.writerows(resumen)
    print("fallos:", fallos, "(volver a correr para reintentar)" if fallos else "", flush=True)


if __name__ == "__main__":
    main()
