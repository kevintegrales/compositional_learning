"""Arma la segunda revisión, a ciegas: 150 descartados al azar + 30 que pasaron, mezclados y sin marcar. Determinista.
Uso: python busqueda/revisar_descartados.py CARPETA_DE_TRABAJO"""
import csv
import json
import random
import sys
from pathlib import Path

D = Path(__file__).resolve().parent / "cribado" / "nivel1"


def main():
    r = [x for x in csv.DictReader(open(D / "decisiones.csv", encoding="utf-8")) if x["origen"] == "candidato"]
    rng = random.Random(20261227)
    el = rng.sample([x for x in r if x["decision"] == "no"], 150) + rng.sample([x for x in r if x["decision"] != "no"], 30)
    rng.shuffle(el)
    txt = {(x["lote"], x["n"]): json.loads(l) for b in {x["lote"] for x in el}
           for x, l in zip([{"lote": b, "n": str(i)} for i in range(1, 999)],
                           (D / f"entrada_{int(b):02d}.jsonl").read_text(encoding="utf-8").splitlines())}
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    lin = []
    with open(D / "revision2_clave.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["m", "lote", "n", "s2", "titulo", "decision", "codigo"])
        for m, x in enumerate(el, 1):
            e = txt[x["lote"], x["n"]]
            w.writerow([m, x["lote"], x["n"], x["s2"], x["titulo"], x["decision"], x["codigo"]])
            lin.append(json.dumps({"n": m, "titulo": e["titulo"], "resumen": e["resumen"]}, ensure_ascii=False) + "\n")
            assert e["titulo"] == x["titulo"]
    for j in range(0, len(lin), 45):
        (out / f"rev_{j // 45 + 1}.jsonl").write_text("".join(lin[j:j + 45]), encoding="utf-8", newline="\n")
    print(len(lin), "en", out)


if __name__ == "__main__":
    main()
