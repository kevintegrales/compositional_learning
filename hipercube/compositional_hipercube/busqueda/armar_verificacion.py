"""Segunda revisión: lista, sin el veredicto del primer lector, las comparaciones que cambian exactamente un bit y no tienen «?».
Uso: python busqueda/armar_verificacion.py N  -> lectura/verificacion/lista_N.jsonl (solo las que no están en listas anteriores)"""
import json
import sys
from pathlib import Path

L = Path(__file__).resolve().parent / "lectura"


def main():
    V = L / "verificacion"
    n = int(sys.argv[1])
    ya = {json.loads(x)["id"] for i in range(1, n) for x in open(V / f"lista_{i}.jsonl", encoding="utf-8")}
    out = []
    for f in sorted((L / "fichas").glob("*.jsonl")):
        for linea in f.read_text(encoding="utf-8").splitlines():
            x = json.loads(linea)
            c = {k["id"]: k for k in x.get("condiciones", [])}
            for i, y in enumerate(x.get("comparaciones", []), 1):
                a, b = c[y["a"]], c[y["b"]]
                dif = [j + 1 for j in range(6) if a["bits"][j] != b["bits"][j]]
                k = f"{x['clave']}#{i}"
                if len(dif) == 1 and "?" not in a["bits"] + b["bits"] and k not in ya:
                    out.append({"id": k, "locus_a": a["locus"], "locus_b": b["locus"], "bits_a": a["bits"], "bits_b": b["bits"],
                                "bit": dif[0], "a": a["descripcion"], "b": b["descripcion"], "ubicacion": y.get("ubicacion"),
                                "metrica": y.get("metrica"), "valor_a": y.get("valor_a"), "valor_b": y.get("valor_b")})
    (V / f"lista_{n}.jsonl").write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in out), encoding="utf-8")
    print(len(out), [(o["id"], o["bits_a"], o["bits_b"]) for o in out])


if __name__ == "__main__":
    main()
