"""Valida y resume las fichas de lectura (lectura/fichas/*.jsonl). Determinista: recalcula el tipo de cada comparación desde los bits
y comprueba que cada cita exista en el texto. Uso: python busqueda/evaluar_lectura.py  ->  lectura/resumen.csv, lectura/comparaciones.csv"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

from terminos import comprimir

BUS = Path(__file__).resolve().parent
L = BUS / "lectura"
SALIDAS = {"limpia", "confundida", "solo_uso", "nada"}


def main():
    with open(BUS / "prioritarios.csv", encoding="utf-8") as f:
        meta = {r["arxiv"].replace("/", "_") or "s2_" + r["s2"][:12]: r for r in csv.DictReader(f)}
    esperadas = {}
    for p in sorted(L.glob("lotes_*.json")):
        for i, lote in enumerate(json.loads(p.read_text()), 1):
            esperadas[f"{p.stem[6:]}_{i:02d}"] = lote
    res, comp, prob = [], [], []
    for nombre, lote in esperadas.items():
        ruta = L / "fichas" / f"{nombre}.jsonl"
        if not ruta.exists():
            continue
        filas = []
        for n, x in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
            if x.strip():
                try:
                    filas.append(json.loads(x))
                except json.JSONDecodeError as e:
                    prob.append(f"{nombre}:{n} JSON inválido ({e})")
        if [f["clave"] for f in filas] != lote:
            prob.append(f"{nombre}: claves distintas de las esperadas; faltan {set(lote) - {f['clave'] for f in filas}}")
        for f in filas:
            k = f["clave"]
            if k not in lote:
                continue
            texto = comprimir((BUS / "textos" / f"{k}.txt").read_text(encoding="utf-8"))[0]
            cond = {c["id"]: c for c in f.get("condiciones", [])}
            for c in cond.values():
                if not re.fullmatch(r"[01?]{6}", c["bits"]):
                    prob.append(f"{k}: bits {c['bits']}")
            tipos = []
            for c in f.get("comparaciones", []):
                a, b = cond.get(c["a"]), cond.get(c["b"])
                if not a or not b:
                    prob.append(f"{k}: comparación con condición desconocida")
                    continue
                dif = [i + 1 for i, (x, y) in enumerate(zip(a["bits"], b["bits"])) if x != y and "?" not in x + y]
                inc = any("?" in x + y for x, y in zip(a["bits"], b["bits"]))
                ci = comprimir(c.get("cita", ""))[0]
                cita = len(ci) > 25 and ci in texto
                tipo = "sin_cambio" if not dif and not inc else "limpia" if (len(dif) == 1 and not inc and a["locus"] == b["locus"]
                        and c["tipo"] == "limpia" and cita) else "confundida"
                tipos.append(tipo)
                comp.append([k, meta[k]["titulo"], a["locus"], a["bits"], b["bits"], ";".join(map(str, dif)), tipo, c["tipo"], c["resultado"],
                             c.get("metrica", ""), c.get("valor_a", ""), c.get("valor_b", ""), c.get("ubicacion", ""),
                             "sí" if cita else "no", " | ".join(c.get("confusores") or []), a["descripcion"], b["descripcion"]])
            if f["salida"] not in SALIDAS:
                prob.append(f"{k}: salida {f['salida']}")
            real = "nada" if f["salida"] == "nada" else "limpia" if "limpia" in tipos else "confundida" if "confundida" in tipos else "solo_uso"
            res.append([k, meta[k]["s2"], meta[k]["titulo"], meta[k]["via"], meta[k]["codigo"], real, f["salida"],
                        ";".join(sorted({c["bits"] for c in cond.values()})), f.get("motivo", "")])
    for nom, cab, filas in (("resumen", "clave s2 titulo via codigo salida salida_modelo bits motivo", res),
                            ("comparaciones", "clave titulo locus bits_a bits_b cambian tipo tipo_modelo resultado metrica valor_a valor_b "
                             "ubicacion cita_verificada confusores desc_a desc_b", comp)):
        with open(L / f"{nom}.csv", "w", newline="", encoding="utf-8") as g:
            w = csv.writer(g)
            w.writerow(cab.split())
            w.writerows(filas)
    print(len(res), "fichas:", dict(Counter(r[5] for r in res)), "| comparaciones:", dict(Counter(c[6] for c in comp)),
          "| citas no halladas:", sum(c[13] == "no" for c in comp))
    print("\n".join(prob) or "sin problemas de formato")


if __name__ == "__main__":
    main()
