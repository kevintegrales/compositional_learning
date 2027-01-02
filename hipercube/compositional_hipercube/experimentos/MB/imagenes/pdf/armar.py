"""Arma imagenes.tex con plantilla.tex, resultados.tex y veredictos.txt (bloques «## NOMBRE»). python3 armar.py"""
import re
p = open("plantilla.tex").read().replace("@@RESULTADOS@@", open("resultados.tex").read()).replace("@@SEGUNDA@@", open("segunda.tex").read()).replace("@@TERCERA@@", open("tercera.tex").read()).replace("@@NOVEDAD@@", open("novedad.tex").read())
b = re.split(r"^## (\w+)\n", open("veredictos.txt").read(), flags=re.M); v = dict(zip(b[1::2], b[2::2]))
for k, t in v.items(): assert f"@@{k}@@" in p, k; p = p.replace(f"@@{k}@@", t.strip())
assert "@@" not in p, re.findall("@@.*?@@", p); open("imagenes.tex", "w").write(p)
