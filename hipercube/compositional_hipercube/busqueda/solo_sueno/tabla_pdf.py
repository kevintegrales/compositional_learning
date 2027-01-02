"""Dibuja las dos tablas con sus celdas verdes. Uso: python3 tabla_pdf.py -> tablas.html (se imprime a PDF con Chromium)."""
import csv, re
from pathlib import Path
A = Path(__file__).resolve().parent
COL = ["control", "imagen", "memoria", "representacion", "programas", "audio", "busqueda", "otros"]
NOM = ["Control", "Imagen y video", "Memoria y sueño", "Represen­tación", "Programas", "Audio y voz", "Búsqueda", "Otros"]
V, cur = {}, None
for l in (A / "resumen.txt").read_text(encoding="utf-8").splitlines():
    if m := re.match(r"== (\w+)", l): cur = m[1]; V[cur] = {}
    if m := re.match(r"  VERDE (\d{6}) (\w+): vecinos (\d+)", l): V[cur][m[1], m[2]] = int(m[3])
h = ["""<meta charset=utf-8><style>@page{size:A4;margin:13mm 14mm}body{font:10pt/1.35 'DejaVu Sans',Arial,sans-serif;color:#222}h1{font-size:15pt;margin:0 0 4px}h2{font-size:11.5pt;margin:0 0 4px}
table{border-collapse:collapse;width:100%;font-size:8.6pt}th{background:#e8ecf3;font-weight:600;padding:4px 3px;vertical-align:bottom}td{padding:2.6px 3px;text-align:center;border-bottom:1px solid #e3e3e3}td:first-child{font-family:'DejaVu Sans Mono',monospace}
.f{background:#4fb477;font-weight:700}.g{background:#cdeed9}section{break-after:page}section:last-child{break-after:auto}p{margin:5px 0}.k{display:inline-block;width:11px;height:11px;vertical-align:-1px}.z{color:#aaa}</style>"""]
T = {"estricto": "Solo sueño-vigilia estricto", "ampliada": "Estricto + los que aprenden de lo imaginado"}
for n in T:
    R = list(csv.DictReader(open(A / f"tabla_{n}.csv", encoding="utf-8"))); tot, R = R[0], R[1:]
    h.append(f"<section><h1>{T[n]}: {tot['durmiendo']} trabajos</h1><p>Cada número dice cuántos trabajos usan esa combinación <b>mientras duermen</b>. Entre paréntesis, los trabajos del dominio. 0 es «no lo encontramos».</p>"
             "<p><span class='k f'></span> verde firme: sigue verde aunque se quite cualquier trabajo. &nbsp; <span class='k g'></span> verde frágil: se cae al quitar uno.</p><table><tr><th>Combi­nación<th>Veces usada"
             + "".join(f"<th>{a} ({tot[c]})" for a, c in zip(NOM, COL)) + "<th>Aparte: dos valores<th>Dudosos<th>En todo el corpus</tr>")
    for r in R:
        cel = "".join(f"<td class='{'f' if V[n].get((r['bits'], c), 0) > 3 else 'g' if (r['bits'], c) in V[n] else 'z' if r[c] == '0' else ''}'>{r[c]}" for c in COL)
        h.append(f"<tr><td>{r['bits']}<td><b>{r['durmiendo']}</b>{cel}<td>{r['dos_valores_aparte']}<td>{r['dudosos']}<td>{r['en_todo_el_corpus']}</tr>")
    h.append("</table><p>Piezas, en orden: 1 capacidad limitada, 2 código como índice, 3 pérdida de clasificación, 4 varios futuros, 5 redondeo, 6 identidad exacta. Un trabajo puede contar en dos dominios y en varias filas. Hay trabajos sin ninguna combinación clara, y esos no aparecen en las filas.</p></section>")
(A / "tablas.html").write_text("\n".join(h), encoding="utf-8")
