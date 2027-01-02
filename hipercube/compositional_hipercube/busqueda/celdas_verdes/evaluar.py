"""Cuentas de la búsqueda dirigida. Sin modelos de lenguaje.
Uso: python3 evaluar.py --cribado     une a los dos lectores, mide acuerdo y deja cribado.csv
     python3 evaluar.py --textos      baja el texto de lo que pasó (reanudable) y deja textos.csv
     python3 evaluar.py --lectura     comprueba citas, mide acuerdo por pieza y deja desacuerdos.jsonl
     python3 evaluar.py --resultado   estado de cada celda y cobertura
     python3 evaluar.py --sueno       cuáles de los leídos son de sueño-vigilia"""
import csv
import json
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

A = Path(__file__).resolve().parent
CELDAS = {"101011": "programas", "101111": "programas", "101100": "imagen y video", "100100": "imagen y video", "110111": "audio y voz"}
UA = {"User-Agent": "literature-review-script/1.0"}


def jl(pat):
    return [json.loads(x) for p in sorted(A.glob(pat)) for x in open(p, encoding="utf-8") if x.strip()]


def leer(n):
    return list(csv.DictReader(open(A / n, encoding="utf-8")))


def escribir(n, filas):
    with open(A / n, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(filas[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(filas)


def kappa(x, y):
    n = len(x)
    po = sum(a == b for a, b in zip(x, y)) / n
    cx, cy = Counter(x), Counter(y)
    pe = sum(cx[c] * cy[c] for c in cx) / n ** 2
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


def clave(r):
    return r["arxiv"].replace("/", "_") or (r["id"][:14] and "s2_" + r["id"][:12]) or "n_" + r["n"]


def cribado():
    a, b = ({r["n"]: r for r in jl(f"cribado_{x}_*.jsonl")} for x in "ab")
    C = leer("candidatos.csv")
    assert len(a) == len(b) == len(C), (len(a), len(b), len(C))
    filas = []
    for r in C:
        x, y = a[int(r["n"])], b[int(r["n"])]
        prev = "previos" in r["vias"].split(";")
        filas.append({"n": r["n"], "clave": clave(r), "a": x["decision"], "b": y["decision"], "celda_a": x["celda"], "celda_b": y["celda"],
                      "pasa": "previo" if prev else "si" if {"si", "duda"} & {x["decision"], y["decision"]} else "no", "titulo": r["titulo"]})
    escribir("cribado.csv", filas)
    xs, ys = [f["a"] for f in filas], [f["b"] for f in filas]
    print("tres categorías: acuerdo %.2f kappa %.2f" % kappa(xs, ys))
    print("pasa o no: acuerdo %.2f kappa %.2f" % kappa([x != "no" for x in xs], [y != "no" for y in ys]))
    print(Counter((f["a"], f["b"]) for f in filas), Counter(f["pasa"] for f in filas))


def bajar(url, destino):
    for i in range(3):
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            break
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404, 410):
                return f"http_{e.code}"
        except Exception:
            pass
        time.sleep(8 * (i + 1))
    else:
        return "sin_respuesta"
    if d[:4] != b"%PDF":
        return "no_es_pdf"
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "x.pdf").write_bytes(d)
        subprocess.run(["pdftotext", "-enc", "UTF-8", t + "/x.pdf", t + "/x.txt"], capture_output=True, timeout=120)
        s = (Path(t) / "x.txt").read_text(encoding="utf-8", errors="replace") if (Path(t) / "x.txt").exists() else ""
    if len(s) < 5000:
        return "texto_insuficiente"
    destino.write_text(s, encoding="utf-8")
    return "ok"


CUPO = {"101011": 40, "101111": 20, "101100": 40, "100100": 20, "110111": 20}


def orden():
    """Lista por celda: previos, los que ambos marcaron `si`, los que marcó uno. Dentro de cada grupo, orden al azar con semilla fija."""
    import random
    prev = {r["arxiv"]: r["celda"] for r in leer("previos.csv")}
    C = {r["n"]: r for r in leer("candidatos.csv")}
    L = defaultdict(list)
    for f in leer("cribado.csv"):
        g = 0 if f["pasa"] == "previo" else 1 if f["a"] == f["b"] == "si" else 2 if "si" in (f["a"], f["b"]) else 9
        cel = prev.get(C[f["n"]]["arxiv"]) if g == 0 else f["celda_b"] if f["celda_b"] in CELDAS else f["celda_a"]
        if g < 9 and cel in CELDAS:
            L[cel].append((g, f))
    for cel in CELDAS:
        random.Random(20270101).shuffle(L[cel])
        L[cel].sort(key=lambda x: x[0])
    return L, C


def textos():
    """Baja en orden hasta llenar el cupo de cada celda. Lo que no tiene copia accesible se anota y entra el siguiente. Reanudable."""
    (A / "textos").mkdir(exist_ok=True)
    L, C = orden()
    pdf = {str(r["n"]): r["pdf"] for r in jl("candidatos.jsonl")}
    est = {r["clave"]: r["estado"] for r in leer("textos.csv")} if (A / "textos.csv").exists() else {}
    filas, vistos = [], set()
    for cel in CELDAS:
        n = 0
        for g, f in L[cel]:
            k, ax = f["clave"], C[f["n"]]["arxiv"]
            if k in vistos:
                continue
            vistos.add(k)
            d = A / "textos" / f"{k}.txt"
            if n >= CUPO[cel]:
                e = "fuera_de_cupo"
            elif d.exists():
                e = "ok"
            elif est.get(k, "pendiente") not in ("pendiente", "fuera_de_cupo"):
                e = est[k]
            elif ax or pdf[f["n"]].startswith("http"):
                e = bajar(f"https://arxiv.org/pdf/{ax}" if ax else pdf[f["n"]], d)
                time.sleep(3 if ax else 0)
                print(cel, n, k, e, flush=True)
            else:
                e = "sin_copia_abierta"
            n += e == "ok"
            filas.append({"n": f["n"], "clave": k, "celda": cel, "grupo": ["previo", "ambos", "uno"][g], "estado": e, "titulo": f["titulo"]})
    escribir("textos.csv", filas)
    print({c: dict(Counter(f["estado"] for f in filas if f["celda"] == c)) for c in CELDAS})


def plano(t):
    t = unicodedata.normalize("NFKD", t).replace("-\n", "").replace("-\r\n", "")
    return re.sub(r"[^a-z0-9]+", "", t.lower())


def revisar_citas(fichas):
    """Una pieza en 1 necesita una cita que exista en el texto; si no, pasa a '?'. Un 0 admite cita vacía con razón."""
    malas = total = 0
    cache = {}
    for f in fichas:
        for c in f.get("condiciones", []):
            b = list(c["bits"])
            for i in range(6):
                q = plano((c.get("citas") or {}).get(str(i + 1)) or "")
                if f["clave"] not in cache:
                    cache[f["clave"]] = plano((A / "textos" / f"{f['clave']}.txt").read_text(encoding="utf-8"))
                if q:
                    total += 1
                    if q not in cache[f["clave"]]:
                        malas += 1
                        q = ""
                        if b[i] != "?":
                            c.setdefault("cita_no_hallada", []).append(i + 1)
                if b[i] == "1" and not q:
                    b[i] = "?"
            c["bits_citados"] = "".join(b)
    return malas, total


def lectura():
    R = {}
    for x in "ab":
        F = jl(f"lectura_{x}_*.jsonl")
        print(x, len(F), "fichas; citas no halladas %d de %d" % revisar_citas(F))
        R[x] = {f["clave"]: f for f in F}
    comunes = [k for k in R["a"] if k in R["b"]]
    print("comunes", len(comunes), "sirve: acuerdo %.2f kappa %.2f" % kappa([R["a"][k]["sirve"] for k in comunes], [R["b"][k]["sirve"] for k in comunes]))
    ambos = [k for k in comunes if R["a"][k]["condiciones"] and R["b"][k]["condiciones"]]
    pr = lambda x, k: R[x][k]["condiciones"][0]["bits_citados"]
    for i, n in enumerate(["Capacidad", "Geometría", "Pérdida", "Modos", "Redondeo", "Identidad"]):
        p = [(pr("a", k)[i], pr("b", k)[i]) for k in ambos]
        q = [x for x in p if "?" not in x]
        print(f"{n:10} acuerdo %.2f kappa %.2f" % kappa(*zip(*q)), f"| comparables {len(q)} de {len(p)}")
    print("las seis iguales:", sum(pr("a", k) == pr("b", k) for k in ambos), "de", len(ambos))
    with open(A / "lectura_ab.json", "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=0)


def resultado():
    """Estado de cada celda. Confirmado: el tercer lector da la combinación exacta y al menos uno de los dos primeros la leyó compatible (máximo dos `?`)."""
    T = {r["clave"]: r for r in leer("textos.csv")}
    R = json.load(open(A / "lectura_ab.json", encoding="utf-8"))
    F = jl("arbitraje_*.jsonl")
    print("arbitrados", len(F), "citas no halladas %d de %d" % revisar_citas(F))
    igual = lambda b, v: all(x in ("?", y) for x, y in zip(b, v)) and b.count("?") <= 2
    filas = []
    for f in F:
        for c in f["condiciones"]:
            b = c["bits_citados"]
            for v in CELDAS:
                if not igual(b, v):
                    continue
                ap = sum(any(igual(d["bits_citados"], v) for d in R[x][f["clave"]]["condiciones"]) for x in "ab")
                ex = sum(any(d["bits_citados"] == v for d in R[x][f["clave"]]["condiciones"]) for x in "ab")
                dom = CELDAS[v] in f["dominio"]
                filas.append({"celda": v, "estado": "confirmado" if b == v and ap else "dudoso", "en_dominio": "si" if dom else "no", "clave": f["clave"],
                              "titulo": T[f["clave"]]["titulo"], "dominio": f["dominio"], "papel": c["papel"], "bits": b, "lectores_exactos": ex, "lectores_compatibles": ap,
                              "binario": "si" if c.get("binario") else "no", "seguridad": c["seguridad"], "punto_debil": c["punto_debil"], "descripcion": c["descripcion"]})
    filas.sort(key=lambda r: (list(CELDAS).index(r["celda"]), r["estado"], r["en_dominio"] == "no", -r["lectores_exactos"], r["clave"]))
    escribir("ocupantes.csv", filas)
    for v in CELDAS:
        X = [r for r in filas if r["celda"] == v]
        k = lambda e, d: len({r["clave"] for r in X if r["estado"] == e and r["en_dominio"] == d})
        q = lambda b: len({r["clave"] for r in X if r["estado"] == "confirmado" and r["en_dominio"] == "si" and r["binario"] == b})
        print(v, f"[códigos de más de dos valores {q('no')}, de dos valores {q('si')}]", "confirmados en el dominio", k("confirmado", "si"), "fuera", k("confirmado", "no"), "| dudosos en", k("dudoso", "si"), "fuera", k("dudoso", "no"))
    C = {r["n"]: r["vias"].split(";") for r in leer("candidatos.csv")}
    n_de = {r["clave"]: r["n"] for r in leer("textos.csv")}
    L = {r["n"]: r for r in leer("cribado.csv")}
    rel = [n for n in C if "si" in (L[n]["a"], L[n]["b"])]
    I = {n for n in rel if any(w.startswith("indep") for w in C[n])}
    S = {n for n in rel if any(not w.startswith(("indep", "previos")) for w in C[n])}
    m = len(I & S)
    print("relevantes (algún `si`): vía fija", len(S), "| independiente", len(I), "| ambas", m, "| Chapman %.0f" % ((len(I) + 1) * (len(S) + 1) / (m + 1) - 1))
    con = {n_de[r["clave"]] for r in filas if r["estado"] == "confirmado"}
    print("vías de los confirmados:", Counter(("fija" if any(not w.startswith(("indep", "previos")) for w in C[n]) else "") + "+" + ("indep" if any(w.startswith("indep") for w in C[n]) else "") + "+" + ("previo" if "previos" in C[n] else "") for n in con))


# Tercera lectura (a mano, sobre el texto) donde los dos lectores no coinciden o donde S8 había dicho otra cosa.
FINAL_SUENO = {
    "2509.22925": ("no", "destilación común: el criterio la deja fuera; S8 también dijo no"),
    "1912.05492": ("no", "las transiciones inventadas son de AMA2, el método previo que usa de comparación; S8 lo había puesto en frontera"),
    "2106.04615": ("no", "se entrena con trayectorias reales de expertos y la búsqueda solo actúa; S8 lo había puesto en frontera por ser familia MuZero"),
    "1903.11277": ("frontera", "ambos lectores dijeron no; se mantiene S8: usa el clasificador de Latplan, que aprende con ejemplos generados"),
    "2612.45930": ("frontera", "aprende de sus propias muestras, pero un verificador externo las puntúa; igual que 1801.03526"),
    "2612.06003": ("frontera", "ídem, solo en la etapa final"),
}


def sueno():
    a, b = ({r["clave"]: r for r in jl(f"sueno_{x}_*.jsonl")} for x in "ab")
    T = [r for r in leer("textos.csv") if r["estado"] == "ok"]
    O = defaultdict(set)
    for r in leer("ocupantes.csv"):
        if r["estado"] == "confirmado":
            O[r["clave"]].add(r["celda"] + ("" if r["en_dominio"] == "si" else " (otro dominio)"))
    filas, malas = [], 0
    for r in T:
        k = r["clave"]
        x, y = a[k], b[k]
        txt = plano((A / "textos" / f"{k}.txt").read_text(encoding="utf-8"))
        malas += sum(bool(z["cita"]) and plano(z["cita"]) not in txt for z in (x, y))
        v, nota = FINAL_SUENO.get(k, (x["veredicto"], "") if x["veredicto"] == y["veredicto"] else ("SIN RESOLVER", ""))
        c = next((z for z in (y, x) if z["veredicto"] == v), y)
        filas.append({"clave": k, "titulo": r["titulo"], "celda_buscada": r["celda"], "ocupa": ";".join(sorted(O[k])), "final": v, "a": x["veredicto"], "b": y["veredicto"],
                      "que_aprende": c["que_aprende"], "de_donde": c["de_donde"], "cita": c["cita"], "nota": nota or c["nota"]})
    orden = ["estricto", "aprende_de_lo_imaginado", "frontera", "duda", "SIN RESOLVER", "no"]
    filas.sort(key=lambda f: (orden.index(f["final"]), f["clave"]))
    escribir("sueno.csv", filas)
    print("acuerdo %.2f kappa %.2f" % kappa([a[r["clave"]]["veredicto"] for r in T], [b[r["clave"]]["veredicto"] for r in T]), "| citas no halladas", malas)
    print(Counter(f["final"] for f in filas))
    print("entre los que ocupan celda:", Counter(f["final"] for f in filas if f["ocupa"]))


if __name__ == "__main__":
    {"--cribado": cribado, "--textos": textos, "--lectura": lectura, "--resultado": resultado, "--sueno": sueno}[sys.argv[1]]()
