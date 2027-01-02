"""Reúne los trabajos, comprueba citas y cuenta. Uso: python3 contar.py -> trabajos.csv, tabla_estricto.csv, tabla_ampliada.csv, resumen.txt
Determinista. Las decisiones a mano están arriba, con su motivo."""
import csv, json, re
from collections import Counter, defaultdict
from pathlib import Path
from citas_b import B as CITA_B

A = Path(__file__).resolve().parent
H = A.parent.parent
leer = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
jl = lambda p: [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]
E, I, F = "estricto", "aprende_de_lo_imaginado", "frontera"

# --- Veredictos finales que no salen directo del segundo lector o del nivel anterior ---
DEC = {
    "robinson2022sleep": (I, "repaso y sueño van mezclados con la tarea en cada iteración; no hay fases que se alternen"),
    "thiele2017spikingws": (F, "el sueño parte solo de ruido"), "marinari2026dreaming": (F, "el sueño parte solo de ruido"),
    "tziafas2024lrll": (F, "dormido reorganiza programas; no entrena ninguna red"),
    "spens2025offline": (E, "según su extracción: cada ciclo duerme y luego despierta; aquí no hubo texto para copiar la cita"),
    "n162": (I, "los dos pasos ocurren a la vez; solo recuerda al sueño-vigilia"), "n1768": (F, "lo inventado solo se usa antes de empezar"),
    "n1980": (I, "los autores solo lo reinterpretan así"),
}
RECORDADO = {"spens2025offline": "ambos", "liu2024teach": "recordado", "2107.06393": "ambos", "2306.07856": "ambos", "2403.15476": "inventado", "2406.02383": "inventado"}
BIN = set("""agliari2019dreamrig agliari2023unlearn bazhenov2026src benedetti2022unlearn golden2022sleep gonzalez2020sleep krishnan2019sleep krishnan2024unsup kubo2025eqprop
sleephomeo2026 tadros2022src 2011.14960 2601.17523 2003.11859 marinari2026dreaming singh2022cls s2_0367b1f4541e 1705.00154 1903.11277 1912.05492 bornschein2015rws""".split())  # códigos de dos valores (S8 y su propia ficha)
MISMO = {"2006.08381": "ellis2021dreamcoder", "2007.03132": "hewitt2020mws", "2502.11537": "cohen2025simulus"}
DOM = {"modelos_mundo_control": "control", "imagen_video": "imagen", "memoria_sueno": "memoria", "representacion": "representacion", "programas_simbolos": "programas", "audio_voz": "audio", "exploracion_busqueda": "busqueda",
       "imagen y video": "imagen", "memoria y sueño": "memoria", "representación": "representacion", "audio y voz": "audio", "búsqueda": "busqueda", "control": "control", "programas": "programas"}
COL = ["control", "imagen", "memoria", "representacion", "programas", "audio", "busqueda", "otros"]
# trabajos de S8 y de celdas_verdes sin etiqueta de dominio previa
DOMX = {"s2_0367b1f4541e": "programas;busqueda", "2303.10725": "memoria", "2003.11859": "memoria", "2601.17523": "memoria", "2011.14960": "memoria", "1802.04325": "control", "1912.05492": "programas",
        "2107.06393": "programas", "2306.07856": "programas", "2403.15476": "programas;imagen", "2406.02383": "programas;imagen", "2610.33811": "otros", "2602.02283": "otros", "2206.04384": "control", "2007.00717": "otros", "2612.12052": "otros"}

W = {}  # clave -> dict(titulo, origen, grupo, sonado, cita, nota, conds[(bits,fase,bin,locus)], dom)
V = {j["clave"]: j for j in jl(A / "lector_v.jsonl")}
ea, eb = ({r["clave"]: r["contexto"] for r in leer(H / f"busqueda/contextos/etiquetas_{x}.csv")} for x in "ab")
NIV = {"imaginacion": I, "replay_generado": I, "replay_real": I, "nucleo": E, "frontera": F}

def une(a, b):
    return "".join(y if x == "?" else x if y in ("?", x) else "?" for x, y in zip(a, b))

for p in sorted((H / "sueno_vigilia/extraccion").glob("*.json")):
    j = json.loads(p.read_text(encoding="utf-8")); k = j["paper_id"]
    g, nota = DEC.get(k) or ((V[k]["veredicto"], V[k]["nota"]) if k in V else (NIV[j["nivel"]], "nivel de la extracción: " + j["nivel"]))
    D1 = {s.get("D1") for v in j["sv"]["variantes"] for s in v.get("sueños", [])}
    son = V[k]["soñado"] if k in V else RECORDADO.get(k) or ("ruido" if D1 == {"ruido"} else "recordado" if D1 == {"real_guardada"} else "ambos" if "real_guardada" in D1 or "mezcla" in D1 else "inventado")
    W[k] = dict(titulo=j["titulo"], origen="mapa_101", grupo=g, sonado=son, cita=V[k]["cita"] if k in V else CITA_B.get(k, ""), nota=nota,
                conds=[(c["bits"], c.get("fase", ""), k in BIN, c["locus"]) for c in j["condiciones"]], dom={DOM.get(x, "otros") for x in (ea[k], eb[k])})
S = {r["clave"]: r for r in leer(H / "experimentos/S8/datos/clasificacion.csv") if r["sueno"] in ("sí", "frontera", "duda")}
des = {r["clave"]: r["final"] for r in leer(H / "experimentos/S8/datos/desacuerdos.csv")}
CS = defaultdict(list)
for c in leer(H / "experimentos/S8/datos/condiciones.csv"):
    if c["bits"]: CS[c["clave"]].append((c["bits"], c["fase"], c["clave"] in BIN, c["locus"]))
for k, r in S.items():
    fin = des.get(k, r["sueno"])
    if k in MISMO or fin == "no": continue
    g = V[k]["veredicto"] if k in V else I if fin == "sí" else F
    dom = set(DOMX[k].split(";")) if k in DOMX else {DOM.get(x, "otros") for x in (ea[k], eb[k])} if k in ea else {"control"}
    W[k] = dict(titulo=r["titulo"], origen="S8", grupo=g, sonado=V[k]["soñado"] if k in V else "", cita=r["cita"], nota=r["motivo"], conds=CS[k], dom=dom)
CV = H / "busqueda/celdas_verdes"
lec = defaultdict(list)
for q in "ab":
    for f in sorted(CV.glob(f"lectura_{q}_*.jsonl")):
        for j in jl(f):
            if j.get("condiciones"): lec[j["clave"]].append([(c["bits"], c.get("binario", False), c["locus"]) for c in j["condiciones"]])
for r in leer(CV / "sueno.csv"):
    k = r["clave"]
    if r["final"] in ("no", "duda", ""): continue
    L = lec[k]; c1 = [(une(L[0][0][0], L[1][0][0]), "ambas", L[0][0][1], L[0][0][2])] if len(L) > 1 else [(L[0][0][0], "ambas", L[0][0][1], L[0][0][2])] if L else []
    if k in MISMO:
        b = {"2006.08381": "001111", "2007.03132": "?01111"}[k]; u = W[MISMO[k]]
        dist = lambda x: une(x, c1[0][0])
        u["conds"] = [(dist(c[0]) if c[0][5] != "0" else une(c[0], L[0][1][0]), *c[1:]) for c in u["conds"]]; continue
    if k in W: continue
    W[k] = dict(titulo=r["titulo"], origen="celdas_verdes", grupo=r["final"], sonado=RECORDADO.get(k, ""), cita=r["cita"], nota=r["nota"], conds=c1, dom=set(DOMX.get(k, "programas" if r["celda_buscada"][:3] == "101" else "otros").split(";")))
N = {str(r["n"]): r for r in leer(A / "candidatos.csv")}
LA = {j["clave"]: j for f in ("lector_a_1.jsonl", "lector_a_2.jsonl") for j in jl(A / f)}
LB = {j["clave"]: j for j in jl(A / "lector_b.jsonl")}
ig = Counter()
for k, b in LB.items():
    a = LA[k]; ig["veredicto"] += a["veredicto"] == b["veredicto"]
    g, nota = DEC.get(k) or (b["veredicto"], b["nota"])
    if k not in DEC: assert a["veredicto"] == b["veredicto"], k
    con = []
    for i, c in enumerate(b["condiciones"]):
        o = a["condiciones"][i] if i < len(a["condiciones"]) else c
        f = c["fase"] if c["fase"] != "vigilia" else o["fase"]
        con.append((une(o["bits"], c["bits"]), f, bool(c.get("binario") or o.get("binario")), c["locus"]))
        for x in range(6): ig["pieza"] += o["bits"][x] == c["bits"][x]; ig["pieza_n"] += 1
    r = N[k[1:]]
    W[k] = dict(titulo=r["titulo"], origen="busqueda_nueva", grupo=g, sonado=b["soñado"], cita=b["cita"], nota=nota, conds=con, arxiv=r["arxiv"],
                dom={DOM.get(d.strip(), "otros") for z in (a, b) for d in z.get("dominio", "").split(";") if d.strip()})

norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())
sin, malas = [], []
for k, w in W.items():
    f = A / "textos" / f"{k}.txt"
    w["cita_ok"] = "sin_cita" if not w["cita"] else "ya comprobada" if w["origen"] in ("S8", "celdas_verdes") else "sin_texto" if not f.exists() else "sí" if norm(w["cita"]) in norm(f.read_text(encoding="utf-8")) else "NO"
with open(A / "trabajos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow("clave titulo origen grupo sonado dominios piezas_al_dormir piezas_despierto dos_valores cita cita_comprobada nota".split())
    for k, x in sorted(W.items(), key=lambda z: (z[1]["grupo"], z[0])):
        d = sorted({c[0] for c in x["conds"] if c[1] in ("sueño", "ambas")}); v = sorted({c[0] for c in x["conds"] if c[1] == "vigilia"})
        w.writerow([k, " ".join(x["titulo"].split()), x["origen"], x["grupo"], x["sonado"], ";".join(sorted(x["dom"])), ";".join(d), ";".join(v), "sí" if any(c[2] for c in x["conds"]) else "", x["cita"], x["cita_ok"], x["nota"]])

CR = {r["bits"]: r for r in leer(H / "busqueda/contextos/cruce.csv")}
CL = [b for b in CR if CR[b]["dudoso"] == "no"]
EXTRA = {"101111": "Latent Programmer", "100100": "Unified Latents y otros dos", "110111": "Kamper et al. y otros cinco", "101011": "VQ-WM"}  # celdas_verdes/RESULTADO.md, sin contar códigos de dos valores
despierto = lambda b: int(CR[b]["trabajos"]) > 0 or b in EXTRA
comp = lambda b, v: all(x in ("?", y) for x, y in zip(b, v))
vec = lambda b: [b[:i] + "10"[int(b[i])] + b[i + 1:] for i in range(6)]

def contar(grupos, fases=("sueño", "ambas"), quitar=None, solo=None):
    n, q, bi = (defaultdict(set) for _ in range(3))
    for k, w in W.items():
        if k == quitar or w["grupo"] not in grupos | {F}: continue
        for b, f, dos, _ in w["conds"]:
            if f not in fases: continue
            for v in CL:
                if not comp(b, v) or b.count("?") > 2: continue
                firme = "?" not in b and w["grupo"] in grupos and (not solo or w["sonado"] in solo)
                for d in w["dom"] | {"total"}:
                    (bi if dos and w["grupo"] in grupos else n if firme else q)[v, d].add(k)
    for c in list(q): q[c] -= n[c]
    return n, q, bi

def regla_vieja(n, tam):
    orden = sorted(CL, key=lambda b: (len(n[b, "total"]), b)); corte = len(n[orden[4], "total"])
    empate = [b for b in CL if len(n[b, "total"]) <= corte]
    r = {}
    for b in empate:
        s = {d: len(set().union(*(n[x, d] for x in vec(b) if x in CL))) for d in COL if d != "otros"}
        m = max((s[d] / tam[d] if tam[d] else 0) for d in s)
        r[b] = tuple(d for d in s if tam[d] and s[d] / tam[d] == m) if m else ()
    return r

def regla_nueva(n, q, bi):
    r = {}
    for b in CL:
        for d in COL[:-1]:
            s = set().union(*(n[x, d] for x in vec(b) if x in CL))
            if not n[b, d] and len(s) >= 3:
                r[b, d] = (len(s), sorted(q[b, d] | bi[b, d]), despierto(b), sorted(s))
    return r

o = [f"Trabajos reunidos: {len(W)}. Por grupo: {dict(Counter(w['grupo'] for w in W.values()))}. Por origen: {dict(Counter((w['origen'], w['grupo']) for w in W.values()))}",
     f"Estrictos por lo soñado: {dict(Counter(w['sonado'] or '?' for w in W.values() if w['grupo'] == E))}",
     f"Citas: {dict(Counter(w['cita_ok'] for w in W.values()))}; NO: {[k for k, w in W.items() if w['cita_ok'] == 'NO']}; estrictos sin cita: {[k for k, w in W.items() if w['grupo'] == E and w['cita_ok'] in ('sin_cita', 'sin_texto')]}",
     f"Lectores nuevos: mismo veredicto {ig['veredicto']}/{len(LB)}; misma pieza {ig['pieza']}/{ig['pieza_n']}"]
com = [k for k in V if k in W]
o.append(f"Segundo lector sobre lo que ya teníamos: {len(com)} leídos; cambian tras decidir: {[k for k in com if V[k]['veredicto'] != W[k]['grupo']]}")
for nom, gr in (("estricto", {E}), ("ampliada", {E, I})):
    n, q, bi = contar(gr); n2, _, _ = contar(gr, ("sueño", "ambas", "vigilia"))
    sel = {k: w for k, w in W.items() if w["grupo"] in gr}
    tam = Counter(d for w in sel.values() for d in w["dom"])
    with open(A / f"tabla_{nom}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["bits", "durmiendo", "cualquier_fase", *COL, "dos_valores_aparte", "dudosos", "en_todo_el_corpus", "trabajos", "lista_dudosos"])
        w.writerow(["trabajos", len(sel), len(sel), *(tam[c] for c in COL), "", "", "", "", ""])
        for b in sorted(CL, key=lambda b: (len(n[b, "total"]), b)):
            w.writerow([b, len(n[b, "total"]), len(n2[b, "total"]), *(len(n[b, c]) for c in COL), len(bi[b, "total"]), len(q[b, "total"]), CR[b]["trabajos"], ";".join(sorted(n[b, "total"])), ";".join(sorted(q[b, "total"]))])
    o.append(f"\n== {nom}: {len(sel)} trabajos; con alguna combinación clara y firme al dormir: {len(set().union(*(n[b, 'total'] for b in CL)))}; dominios {dict(tam)}")
    o.append(f"combinaciones usadas: {sum(bool(n[b, 'total']) for b in CL)} de 24 (cualquier fase {sum(bool(n2[b, 'total']) for b in CL)}); en cero: {[b for b in CL if not n[b, 'total']]}")
    o.append(f"dos valores: { {b: sorted(bi[b, 'total']) for b in CL if bi[b, 'total']} }")
    rv = regla_vieja(n, tam); o.append(f"regla vieja: {len(rv)} empatadas entre las menos usadas: {rv}")
    camb = []
    for k in sel:
        nn, _, _ = contar(gr, quitar=k); t2 = Counter(tam); t2.subtract(sel[k]["dom"])
        if regla_vieja(nn, t2) != rv: camb.append(k)
    o.append(f"regla vieja: cambia al quitar uno de {len(camb)} trabajos (de {len(sel)}): {camb}")
    rn = regla_nueva(n, q, bi)
    for (b, d), (s, dq, de, ks) in sorted(rn.items(), key=lambda z: -z[1][0]):
        o.append(f"  {'VERDE' if not dq and de else 'arriesgada' if not dq else 'dudosa   '} {b} {d}: vecinos {s} de {tam[d]}; despierto {de}; dudosos {dq}; {ks if s < 9 else ''}")
    vd = {c for c, x in rn.items() if not x[1] and x[2]}
    for etq, kw in (("cualquier fase", dict(fases=("sueño", "ambas", "vigilia"))), ("solo inventado o ambos", dict(solo=("inventado", "ambos", "")))):
        a = contar(gr, **kw); v2 = {c for c, x in regla_nueva(*a).items() if not x[1] and x[2]}
        o.append(f"regla nueva con {etq}: entran {sorted(v2 - vd)}; salen {sorted(vd - v2)}")
    fr = Counter()
    for k in sel:
        v2 = {c for c, x in regla_nueva(*contar(gr, quitar=k)).items() if not x[1] and x[2]}
        for c in vd - v2: fr[c] += 1
    o.append(f"regla nueva, al quitar un trabajo salen: {dict(fr)}")
(A / "resumen.txt").write_text("\n".join(map(str, o)) + "\n", encoding="utf-8")
print("\n".join(map(str, o)))
