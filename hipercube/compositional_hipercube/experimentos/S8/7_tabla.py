"""Acuerdo entre lectores, veredicto final y tabla de combinación por fase.
Uso: python3 7_tabla.py  ->  datos/desacuerdos.csv, resultados/tabla_fase.csv, resultados/igualdad_dormida.csv, resultados/resumen.txt"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

D = Path(__file__).resolve().parent
H = D.parent.parent
leer = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
S = {r["clave"]: r for r in leer(D / "datos/clasificacion.csv")}
C = leer(D / "datos/condiciones.csv")
L2 = {r["clave"]: r for r in leer(D / "datos/lector2.csv")}
# Desacuerdos: gana lo que se puede mostrar con una cita; si no se puede, duda.
R = {
 "1903.11277": ("frontera", "Hay cita de que usa AMA2, la parte de Latplan que aprende con pares generados"),
 "1912.05492": ("frontera", "Hay cita de las transiciones falsas con que aprende"),
 "2106.04615": ("no", "Cita del segundo lector: aprende de trayectorias fijas; la búsqueda no entrena la red"),
 "2209.06356": ("frontera", "Cita de los dos: aprende sobre pares hipotéticos, sin fase aparte"),
 "2407.19532": ("duda", "El texto no dice cómo aprende la política de IRIS"),
 "2612.12052": ("frontera", "Resuelve el modelo sin muestrear pasos; así lo fija el plan"),
 "2404.18464": ("no", "Simulador dado, no aprendido"),
 "2503.20425": ("no", "No describe pasos inventados para aprender"),
}
comunes = [k for k in L2 if k in S]
des = [k for k in comunes if S[k]["sueno"] != L2[k]["sueno"]]
assert set(des) == set(R), set(des) ^ set(R)
final = {k: R[k][0] if k in R else S[k]["sueno"] for k in S}
escribir = lambda p, T: (lambda f: (lambda w: (w.writeheader(), w.writerows(T)))(csv.DictWriter(f, T[0])))(open(p, "w", newline="", encoding="utf-8"))
escribir(D / "datos/desacuerdos.csv", [{"clave": k, "lector1": S[k]["sueno"], "lector2": L2[k]["sueno"], "final": R[k][0], "motivo": R[k][1]} for k in sorted(des)])

base = {r["bits"]: r for r in leer(H / "sueno_vigilia/cruce/sueno_por_combinacion.csv")}
comp = lambda b, v: all(x in ("?", y) for x, y in zip(b, v))
# Dudosos de los 101 que se resuelven leyendo su propia ficha: no pueden ser esa combinación.
FUERA = {("hafner2020dreamerv1", "accion"), ("sekar2020plan2explore", "accion"), ("meo2025gitstorm", "estado"), ("nijjer2026dreamrehearsal", "estado")}
K2 = "agliari2019dreamrig agliari2023unlearn bazhenov2026src benedetti2022unlearn golden2022sleep gonzalez2020sleep krishnan2019sleep krishnan2024unsup kubo2025eqprop sleephomeo2026 tadros2022src 2011.14960 2601.17523 2003.11859".split()
viejos = defaultdict(set)
firme_estricto = defaultdict(set)  # los 101 sin los de nivel «frontera», para medirlos como a los nuevos
vig = defaultdict(set)
for p in sorted((H / "sueno_vigilia/extraccion").glob("*.json")):
    j = json.loads(p.read_text(encoding="utf-8"))
    for c in j["condiciones"]:
        for v in base:
            if comp(c["bits"], v):
                if c.get("fase") in ("sueño", "ambas") and "?" in c["bits"] and (j["paper_id"], c["locus"]) not in FUERA:
                    viejos[v].add(j["paper_id"])
                if c.get("fase") in ("sueño", "ambas") and "?" not in c["bits"] and j["nivel"] != "frontera":
                    firme_estricto[v].add(j["paper_id"])
                if c.get("fase") == "vigilia" and "?" not in c["bits"]:
                    vig[v].add(j["paper_id"])
T = []
for v, b in base.items():
    fi = set(filter(None, b["papers"].split(";")))
    n = defaultdict(set)
    for c in C:
        if not c["bits"] or not comp(c["bits"], v):
            continue
        e, claro = final[c["clave"]], "?" not in c["bits"]
        dorm = c["fase"] in ("sueño", "ambas")
        if not dorm:
            claro and n["vigilia"].add(c["clave"])
        elif e == "sí" and claro:
            n["sin2" if c["clave"] not in L2 else "nuevo"].add(c["clave"])  # sin2: vacía desde que DeepCubeAI quedó dudoso
        elif e == "sí" or (e in ("frontera", "duda") and claro):
            n["quiza"].add(c["clave"])
        elif e in ("frontera", "duda"):
            n["quiza"].add(c["clave"])
    q = (viejos[v] - fi) | (n["quiza"] - n["nuevo"] - n["sin2"])
    T.append({"bits": v, "en_todo_el_mapa": b["trabajos_en_todo_el_mapa"], "durmiendo_101": len(fi), "durmiendo_101_sin_frontera": len(firme_estricto[v]), "durmiendo_nuevos": len(n["nuevo"]), "nuevo_sin_segunda_lectura": len(n["sin2"]),
              "dudosos_o_frontera": len(q), "seguros_si_K2_cuenta": len(fi) + len(n["nuevo"]) + len(q & (set(K2) if v == "100010" else {"s2_0367b1f4541e"} if v == "100011" else set())), "de_ellos_solo_por_K2": len(q & set(K2)) if comp("?00010", v) else 0, "solo_despiertos": len(vig[v] | n["vigilia"]),
              "nuevos": ";".join(sorted(n["nuevo"] | n["sin2"])), "que_representa": ";".join(sorted({c["locus"] for c in C if c["bits"] == v and c["fase"] != "vigilia" and c["clave"] in n["nuevo"] | n["sin2"]})), "dudosos": ";".join(sorted(q))})
escribir(D / "resultados/tabla_fase.csv", T)
ig = [{"clave": k, "sueno": final.get(k, "sí (101)"), "estados": r["estados"], "igualdad": r["igualdad"], "cita": r["cita_igualdad"]} for k, r in L2.items() if r["igualdad"] in ("exacta", "aproximada")]
ig += [{"clave": "s2_0367b1f4541e", "sueno": "sí", "estados": "aprendidos", "igualdad": "exacta", "cita": "During training and search, two latent states are considered equal if 100% of the bits in the latent state are equal (sección 5)"}]
escribir(D / "resultados/igualdad_dormida.csv", sorted(ig, key=lambda r: (r["igualdad"], r["estados"], r["sueno"])))
o = []
o.append(f"Trabajos revisados: {len(S)}. Final: {dict(Counter(final.values()))}")
for g in ("mapa", "direccion_a", "busqueda"):
    o.append(f"  {g}: {dict(Counter(final[k] for k in S if S[k]['origen'] == g))}")
no15 = [k for k in comunes if S[k]["sueno"] == "no"]
o.append(f"Acuerdo entre lectores: {len(comunes) - len(des)} de {len(comunes)}; en los {len(no15)} `no` mezclados: {sum(L2[k]['sueno'] == 'no' for k in no15)}")
o.append(f"Combinaciones usadas durmiendo: antes {sum(t['durmiendo_101'] > 0 for t in T)} de 24; ahora {sum(t['durmiendo_101'] + t['durmiendo_nuevos'] > 0 for t in T)}, y {sum(t['durmiendo_101'] + t['durmiendo_nuevos'] + t['nuevo_sin_segunda_lectura'] > 0 for t in T)} contando lo que no tuvo segunda lectura")
for t in T:
    o.append("  " + " | ".join(str(t[c]) for c in ("bits", "en_todo_el_mapa", "durmiendo_101", "durmiendo_nuevos", "nuevo_sin_segunda_lectura", "dudosos_o_frontera", "de_ellos_solo_por_K2", "nuevos")))
o.append(f"Con el criterio de los nuevos en los 101 (sin frontera): {sum(t['durmiendo_101_sin_frontera'] > 0 for t in T)} de 24 antes; {sum(t['durmiendo_101_sin_frontera'] + t['durmiendo_nuevos'] > 0 for t in T)} ahora. Cambian: " + ", ".join(f"{t['bits']} {t['durmiendo_101']}→{t['durmiendo_101_sin_frontera']}" for t in T if t["durmiendo_101"] != t["durmiendo_101_sin_frontera"]))
o.append(f"Si dos valores (K = 2) cuentan como capacidad limitada: {sum(t['seguros_si_K2_cuenta'] > 0 for t in T)} de 24; " + ", ".join(f"{t['bits']} {t['durmiendo_101'] + t['durmiendo_nuevos']}→{t['seguros_si_K2_cuenta']}" for t in T if t["seguros_si_K2_cuenta"] != t["durmiendo_101"] + t["durmiendo_nuevos"]))
fr = {c["bits"] for c in C if final[c["clave"]] == "frontera" and c["fase"] != "vigilia" and c["bits"] and "?" not in c["bits"]} & set(base)
o.append(f"Con el criterio de los 101 en los nuevos (frontera cuenta), estas claras sumarían: {sorted(fr)}")
sb = sorted({c["clave"] for c in C if not c["bits"] and final[c["clave"]] in ("sí", "frontera", "duda")})
o.append("Sueñan o están en la frontera, pero sin piezas asignadas, así que NO entran en la tabla: " + ", ".join(f"{k} ({final[k]})" for k in sb))
for v in ("100010", "100011", "111111"):
    o.append(f"{v} dudosos: " + next(t["dudosos"] for t in T if t["bits"] == v))
(D / "resultados/resumen.txt").write_text("\n".join(o) + "\n", encoding="utf-8")
print("\n".join(o))
