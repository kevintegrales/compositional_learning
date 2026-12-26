"""Paso 4 de la arquitectura: qué artículos del cribado se leen a texto completo. Determinista, sin modelos.

Entra a la lista quien pasó el cribado y cumple una de estas dos condiciones:
  - S1: su resumen anuncia una comparación en alguna pieza;
  - S2 con la pieza 2 o la 6: trata justo de las piezas donde el mapa tiene los huecos.
En la vía dirigida entran S1, todos los S2 y las dudas (D1-D3) marcadas con la pieza 2 o 6: esas consultas ya buscan ahí, y el
resumen rara vez nombra la pieza (el cribado la marcó en 3 de 18 controles que cambian la 2).
El resto queda en decisiones.csv como «guardado sin leer»: no está descartado.

Uso: python busqueda/prioritarios.py   ->  prioritarios.csv (s2, arxiv, codigo, piezas, titulo, via)"""
import csv
import gzip
import io
from collections import Counter
from pathlib import Path

BUS = Path(__file__).resolve().parent
HUECOS = {"2", "6"}


def entra(r, via):
    hueco = HUECOS & set(r["piezas"].split(";"))
    if via == "dirigida":
        return r["decision"] == "si" or r["decision"] == "duda" and hueco
    return r["codigo"] == "S1" or r["codigo"] == "S2" and hueco


def leer(ruta):
    with (gzip.open(ruta, "rt", encoding="utf-8") if ruta.suffix == ".gz" else open(ruta, encoding="utf-8")) as f:
        return list(csv.DictReader(f))


def main():
    ax = {r["s2"]: r["arxiv"] for r in leer(BUS / "candidatos_nivel1.csv.gz")}
    fuentes = [("citas", [r for r in leer(BUS / "cribado/nivel1/decisiones.csv") if r["origen"] == "candidato"])]
    dirig = BUS / "cribado/dirigidas/decisiones.csv"
    if dirig.exists():
        ax.update({r["s2"]: r["arxiv"] for r in leer(BUS / "dirigidas_resultados.csv.gz")})
        fuentes.append(("dirigida", [r for r in leer(dirig) if r["origen"] == "candidato"]))
    filas = {}
    for via, rs in fuentes:
        for r in rs:
            if entra(r, via):
                filas.setdefault(r["s2"], [r["s2"], ax.get(r["s2"], ""), r["codigo"], r["piezas"], r["titulo"], via])
    filas = sorted(filas.values(), key=lambda f: (f[5], f[2], f[0]))
    with open(BUS / "prioritarios.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["s2", "arxiv", "codigo", "piezas", "titulo", "via"])
        w.writerows(filas)
    print(len(filas), Counter((f[5], f[2]) for f in filas), "sin arXiv:", sum(not f[1] for f in filas))


if __name__ == "__main__":
    main()
