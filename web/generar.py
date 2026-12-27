"""Convierte los datos del proyecto en los archivos que lee la web (sitio/datos/*.js). Determinista y sin dependencias.
Uso, desde cualquier carpeta: python3 web/generar.py
No abre las claves de revisión (diez_clave.csv): los papers que esperan la clasificación humana aparecen sin su código."""
import csv
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from statistics import mean

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
H = RAIZ / "hipercube" / "compositional_hipercube"
B, U = H / "busqueda", H / "auditoria" / "hipercubos" / "orig_union_completo"
A, RES = B / "direccion_a", H / "experimentos_a" / "resultados"
SAL = AQUI / "sitio" / "datos"
sys.path[:0] = [str(B), str(AQUI)]
import generar_apunte  # noqa: E402
from contenido import APUESTAS, IDEAS, NOTAS_HUECO, PASOS  # noqa: E402
from cruce_contextos import MISMO  # noqa: E402
from mapa_ampliado import correcciones, jl  # noqa: E402


def leer(r):
    with open(r, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def jsonl(d, patron):
    return [json.loads(x) for p in sorted(d.glob(patron)) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def guardar(nombre, var, x):
    (SAL / nombre).write_text(f"window.{var}={json.dumps(x, ensure_ascii=False, separators=(',', ':'))};\n", encoding="utf-8")
    print(f"{nombre}: {(SAL / nombre).stat().st_size // 1024} KB")


def dist(a, b):
    return sum(x != y for x, y in zip(a, b))


def arista(a, b):
    return "-".join(sorted((a, b)))


def candidatas(a, b):
    """Aristas compatibles con un par de códigos que puede tener «?»."""
    R = lambda s: ["".join(v) for v in product(*[("0", "1") if c == "?" else (c,) for c in s])]
    return {arista(x, y) for x in R(a) for y in R(b) if dist(x, y) == 1} if len(a) == len(b) == 6 else set()


GRUPOS = {"estado", "objetivo", "tokens_imagen", "tokens_entrada", "accion"}
grupo = lambda x: x if x in GRUPOS else "otros"
RES_COD = {"a mejor que b": "a", "b mejor que a": "b", "a ≈ b": "=", "mixto": "m"}
CORTO = lambda s, n=240: s if len(s := " ".join((s or "").split())) <= n else s[:n - 1].rstrip() + "…"

SOLO = lambda s: "solo en la figura" if s == "solo figura" else CORTO(s, 60)


def mapa():
    """Papers, códigos y comparaciones con la etapa en que entraron, para poder reproducir cómo creció el mapa.
    Etapas: 0 corpus general, 1 sueño-vigilia, 2 citas, 3 consultas dirigidas, 4 segunda revisión, 5 búsqueda sobre A."""
    ocultos = set(re.findall(r"abs/([\d.]+)", (RAIZ / "avance" / "21.12.26 - 27.12.26" / "revision_10_papers.md").read_text(encoding="utf-8")))
    ctx = [{r["clave"]: r["contexto"] for r in leer(B / "contextos" / f"etiquetas_{x}.csv")} for x in "ab"]
    pro = {r["paper_id"]: r for r in leer(B / "procedencia.csv")}
    tit, enl = {}, {}
    for r in leer(B / "prioritarios.csv"):
        for k in (r["arxiv"].replace("/", "_") or "-", "s2_" + r["s2"][:12]):
            tit[k] = r["titulo"]
    for r in leer(A / "textos.csv"):
        tit.setdefault(r["clave"], r["titulo"])
    for r in leer(H / "corpus" / "corpus.csv") + leer(H / "sueno_vigilia" / "corpus" / "corpus_sv.csv"):
        tit.setdefault(r["paper_id"], r["titulo"])
        enl[r["paper_id"]] = r["enlace"]
    tit["bornschein2015rws"], enl["bornschein2015rws"] = "Reweighted Wake-Sleep", "https://arxiv.org/abs/1406.2751"
    P, idx = [], {}

    def paper(k, etapa, corpus=None, titulo=None, url=None):
        if k in idx:
            return idx[k]
        url = url or ("" if k.startswith("s2_") else "https://arxiv.org/abs/" + k.replace("_", "/"))
        if k.startswith("s2_"):
            url = "https://www.semanticscholar.org/search?q=" + re.sub(r"[^\w]+", "+", tit.get(k, k))
        idx[k] = len(P)
        P.append({"k": k, "t": titulo or tit.get(k, k), "u": url, "e": etapa, "c": sorted({c[k] for c in ctx if k in c}), "s": corpus, "o": 1 if k in ocultos else 0})
        return idx[k]

    cond, contr = leer(U / "condiciones.csv"), leer(U / "contrastes.csv")
    ids = {r["paper_id"] for r in cond}
    de = lambda k: pro.get(k, {}).get("corpus", "")
    for k in sorted(ids, key=lambda k: ("general" not in de(k), k)):
        r = pro.get(k, {}) if k != "bornschein2015rws" else {}
        sv = "sueno_vigilia" in de(k)
        paper(k, 0 if "general" in de(k) else 1, "ambos" if sv and "general" in de(k) else "sv" if sv else "general", r.get("titulo"), r.get("enlace") or enl.get(k))
    via = {r["clave"]: r["via"] for r in leer(B / "lectura" / "resumen.csv")}
    F = jl("fichas/*.jsonl")
    for f in sorted(F, key=lambda f: (via[f["clave"]] != "citas", f["clave"])):
        paper(f["clave"], 2 if via[f["clave"]] == "citas" else 3, "ampliacion")
    REV = {r["clave"]: r for r in jsonl(A, "revision.jsonl")}
    G = jsonl(A, "fichas_?.jsonl")
    for f in sorted(G, key=lambda f: f["clave"]):
        paper(f["clave"], 5, "a")

    # X: cada fila es [paper, código, entra, sale, estado al entrar, estado final, grupo]; f firme, r revisado, p provisional, m provisional con confianza media, a búsqueda sobre A
    X = {}

    def uso(k, b, entra, estado, final=None, g="otros", sale=None):
        q = (k, b, sale is not None)
        if q in X:
            x = X[q]
            x[2] = min(x[2], entra)
            x[5] = min(x[5], final or estado, key="frpma".index)
            x[6] = sorted({*x[6], g})
        else:
            X[q] = [idx[k], b, entra, sale, estado, final or estado, [g]]

    for r in cond:
        if "?" not in r["bits"]:
            uso(r["paper_id"], r["bits"], P[idx[r["paper_id"]]]["e"], "f", g=grupo(r["locus"]))
    media = set()
    for r in jl("verificacion/bits_resueltos.jsonl"):
        if "?" not in r["bits_despues"]:
            if r["confianza"] == "alta":
                uso(r["paper_id"], r["bits_despues"], 4, "r")
            elif (r["paper_id"], r["bits_despues"], False) not in X:
                media.add((r["paper_id"], r["bits_despues"]))
    cambio, choque = correcciones()
    rev = defaultdict(set)
    limpias = {}
    listas = {r["id"]: r for r in jl("verificacion/lista_*.jsonl")}
    for j in jl("verificacion/juicio_*.jsonl"):
        if j["veredicto"] == "limpia":
            limpias[j["id"]] = j
            for b in (j["bits_a"], j["bits_b"]):
                if "?" not in b:
                    rev[b].add(j["id"].split("#")[0])
    for r in jl("verificacion/vertices_juicio_*.jsonl"):
        if "?" not in r["bits"] and r["veredicto"] != "indeciso":
            if (r["clave"], r["bits_lector"]) in choque:      # dos revisiones no coinciden
                media.add((r["clave"], r["bits"]))
            else:
                rev[r["bits"]].add(r["clave"])
    for f in F:
        k = f["clave"]
        for c in f.get("condiciones", []):
            crudo = c["bits"]
            fin = cambio.get((k, crudo), crudo)
            g, e = grupo(c.get("locus", "")), P[idx[k]]["e"]
            sigue = fin == crudo
            if "?" not in crudo:
                uso(k, crudo, e, "p", "r" if sigue and k in rev[crudo] else "p", g, None if sigue else 4)
            if fin and "?" not in fin and not (sigue and "?" not in crudo):
                uso(k, fin, 4, "p", "r" if k in rev[fin] else "p", g)
    for b, ks in rev.items():      # confirmados por la segunda revisión que no estaban en las fichas con ese código
        for k in sorted(ks):
            if (k, b, False) not in X and k in idx:
                uso(k, b, 4, "r")
            elif k in idx and X[(k, b, False)][5] == "p":
                X[(k, b, False)][5] = "r"
    for f in G:
        r = REV.get(f["clave"], f)
        if r["categoria"] != "no":
            for b in (r.get("bits_con"), r.get("bits_sin")):
                if b and len(b) == 6 and "?" not in b:
                    uso(f["clave"], b, 5, "a", g="estado")
    for k, b in sorted(media):      # bits resueltos con confianza media: provisionales, y no se cuentan como trabajo
        uso(k, b, 4, "m")
    usos = [x for x in X.values() if not P[x[0]]["o"]]

    # Comprobación: el estado final debe coincidir con el mapa que calcula el proyecto
    cruce = {r["bits"]: r for r in leer(B / "contextos" / "cruce.csv")}
    nivel = {"f": "firme", "r": "firme_revisado", "p": "provisional", "m": "provisional"}
    for b, r in cruce.items():
        vivos = [x for x in X.values() if x[1] == b and x[3] is None and x[5] != "a"]
        n = len({MISMO.get(P[x[0]]["k"], P[x[0]]["k"]) for x in vivos if x[5] != "m"})
        v = nivel[min((x[5] for x in vivos), key="frpm".index)] if vivos else "sin_firme"
        if n != int(r["trabajos"]) or v != r["nivel"]:
            print(f"  aviso {b}: web {v} {n}, mapa {r['nivel']} {r['trabajos']}")

    # Comparaciones por arista. z: 1 limpia, 0 con dudas
    E = defaultdict(list)

    def comp(k, ar, etapa, limpia, g, r, a, b, res, met, va, vb, da, db, ubi, conf):
        E[ar].append([idx[k], etapa, limpia, g, a, b, RES_COD.get(res, "m"), CORTO(met, 120), SOLO(va), SOLO(vb), CORTO(da), CORTO(db), CORTO(ubi, 120), CORTO(conf, 300)])

    for r in contr:
        if r["eje"] == "piezas" and r["dist_min"] in "01" and int(r["dist_max"]) >= 1:
            for ar in sorted(candidatas(r["bits_a"], r["bits_b"])):
                comp(r["paper_id"], ar, P[idx[r["paper_id"]]]["e"], int(r["limpia"] == "sí"), grupo(r["locus"]), r, r["bits_a"], r["bits_b"], r["resultado"], r["metrica"], r["valor_a"], r["valor_b"],
                     r["contexto_a"], r["contexto_b"], r["ubicacion"], r["confusores"])
    hechas = set()
    for i, j in limpias.items():
        q, k = listas[i], i.split("#")[0]
        hechas |= {(k, q["bits_a"], q["bits_b"]), (k, j["bits_a"], j["bits_b"])}
        comp(k, arista(j["bits_a"], j["bits_b"]), 4, 1, grupo(q["locus_a"]), q, j["bits_a"], j["bits_b"], j["resultado"], q["metrica"], q["valor_a"], q["valor_b"], q["a"], q["b"], j["ubicacion"], "")
    for r in leer(B / "lectura" / "comparaciones.csv"):
        if (r["clave"], r["bits_a"], r["bits_b"]) not in hechas and r["clave"] in idx and not P[idx[r["clave"]]]["o"]:
            for ar in sorted(candidatas(r["bits_a"], r["bits_b"])):
                comp(r["clave"], ar, P[idx[r["clave"]]]["e"], 0, grupo(r["locus"]), r, r["bits_a"], r["bits_b"], r["resultado"], r["metrica"], r["valor_a"], r["valor_b"], r["desc_a"], r["desc_b"], r["ubicacion"], r["confusores"])
    finales = {k for k, v in E.items() if any(c[2] for c in v)}
    esperadas = {r["arista"] for r in leer(B / "lectura" / "mapa_aristas.csv")}
    if finales != esperadas:
        print("  aviso: aristas limpias distintas", finales ^ esperadas)
    rub = {r["bits"]: r for r in leer(H / "rubrica" / "vertices.csv")}
    V = {b: {"n": cruce[b]["nivel"], "d": int(cruce[b]["dudoso"] == "sí"), "j": CORTO(rub[b]["justificacion"], 260)} for b in cruce}
    n_et = Counter(p["e"] for p in P)
    for p in P:      # mismo trabajo con dos registros: se cuenta una vez
        if MISMO.get(p["k"]) in idx:
            p["m"] = idx[MISMO[p["k"]]]
    guardar("mapa.js", "MAPA", {"P": P, "X": usos, "V": V, "E": {k: [[c[0], c[1], c[2], c[3], (None if c[6] in "=m" else (c[4] if c[6] == "a" else c[5])), c[6]] for c in v] for k, v in E.items()}, "n": [n_et[i] for i in range(6)]})
    guardar("comparaciones.js", "COMP", E)
    return {"papers": len(P), "por_etapa": [n_et[i] for i in range(6)], "usadas": sum(v["n"].startswith("firme") for v in V.values()), "provisionales": sum(v["n"] == "provisional" for v in V.values()),
            "aristas": len(esperadas), "comparaciones": len(contr) + len(leer(B / "lectura" / "comparaciones.csv"))}


CTX = {"modelos_mundo_control": "Modelos de mundo y control", "imagen_video": "Imagen y vídeo", "memoria_sueno": "Memoria y sueño", "representacion": "Representación",
       "programas_simbolos": "Programas", "audio_voz": "Audio y voz", "exploracion_busqueda": "Búsqueda y exploración"}
TEMA = {"modelos_mundo_control", "memoria_sueno", "programas_simbolos", "exploracion_busqueda"}


def huecos():
    """Cruza combinación y dominio. Cuatro señales automáticas; el texto de cada apuesta es una conjetura nuestra (contenido.py)."""
    cruce = {r["bits"]: r for r in leer(B / "contextos" / "cruce.csv")}
    et = [{r["clave"]: r["contexto"] for r in leer(B / "contextos" / f"etiquetas_{x}.csv")} for x in "ab"]
    tot = Counter(c for k in {MISMO.get(k, k) for k in et[0]} if k in et[0] for c in {et[0][k], et[1][k]})
    lim = {r["arista"]: int(r["limpias_nuevas"]) + int(r["limpias_antes"]) for r in leer(B / "lectura" / "mapa_aristas.csv")}
    filas = []
    for b, r in cruce.items():
        if r["dudoso"] == "sí":
            continue
        cel = {}
        for c in CTX:
            n = int(r[c])
            fuera = int(r["trabajos"]) - n
            vec = [b[:k] + str(1 - int(b[k])) + b[k + 1:] for k in range(6)]
            base = max(vec, key=lambda v: int(cruce[v][c]))
            nb = int(cruce[base][c])
            cl = lim.get(arista(b, base), 0)
            s = [int(fuera >= 5), int(nb >= 5), int(cl <= 2), int(c in TEMA)]
            cel[c] = {"n": n, "fuera": fuera, "base": base, "nb": nb, "cl": cl, "s": s, "p": int(n <= 1 and sum(s) == 4), "x": APUESTAS.get(f"{b}|{c}")}
        filas.append({"b": b, "t": int(r["trabajos"]), "n": r["nivel"], "c": cel, "nota": NOTAS_HUECO.get(b, "")})
    marcadas = {f"{f['b']}|{c}" for f in filas for c, x in f["c"].items() if x["p"]}
    if marcadas != set(APUESTAS):
        print("  aviso: apuestas sin texto o de más:", marcadas ^ set(APUESTAS))
    guardar("huecos.js", "HUECOS", {"ctx": [[c, CTX[c], tot[c], int(c in TEMA)] for c in CTX], "filas": filas})
    return {"apuestas": len(marcadas)}


def f(x):
    return float(x)


def promedio(d, regla, medida, casos):
    """Promedio por semilla y después entre semillas, para cada caso. casos: [(nombre, filtro)]"""
    R = list(dict.fromkeys(r[regla] for r in d))
    sal = []
    for r in R:
        v = []
        for _, q in casos:
            s = defaultdict(list)
            for x in d:
                if x[regla] == r and q(x):
                    s[x["semilla"]].append(f(x[medida]))
            v.append(round(mean(mean(z) for z in s.values()), 4) if s else None)
        sal.append([r, v])
    return sal


def ideas():
    C = lambda n: leer(RES / n)
    d1 = C("idea1_reglas.csv")
    est = lambda d, col="ruido": {u: mean(f(r["estable"]) for r in d if r[col] == u) for u in sorted({r[col] for r in d}, key=f)}
    pc = lambda x: f"código {100 * x:.0f} % estable"
    G = {}
    G[1] = {"sube": 1, "u": "%", "m": "Metas alcanzadas", "casos": ["Llaves", "Rompecabezas"], "d": promedio([r for r in d1 if r["meta"] == "igual"], "visto", "exito", [("", lambda r: r["mundo"] == "llaves"), ("", lambda r: r["mundo"] == "rompecabezas")])}
    G[2] = {"sube": 1, "u": "%", "m": "Metas alcanzadas, según la regla que se usa solo en la meta", "casos": ["Llaves", "Rompecabezas"],
            "d": promedio([r for r in d1 if r["visto"] == "igual"], "meta", "exito", [("", lambda r: r["mundo"] == "llaves"), ("", lambda r: r["mundo"] == "rompecabezas")])}
    d3 = [r for r in C("idea3_mapa.csv") if r["ruido"] == "0.1"]
    G[3] = {"sube": 1, "u": "%", "m": "Metas alcanzadas con 800 paseos", "casos": ["Día y noche", "Solo de día"], "d": promedio(d3, "regla", "exito", [("", lambda r: r["paseos"] == "800" and r["sueno"] == "1"), ("", lambda r: r["paseos"] == "800" and r["sueno"] == "0")])}
    d4 = [r for r in C("idea4_arbol.csv") if r["planificador"] == "capas" and r["presupuesto"] == "800"]
    e4 = est(d4)
    G[4] = {"sube": 0, "u": "", "m": "Recompensa perdida (menos es mejor)", "casos": [pc(v) for v in e4.values()], "d": promedio(d4, "regla", "costo", [("", lambda r, u=u: r["ruido"] == u) for u in e4])}
    d5 = C("idea5_curiosidad.csv")
    e5 = est(d5)
    G[5] = {"sube": 1, "u": "", "m": "Estados distintos visitados en 150 pasos", "casos": [pc(v) for v in e5.values()], "d": promedio(d5, "regla", "estados_150", [("", lambda r, u=u: r["ruido"] == u) for u in e5])}
    d6 = [r for r in C("idea6_libreta.csv") if r["suenos"] == "10000"]
    e6 = est([r for r in d6 if r["estable"]])
    G[6] = {"sube": 1, "u": "", "m": "Recompensa real tras 10.000 sueños", "casos": [pc(v) for v in e6.values()], "d": promedio(d6, "regla", "recompensa", [("", lambda r, u=u: r["ruido"] == u) for u in e6])}
    d7 = [{**r, "regla": ("cuadro entero, " if r["clave"] == "completo" else "" if r["regla"] == "red" else "por partes, ") + r["regla"]} for r in C("idea7_partes.csv") if r["ruido"] == "0.2" and r["n"] == "1000"]
    cj = sorted({int(r["cajas"]) for r in d7})
    G[7] = {"sube": 1, "u": "%", "m": "Tableros predichos sin ningún error, ruido 0,2", "casos": [f"{c} cajas" for c in cj], "d": promedio(d7, "regla", "tablero_ok", [("", lambda r, c=c: int(r["cajas"]) == c) for c in cj])}
    d8 = C("idea8_final.csv")
    k8 = list(dict.fromkeys((r["mundo"], int(r["n_trans"]), r["ruido"]) for r in d8))
    k8.sort(key=lambda k: (k[0], k[2], k[1]))
    hechos = len({(r["mundo"], r["n_trans"], r["ruido"], r["semilla"]) for r in d8})
    nom8 = [f"{'Llaves' if m == 'llaves' else 'Rompecabezas'}, {n:,} datos".replace(",", ".").replace(". ", ", ", 1) + (", mucho ruido" if u == "0.2" else "") for m, n, u in k8]
    g8 = promedio(d8, "regla", "exito", [("", lambda r, k=k: (r["mundo"], int(r["n_trans"]), r["ruido"]) == k) for k in k8])
    G[8] = {"sube": 1, "u": "%", "m": "Metas alcanzadas", "casos": ["Promedio de los casos", *nom8], "d": [[r, [round(mean(x for x in v if x is not None), 4), *v]] for r, v in g8], "avance": [hechos, 40]}
    d9 = C("idea9_final.csv")
    e9 = est(d9)
    g9 = promedio(d9, "regla", "costo", [("", lambda r, u=u: r["ruido"] == u) for u in e9])
    G[9] = {"sube": 0, "u": "", "m": "Recompensa perdida (menos es mejor)", "casos": ["Promedio de los casos", *[pc(v) for v in e9.values()]], "d": [[r, [round(mean(v), 4), *v]] for r, v in g9]}
    S = {1: d1, 2: d1, 3: d3, 4: d4, 5: d5, 6: d6, 7: d7, 8: d8, 9: d9}
    for i, t in enumerate(IDEAS, 1):
        t["g"] = {**G[i], "semillas": len({r["semilla"] for r in S[i]})}
    guardar("ideas.js", "IDEAS", IDEAS)


def main():
    SAL.mkdir(parents=True, exist_ok=True)
    r = {**mapa(), **huecos(), "fecha": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}
    ideas()
    if not generar_apunte.main():
        sys.exit(1)
    shutil.copy(RAIZ / "avance" / "bitacora" / "datos.js", SAL / "bitacora.js")
    guardar("pasos.js", "PASOS", PASOS)
    guardar("resumen.js", "RESUMEN", r)
    print(r)


if __name__ == "__main__":
    main()
