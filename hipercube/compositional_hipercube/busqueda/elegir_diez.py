"""Elige 10 artículos para la revisión humana: 7 en que los dos modelos no coinciden en si pasa o no, y 3 en que
coinciden (S1, S2 y un descartado). Solo con resumen y arXiv. Determinista. Escribe la hoja sin las respuestas y su clave."""
import csv
import gzip
import io
import json
import random
from pathlib import Path

BUS = Path(__file__).resolve().parent
D = BUS / "cribado" / "nivel1"
HOJA = BUS.parents[2] / "avance" / "21.12.26 - 27.12.26" / "revision_10_papers.md"


def main():
    with gzip.open(BUS / "candidatos_nivel1.csv.gz") as g:
        ax = {r["s2"]: r["arxiv"] for r in csv.DictReader(io.TextIOWrapper(g, encoding="utf-8"))}
    k = list(csv.DictReader(open(D / "revision2_clave.csv", encoding="utf-8")))
    s = [json.loads(x) for x in open(D / "revision2_salida.jsonl", encoding="utf-8") if x.strip()]
    r = [{**a, "opus": b["decision"], "opus_codigo": b["codigo"]} for a, b in zip(k, s) if ax.get(a["s2"]) and b["codigo"] != "D2"]
    rng = random.Random(10)
    el = rng.sample([x for x in r if (x["decision"] == "no") != (x["opus"] == "no")], 7)
    for c in ("S1", "S2", "N3"):
        el += rng.sample([x for x in r if x["codigo"] == c and x["opus"] == x["decision"]], 1)
    rng.shuffle(el)
    with open(D / "diez_clave.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["i", "s2", "titulo", "sonnet", "opus"])
        w.writerows([i, x["s2"], x["titulo"], x["codigo"], x["opus_codigo"]] for i, x in enumerate(el, 1))
    L = ["# Tus 10 papers", "",
         "Lee el título y el resumen (*abstract*) en el enlace y responde: **¿vale la pena abrir el paper completo?**", "",
         "- **sí:** propone, cambia o estudia alguna de las seis piezas.",
         "- **duda:** podría tocar alguna, pero el resumen no alcanza para saberlo, o la usa solo como herramienta.",
         "- **no:** claramente estudia otra cosa.", "",
         "Que el resumen no mencione una comparación **no** es motivo para poner «no». No mires `diez_clave.csv` antes.", "",
         "| # | Paper | sí / duda / no | Por qué (opcional) |", "|---:|---|---|---|"]
    L += [f"| {i} | [{x['titulo']}](https://arxiv.org/abs/{ax[x['s2']]}) | | |" for i, x in enumerate(el, 1)]
    HOJA.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print(HOJA.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
