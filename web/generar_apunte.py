"""Convierte web/apunte/*.md en sitio/datos/apunte.js. Sin dependencias; también lo llama generar.py.
Uso, desde cualquier carpeta:
    python3 web/generar_apunte.py            revisa y escribe
    python3 web/generar_apunte.py revisar    solo revisa (lo que corre cada agente antes de subir su idea)
El formato está explicado en web/apunte/LEEME.md. Si algo está mal escrito, se detiene y dice dónde."""
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FUENTE, SITIO = AQUI / "apunte", AQUI / "sitio"
LINEAS = {"A": "¿Igual o parecido?", "B": "¿Índice o vector?", "C": "Construir lo que nadie ha construido", "S": "Soñar", "H": "Otros huecos del mapa"}
ESTADOS = ["propuesta", "en curso", "piloto", "comparada", "confirmada", "no ayudó"]
CAMPOS = {"id", "titulo", "pregunta", "linea", "version", "codigo", "estado", "fruto", "veredicto", "consulta", "sueno"}
CORTO = "En pocas palabras"
SIMBOLOS = {"beta": "β", "alpha": "α", "epsilon": "ε", "tau": "τ", "le": "≤", "ge": "≥", "times": "×", "cdot": "·", "to": "→", "approx": "≈", "pm": "±", "neq": "≠", "sum": "Σ"}


class Mal(Exception):
    pass


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def mate(s):
    """Fórmulas cortas: letras, sub y superíndices, raíz, fracción en línea y los símbolos de arriba."""
    s = re.sub(r"\\sqrt\{([^{}]*)\}", r"√\1", s)
    s = re.sub(r"\\([a-zA-Z]+)", lambda m: SIMBOLOS.get(m[1]) or (_ for _ in ()).throw(Mal(f"símbolo \\{m[1]} desconocido en ${s}$")), s)
    s = re.sub(r"\^(?:\{([^{}]*)\}|(\w))", lambda m: f"<sup>{m[1] or m[2]}</sup>", s)
    s = re.sub(r"_(?:\{([^{}]*)\}|(\w))", lambda m: f"<sub>{m[1] or m[2]}</sub>", s)
    if "\\" in s or "{" in s:
        raise Mal(f"fórmula que no sé escribir: {s}")
    return '<span class="mt">' + re.sub(r"(?<![\w<&/])([a-zA-Z])(?![\w>;])", r"<var>\1</var>", s) + "</span>"


class Texto:
    """Un documento: guarda las notas al pie de cada panel y los enlaces a otras ideas."""

    def __init__(self):
        self.notas, self.ideas, self.figuras = [], set(), set()

    def linea(self, s):
        fijo = []

        def guarda(h):
            fijo.append(h)
            return f"\x00{len(fijo) - 1}\x00"

        s = s.replace("\\*", "\x01")
        s = re.sub(r"`([^`]+)`", lambda m: guarda(f"<code>{esc(m[1])}</code>"), s)
        s = re.sub(r"\$([^$]+)\$", lambda m: guarda(mate(m[1].replace("<", "&lt;").replace(">", "&gt;"))), s)
        while (i := s.find("^[")) >= 0:
            n, j = 0, i + 1
            while True:
                if j >= len(s):
                    raise Mal("nota al pie sin cerrar: " + s[i:i + 60])
                n += (s[j] == "[") - (s[j] == "]")
                j += 1
                if not n:
                    break
            nota = re.sub("\x00(\\d+)\x00", lambda m: fijo[int(m[1])], self.linea(s[i + 2:j - 1]))
            self.notas.append(nota)
            s = s[:i] + guarda(f"<sup>{len(self.notas)}</sup>") + s[j:]
        s = re.sub(r"\[\[(\w+)\]\]", lambda m: (self.ideas.add(m[1]), guarda(f'<a href="#{m[1]}">{m[1]}</a>'))[1], s)

        def enlace(m):
            if not re.match(r"https?://|[\w-]+\.html(#\w+)?$|#\w+$", m[2]):
                raise Mal(f"enlace no permitido: {m[2]}")
            fuera = ' target="_blank" rel="noopener"' if m[2].startswith("http") else ""
            return guarda(f'<a href="{esc(m[2])}"{fuera}>') + m[1] + guarda("</a>")

        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", enlace, s)
        s = esc(s)
        s = re.sub(r"\{\{(nada|igual|parecido)\}\}", r'<b class="r-\1">\1</b>', s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
        if "**" in s or "{{" in s:
            raise Mal("negrita o {{regla}} mal cerrada: " + s[:80])
        for _ in range(3):
            s = re.sub("\x00(\\d+)\x00", lambda m: fijo[int(m[1])], s)
        return s.replace("\x01", "*")

    def figura(self, pie, ruta):
        p = SITIO / ruta
        if not re.fullmatch(r"figuras/[\w.-]+\.(svg|png|webp)", ruta) or not p.exists():
            raise Mal(f"no está la figura {ruta} (va en web/sitio/figuras/)")
        self.figuras.add(ruta)
        ancho = 720
        if p.suffix == ".svg" and (m := re.search(r'<svg[^>]*?\bwidth="([\d.]+)', p.read_text(encoding="utf-8")[:2000])):
            ancho = round(float(m[1]) * 2)
        alt = re.sub(r"[*`$]|\{\{|\}\}|\^\[.*?\]", "", pie)
        return f'<figure><div class="lam"><img src="{ruta}" alt="{esc(alt)}" loading="lazy" style="width:{ancho}px"></div><figcaption>{self.linea(pie)}</figcaption></figure>'

    def tabla(self, L):
        F = [[c.strip() for c in x.strip().strip("|").split("|")] for x in L]
        if len(F) < 3 or not all(re.fullmatch(r":?-+:?", c) for c in F[1]) or len({len(f) for f in F}) > 1:
            raise Mal("tabla mal armada (falta la línea |---| o hay filas de distinto largo): " + L[0][:80])
        cab = "".join(f"<th>{self.linea(c)}</th>" for c in F[0])
        return f'<div class="scroll"><table><thead><tr>{cab}</tr></thead><tbody>' + "".join("<tr>" + "".join(f"<td>{self.linea(c)}</td>" for c in f) + "</tr>" for f in F[2:]) + "</tbody></table></div>"

    def barras(self, titulo, L):
        F = []
        for x in L:
            m = re.fullmatch(r"(.+?)\s*\|\s*(-?\d+(?:,\d+)?)\s*(%?)\s*(\*?)", x)
            if not m:
                raise Mal(f"barra mal escrita, se espera «nombre | 12,5 %»: {x}")
            F.append((m[1], float(m[2].replace(",", ".")), m[2] + (" %" if m[3] else ""), m[4]))
        if any(f[1] < 0 for f in F):
            raise Mal("las barras no aceptan valores negativos: usa una tabla")
        tope = 100 if all("%" in f[2] for f in F) else max(f[1] for f in F)
        return f'<figure><figcaption class="tb">{self.linea(titulo)}</figcaption><div class="bar">' + "".join(
            f'<div class="n">{self.linea(n)}</div><div class="r"><i style="--c:var(--{"ac" if d else "gris"});width:{v / tope * 100:.1f}%"></i></div><div class="v">{t}</div>' for n, v, t, d in F) + "</div></figure>"

    def bloque(self, s):
        """Un trozo de texto a HTML. Los bloques se separan con una línea vacía."""
        H, L, i = [], s.split("\n"), 0
        while i < len(L):
            x = L[i].rstrip()
            if not x:
                i += 1
            elif x.startswith(":::"):
                m = re.fullmatch(r"::: (paper|nota|barras)\s*(.*)", x)
                fin = next((j for j in range(i + 1, len(L)) if L[j].strip() == ":::"), None)
                if not m or fin is None:
                    raise Mal(f"recuadro desconocido o sin cerrar: {x[:80]}")
                dentro = L[i + 1:fin]
                if m[1] == "barras":
                    H.append(self.barras(m[2], [y.strip() for y in dentro if y.strip()]))
                elif m[1] == "nota":
                    H.append(f'<div class="nota">{self.bloque(chr(10).join(dentro))}</div>')
                else:
                    q = [y.strip() for y in m[2].split("|")]
                    if len(q) != 4:
                        raise Mal("un paper lleva «nombre | autores, año | enlace | texto del enlace»: " + x[:80])
                    H.append(f'<div class="paper"><h5>{self.linea(q[0])}</h5><p class="ch s">{self.linea(q[1])} · {self.linea(f"[{q[3]}]({q[2]})")}</p>{self.bloque(chr(10).join(dentro))}</div>')
                i = fin + 1
            elif x.startswith("### "):
                H.append(f"<h4>{self.linea(x[4:])}</h4>")
                i += 1
            elif m := re.fullmatch(r"!\[(.*)\]\(([^)]+)\)", x):
                H.append(self.figura(m[1], m[2]))
                i += 1
            elif x.startswith("|"):
                j = i
                while j < len(L) and L[j].startswith("|"):
                    j += 1
                H.append(self.tabla(L[i:j]))
                i = j
            elif re.match(r"- |\d+\. ", x):
                t = "ul" if x[0] == "-" else "ol"
                it = []
                while i < len(L) and (not L[i].strip() or re.match(r"- |\d+\. ", L[i]) and (L[i][0] == "-") == (t == "ul")):
                    if L[i].strip():
                        it.append(self.linea(re.sub(r"^(- |\d+\. )", "", L[i].rstrip())))
                    i += 1
                H.append(f"<{t}>" + "".join(f"<li>{y}</li>" for y in it) + f"</{t}>")
            elif x.startswith("#"):
                raise Mal(f"título de nivel no permitido: {x[:60]}")
            else:
                j = i
                while j < len(L) and L[j].strip() and not re.match(r":::|### |!\[|\||- |\d+\. ", L[j]):
                    j += 1
                if j == i:
                    raise Mal(f"no entiendo esta línea: {x[:80]}")
                H.append(f"<p>{self.linea(' '.join(y.strip() for y in L[i:j]))}</p>")
                i = j
        return "".join(H)

    def panel(self, s):
        self.notas = []
        h = self.bloque(s)
        return h + ('<ol class="pie">' + "".join(f"<li>{n}</li>" for n in self.notas) + "</ol>" if self.notas else "")


def leer(p):
    m = re.fullmatch(r"---\n(.*?)\n---\n(.*)", p.read_text(encoding="utf-8"), re.S)
    if not m:
        raise Mal("falta la cabecera entre dos líneas ---")
    c = {}
    for x in m[1].split("\n"):
        k, _, v = x.partition(":")
        if k.strip() not in CAMPOS:
            raise Mal(f"campo desconocido en la cabecera: {k}")
        c[k.strip()] = v.strip()
    t, partes = Texto(), re.split(r"^## (.+)\n", m[2], flags=re.M)
    if partes[0].strip():
        raise Mal("hay texto antes del primer «## »")
    S = [[partes[i].strip(), t.panel(partes[i + 1])] for i in range(1, len(partes), 2)]
    if not c.get("titulo") or not S:
        raise Mal("falta el título o el contenido")
    if "id" in c:
        if c["id"] != p.stem or c.get("linea") not in LINEAS or c["id"][0] != c["linea"]:
            raise Mal("el id debe ser igual al nombre del archivo y empezar con la letra de su línea")
        if c.get("estado") not in ESTADOS:
            raise Mal(f"estado «{c.get('estado')}»: usa uno de {', '.join(ESTADOS)}")
        if c.get("fruto") not in {"1", "2", "3"} or not c.get("veredicto") or not c.get("pregunta"):
            raise Mal("faltan fruto (1, 2 o 3), veredicto o pregunta")
        if c.get("sueno") not in {"sí", "en parte", "no"}:
            raise Mal("falta sueno: sí, en parte o no (la definición está en 02_sueno_vigilia.md)")
        if S[0][0] != CORTO:
            raise Mal(f"la primera sección debe ser «{CORTO}»")
        n = len(re.sub(r"<[^>]+>", "", S[0][1]).split())
        if n > 110:
            raise Mal(f"«{CORTO}» tiene {n} palabras; el máximo es 110")
        for k in ("veredicto", "pregunta", "consulta"):
            c[k] = t.linea(c.get(k, ""))
    return c, S, t


def armar():
    ideas, textos, mal, enlaces, figs = [], [], [], {}, set()
    for p in sorted(FUENTE.glob("*.md")):
        if p.stem in {"LEEME", "PLANTILLA"}:
            continue
        try:
            c, S, t = leer(p)
        except Mal as e:
            mal.append(f"{p.name}: {e}")
            continue
        figs |= t.figuras
        enlaces[p.name] = t.ideas
        (ideas if "id" in c else textos).append({**c, "archivo": p.stem, "s": S})
    ids = {x["id"] for x in ideas}
    mal += [f"{a}: enlaza a [[{i}]], que no existe" for a, x in enlaces.items() for i in sorted(x - ids)]
    ideas.sort(key=lambda x: (list(LINEAS).index(x["linea"]), int(x["id"][1:])))
    return ideas, textos, mal, figs


def main(escribir=True):
    ideas, textos, mal, figs = armar()
    for m in mal:
        print("  error", m)
    if mal:
        return False
    sobran = {f"figuras/{p.name}" for p in (SITIO / "figuras").iterdir()} - figs
    if sobran:
        print("  aviso: figuras sin usar:", ", ".join(sorted(sobran)))
    if escribir:
        p = SITIO / "datos" / "apunte.js"
        p.write_text("window.APUNTE=" + json.dumps({"lineas": LINEAS, "estados": ESTADOS, "ideas": ideas, "textos": textos}, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
        print(f"apunte.js: {p.stat().st_size // 1024} KB")
    print(f"{len(ideas)} ideas y {len(textos)} textos generales, sin errores")
    return True


if __name__ == "__main__":
    sys.exit(0 if main("revisar" not in sys.argv) else 1)
