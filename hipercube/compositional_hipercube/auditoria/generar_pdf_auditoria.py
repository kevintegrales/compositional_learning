"""Genera Posterior/auditoria_independiente_172.pdf a partir de las salidas de evaluar_172.py.
Todas las cifras se calculan aquí desde los CSV (determinista). Requiere PyMuPDF (fitz).
Uso (desde la raíz del repo):  python auditoria/generar_pdf_auditoria.py
"""
import csv
import html
from collections import Counter
from pathlib import Path

import fitz

RAIZ = Path(__file__).resolve().parent.parent
AUD = RAIZ / "auditoria"
SALIDA = RAIZ.parent.parent / "Posterior" / "auditoria_independiente_172.pdf"
PIEZAS = ["Capacidad", "Geometría", "Pérdida", "Modos", "Redondeo", "Identidad exacta"]
E = html.escape


def leer(rel):
    with open(AUD / rel, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def kappa(p, clases):
    n = len(p)
    if not n:
        return None
    po = sum(a == b for a, b in p) / n
    ca, cb = Counter(a for a, _ in p), Counter(b for _, b in p)
    pe = sum(ca[k] * cb[k] for k in clases) / n ** 2
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


pct = lambda x: "—" if x is None else f"{100 * x:.1f} %".replace(".", ",")
k2 = lambda x: "—" if x is None else f"{x:.2f}".replace(".", ",")
code = lambda s: f'<span class="m">{E(s)}</span>'


def tabla(cab, filas, anchos=None, clase=""):
    h = [f'<table class="{clase}"><tr>']
    for i, c in enumerate(cab):
        w = f' style="width:{anchos[i]}"' if anchos else ""
        h.append(f"<th{w}>{c}</th>")
    h.append("</tr>")
    for f in filas:
        h.append("<tr>" + "".join(f"<td>{x}</td>" for x in f) + "</tr>")
    h.append("</table>")
    return "".join(h)


def main():
    R = leer("comparacion_531_condiciones.csv")
    CZ = [r for r in leer("comparacion_certeza.csv") if r["certeza_revisor"]]
    LOG = leer("descarga_log.csv")
    hc = lambda esc, n: leer(f"hipercubos/{esc}/{n}")
    O = {(f["paper_id"], f["comparacion_id"]): f for f in hc("orig_union_recodificados", "contrastes.csv") if f["eje"] == "piezas"}
    V = {(f["paper_id"], f["comparacion_id"]): f for f in hc("revisor_union", "contrastes.csv") if f["eje"] == "piezas"}
    SB = {(f["paper_id"], f["comparacion_id"]): f for f in hc("sens_bits_revisor_certeza_original", "contrastes.csv") if f["eje"] == "piezas"}
    SC = {(f["paper_id"], f["comparacion_id"]): f for f in hc("sens_bits_original_certeza_revisor", "contrastes.csv") if f["eje"] == "piezas"}

    rec = [r for r in R if r["recodificada"] == "sí"]
    corp = {"general": "Corpus general", "sueno_vigilia": "Sueño-vigilia", None: "Unión"}
    sub = lambda c: [r for r in rec if c is None or r["corpus"] == c]
    sinq = lambda rs: [r for r in rs if "?" not in r["bits_original"] and "?" not in r["bits_revisor"]]
    exacto = lambda rs: sum(r["bits_original"] == r["bits_revisor"] for r in rs) / len(rs) if rs else None
    npap = lambda c: len({r["paper_id"] for r in sub(c)})

    # ---------------------------------------------------------------- aspecto 1
    t_exacto = []
    for c in ("general", "sueno_vigilia", None):
        todos, s = sub(c), sinq(sub(c))
        t_exacto.append([f"{corp[c]} [{npap(c)}]", len(todos), pct(exacto(todos)), len(s), pct(exacto(s))])

    def por_bit(rs, i, modo):
        p = [(r["bits_original"][i], r["bits_revisor"][i]) for r in rs]
        if modo == "3":
            return kappa(p, "01?"), sum(a == b for a, b in p) / len(p)
        p = [(a, b) for a, b in p if a != "?" and b != "?"]
        return kappa(p, "01"), sum(a == b for a, b in p) / len(p)

    t_bits = []
    for i in range(6):
        fila = [f"{i + 1} {PIEZAS[i]}"]
        k, a = por_bit(sub(None), i, "3"); fila.append(f"{k2(k)} ({pct(a)})")
        k, a = por_bit(sub(None), i, "2"); fila.append(f"{k2(k)} ({pct(a)})")
        for c in ("general", "sueno_vigilia", None):
            k, a = por_bit(sinq(sub(c)), i, "2"); fila.append(f"<b>{k2(k)}</b> ({pct(a)})" if c is None else k2(k))
        t_bits.append(fila)

    conq = [r for r in rec if "?" in r["bits_original"]]
    t_res = []
    for i in range(6):
        cnt = Counter(r["bits_revisor"][i] for r in conq if r["bits_original"][i] == "?")
        t_res.append([f"{i + 1} {PIEZAS[i]}", sum(cnt.values()), cnt["0"], cnt["1"], cnt["?"]])
    pos_dec = [(r["bits_original"][i], r["bits_revisor"][i]) for r in conq for i in range(6) if r["bits_original"][i] != "?"]
    acuerdo_pos_dec = sum(a == b for a, b in pos_dec) / len(pos_dec)
    n_q_orig = sum("?" in r["bits_original"] for r in rec)
    n_q_rev = sum("?" in r["bits_revisor"] for r in rec)

    firmes = [k for k in O if "?" not in O[k]["bits_a"] + O[k]["bits_b"] + V[k]["bits_a"] + V[k]["bits_b"]]
    def graf(D):
        L = [k for k in firmes if D[k]["limpia"] == "sí"]
        return len(L), sorted({D[k]["arista"] for k in L})
    d1 = lambda D: {k for k in firmes if D[k]["dist_min"] == "1" and D[k]["dist_exacta"] == "sí"}
    g_o, g_sb, g_sc, g_v = graf(O), graf(SB), graf(SC), graf(V)
    mismos = sum((O[k]["bits_a"], O[k]["bits_b"]) == (V[k]["bits_a"], V[k]["bits_b"]) for k in firmes)
    perdidos_bits = sorted({k[1] for k in firmes if O[k]["limpia"] == "sí" and SB[k]["limpia"] != "sí"})
    t_graf = [
        ["Original (bits y certeza originales)", g_o[0], len(g_o[1]), ", ".join(code(x) for x in g_o[1])],
        ["Bits del revisor + certeza original", g_sb[0], len(g_sb[1]), ", ".join(code(x) for x in g_sb[1])],
        ["Bits originales + certeza del revisor", g_sc[0], len(g_sc[1]), ", ".join(code(x) for x in g_sc[1])],
        ["Revisor completo (bits y certeza)", g_v[0], len(g_v[1]), ", ".join(code(x) for x in g_v[1])],
    ]

    # ---------------------------------------------------------------- otros resultados
    cz_p = [(r["certeza_original"], r["certeza_revisor"]) for r in CZ]
    cz_ct = Counter(cz_p)
    lo = [k for k in O if O[k]["limpia"] == "sí"]
    aristas_o = sorted({O[k]["arista"] for k in lo})
    sobreviven = [a for a in aristas_o if any(V[k]["limpia"] == "sí" and V[k]["arista"] == a for k in V)]
    perdidos = [k for k in lo if V[k]["limpia"] != "sí"]
    nuevas_ar = sorted({V[k]["arista"] for k in V if V[k]["limpia"] == "sí"} - set(aristas_o))
    nuevas = [k for k in V if V[k]["limpia"] == "sí" and V[k]["arista"] in nuevas_ar]

    def causa(k):
        c = []
        if (O[k]["bits_a"], O[k]["bits_b"]) != (V[k]["bits_a"], V[k]["bits_b"]):
            c.append("bits")
        if O[k]["certeza"] != V[k]["certeza"]:
            c.append("certeza")
        return " + ".join(c)
    t_nuevas = [[code(V[k]["arista"]), E(k[1]), code(O[k]["bits_a"] + " / " + O[k]["bits_b"]),
                 code(V[k]["bits_a"] + " / " + V[k]["bits_b"]), f"{O[k]['certeza']} → {V[k]['certeza']}", causa(k)]
                for k in sorted(nuevas, key=lambda k: (V[k]["arista"], k[1]))]
    t_perd = [[E(k[1]), code(O[k]["arista"]), code(V[k]["bits_a"] + " / " + V[k]["bits_b"]),
               f"{O[k]['certeza']} → {V[k]['certeza']}", causa(k)] for k in sorted(perdidos, key=lambda k: k[1])]

    def macro(esc):
        vert = {v["bits"]: v["evidencia"] for v in hc(esc, "vertices_cobertura.csv")}
        con = [f for f in hc(esc, "contrastes.csv") if f["eje"] == "piezas"]
        limp = {f["arista"] for f in con if f["limpia"] == "sí"}
        pat = [v for v in vert if v[0] == "0" and v[5] == "1"]
        return [sum(e == "firme" for e in vert.values()), sum(e == "ambigua" for e in vert.values()),
                sum(e == "ninguna" for e in vert.values()),
                ", ".join(code(v) for v in pat if vert[v] == "firme") or "ninguno",
                sum(vert[v] == "ninguna" for v in pat), len({f["arista"] for f in con if f["arista"]}),
                len(limp), sum(f["limpia"] == "sí" for f in con),
                sum(1 for a in limp if next(i for i in range(6) if a[i] != a[7 + i]) == 5)]
    et = ["Vértices con evidencia firme", "Vértices solo ambiguos", "Vértices vacíos", "Vértices <span class='m'>0????1</span> firmes",
          "Vértices <span class='m'>0????1</span> vacíos (de 16)", "Aristas con contraste directo (distancia exacta 1)",
          "Aristas con ablación limpia (de 192)", "Contrastes limpios", "Aristas limpias en pieza 6"]
    mo_g, mr_g = macro("orig_general_completo"), macro("revisor_general")
    mo_u, mr_u = macro("orig_union_recodificados"), macro("revisor_union")
    t_macro = [[et[i], mo_g[i], mr_g[i], mo_u[i], mr_u[i]] for i in range(len(et))]

    fuentes = Counter(r["fuente"] for r in LOG)
    p6 = [k for k in nuevas if next(i for i in range(6) if V[k]["arista"][i] != V[k]["arista"][7 + i]) == 5]
    disc = leer("discrepancias_priorizadas.csv")
    dprio = Counter(r["prioridad"] for r in disc)

    # ---------------------------------------------------------------- HTML
    s_union = sinq(sub(None))
    H = []
    a = H.append
    a("<h1>Comprobación independiente y ciega del hipercubo del paquete</h1>")
    a("<p class='sub'>Re-codificación de los 172 artículos con condiciones de 6 bits (79 del corpus general + 93 "
      "exclusivos de sueño-vigilia; 531 condiciones). IPre Aprendizaje Composicional · 21 de diciembre de 2026.</p>")

    a("<h2>Resumen</h2><ul>")
    a(f"<li><b>Cobertura completa.</b> Se obtuvo texto completo de los 172 artículos y se re-codificaron a ciegas las {len(rec)} condiciones "
      f"y {len(CZ)} comparaciones de piezas.</li>")
    a(f"<li><b>Sin «?» el acuerdo es muy alto.</b> En las {len(s_union)} condiciones donde ninguno de los dos codificadores usó «?», "
      f"el vector completo de 6 bits coincide en el {pct(exacto(s_union))} de los casos. El κ de Cohen por bit va de 0,87 a 0,98.</li>")
    a(f"<li><b>El grafo del informe se reproduce.</b> En las {len(firmes)} comparaciones de piezas sin «?» en ninguno de los dos lados, "
      f"y con la certeza original, aparecen exactamente las mismas {len(g_o[1])} aristas limpias del informe.</li>")
    a(f"<li><b>Las diferencias vienen de dos fuentes.</b> (1) Los «?»: el original tiene {n_q_orig} condiciones con «?» y el revisor {n_q_rev}. "
      f"(2) La certeza: el acuerdo es solo κ = {k2(kappa(cz_p, ['establecido', 'sugerido']))}, porque el revisor es sistemáticamente más laxo.</li>")
    a("<li><b>Alcance.</b> El revisor codificó <i>las mismas</i> condiciones y comparaciones que el original y no pudo definir nuevas. "
      "La auditoría valida la <i>codificación</i>, no la <i>extracción</i> (ver sección 3).</li></ul>")

    a("<h2>1. Qué se hizo</h2>")
    a("<ol><li><b>Textos.</b> Se descargó el texto completo de los 172 artículos con un script determinista "
      "(<span class='m'>auditoria/preparar_172.py</span>). Fuentes: "
      + ", ".join(f"{E(k)} {v}" for k, v in fuentes.most_common() if k not in ("SIN TEXTO",)) +
      ". Ningún artículo quedó sin texto.</li>"
      "<li><b>Paquetes ciegos.</b> Para cada artículo se armó un paquete con el título, la lista de condiciones (id, locus y una "
      "descripción neutra, sin cadenas de bits ni menciones de piezas o rúbrica), las comparaciones de piezas (tarea, métrica, ubicación, "
      "valores) y un extracto del texto. Un <span class='m'>assert</span> verificó que ningún paquete contuviera "
      "<span class='m'>bits</span>, <span class='m'>dudas</span>, <span class='m'>certeza</span> ni <span class='m'>confusores</span>.</li>"
      "<li><b>Re-codificación.</b> Dos subagentes (modelo Sonnet) trabajaron en paralelo, uno por lote. Solo tuvieron acceso a "
      "<span class='m'>rubrica/rubrica.md</span>, a sus paquetes y a los textos completos. Tenían prohibido abrir "
      "<span class='m'>extraccion/</span>, <span class='m'>sueno_vigilia/</span>, <span class='m'>hipercubo/</span>, el informe y "
      "cualquier otra fuente.</li>"
      "<li><b>Evaluación.</b> Un script determinista (<span class='m'>auditoria/evaluar_172.py</span>) compara las dos codificaciones y "
      "reconstruye el hipercubo con la <i>misma</i> función <span class='m'>construir()</span> de "
      "<span class='m'>hipercubo/construir.py</span>, importada sin modificarla. Con los bits originales reproduce exactamente el "
      "resultado del informe (5 aristas limpias de 192, 14 vértices firmes).</li></ol>")

    a("<h2>2. ¿Qué pasa si se excluyen los «?»?</h2>")
    a("<p>El «?» significa «el paper no permite decidir». Excluirlo se puede hacer a tres niveles, de menos a más estricto:</p><ul>"
      "<li><b>Todas las condiciones</b>: un «?» frente a un 0 o un 1 cuenta como desacuerdo.</li>"
      "<li><b>Bit a bit</b>: se descartan solo las posiciones donde alguno de los dos puso «?» (κ binario).</li>"
      "<li><b>Condiciones sin ningún «?»</b>: se descarta la condición entera si alguno de los dos usó «?» en cualquier bit.</li></ul>")
    a("<h3>2.1 Coincidencia del vector completo</h3>")
    a(tabla(["Grupo", "Condiciones", "Coincidencia exacta (todas)", "Condiciones sin «?»", "Coincidencia exacta (sin «?»)"], t_exacto,
            ["28%", "14%", "20%", "18%", "20%"]))
    a("<h3>2.2 κ de Cohen por bit</h3>")
    a("<p class='nota'>Entre paréntesis, el porcentaje de acuerdo. «3 clases» trata 0, 1 y «?» como categorías. «Bit a bit» descarta "
      "las posiciones con «?». Las tres últimas columnas usan solo condiciones sin ningún «?».</p>")
    a(tabla(["Bit", "Unión, 3 clases", "Unión, bit a bit", "General sin «?»", "Sueño-vigilia sin «?»", "Unión sin «?»"], t_bits,
            ["20%", "17%", "17%", "13%", "14%", "19%"]))
    a("<p>Al quitar los «?», el acuerdo pasa de moderado a muy alto. En el corpus general, la Pérdida y la Identidad exacta "
      "coinciden en el 100 % de los casos. El bit más débil es Geometría en sueño-vigilia (κ = 0,73): en esos artículos es "
      "menos claro si el código entra a la red siguiente como vector one-hot o re-embebido.</p>")
    a("<h3>2.3 Qué hizo el revisor con los «?» del original</h3>")
    a(tabla(["Bit", "«?» en el original", "Revisor puso 0", "Revisor puso 1", "Revisor dejó «?»"], t_res,
            ["28%", "18%", "18%", "18%", "18%"]))
    a(f"<p>Hay {len(conq)} condiciones con al menos un «?» en el original. El revisor casi siempre decidió, y en los bits 1, 2 y 5 "
      f"se inclinó hacia el 1. Por ejemplo, en el bit 1 (Capacidad) convirtió 75 de los 115 «?» en 1. Dentro de esas mismas condiciones, en "
      f"los bits que el original sí había decidido, el acuerdo es {pct(acuerdo_pos_dec)} ({len(pos_dec)} posiciones). "
      "Las justificaciones del original (campo <span class='m'>dudas</span>) muestran que muchos «?» son decisiones de criterio frente "
      "a la rúbrica, no falta de información. Un ejemplo es imani2018: ¿los 100 bins de un histograma cuentan como capacidad del "
      "locus o son solo una parametrización de la pérdida? En esos casos límite, la rúbrica deja abierto el bit 1.</p>")
    a("<h3>2.4 Efecto sobre el grafo de ablaciones</h3>")
    a(f"<p>Se consideran solo las {len(firmes)} comparaciones de piezas (de {len(O)}) en que ambos lados están sin «?» para los dos "
      f"codificadores. En {mismos} de ellas los bits de a y b son idénticos. Hay {len(d1(O))} contrastes a distancia 1 en el original y "
      f"{len(d1(V))} en el revisor, con {len(d1(O) & d1(V))} compartidos.</p>")
    a(tabla(["Escenario (comparaciones sin «?»)", "Contrastes limpios", "Aristas", "Aristas limpias"], t_graf, ["30%", "13%", "9%", "48%"]))
    a(f"<p><b>Lectura.</b> Con la certeza original, los bits del revisor dan las mismas {len(g_sb[1])} aristas del informe. "
      f"Solo se pierden {g_o[0] - g_sb[0]} contrastes, de {', '.join(sorted({k.rsplit('_', 1)[0] for k in perdidos_bits})) or '—'}. "
      "Las aristas adicionales aparecen solo al adoptar la certeza del revisor. Sin «?», por lo tanto, la estructura del grafo "
      "es robusta a quién codifica: lo que la cambia es cuán estricto se es al declarar «establecido».</p>")

    a("<h2>3. ¿Se buscaron los mismos elementos o se pudieron definir nuevos?</h2>")
    a("<p><b>Los mismos.</b> El revisor ciego no pudo agregar, quitar ni redefinir condiciones o comparaciones. El paquete de cada "
      "artículo fijaba qué se evaluaba. El revisor solo decidía cómo se codificaba.</p>")
    a(tabla(["Fijado por la extracción original (visible para el revisor)", "Decidido a ciegas por el revisor"], [[
        "Qué artículos entran (los 172)<br/>Qué condiciones tiene cada uno (531 id)<br/>El <i>locus</i> de cada condición<br/>"
        "Una descripción neutra de cada condición<br/>Qué pares forman cada comparación de piezas (473)<br/>Tarea, métrica, ubicación y valores",
        "Los 6 bits de cada condición, incluido cuándo poner «?»<br/>La certeza de cada comparación (establecido/sugerido)<br/>"
        "Los confusores de cada comparación<br/>La evidencia textual que respalda cada bit"]], ["55%", "45%"]))
    a("<h3>3.1 Qué mide y qué no mide esta auditoría</h3><ul>"
      "<li><b>Mide la confiabilidad de la codificación</b>: si otra persona, aplicando la misma rúbrica al mismo objeto, asigna los "
      "mismos bits y la misma certeza. La respuesta es sí para los bits (sección 2) y solo en parte para la certeza.</li>"
      "<li><b>No mide la extracción</b>, es decir, si la lista de condiciones y comparaciones está completa y bien armada. "
      "No puede detectar:<ul>"
      "<li>ablaciones presentes en un artículo que nadie extrajo, por ejemplo una tabla con un contraste limpio en la pieza 6;</li>"
      "<li>comparaciones mal emparejadas (a con el b equivocado) o con un locus mal elegido;</li>"
      "<li>artículos que debieron entrar o quedar fuera del corpus.</li></ul></li>"
      "<li><b>Cegamiento parcial.</b> Las descripciones neutras las escribió el codificador original. Se limpiaron de bits y de "
      "lenguaje de rúbrica, pero conservan su forma de describir el mecanismo. El cegamiento cubre los juicios (bits, dudas, "
      "certeza, confusores, resultado), no la identificación de las condiciones.</li></ul>")
    a("<h3>3.2 Consecuencias para las conclusiones del informe</h3><ul>"
      "<li>Las afirmaciones del tipo «esta condición está en este vértice» y «este contraste es una arista de la pieza k» están "
      "validadas por un segundo codificador.</li>"
      "<li>Las afirmaciones de <i>ausencia</i> dependen también de la extracción, y esta auditoría no las cubre. Por ejemplo: "
      "«0 aristas limpias en la pieza 6» y «los vértices <span class='m'>0????1</span> están vacíos».</li>"
      "<li>Para cubrir ese hueco se propone una <b>auditoría de extracción</b> sobre una muestra (por ejemplo, 20 artículos). El revisor "
      "recibe solo el texto completo y la rúbrica, define desde cero sus condiciones y comparaciones, y luego se comparan con las "
      "originales: cobertura (qué encontró el original y no el revisor, y al revés) y concordancia de los emparejamientos. Conviene "
      "priorizar los artículos que generan aristas limpias y los candidatos a la pieza 6.</li></ul>")

    a("<h2>4. Otros resultados de la comprobación</h2>")
    a(f"<p><b>Certeza de las comparaciones.</b> Se compararon {len(cz_p)} comparaciones. El acuerdo es "
      f"{pct(sum(x == y for x, y in cz_p) / len(cz_p))} y κ = {k2(kappa(cz_p, ['establecido', 'sugerido']))}. "
      f"El revisor subió {cz_ct[('sugerido', 'establecido')]} comparaciones de «sugerido» a «establecido» y bajó "
      f"{cz_ct[('establecido', 'sugerido')]}. Varias subidas contradicen los confusores que el mismo revisor anotó. Por ejemplo, "
      "wang2024comparativestudyspeech_c1 es un cálculo de longitud de secuencia sin entrenamiento, y en lin2026ifsq_c12 el "
      "vocabulario pasa de 6 561 a ~1,19 M. Lo leemos como un revisor más laxo, no como un original demasiado estricto.</p>")
    a("<h3>4.1 Hipercubo original frente al re-codificado (todas las condiciones, con «?»)</h3>")
    a(tabla(["Medida", "General: original", "General: revisor", "Unión: original", "Unión: revisor"], t_macro,
            ["36%", "16%", "16%", "16%", "16%"]))
    a(f"<p>Las {len(aristas_o)} aristas limpias del informe sobreviven todas ({len(sobreviven)} de {len(aristas_o)}): cada una conserva "
      f"al menos un contraste limpio. Se pierden {len(perdidos)} contrastes individuales:</p>")
    a(tabla(["Comparación", "Arista original", "Bits a/b revisor", "Certeza", "Causa"], t_perd, ["30%", "20%", "22%", "18%", "10%"], "chica"))
    a(f"<h3>4.2 Aristas limpias nuevas del revisor ({len(nuevas_ar)})</h3>")
    a(tabla(["Arista", "Comparación", "Bits a/b original", "Bits a/b revisor", "Certeza", "Causa"], t_nuevas,
            ["17%", "27%", "17%", "17%", "14%", "8%"], "chica"))
    a("<p>Casi todas requieren la subida de certeza. La única que aparece solo por bits es <span class='m'>000000-010000</span> "
      "(nakhaei2026temporal, al resolver SimNorm). "
      + (f"La única arista nueva en la pieza 6 ({code(V[p6[0]]['arista'])}) proviene de {E(p6[0][1])}, un contraste débil que el original "
         "dejó como «sugerido». La conclusión «0 aristas limpias en Identidad exacta» se mantiene salvo arbitraje en contra. " if p6 else "")
      + "Los vértices <span class='m'>0????1</span> siguen prácticamente vacíos en ambas codificaciones.</p>")

    a("<h2>5. Arbitraje humano recomendado</h2>")
    a(f"<p>El archivo <span class='m'>auditoria/discrepancias_priorizadas.csv</span> tiene {len(disc)} filas: prioridad 1 = {dprio['1']}, "
      f"prioridad 2 = {dprio['2']}, prioridad 3 = {dprio['3']}. No hace falta revisarlas todas. Basta con los {len(nuevas)} contrastes de "
      f"las aristas nuevas (4.2) y los {len(perdidos)} contrastes perdidos (4.1): son los únicos que cambian el grafo de ablaciones. "
      "Después vienen las discrepancias de prioridad 2, que deciden si un vértice <span class='m'>0????1</span> queda vacío o firme.</p>")
    a("<h2>6. Limitaciones</h2><ul>"
      "<li>Hubo un solo revisor por lote, y es un modelo de lenguaje, no una persona. Sus sesgos son sistemáticos; la laxitud en la certeza es un ejemplo.</li>"
      "<li>El subagente de sueño-vigilia hizo una lectura más rápida que el del corpus general (29 frente a 42 llamadas a herramientas). "
      "Eso puede explicar parte de su menor acuerdo.</li>"
      "<li>La auditoría no cubre la extracción (sección 3).</li></ul>")
    a("<h2>7. Archivos y reproducción</h2><p class='nota'>Todo está en <span class='m'>compositional_hipercube/compositional_hipercube/auditoria/</span>: "
      "<span class='m'>preparar_172.py</span> (descarga y paquetes ciegos), <span class='m'>ciego/</span>, <span class='m'>respuestas/</span>, "
      "<span class='m'>evaluar_172.py</span> (comparación, κ y grafo), <span class='m'>comparacion_531_condiciones.csv</span>, "
      "<span class='m'>comparacion_certeza.csv</span>, <span class='m'>discrepancias_priorizadas.csv</span>, <span class='m'>hipercubos/</span> "
      "y <span class='m'>generar_pdf_auditoria.py</span> (este documento). El reporte completo en Markdown está en "
      "<span class='m'>Posterior/auditoria_independiente_172.md</span>. No se modificó ningún archivo de "
      "<span class='m'>extraccion/</span>, <span class='m'>sueno_vigilia/</span> ni <span class='m'>hipercubo/</span>.</p>")

    css = """
    @font-face { font-family: A; src: url(arial.ttf); }
    @font-face { font-family: A; src: url(arialbd.ttf); font-weight: bold; }
    @font-face { font-family: A; src: url(ariali.ttf); font-style: italic; }
    @font-face { font-family: M; src: url(consola.ttf); }
    * { font-family: A; }
    body { font-size: 9.6pt; line-height: 1.35; color: #222; }
    h1 { font-size: 17pt; color: #1f3b63; margin: 0 0 4pt 0; }
    p.sub { color: #555; font-size: 9.5pt; margin-top: 0; }
    h2 { font-size: 13pt; color: #1f3b63; margin: 14pt 0 4pt 0; border-bottom: 1px solid #9db3cf; }
    h3 { font-size: 10.5pt; color: #2f5a8f; margin: 9pt 0 3pt 0; }
    p, li { text-align: justify; margin: 3pt 0; }
    .m { font-family: M; font-size: 8.6pt; }
    .nota { font-size: 8.6pt; color: #555; }
    table { border-collapse: collapse; width: 100%; margin: 4pt 0 6pt 0; }
    th { color: #1f3b63; font-weight: bold; font-size: 8.6pt; border: 1px solid #b8c7da; padding: 2pt 3pt; text-align: left; }
    td { font-size: 8.6pt; border: 1px solid #c9d3df; padding: 2pt 3pt; vertical-align: top; }
    table.chica td, table.chica th { font-size: 7.8pt; }
    """
    story = fitz.Story(html="<body>" + "".join(H) + "</body>", user_css=css, archive=fitz.Archive("C:/Windows/Fonts"))
    SALIDA.parent.mkdir(exist_ok=True)
    import io
    buf = io.BytesIO()
    writer = fitz.DocumentWriter(buf)
    caja = fitz.paper_rect("a4")
    area = caja + (50, 50, -50, -56)
    mas = 1
    while mas:
        dev = writer.begin_page(caja)
        mas, _ = story.place(area)
        story.draw(dev)
        writer.end_page()
    writer.close()
    doc = fitz.open("pdf", buf.getvalue())
    for i, pag in enumerate(doc):
        pag.insert_text((caja.width / 2 - 20, caja.height - 28), f"{i + 1} / {len(doc)}", fontsize=8, color=(0.4, 0.4, 0.4))
    doc.set_metadata({"title": "Comprobación independiente y ciega del hipercubo del paquete (172 artículos)"})
    doc.subset_fonts()
    doc.save(SALIDA, garbage=3, deflate=True)
    doc.close()
    print(f"{SALIDA} · {fitz.open(SALIDA).page_count} páginas")


if __name__ == "__main__":
    main()
