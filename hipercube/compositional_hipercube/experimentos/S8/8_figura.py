"""Figura: qué combinaciones se usan durmiendo, antes y ahora. Uso: python3 8_figura.py  ->  web/sitio/figuras/S8_antes_ahora.svg"""
import csv
from pathlib import Path
D = Path(__file__).resolve().parent
T = {r["bits"]: r for r in csv.DictReader(open(D / "resultados/tabla_fase.csv", encoding="utf-8"))}
F = [("111110", "A complejo"), ("100010", "A simple"), ("100011", "A simple + igualdad"), ("111111", "A complejo + igualdad"), ("101110", "códigos vecinos y al azar"), ("110110", "categorías al azar")]
o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 330" font-family="system-ui, sans-serif" font-size="14">', '<rect width="640" height="330" fill="#fff"/>',
     '<g fill="#444" font-weight="600"><text x="16" y="28">Combinación</text><text x="330" y="28" text-anchor="middle">Antes</text><text x="430" y="28" text-anchor="middle">Ahora</text><text x="555" y="28" text-anchor="middle">Si 2 valores cuentan</text></g>']
for i, (b, n) in enumerate(F):
    t, y = T[b], 60 + 44 * i
    a = int(t["durmiendo_101"]); h = a + int(t["durmiendo_nuevos"]); s = int(t["nuevo_sin_segunda_lectura"])
    o.append(f'<text x="16" y="{y}" font-family="monospace" fill="#111">{b}</text><text x="84" y="{y}" fill="#444">{n}</text>')
    for x, v, m in ((330, a, ""), (430, h + s, "*" if s else "")):
        o.append(f'<rect x="{x-34}" y="{y-21}" width="68" height="31" rx="6" fill="{"#2a78d6" if v else "#fff"}" stroke="{"#2a78d6" if v else "#999"}"{"" if v else " stroke-dasharray=\"4 3\""}/><text x="{x}" y="{y}" text-anchor="middle" fill="{"#fff" if v else "#444"}">{v}{m}</text>')
    o.append(f'<text x="555" y="{y}" text-anchor="middle" fill="#444">{t["seguros_si_K2_cuenta"]}</text>')
o.append('<text x="16" y="318" font-size="12" fill="#555">Trabajos que usan cada combinación mientras duermen. «Si 2 valores cuentan»: la otra lectura posible.</text></svg>')
(D.parents[3] / "web/sitio/figuras/S8_antes_ahora.svg").write_text("\n".join(o), encoding="utf-8")
