"""Auditoría ciega de los 172 papers. Paso 3 (determinista, sin LLM).

Une auditoria/respuestas/lote*_out.json, los compara con los JSON originales (extraccion/ y los 93 exclusivos
de sueno_vigilia/extraccion/), calcula acuerdo y κ de Cohen por bit y reconstruye el hipercubo con la MISMA
función construir() de hipercubo/construir.py (importada sin modificarla; las salidas van a auditoria/).

Salidas:
  auditoria/comparacion_531_condiciones.csv
  auditoria/comparacion_certeza.csv
  auditoria/discrepancias_priorizadas.csv
  auditoria/hipercubos/<escenario>/            (condiciones.csv, contrastes.csv, vertices_cobertura.csv, png)
  ../../Posterior/auditoria_independiente_172.md
Uso (desde la raíz del repo):  python auditoria/evaluar_172.py
"""
import contextlib
import copy
import csv
import glob
import importlib.util
import io
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True  # no dejar __pycache__ dentro de hipercubo/
RAIZ = Path(__file__).resolve().parent.parent
AUD = RAIZ / "auditoria"
RESP = AUD / "respuestas"
POSTERIOR = RAIZ.parent.parent / "Posterior"
SALIDA_MD = POSTERIOR / "auditoria_independiente_172.md"
PIEZAS = ["Capacidad", "Geometría", "Pérdida", "Modos", "Redondeo", "Identidad exacta"]
CANDIDATOS = ["imani2018", "nakhaei2026temporal", "caron2020swav", "scannell2025dcwm", "hewitt2020mws",
              "wang2024comparativestudyspeech", "czech2021mcgs"]
BITS_OK = re.compile(r"^[01?]{6}$")

spec = importlib.util.spec_from_file_location("construir_orig", RAIZ / "hipercubo" / "construir.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)


# ----------------------------------------------------------------------------- carga
def originales():
    gen = {Path(f).stem: f for f in sorted(glob.glob(str(RAIZ / "extraccion" / "*.json")))}
    sv = {Path(f).stem: f for f in sorted(glob.glob(str(RAIZ / "sueno_vigilia" / "extraccion" / "*.json")))}
    out = {}
    for lote, fuente in ((1, gen), (2, {k: v for k, v in sv.items() if k not in gen})):
        for pid, ruta in fuente.items():
            with open(ruta, encoding="utf-8") as f:
                out[pid] = (lote, json.load(f))
    return out


def respuestas():
    """paper_id -> {'cond': {id: (bits, evidencia)}, 'comp': {id: (certeza, confusores)}}"""
    rev, problemas = {}, []
    for ruta in sorted(RESP.glob("lote*_out.json")):
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
        if isinstance(datos, dict):
            datos = datos.get("papers", list(datos.values()))
        for p in datos:
            pid = p["paper_id"]
            r = rev.setdefault(pid, {"cond": {}, "comp": {}, "archivo": ruta.name})
            for c in p.get("condiciones", []):
                b = str(c.get("bits_revisor", "")).strip()
                if not BITS_OK.match(b):
                    problemas.append(f"{pid}/{c.get('id')}: bits_revisor inválido «{b}»")
                    continue
                r["cond"][c["id"]] = (b, c.get("evidencia_breve", ""))
            for x in p.get("comparaciones_piezas", p.get("comparaciones", [])):
                cz = str(x.get("certeza_revisor", "")).strip().lower()
                if cz not in ("establecido", "sugerido"):
                    problemas.append(f"{pid}/{x.get('id')}: certeza_revisor inválida «{cz}»")
                    continue
                r["comp"][x["id"]] = (cz, x.get("confusores_revisor", ""))
    return rev, problemas


# ----------------------------------------------------------------------------- estadística
def kappa(pares, clases):
    n = len(pares)
    if n == 0:
        return None
    po = sum(a == b for a, b in pares) / n
    ca, cb = Counter(a for a, _ in pares), Counter(b for _, b in pares)
    pe = sum(ca[k] * cb[k] for k in clases) / n ** 2
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def fmt(x, pct=False):
    if x is None:
        return "—"
    return f"{100 * x:.1f}%" if pct else f"{x:.2f}"


# ----------------------------------------------------------------------------- hipercubos
def correr_construir(nombre, docs):
    """Escribe los JSON del escenario y corre construir.construir() tal cual, con salida en auditoria/."""
    ent = AUD / "_entradas" / nombre
    sal = AUD / "hipercubos" / nombre
    for d in (ent, sal):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    for d in docs:
        with open(ent / f"{d['paper_id']}.json", "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
    C.ENTRADAS, C.SALIDA = [ent], sal
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C.construir()
    (sal / "resumen_consola.txt").write_text(buf.getvalue(), encoding="utf-8")
    leer = lambda n: list(csv.DictReader(open(sal / n, encoding="utf-8")))
    return {"contr": leer("contrastes.csv"), "vert": leer("vertices_cobertura.csv"),
            "cond": leer("condiciones.csv"), "consola": buf.getvalue()}


def doc_revisor(d, r, bits=True, certeza=True):
    """Copia del JSON original con bits y/o certeza del revisor ciego. Las condiciones sin respuesta quedan '??????'."""
    d2 = copy.deepcopy(d)
    for c in d2["condiciones"]:
        if bits:
            c["bits"] = r["cond"].get(c["id"], ("??????", ""))[0]
    for x in d2["comparaciones"]:
        if x["eje"] == "piezas" and certeza:
            x["certeza"] = r["comp"].get(x["id"], ("sugerido", ""))[0]
    return d2


def macro(h):
    est = {v["bits"]: v["evidencia"] for v in h["vert"]}
    patron = lambda v: v[0] == "0" and v[5] == "1"
    vacios = [v for v, e in est.items() if e == "ninguna"]
    contr_p = [f for f in h["contr"] if f["eje"] == "piezas"]
    directas = {f["arista"] for f in contr_p if f["arista"]}
    limpias = {f["arista"] for f in contr_p if f["limpia"] == "sí"}
    pieza = lambda a: next(i for i in range(6) if a[i] != a[7 + i]) + 1
    return {
        "papers": len({f["paper_id"] for f in h["cond"]}), "condiciones": len(h["cond"]),
        "ambiguas": sum(f["ambigua"] == "sí" for f in h["cond"]),
        "comp_piezas": len(contr_p),
        "firmes": sum(e == "firme" for e in est.values()), "solo_ambigua": sum(e == "ambigua" for e in est.values()),
        "vacios": len(vacios), "vacios_0____1": sum(map(patron, vacios)),
        "total_0____1_firmes": sum(patron(v) and e == "firme" for v, e in est.items()),
        "aristas_directas": len(directas), "aristas_limpias": len(limpias),
        "contrastes_limpios": sum(f["limpia"] == "sí" for f in contr_p),
        "aristas_limpias_p6": sum(pieza(a) == 6 for a in limpias),
        "contrastes_limpios_p6": sum(f["limpia"] == "sí" and f["bits_cambian"] == "6" for f in contr_p),
        "posibles": sum(f["posible_arista"] == "sí" for f in contr_p),
        "solo_confusores": sum(f["solo_confusores"] == "sí" for f in contr_p),
        "lista_limpias": sorted(limpias), "lista_firmes": sorted(v for v, e in est.items() if e == "firme"),
        "estado": est,
    }


# ----------------------------------------------------------------------------- main
def main():
    orig = originales()
    rev, problemas = respuestas()
    lote_de = {pid: l for pid, (l, _) in orig.items()}
    sin_texto = set()
    if (AUD / "sin_texto.csv").exists():
        sin_texto = {r["paper_id"] for r in csv.DictReader(open(AUD / "sin_texto.csv", encoding="utf-8"))}
    recod = {pid for pid in orig if pid in rev and rev[pid]["cond"]}

    # ---- tabla de 531 condiciones
    filas = []
    for pid in sorted(orig, key=lambda p: (lote_de[p], p)):
        lote, d = orig[pid]
        for c in d["condiciones"]:
            rb, ev = rev.get(pid, {"cond": {}})["cond"].get(c["id"], ("", ""))
            dif = [str(i + 1) for i in range(6) if rb and c["bits"][i] != rb[i]]
            filas.append({
                "corpus": "general" if lote == 1 else "sueno_vigilia", "paper_id": pid, "condicion_id": c["id"],
                "locus": c["locus"], "bits_original": c["bits"], "bits_revisor": rb,
                "recodificada": "sí" if rb else "no", "texto_completo": "no" if pid in sin_texto else "sí",
                "coincide_exacto": ("sí" if rb == c["bits"] else "no") if rb else "",
                "bits_discrepantes": ";".join(dif), "evidencia_revisor": ev,
                "dudas_original": " | ".join(f"{k}: {v}" for k, v in (c.get("dudas") or {}).items()),
                "descripcion": c["descripcion"],
            })
    with open(AUD / "comparacion_531_condiciones.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)

    # ---- certeza de comparaciones
    fc = []
    for pid in sorted(recod):
        for x in orig[pid][1]["comparaciones"]:
            if x["eje"] != "piezas":
                continue
            cz, cf = rev[pid]["comp"].get(x["id"], ("", ""))
            fc.append({"corpus": "general" if lote_de[pid] == 1 else "sueno_vigilia", "paper_id": pid,
                       "comparacion_id": x["id"], "certeza_original": x["certeza"], "certeza_revisor": cz,
                       "coincide": ("sí" if cz == x["certeza"] else "no") if cz else "",
                       "confusores_original": " | ".join(x.get("confusores", [])), "confusores_revisor": cf})
    with open(AUD / "comparacion_certeza.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(fc[0]) if fc else ["paper_id"])
        w.writeheader()
        w.writerows(fc)

    # ---- acuerdo y κ
    def stats(sub):
        sub = [r for r in sub if r["recodificada"] == "sí"]
        out = {"n": len(sub), "exacto": sum(r["coincide_exacto"] == "sí" for r in sub) / len(sub) if sub else None,
               "bits": []}
        for i in range(6):
            p3 = [(r["bits_original"][i], r["bits_revisor"][i]) for r in sub]
            p2 = [(a, b) for a, b in p3 if a != "?" and b != "?"]
            out["bits"].append({
                "acuerdo3": sum(a == b for a, b in p3) / len(p3) if p3 else None, "k3": kappa(p3, "01?"),
                "n2": len(p2), "acuerdo2": sum(a == b for a, b in p2) / len(p2) if p2 else None,
                "k2": kappa(p2, "01"),
                "o?": sum(a == "?" for a, _ in p3), "r?": sum(b == "?" for _, b in p3),
                "o1": sum(a == "1" for a, _ in p3), "r1": sum(b == "1" for _, b in p3),
            })
        return out
    grupos = {"Corpus general [79]": [r for r in filas if r["corpus"] == "general"],
              "Sueño-vigilia [93]": [r for r in filas if r["corpus"] == "sueno_vigilia"],
              "Unión [172]": filas}
    S = {g: stats(v) for g, v in grupos.items()}
    cz_pares = [(r["certeza_original"], r["certeza_revisor"]) for r in fc if r["certeza_revisor"]]

    # ---- hipercubos (misma función construir())
    docs_o = {pid: d for pid, (_, d) in orig.items()}
    docs_r = {pid: doc_revisor(docs_o[pid], rev[pid]) for pid in recod}
    esc = {}
    for nombre, ids in (("general", [p for p in orig if lote_de[p] == 1]),
                        ("sueno_vigilia", [p for p in orig if lote_de[p] == 2]),
                        ("union", list(orig))):
        esc[f"orig_{nombre}_completo"] = macro(correr_construir(f"orig_{nombre}_completo", [docs_o[p] for p in ids]))
        sub = [p for p in ids if p in recod]
        H_o = correr_construir(f"orig_{nombre}_recodificados", [docs_o[p] for p in sub])
        H_r = correr_construir(f"revisor_{nombre}", [docs_r[p] for p in sub])
        esc[f"orig_{nombre}_recodificados"], esc[f"revisor_{nombre}"] = macro(H_o), macro(H_r)
        if nombre == "union":
            HO, HR = H_o, H_r
            esc["sens_bits_rev"] = macro(correr_construir("sens_bits_revisor_certeza_original",
                                                          [doc_revisor(docs_o[p], rev[p], certeza=False) for p in sub]))
            esc["sens_cert_rev"] = macro(correr_construir("sens_bits_original_certeza_revisor",
                                                          [doc_revisor(docs_o[p], rev[p], bits=False) for p in sub]))

    # ---- discrepancias priorizadas (sobre la unión recodificada)
    co = {(f["paper_id"], f["comparacion_id"]): f for f in HO["contr"]}
    cr = {(f["paper_id"], f["comparacion_id"]): f for f in HR["contr"]}
    cond_disc = {(r["paper_id"], r["condicion_id"]): r for r in filas if r["coincide_exacto"] == "no"}
    prio = {}
    efectos = defaultdict(list)
    for k, fo in co.items():
        if fo["eje"] != "piezas" or k not in cr:
            continue
        fr = cr[k]
        d1o = fo["dist_exacta"] == "sí" and fo["dist_min"] == "1"
        d1r = fr["dist_exacta"] == "sí" and fr["dist_min"] == "1"
        if fo["limpia"] == fr["limpia"] and d1o == d1r and fo["arista"] == fr["arista"]:
            continue
        if fo["limpia"] != fr["limpia"]:
            ef = f"{k[1]}: arista limpia {'DESTRUIDA' if fo['limpia'] == 'sí' else 'CREADA'} " \
                 f"({fo['arista'] or fo['bits_a'] + '/' + fo['bits_b']} → {fr['arista'] or fr['bits_a'] + '/' + fr['bits_b']})"
        elif d1o != d1r:
            ef = f"{k[1]}: contraste a distancia 1 {'perdido' if d1o else 'ganado'} " \
                 f"({fo['bits_a']}/{fo['bits_b']} → {fr['bits_a']}/{fr['bits_b']})"
        else:
            ef = f"{k[1]}: arista cambia de {fo['arista']} a {fr['arista']}"
        culpables = [(k[0], fo[l]) for l in ("a", "b") if (k[0], fo[l]) in cond_disc]
        if fo["certeza"] != fr["certeza"]:
            culpables.append((k[0], k[1]))  # la certeza también cambió
            ef += f" [certeza {fo['certeza']} → {fr['certeza']}]"
        for c in culpables:
            prio[c] = 1
            efectos[c].append(ef)
    eo, er = macro(HO)["estado"], macro(HR)["estado"]
    cambiados = [v for v in eo if v[0] == "0" and v[5] == "1" and eo[v] != er[v]]
    for key, r in cond_disc.items():
        if key in prio:
            continue
        vo, vr = set(C.compatibles(r["bits_original"])), set(C.compatibles(r["bits_revisor"]))
        toca = [v for v in cambiados if v in vo | vr]
        if toca:
            prio[key] = 2
            efectos[key] += [f"vértice {v}: {eo[v]} → {er[v]}" for v in toca]
        else:
            prio[key] = 3
    fd = []
    certezas = {(r["paper_id"], r["comparacion_id"]): r for r in fc}
    for key, p in prio.items():
        if key in cond_disc:
            r = cond_disc[key]
            fd.append({"prioridad": p, "tipo": "condición", "paper_id": key[0], "id": key[1],
                       "original": r["bits_original"], "revisor_ciego": r["bits_revisor"],
                       "bits_discrepantes": r["bits_discrepantes"], "efecto": " ; ".join(efectos[key]),
                       "cita_revisor": r["evidencia_revisor"], "justificacion_original": r["dudas_original"],
                       "descripcion": r["descripcion"]})
        else:
            r = certezas.get(key, {})
            fd.append({"prioridad": p, "tipo": "certeza", "paper_id": key[0], "id": key[1],
                       "original": r.get("certeza_original", ""), "revisor_ciego": r.get("certeza_revisor", ""),
                       "bits_discrepantes": "", "efecto": " ; ".join(efectos[key]),
                       "cita_revisor": r.get("confusores_revisor", ""),
                       "justificacion_original": r.get("confusores_original", ""), "descripcion": ""})
    fd.sort(key=lambda x: (x["prioridad"], -len(x["efecto"].split(" ; ")) if x["efecto"] else 0, x["paper_id"], x["id"]))
    campos = ["prioridad", "tipo", "paper_id", "id", "original", "revisor_ciego", "bits_discrepantes", "efecto",
              "cita_revisor", "justificacion_original", "descripcion"]
    with open(AUD / "discrepancias_priorizadas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(fd)

    # ---- verificación de aristas limpias originales y candidatos
    limpias_o = [f for f in HO["contr"] if f["limpia"] == "sí"]
    candidatos = [f for f in HO["contr"] if f["paper_id"] in CANDIDATOS and f["eje"] == "piezas"]

    nuevas = []
    lo = {f["arista"] for f in HO["contr"] if f["limpia"] == "sí"}
    for k, fr in cr.items():
        if fr["limpia"] == "sí" and fr["arista"] not in lo:
            fo = co[k]
            causa = []
            if (fo["bits_a"], fo["bits_b"]) != (fr["bits_a"], fr["bits_b"]):
                causa.append("bits")
            if fo["certeza"] != fr["certeza"]:
                causa.append("certeza")
            nuevas.append((fr["arista"], fo, fr, "+".join(causa)))
    nuevas.sort(key=lambda t: (t[0], t[1]["comparacion_id"]))
    firmes_o = [r for r in filas if r["recodificada"] == "sí" and "?" not in r["bits_original"]]
    extra = {"nuevas": nuevas, "firmes_o": firmes_o}
    reporte(orig, recod, sin_texto, problemas, S, cz_pares, esc, fd, limpias_o, candidatos, cr, co, filas, extra)
    print(f"Recodificados: {len(recod)}/172 papers · {sum(r['recodificada'] == 'sí' for r in filas)}/{len(filas)} condiciones")
    print(f"Problemas de formato: {len(problemas)} · discrepancias: {len(fd)} "
          f"(P1 {sum(x['prioridad'] == 1 for x in fd)}, P2 {sum(x['prioridad'] == 2 for x in fd)}, P3 {sum(x['prioridad'] == 3 for x in fd)})")


def reporte(orig, recod, sin_texto, problemas, S, cz_pares, esc, fd, limpias_o, candidatos, cr, co, filas, extra):
    L = []
    a = L.append
    n_cond = len(filas)
    n_rec = sum(r["recodificada"] == "sí" for r in filas)
    a("# Auditoría independiente y ciega de los 172 artículos (531 condiciones)\n")
    a("Generado por `compositional_hipercube/compositional_hipercube/auditoria/evaluar_172.py` (determinista). "
      "Re-codificación ciega hecha por 2 subagentes que solo vieron `rubrica/rubrica.md`, los paquetes "
      "`auditoria/ciego/*.json` (sin bits, dudas, certeza, confusores ni resultado) y los textos en `auditoria/papers/`. "
      "El grafo se reconstruye con la misma función `construir()` de `hipercubo/construir.py`, sin modificarla.\n")
    a("## 1. Cobertura\n")
    por_lote = lambda l, s: sum(1 for p in s if orig[p][0] == l)
    con_texto = [p for p in orig if p not in sin_texto]
    a("| | Corpus general | Sueño-vigilia | Unión |\n|---|---:|---:|---:|")
    a(f"| Papers | {por_lote(1, orig)} | {por_lote(2, orig)} | {len(orig)} |")
    a(f"| Papers con texto completo descargado | {por_lote(1, con_texto)} | {por_lote(2, con_texto)} | {len(con_texto)} |")
    a(f"| Papers re-codificados a ciegas | {por_lote(1, recod)} | {por_lote(2, recod)} | {len(recod)} |")
    cl = lambda c, k=None: sum(1 for r in filas if (k is None or r["corpus"] == k) and (c is None or r["recodificada"] == c))
    a(f"| Condiciones | {cl(None, 'general')} | {cl(None, 'sueno_vigilia')} | {n_cond} |")
    a(f"| Condiciones re-codificadas | {cl('sí', 'general')} | {cl('sí', 'sueno_vigilia')} | {n_rec} |\n")
    if sin_texto:
        a(f"Sin texto completo (fuera del denominador; ver `auditoria/sin_texto.csv`): {', '.join(sorted(sin_texto))}.\n")
    if problemas:
        a(f"Respuestas con formato inválido descartadas: {len(problemas)} ({'; '.join(problemas[:8])}{' …' if len(problemas) > 8 else ''}).\n")

    a("## 2. Acuerdo global y κ de Cohen por pieza\n")
    a("| Grupo | Condiciones comparadas | Coincidencia exacta del vector de 6 caracteres |\n|---|---:|---:|")
    for g, s in S.items():
        a(f"| {g} | {s['n']} | {fmt(s['exacto'], True)} |")
    a("")
    for g, s in S.items():
        a(f"**{g}**\n")
        a("| Bit | Acuerdo (0/1/?) | κ 3 clases | n ambos deciden | Acuerdo 0 vs 1 | κ binario | `1` orig / rev | `?` orig / rev |")
        a("|---|---:|---:|---:|---:|---:|---:|---:|")
        for i, b in enumerate(s["bits"]):
            a(f"| {i + 1} {PIEZAS[i]} | {fmt(b['acuerdo3'], True)} | {fmt(b['k3'])} | {b['n2']} | "
              f"{fmt(b['acuerdo2'], True)} | {fmt(b['k2'])} | {b['o1']} / {b['r1']} | {b['o?']} / {b['r?']} |")
        a("")
    if cz_pares:
        ac = sum(x == y for x, y in cz_pares) / len(cz_pares)
        ct = Counter(cz_pares)
        a(f"**Certeza de las comparaciones de piezas** ({len(cz_pares)} comparadas): acuerdo {fmt(ac, True)}, "
          f"κ = {fmt(kappa(cz_pares, ['establecido', 'sugerido']))}. "
          f"Establecido→sugerido: {ct[('establecido', 'sugerido')]}; sugerido→establecido: {ct[('sugerido', 'establecido')]}.\n")

    fo_ = extra["firmes_o"]
    if fo_:
        ex = sum(r["coincide_exacto"] == "sí" for r in fo_) / len(fo_)
        rq = sum("?" in r["bits_revisor"] for r in fo_)
        a(f"**Solo condiciones que el original codificó sin «?»** ({len(fo_)}): coincidencia exacta {fmt(ex, True)}; "
          f"el revisor puso «?» en {rq} de ellas. El grueso de la discrepancia restante viene de los «?» del original "
          f"que el revisor resolvió ({sum('?' in r['bits_original'] for r in filas)} condiciones con «?» en el original, "
          f"{sum('?' in r['bits_revisor'] for r in filas)} en el revisor).\n")
    a("## 3. Nivel macro: hipercubo original vs. re-codificado a ciegas\n")
    a("«Original (recodificados)» usa solo los papers que el revisor también codificó, para comparar sobre la misma base. "
      "Unión = 79 JSON de `extraccion/` + 93 exclusivos de `sueno_vigilia/extraccion/` (para los 8 papers repetidos manda la "
      "versión de `extraccion/`, la que se re-codificó; por eso puede diferir levemente de `sueno_vigilia/cruce/hipercubo_union`).\n")
    filas_macro = [("Papers", "papers"), ("Condiciones", "condiciones"), ("Condiciones con «?»", "ambiguas"),
                   ("Comparaciones de piezas", "comp_piezas"), ("Vértices con evidencia firme", "firmes"),
                   ("Vértices solo ambiguos", "solo_ambigua"), ("Vértices vacíos", "vacios"),
                   ("…de ellos con patrón `0????1`", "vacios_0____1"), ("Vértices `0????1` firmes (de 16)", "total_0____1_firmes"),
                   ("Aristas con contraste directo (distancia exacta 1)", "aristas_directas"),
                   ("Aristas con ablación limpia (de 192)", "aristas_limpias"), ("Contrastes limpios", "contrastes_limpios"),
                   ("Aristas limpias en pieza 6 Identidad exacta", "aristas_limpias_p6"),
                   ("Posibles aristas (con «?»)", "posibles"), ("Contrastes de piezas solo confusores (dist. 0)", "solo_confusores")]
    for nombre in ("general", "sueno_vigilia", "union"):
        a(f"**{ {'general': 'Corpus general', 'sueno_vigilia': 'Sueño-vigilia', 'union': 'Unión'}[nombre] }**\n")
        a("| Medida | Original (completo) | Original (recodificados) | Revisor ciego |\n|---|---:|---:|---:|")
        for et, k in filas_macro:
            a(f"| {et} | {esc[f'orig_{nombre}_completo'][k]} | {esc[f'orig_{nombre}_recodificados'][k]} | {esc[f'revisor_{nombre}'][k]} |")
        a(f"\nAristas limpias — original: {', '.join(esc[f'orig_{nombre}_completo']['lista_limpias']) or 'ninguna'}; "
          f"revisor: {', '.join(esc[f'revisor_{nombre}']['lista_limpias']) or 'ninguna'}.\n")
        fo, fr = set(esc[f"orig_{nombre}_recodificados"]["lista_firmes"]), set(esc[f"revisor_{nombre}"]["lista_firmes"])
        a(f"Vértices firmes solo en el original: {', '.join(sorted(fo - fr)) or 'ninguno'}; "
          f"solo en el revisor: {', '.join(sorted(fr - fo)) or 'ninguno'}.\n")

    a("### 3.1 Las aristas limpias del original, una por una (unión)\n")
    a("| Comparación | Arista original | Bits a/b original | Bits a/b revisor | Certeza orig → rev | ¿Sigue limpia? |\n|---|---|---|---|---|---|")
    for f in limpias_o:
        r = cr.get((f["paper_id"], f["comparacion_id"]))
        if r is None:
            a(f"| {f['comparacion_id']} | {f['arista']} | {f['bits_a']} / {f['bits_b']} | (no re-codificado) | | |")
            continue
        a(f"| {f['comparacion_id']} | {f['arista']} | {f['bits_a']} / {f['bits_b']} | {r['bits_a']} / {r['bits_b']} | "
          f"{f['certeza']} → {r['certeza']} | {'sí' if r['limpia'] == 'sí' else 'no'}{' (' + r['arista'] + ')' if r['arista'] and r['arista'] != f['arista'] else ''} |")
    a("\n### 3.2 Aristas limpias nuevas del revisor y su causa (unión)\n")
    a("Sensibilidad (unión): con bits del revisor y certeza original hay "
      f"{esc['sens_bits_rev']['aristas_limpias']} aristas limpias ({esc['sens_bits_rev']['contrastes_limpios']} contrastes; "
      f"{', '.join(esc['sens_bits_rev']['lista_limpias'])}); con bits originales y certeza del revisor hay "
      f"{esc['sens_cert_rev']['aristas_limpias']} ({esc['sens_cert_rev']['contrastes_limpios']} contrastes; "
      f"{', '.join(esc['sens_cert_rev']['lista_limpias'])}).\n")
    a("| Arista nueva | Comparación | Bits a/b original | Bits a/b revisor | Certeza orig → rev | Causa |\n|---|---|---|---|---|---|")
    for ar, fo, fr, causa in extra["nuevas"]:
        a(f"| {ar} | {fr['comparacion_id']} | {fo['bits_a']} / {fo['bits_b']} | {fr['bits_a']} / {fr['bits_b']} | "
          f"{fo['certeza']} → {fr['certeza']} | {causa} |")
    a("\n### 3.3 Candidatos con «?»\n")
    a("| Comparación | Bits a/b original | dist. orig | Bits a/b revisor | dist. rev | Certeza orig → rev | Limpia en revisor |\n|---|---|---|---|---|---|---|")
    for f in candidatos:
        r = cr.get((f["paper_id"], f["comparacion_id"]))
        do = f"{f['dist_min']}–{f['dist_max']}"
        if r is None:
            a(f"| {f['comparacion_id']} | {f['bits_a']} / {f['bits_b']} | {do} | (no re-codificado) | | | |")
            continue
        a(f"| {f['comparacion_id']} | {f['bits_a']} / {f['bits_b']} | {do} | {r['bits_a']} / {r['bits_b']} | "
          f"{r['dist_min']}–{r['dist_max']} | {f['certeza']} → {r['certeza']} | {r['limpia']}{' (' + r['arista'] + ')' if r['limpia'] == 'sí' else ''} |")
    faltan = [c for c in CANDIDATOS if c not in {f['paper_id'] for f in candidatos}]
    if faltan:
        a(f"\nSin comparaciones de piezas en el original (o paper no encontrado): {', '.join(faltan)}.")

    a("\n## 4. Lista corta para arbitraje humano (Kevin)\n")
    a("Completa en `auditoria/discrepancias_priorizadas.csv` (incluye la justificación original y la cita del revisor).\n")
    for p, titulo in ((1, "Prioridad 1 · crean o destruyen una arista limpia o un contraste a distancia 1"),
                      (2, "Prioridad 2 · cambian si un vértice `0????1` está vacío, ambiguo o firme"),
                      (3, "Prioridad 3 · resto de discrepancias")):
        sub = [x for x in fd if x["prioridad"] == p]
        a(f"### {titulo} ({len(sub)})\n")
        if not sub:
            a("Ninguna.\n")
            continue
        tope = len(sub) if p < 3 else 40
        a("| Paper | Id | Original | Revisor | Efecto | Cita del revisor |\n|---|---|---|---|---|---|")
        for x in sub[:tope]:
            esc_ = lambda s: (s or "").replace("|", "/").replace("\n", " ")
            a(f"| {x['paper_id']} | {x['id']} | `{x['original']}` | `{x['revisor_ciego']}` | {esc_(x['efecto'])[:220]} | {esc_(x['cita_revisor'])[:200]} |")
        if len(sub) > tope:
            a(f"\n…y {len(sub) - tope} más en el CSV.")
        a("")
    lectura = AUD / "lectura_manual.md"
    if lectura.exists():
        a(lectura.read_text(encoding="utf-8"))
    SALIDA_MD.parent.mkdir(exist_ok=True)
    SALIDA_MD.write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    # --respuestas DIR --salida-md RUTA: solo para pruebas (p. ej. respuestas = bits originales)
    if "--respuestas" in sys.argv:
        RESP = Path(sys.argv[sys.argv.index("--respuestas") + 1])
    if "--salida-md" in sys.argv:
        SALIDA_MD = Path(sys.argv[sys.argv.index("--salida-md") + 1])
    main()
