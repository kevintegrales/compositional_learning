"""Paso 5: arma los extractos y los lotes de lectura desde prioritarios.csv y busqueda/textos. Determinista.
Orden de lectura: 1) pieza 2 o 6; 2) S1 con pieza 3 o 4; 3) el resto. Desempate: menos piezas y luego identificador.
Uso: python busqueda/preparar_lectura.py [--via citas|dirigida|abiertas]   ->  lectura/entrada/*.txt y lectura/lotes_<via>.json"""
import argparse
import csv
import json
from pathlib import Path

from detectar import cuerpo, pasajes

BUS = Path(__file__).resolve().parent
TAM, INICIO, MARGEN, TOPE = 12, 3500, 350, 16000


def turno(r):
    p = set(filter(None, r["piezas"].split(";")))
    return (1 if p & {"2", "6"} else 2 if p & {"3", "4"} else 3, len(p) or 9, r["s2"])


def extracto(r, t):
    c = cuerpo(t)
    marcas = sorted((max(0, a - MARGEN), min(len(c), b + MARGEN), k) for k, v in pasajes(c).items() for a, b in v)
    vent = []
    for a, b, k in marcas:
        if vent and a <= vent[-1][1]:
            vent[-1][1] = max(b, vent[-1][1])
            vent[-1][2].add(k)
        else:
            vent.append([a, b, {k}])
    vent.sort(key=lambda v: (-len(v[2]), v[0]))
    usados, n = [], INICIO
    for v in vent:
        if n + v[1] - v[0] <= TOPE:
            usados.append(v)
            n += v[1] - v[0]
    s = f"TÍTULO: {r['titulo']}\n\n== COMIENZO\n{c[:INICIO]}\n"
    for a, b, k in sorted(usados, key=lambda v: v[0]):
        s += f"\n== PASAJE ({', '.join(sorted(k))})\n{c[a:b]}\n"
    return s + f"\n({len(vent) - len(usados)} pasajes no incluidos; están en el texto completo)\n"


def main():
    via = argparse.ArgumentParser()
    via.add_argument("--via", default="citas")
    via = via.parse_args().via
    with open(BUS / "prioritarios.csv", encoding="utf-8") as f:
        filas = sorted((r for r in csv.DictReader(f) if r["via"] == via or via == "abiertas" and not r["arxiv"]), key=turno)
    ent = BUS / "lectura" / "entrada"
    ent.mkdir(parents=True, exist_ok=True)
    with open(BUS / "textos.csv", encoding="utf-8") as f:
        fallidos = {r["s2"] for r in csv.DictReader(f) if r["estado"].startswith(("http", "no_es", "texto_"))}
    claves = []
    for r in filas:
        k = r["arxiv"].replace("/", "_") or ("s2_" + r["s2"][:12] if via == "abiertas" else "")
        ruta = BUS / "textos" / f"{k}.txt"
        if not k or r["s2"] in fallidos or via == "abiertas" and not ruta.exists():
            continue
        claves.append(k)  # los lotes no dependen de cuántos textos se hayan bajado ya
        if ruta.exists():
            (ent / f"{k}.txt").write_text(extracto(r, ruta.read_text(encoding="utf-8")), encoding="utf-8")
    lotes = [claves[i:i + TAM] for i in range(0, len(claves), TAM)]
    (BUS / "lectura" / f"lotes_{via}.json").write_text(json.dumps(lotes, indent=0), encoding="utf-8")
    listos = [i for i, x in enumerate(lotes, 1) if all((ent / f"{k}.txt").exists() for k in x)]
    print(len(filas), "prioritarios;", len(claves), "con arXiv;", len(lotes), "lotes; completos:", listos)


if __name__ == "__main__":
    main()
