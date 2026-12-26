"""Auditoría ciega de los 172 papers con condiciones de 6 bits. Paso 1 (determinista, sin LLM).

1. Une los 79 paper_id de extraccion/ con los 93 exclusivos de sueno_vigilia/extraccion/.
2. Baja el texto completo a auditoria/papers/<paper_id>.txt (salta los que ya tienen >5000 caracteres).
   Fuentes: arXiv (PDF -> texto con PyMuPDF; si falla, HTML de arxiv.org/ar5iv), PDF directo del enlace
   (CVF, ISCA, IJCAI, PMLR, NeurIPS), Europe PMC fullTextXML (PMCID en el enlace o buscado por DOI) y,
   como último recurso, búsqueda del título exacto en la API de arXiv. No elude paywalls.
   Lo que quede con <3000 caracteres va a auditoria/sin_texto.csv.
3. Arma los paquetes ciegos auditoria/ciego/lote{1,2}_b{1,2,3}.json (sin bits, dudas, certeza, confusores,
   resultado ni notas) y verifica con assert que ninguna de esas claves se filtró.

Solo lee extraccion/, sueno_vigilia/ y corpus/; escribe únicamente en auditoria/.
Uso (desde la raíz del repo):  python auditoria/preparar_172.py [--solo-paquetes]
"""
import csv
import glob
import html
import json
import re
import sys
import time
from difflib import SequenceMatcher
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parent.parent
AUD = RAIZ / "auditoria"
PAPERS = AUD / "papers"
CIEGO = AUD / "ciego"
UA = {"User-Agent": "Mozilla/5.0 (compatible; academic-audit-script/1.0)"}
ARXIV = re.compile(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5}|[a-z\-]+(?:\.[A-Z]{2})?/\d{7})", re.I)
PMC = re.compile(r"PMC\d+")
DOI = re.compile(r"(10\.\d{4,9}/[^\s;,)]+)")
PROHIBIDAS = ("bits", "dudas", "certeza", "confusores", "resultado", "nota", "notas_generales", "magnitud")


# ----------------------------------------------------------------------------- lista de papers
def cargar_papers():
    gen = {Path(f).stem: f for f in sorted(glob.glob(str(RAIZ / "extraccion" / "*.json")))}
    sv = {Path(f).stem: f for f in sorted(glob.glob(str(RAIZ / "sueno_vigilia" / "extraccion" / "*.json")))}
    enlaces = {}
    for ruta in (RAIZ / "corpus" / "corpus.csv", RAIZ / "sueno_vigilia" / "corpus" / "corpus_sv.csv"):
        with open(ruta, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                enlaces.setdefault(r["paper_id"], r.get("enlace", ""))
    papers = []
    for lote, fuente in ((1, gen), (2, {k: v for k, v in sv.items() if k not in gen})):
        for pid, ruta in sorted(fuente.items()):
            with open(ruta, encoding="utf-8") as f:
                d = json.load(f)
            enl = enlaces.get(pid) or d.get("enlace", "")
            papers.append({"lote": lote, "pid": pid, "d": d, "enlace": enl, "enlace_json": d.get("enlace", "")})
    return papers


# ----------------------------------------------------------------------------- descarga
def get(url, ua=True, **kw):
    try:
        r = requests.get(url, headers=UA if ua else None, timeout=60, allow_redirects=True, **kw)
        return r if r.status_code == 200 else None
    except requests.RequestException:
        return None


def pdf_a_texto(contenido):
    import fitz  # PyMuPDF
    with fitz.open(stream=contenido, filetype="pdf") as doc:
        return "\n".join(p.get_text() for p in doc)


def html_a_texto(s):
    s = re.sub(r"(?is)<(script|style|nav|header|footer)[^>]*>.*?</\1>", " ", s)
    s = re.sub(r"(?i)<br\s*/?>|</(p|div|h\d|li|tr|caption|figcaption|section)>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t]+", " ", s)
    return re.sub(r"\n\s*\n+", "\n\n", s)


def bajar_pdf(url):
    r = get(url)
    if r is not None and r.content[:4] == b"%PDF":
        try:
            return pdf_a_texto(r.content)
        except Exception:
            return ""
    return ""


def desde_arxiv(aid):
    t = bajar_pdf(f"https://arxiv.org/pdf/{aid}")
    time.sleep(3)
    if len(t) > 3000:
        return t, "arXiv PDF"
    for url in (f"https://arxiv.org/html/{aid}", f"https://ar5iv.labs.arxiv.org/html/{aid}"):
        r = get(url)
        time.sleep(3)
        if r is not None and "<html" in r.text[:2000].lower():
            t = html_a_texto(r.text)
            if len(t) > 3000:
                return t, "arXiv HTML"
    return "", ""


def desde_pmc(pmcid):
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
    for _ in range(3):
        r = get(url) or get(url, ua=False)
        if r is not None and "<article" in r.text:
            t = re.sub(r"(?i)</(p|title|sec|caption|label|tr)>", "\n", r.text)
            t = html.unescape(re.sub(r"<[^>]+>", " ", t))
            return re.sub(r"[ \t]+", " ", t), "Europe PMC"
        time.sleep(5)
    return "", ""


def pmcid_por_doi(doi):
    r = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
            params={"query": f'DOI:"{doi}"', "format": "json", "resultType": "lite"})
    if r is None:
        return None
    for x in r.json().get("resultList", {}).get("result", []):
        if x.get("pmcid"):
            return x["pmcid"]
    return None


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def arxiv_por_titulo(titulo):
    q = norm(titulo)
    r = get("http://export.arxiv.org/api/query",
            params={"search_query": f'ti:"{q}"', "max_results": 5})
    time.sleep(3)
    if r is None:
        return None
    for ent in re.findall(r"(?s)<entry>(.*?)</entry>", r.text):
        t = re.search(r"(?s)<title>(.*?)</title>", ent)
        i = re.search(r"<id>https?://arxiv\.org/abs/([^<v]+)", ent)
        if t and i and SequenceMatcher(None, norm(t.group(1)), q).ratio() > 0.9:
            return i.group(1)
    return None


def pdf_directo(enlace):
    """Traduce el enlace de un proceedings a la URL del PDF."""
    url = enlace.split()[0]
    if url.lower().endswith(".pdf"):
        return url
    m = re.match(r"(https://proceedings\.neurips\.cc/.*?)/hash/([0-9a-f]+)-Abstract(-Conference)?\.html", url)
    if m:
        return f"{m.group(1)}/file/{m.group(2)}-Paper{m.group(3) or ''}.pdf"
    m = re.match(r"https://proceedings\.mlr\.press/(v\d+)/([^/.]+)\.html", url)
    if m:
        return f"https://proceedings.mlr.press/{m.group(1)}/{m.group(2)}/{m.group(2)}.pdf"
    return None


def bajar(p):
    txt = PAPERS / f"{p['pid']}.txt"
    if txt.exists() and len(txt.read_text(encoding="utf-8", errors="ignore")) > 5000:
        return "ya estaba"
    enlaces = " ".join([p["enlace"], p["enlace_json"]])
    intentos = []
    m = ARXIV.search(enlaces)
    if m:
        intentos.append(lambda: desde_arxiv(m.group(1)))
    url = pdf_directo(p["enlace"]) or pdf_directo(p["enlace_json"])
    if url:
        intentos.append(lambda: (bajar_pdf(url), "PDF directo"))
    pm = PMC.search(enlaces)
    if pm:
        intentos.append(lambda: desde_pmc(pm.group(0)))
    dm = DOI.search(enlaces)
    if dm:
        intentos.append(lambda: (lambda pc: desde_pmc(pc) if pc else ("", ""))(pmcid_por_doi(dm.group(1).rstrip("."))))
    if not m:
        intentos.append(lambda: (lambda a: desde_arxiv(a) if a else ("", ""))(arxiv_por_titulo(p["d"]["titulo"])))
    mejor = ("", "")
    for f in intentos:
        t, fuente = f()
        if len(t) > len(mejor[0]):
            mejor = (t, fuente)
        if len(t) > 5000:
            break
    if len(mejor[0]) > 3000:
        txt.write_text(mejor[0], encoding="utf-8")
        return mejor[1]
    return "SIN TEXTO"


# ----------------------------------------------------------------------------- paquetes ciegos
FRASE_PROHIBIDA = re.compile(
    r"\bbits?\b|\bpiezas?\b|r[uú]brica|one-hot\s*->|\bCE\s*->|v[eé]rtice|hipercubo|Hamming", re.I)


def limpiar(s):
    if not s:
        return ""
    s = re.sub(r"(?<![0-9A-Za-z])[01?]{6}(?![0-9A-Za-z])", "", s)
    # paréntesis o corchetes con lenguaje de codificación
    s = re.sub(r"\([^()]*\)", lambda m: "" if FRASE_PROHIBIDA.search(m.group(0)) else m.group(0), s)
    s = re.sub(r"\[[^\[\]]*\]", lambda m: "" if FRASE_PROHIBIDA.search(m.group(0)) else m.group(0), s)
    # cláusulas (separadas por ; . —) que mencionen bits, piezas, rúbrica, etc.
    partes = re.split(r"(?<=[;.])\s+|\s+—\s+", s)
    s = " ".join(x for x in partes if not FRASE_PROHIBIDA.search(x))
    s = re.sub(r"\s{2,}", " ", s).strip(" ;,")
    return s


SECCIONES = ["method", "approach", "architecture", "latent", "world model", "objective", "loss",
             "implementation", "quantiz", "discret", "tokeniz", "model", "training"]
UBIC = [
    (re.compile(r"(?:Tabla|Table|Tab\.)\s*([A-Z]?\d+[a-z]?)", re.I), lambda n: [rf"(?:Table|TABLE|Tab\.)\s*{re.escape(n)}\b"]),
    (re.compile(r"(?:Figura|Figure|Fig\.)\s*([A-Z]?\d+[a-z]?)", re.I), lambda n: [rf"(?:Figure|FIGURE|Fig\.)\s*{re.escape(n)}\b"]),
    (re.compile(r"(?:Secci[oó]n|Section|Sec\.|§)\s*([A-Z]?\d+(?:\.\d+)*)", re.I), lambda n: [rf"^\s*{re.escape(n)}\.?\s+[A-Z]"]),
    (re.compile(r"(?:Ap[eé]ndice|Appendix)\s*([A-Z](?:\.\d+)*)?", re.I), lambda n: [r"^\s*(?:Appendix|APPENDIX)\b" if not n else rf"^\s*{re.escape(n)}\.?\s+[A-Z]"]),
]


def ventana(lineas, i, radio=25, tope=1400):
    """±radio líneas alrededor de la línea i; si eso da menos de `tope` caracteres (líneas cortas de tablas),
    se amplía simétricamente hasta `tope`; si da más, se recorta centrado en la línea i."""
    a, b = max(0, i - radio), min(len(lineas), i + radio + 1)
    while len("\n".join(lineas[a:b])) < tope and (a > 0 or b < len(lineas)):
        a, b = max(0, a - 1), min(len(lineas), b + 1)
    t = "\n".join(lineas[a:b])
    if len(t) > tope:
        centro = len("\n".join(lineas[a:i]))
        ini = max(0, centro - tope // 2)
        t = t[ini:ini + tope]
    return t


def extracto(texto, ubicaciones, tope_total=4600):
    lineas = [l.rstrip() for l in texto.splitlines()]
    lineas = [l for l in lineas if l.strip()]
    plano = "\n".join(lineas)
    trozos = []
    # 1. Abstract
    m = re.search(r"(?i)\babstract\b", plano[: max(6000, len(plano) // 5)])
    ini = m.start() if m else 0
    trozos.append("[ABSTRACT]\n" + plano[ini:ini + 1100])
    # 2. Ubicaciones citadas (±25 líneas)
    objetivos = []
    for u in ubicaciones:
        for rx, patrones in UBIC:
            for n in rx.findall(u or ""):
                clave = (rx.pattern[:8], n)
                if clave not in [o[0] for o in objetivos]:
                    objetivos.append((clave, patrones(n), f"{rx.pattern[3:9]} {n}".strip()))
    usadas = set()
    presupuesto_ub = max(600, min(1400, 2600 // max(1, len(objetivos))))
    for clave, pats, etiqueta in objetivos[:6]:
        hallado = None
        for pat in pats:
            rx = re.compile(pat)
            idx = [i for i, l in enumerate(lineas) if rx.search(l)]
            # preferir la leyenda (línea que empieza con «Table N»/«Figure N»), si no la primera mención
            leyenda = [i for i in idx if re.match(pat + r"\s*[:.|]", lineas[i].strip())]
            capt = [i for i in idx if rx.match(lineas[i].strip())]
            elegido = (leyenda or capt or idx or [None])[0]
            if elegido is not None and elegido not in usadas:
                hallado = elegido
                break
        if hallado is not None:
            usadas.add(hallado)
            trozos.append(f"[UBICACIÓN «{lineas[hallado].strip()[:60]}» ±25 líneas]\n" + ventana(lineas, hallado, tope=presupuesto_ub))
    # 3. Secciones de método
    restante = tope_total - sum(len(t) for t in trozos)
    vistos = 0
    for kw in SECCIONES:
        if restante < 500 or vistos >= 4:
            break
        for i, l in enumerate(lineas):
            s = l.strip()
            numerada = re.match(r"^(\d+(\.\d+)*\.?|[A-Z]\.\d+(\.\d+)*\.?)\s+[A-Z]", s) and len(s.split()) <= 9
            corta = re.match(r"^[A-Z]", s) and len(s.split()) <= 5 and len(s) < 45
            if 3 < len(s) < 70 and kw in s.lower() and (numerada or corta) \
                    and not re.match(r"(?i)(fig|figure|table|tab)\b", s) \
                    and not re.search(r"[-.,;:]$", s) and i > len(lineas) * 0.03:
                if i in usadas:
                    continue
                usadas.add(i)
                frag = "\n".join(lineas[i:i + 40])[: min(900, restante)]
                trozos.append(f"[SECCIÓN «{s[:60]}»]\n" + frag)
                restante -= len(frag)
                vistos += 1
                break
    return "\n\n".join(compactar(t) for t in trozos)


def compactar(t, ancho=170):
    """Une líneas cortas (celdas de tablas extraídas del PDF) con « ¦ » para que el paquete pese menos."""
    out = []
    for l in t.splitlines():
        if out and not l.startswith("[") and not out[-1].startswith("[") and len(out[-1]) + len(l) < ancho:
            out[-1] += " ¦ " + l.strip()
        else:
            out.append(l.strip())
    return "\n".join(out)


def armar_paquetes(papers, estado):
    CIEGO.mkdir(parents=True, exist_ok=True)
    for f in CIEGO.glob("*.json"):
        f.unlink()
    for lote in (1, 2):
        con_texto = [p for p in papers if p["lote"] == lote and estado[p["pid"]] != "SIN TEXTO"]
        n = len(con_texto)
        cortes = [0, round(n / 3), round(2 * n / 3), n]
        for k in range(3):
            bloque = []
            for p in con_texto[cortes[k]:cortes[k + 1]]:
                d = p["d"]
                comps = [x for x in d["comparaciones"] if x.get("eje") == "piezas"]
                conds = []
                for c in d["condiciones"]:
                    ctx = []
                    for x in d["comparaciones"]:
                        for lado in ("a", "b"):
                            if x[lado] == c["id"]:
                                t = limpiar(x.get(f"contexto_{lado}", ""))
                                if t and t not in ctx:
                                    ctx.append(t)
                    conds.append({"id": c["id"], "locus": c["locus"],
                                  "descripcion_neutra": limpiar(c["descripcion"]),
                                  "contextos_en_comparaciones": ctx[:6]})
                texto = (PAPERS / f"{p['pid']}.txt").read_text(encoding="utf-8", errors="ignore")
                ext = extracto(texto, [x.get("ubicacion", "") for x in comps])
                bloque.append({
                    "paper_id": p["pid"], "titulo": d["titulo"],
                    "ruta_txt_completo": f"auditoria/papers/{p['pid']}.txt",
                    "condiciones": conds,
                    "comparaciones_piezas": [{k2: x.get(k2, "") for k2 in
                                              ("id", "a", "b", "tarea", "metrica", "ubicacion", "valor_a", "valor_b")}
                                             for x in comps],
                    # lista de líneas para que el archivo se pueda leer por rangos
                    "extracto_relevante": ext.splitlines(),
                })
            ruta = CIEGO / f"lote{lote}_b{k + 1}.json"
            with open(ruta, "w", encoding="utf-8") as f:
                json.dump(bloque, f, ensure_ascii=False, indent=1)
            print(f"{ruta.name}: {len(bloque)} papers, {sum(len(b['condiciones']) for b in bloque)} condiciones")
    verificar_ciego()


def claves(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from claves(v)
    elif isinstance(o, list):
        for v in o:
            yield from claves(v)


def verificar_ciego():
    for ruta in CIEGO.glob("*.json"):
        bruto = ruta.read_text(encoding="utf-8")
        for k in ("bits", "dudas", "certeza", "confusores"):
            assert f'"{k}"' not in bruto, f"{ruta.name} contiene la clave {k}"
        fugas = set(claves(json.loads(bruto))) & set(PROHIBIDAS)
        assert not fugas, f"{ruta.name} contiene {fugas}"
        for p in json.loads(bruto):
            for c in p["condiciones"]:
                for t in [c["descripcion_neutra"]] + c["contextos_en_comparaciones"]:
                    assert not re.search(r"(?<![0-9A-Za-z])[01?]{6}(?![0-9A-Za-z])", t), (c["id"], t)
    print("assert OK: ningún paquete ciego contiene bits, dudas, certeza ni confusores")


# ----------------------------------------------------------------------------- main
def main():
    PAPERS.mkdir(parents=True, exist_ok=True)
    papers = cargar_papers()
    assert len(papers) == 172, len(papers)
    print(f"Papers: {len(papers)} ({sum(p['lote'] == 1 for p in papers)} generales + "
          f"{sum(p['lote'] == 2 for p in papers)} SV) · condiciones: {sum(len(p['d']['condiciones']) for p in papers)}")
    estado = {}
    log = AUD / "descarga_log.csv"
    previos = {}
    if log.exists():
        with open(log, encoding="utf-8") as f:
            previos = {r["paper_id"]: r for r in csv.DictReader(f)}
    for p in papers:
        if "--solo-paquetes" in sys.argv:
            t = PAPERS / f"{p['pid']}.txt"
            estado[p["pid"]] = "ya estaba" if t.exists() and t.stat().st_size > 3000 else "SIN TEXTO"
            continue
        e = bajar(p)
        if e == "ya estaba" and p["pid"] in previos:
            e = previos[p["pid"]]["fuente"]
        estado[p["pid"]] = e
        print(f"  {p['pid']}: {e}", flush=True)
        # checkpoint: log reescrito tras cada paper
        filas = [{"paper_id": q["pid"], "lote": q["lote"], "fuente": estado[q["pid"]],
                  "caracteres": len((PAPERS / f"{q['pid']}.txt").read_text(encoding="utf-8", errors="ignore"))
                  if (PAPERS / f"{q['pid']}.txt").exists() else 0} for q in papers if q["pid"] in estado]
        with open(log, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["paper_id", "lote", "fuente", "caracteres"])
            w.writeheader()
            w.writerows(filas)
    sin = [p for p in papers if estado[p["pid"]] == "SIN TEXTO"]
    with open(AUD / "sin_texto.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["paper_id", "lote", "enlace", "n_condiciones", "motivo"])
        for p in sin:
            w.writerow([p["pid"], p["lote"], p["enlace"] or p["enlace_json"], len(p["d"]["condiciones"]),
                        "no se obtuvo texto completo >3000 caracteres de fuentes abiertas"])
    print(f"Con texto: {len(papers) - len(sin)} · sin texto: {len(sin)}")
    armar_paquetes(papers, estado)


if __name__ == "__main__":
    main()
