"""Búsquedas dirigidas a las piezas 2 y 6. Las consultas viven en consultas_dirigidas.csv (única fuente).
Forma de cada consulta: (a | "b c") + (d | e): un grupo por idea, con sus sinónimos; deben cumplirse todos los grupos.

Uso:
    python busqueda/dirigidas.py --probar      # SIN conexión: simula las consultas sobre los artículos ya descargados
    python busqueda/dirigidas.py --contar      # solo pregunta cuántos resultados hay (1 pedido por consulta)
    python busqueda/dirigidas.py --ejecutar    # baja todos los resultados, los ordena y arma la lista por cribar

El conjunto sale de una condición exacta (no de un ranking del buscador), con fecha de corte. El orden lo calcula este
script con el texto guardado, así que la lista por cribar se puede reconstruir desde dirigidas_resultados.csv.gz."""
import csv
import gzip
import io
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

BUS = Path(__file__).resolve().parent
CORTE = "2026-12-26"
TOPE = 30        # artículos nuevos por consulta que se criban
MAXIMO = 5000    # si una consulta trae más, no se usa: hay que acotarla y registrarla con otro número
API = "https://api.semanticscholar.org/graph/v1/paper/search/bulk"


def consultas():
    with open(BUS / "consultas_dirigidas.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def grupos(q):
    return [[t.strip().strip('"') for t in g.strip("() ").split("|")] for g in q.split(" + ")]


def plano(t):
    return " " + re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip() + " "


def rx(termino):
    """Imita la reducción a raíz del buscador: admite plurales y -ed/-ing al final de cada palabra.
    Devuelve (raíz de la primera palabra, expresión); la raíz evita evaluar la expresión donde no puede calzar."""
    raices = [re.sub(r"(?:es|s|e)$", "", p) if len(p) > 4 else p for p in plano(termino).split()]
    return " " + raices[0], re.compile(" " + " ".join(r + r"(?:s|es|e|ed|ing|d)?" for r in raices) + "(?= )")


def esta(x, texto):
    return x[0] in texto and bool(x[1].search(texto))


def puntaje(gs, titulo, resumen):
    """0 si falta algún grupo; si no, 3 por término presente en el título y 1 en el resumen."""
    return _puntaje(gs, plano(titulo), plano(resumen))


def _puntaje(gs, t, r):
    total = 0
    for g in gs:
        s = sum(3 * esta(x, t) + esta(x, r) for x in g)
        if not s:
            return 0
        total += s
    return total


def compilar():
    return [(c, [[rx(t) for t in g] for g in grupos(c["consulta"])]) for c in consultas()]


def probar():
    import candidatos as K
    sem, papers, _, _ = K.juntar(1)
    base = {s["paperId"]: k for k, s in sem.items()}
    todos = {**{k: (p["title"], p.get("abstract")) for k, p in papers.items()}, **{s["paperId"]: (s["title"], s.get("abstract")) for s in sem.values()}}
    textos = [(k, plano(t), plano(r)) for k, (t, r) in todos.items()]
    print(len(todos), "artículos locales;", sum(len(r) > 2 for _, _, r in textos), "con resumen", flush=True)
    union = Counter()
    for c, gs in compilar():
        h = sorted(((_puntaje(gs, t, r), k) for k, t, r in textos), key=lambda x: (-x[0], x[1]))
        h = [k for s, k in h if s]
        union.update(h)
        print(f"\n{c['id']}: {len(h)} | de la base: {[base[k] for k in h if k in base]}")
        for k in h[:6]:
            print("    ", todos[k][0][:110])
    print("\nunión:", len(union))


def pedir(params):
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": "literature-review-script/1.0"})
    for i in range(8):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                raise
            time.sleep(5 * (i + 1))
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(5 * (i + 1))
    raise SystemExit("el buscador no respondió; vuelve a correr el script")


def params(c, campos):
    return {"query": c["consulta"], "publicationDateOrYear": f":{CORTE}", "sort": "paperId", "fields": campos}


def contar():
    for c in consultas():
        print(c["id"], pedir(params(c, "title"))["total"], flush=True)
        time.sleep(1.5)


def ejecutar():
    import candidatos as K
    ax, tit = K.conocidos()
    with open(BUS / "cribado" / "nivel1" / "decisiones.csv", encoding="utf-8") as f:
        antes = {r["s2"]: r["decision"] for r in csv.DictReader(f)}
    dir_ = BUS / "crudo" / "dirigidas"
    dir_.mkdir(parents=True, exist_ok=True)
    filas, lista, vistos = [], [], set()
    for c, gs in compilar():
        ruta = dir_ / f"{c['id']}.json"
        if not ruta.exists():
            p, datos = params(c, "title,abstract,year,publicationDate,externalIds"), []
            while True:
                r = pedir(p)
                if r["total"] > MAXIMO:
                    print(c["id"], r["total"], "resultados: demasiado amplia, no se usa", flush=True)
                    datos = None
                    break
                datos += r.get("data") or []
                if not r.get("token"):
                    break
                p["token"] = r["token"]
                time.sleep(1.5)
            if datos is None:
                continue
            ruta.write_text(json.dumps({"consulta": c["consulta"], "corte": CORTE, "bajado": time.strftime("%Y-%m-%d %H:%M"),
                                        "datos": datos}, ensure_ascii=False), encoding="utf-8")
        j = json.loads(ruta.read_text(encoding="utf-8"))
        if j["consulta"] != c["consulta"] or j["corte"] != CORTE:
            raise SystemExit(f"{c['id']} cambió después de ejecutarse: dale otro número")
        orden = sorted(j["datos"], key=lambda p: (-puntaje(gs, p["title"], p.get("abstract")), p["paperId"]))
        n = 0
        for i, p in enumerate(orden, 1):
            arx = (p.get("externalIds") or {}).get("ArXiv") or ""
            con = ax.get(arx) or tit.get(K.norm(p["title"]))
            est = "ya_conocido" if con else f"cribado_{antes[p['paperId']]}" if p["paperId"] in antes else \
                "repetido" if p["paperId"] in vistos else "por_cribar" if n < TOPE else "sobre_el_tope"
            if est == "por_cribar":
                n += 1
                vistos.add(p["paperId"])
                lista.append(p["paperId"])
            filas.append([c["id"], i, puntaje(gs, p["title"], p.get("abstract")), p["paperId"], arx, p["title"], est, con["paper_id"] if con else ""])
        print(c["id"], len(orden), dict(Counter(f[6] for f in filas if f[0] == c["id"])), flush=True)
    with open(BUS / "dirigidas_resultados.csv.gz", "wb") as g, gzip.GzipFile(filename="", mode="wb", fileobj=g, mtime=0) as z:
        t = io.StringIO()
        w = csv.writer(t, lineterminator="\n")
        w.writerow(["consulta", "orden", "puntaje", "s2", "arxiv", "titulo", "estado", "paper_id"])
        w.writerows(filas)
        z.write(t.getvalue().encode("utf-8"))
    print(len(lista), "por cribar")


if __name__ == "__main__":
    {"--probar": probar, "--contar": contar, "--ejecutar": ejecutar}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
