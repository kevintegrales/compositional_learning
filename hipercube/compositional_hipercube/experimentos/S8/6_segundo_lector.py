"""Lista a ciegas para el segundo lector: todos los sí, frontera y duda con texto, 15 `no` al azar (semilla 0) y 5 dudosos de los 101.
Uso: python3 6_segundo_lector.py  ->  datos/lector2_lista.txt  (mezclada; no dice qué respondió el primero)"""
import csv
import random
from pathlib import Path
D = Path(__file__).resolve().parent
S = list(csv.DictReader(open(D / "datos/clasificacion.csv", encoding="utf-8")))
hay = lambda k: (D / "textos" / f"{k}.txt").exists()
a = [s["clave"] for s in S if s["sueno"] in ("sí", "frontera", "duda") and hay(s["clave"]) and s["clave"] not in ("2502.11537", "s2_0367b1f4541e")]  # la segunda se leyó después, por separado
random.seed(0)
b = random.sample(sorted(s["clave"] for s in S if s["sueno"] == "no" and hay(s["clave"])), 15)
c = [k for k in ("hasselt2019parametric", "shinde2026scm", "marinari2026dreaming", "behrouz2026llmsleep", "llmdream2026") if hay(k)]
L = a + b + c
random.shuffle(L)
(D / "datos/lector2_lista.txt").write_text("\n".join(L) + "\n")
print(len(a), len(b), len(c), len(L))
