"""Define las semillas y la base de la búsqueda. Determinista. Escribe busqueda/base.csv.

SEMILLA = artículo que ya conocíamos antes de cualquier búsqueda y que quedó anotado como tal:
  a) los marcados «candidato» en corpus/semilla.csv (bibliografía del capítulo, fijada el 08-11-2026 antes de
     buscar; quedan fuera los marcados como exclusión: teoría, métricas, fenómenos de colapso);
  b) los dos «papers obligatorios» de sueno_vigilia/plan.md, entregados por el usuario.
Un artículo no pasa a ser semilla por haber quedado incluido después.

INCLUIDO = cualquier otro artículo incluido en el corpus general o en el de sueño-vigilia.
"""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
OBLIGATORIOS = ("bazhenov2026src", "behrouz2026llmsleep")


def leer(ruta):
    with open(RAIZ / ruta, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    general = {r["paper_id"]: r for r in leer("corpus/corpus.csv")}
    sv = {r["paper_id"]: r for r in leer("sueno_vigilia/corpus/corpus_sv.csv")}
    sem = {r["paper_id"] for r in leer("corpus/semilla.csv") if r["estado_preliminar"] == "candidato"} | set(OBLIGATORIOS)
    en_g = {k for k, r in general.items() if r["incluido"] in ("sí", "eje")}
    en_s = {k for k, r in sv.items() if r["incluido"] == "sí"}
    filas = []
    for k in sorted(sem | en_g | en_s):
        r = general.get(k) or sv[k]
        corpus = "+".join([c for c, s in (("general", en_g), ("sueno_vigilia", en_s)) if k in s]) or "ninguno"
        filas.append({"paper_id": k, "titulo": r["titulo"], "enlace": r["enlace"], "rol": "semilla" if k in sem else "incluido",
                      "corpus": corpus, "grupo": r["grupo"] if k in general else "sv_" + r["grupo"]})
    with open(RAIZ / "busqueda" / "base.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(len(filas), "en la base;", sum(r["rol"] == "semilla" for r in filas), "semillas;",
          sum(r["rol"] == "semilla" and r["corpus"] == "ninguno" for r in filas), "semillas que no están incluidas en ningún corpus")


if __name__ == "__main__":
    main()
