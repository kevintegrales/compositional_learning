"""Respaldo de Semantic Scholar: busca en el texto completo de cada artículo de la base el título de los demás.
Compara solo letras y dígitos, así que no le afectan los cortes de línea. Determinista.
Lee auditoria/papers/*.txt (se bajan con auditoria/preparar_172.py; no van en git) y escribe enlaces_texto.csv."""
import csv
import json
from pathlib import Path

from candidatos import leer_csv, norm
from terminos import comprimir

RAIZ = Path(__file__).resolve().parents[1]
MINIMO = 25  # títulos más cortos (en caracteres) darían coincidencias casuales

# obras que circulan con otro título, o con uno corto pero inconfundible
ALIAS = {
    "ellis2021dreamcoder": {"dreamcoderbootstrapping", "dreamcodergrowing"},
    "ha2018worldmodels": {"recurrentworldmodelsfacilitate"},
    "makhzani2013ksparse": {"ksparseautoencoders"},
}


def main():
    base = leer_csv(RAIZ / "busqueda" / "base.csv")
    s2 = json.loads((RAIZ / "busqueda/crudo/nivel1/semillas.json").read_text(encoding="utf-8"))
    tit = {r["paper_id"]: {t for t in (norm(r["titulo"]), norm(s2.get(r["paper_id"], {}).get("title"))) if len(t) >= MINIMO}
           for r in base}
    for k, extra in ALIAS.items():
        tit[k] |= extra
    print("sin título largo:", [k for k, t in tit.items() if not t])
    filas, sin = [], []
    for r in base:
        ruta = RAIZ / "auditoria" / "papers" / f"{r['paper_id']}.txt"
        if not ruta.exists():
            sin.append(r["paper_id"])
            continue
        texto = comprimir(ruta.read_text(encoding="utf-8", errors="replace"))[0]
        filas += [(r["paper_id"], k) for k, ts in tit.items() if k != r["paper_id"] and any(t in texto for t in ts)]
    with open(RAIZ / "busqueda" / "enlaces_texto.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cita", "citado"])
        w.writerows(filas)
    print("enlaces:", len(filas), "| sin texto:", sin)


if __name__ == "__main__":
    main()
