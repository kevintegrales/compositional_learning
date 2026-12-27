"""Arma el mapa conceptual interactivo desde los datos del proyecto. Uso: python3 busqueda/hacer_mapa.py salida.html"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

B = Path(__file__).resolve().parent
A = B / "direccion_a"


def leer(r):
    with open(r, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def jl(d, patron):
    return [json.loads(x) for p in sorted(d.glob(patron)) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def li(*x):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in x) + "</ul>"


NODOS = [
    ("preg", "a", 50, 0, "La pregunta", "¿Qué combinaciones de piezas casi nadie ha probado?",
     "<p>Queremos proponer un modelo nuevo que aporte algo. Para eso hay que saber qué se ha probado, qué se ha comparado bien y dónde quedan huecos.</p>"),
    ("piezas", "a", 22, 150, "Seis piezas", "Seis preguntas de sí o no: 64 combinaciones",
     "<p>Tu capítulo separa «discretizar» en seis decisiones: capacidad, geometría, pérdida, modos, redondeo e identidad exacta.</p>" + li("Cada combinación es un <b>vértice</b> (64).", "Dos combinaciones que difieren en una pieza forman una <b>arista</b> (192).", "La rúbrica dice cómo decidir cada pieza y qué hacer en los casos dudosos.")),
    ("corpus", "ok", 78, 150, "Primeros papers", "172 papers de dos colecciones",
     "<p>Se armaron en noviembre.</p>" + li("<b>General: 79.</b> Parte de la bibliografía de tu capítulo y suma búsquedas web y citas.", "<b>Sueño-vigilia: 100</b>, elegidos entre 168 candidatos de 8 temas.", "Algunos están en ambas: en total son 172.")),
    ("mapa1", "ok", 50, 300, "Primer mapa", "17 combinaciones usadas y 5 aristas con comparación limpia",
     "<p>Cada experimento recibió su código. Con eso se ve qué combinaciones se usan y cuáles se compararon cambiando una sola pieza.</p><p>De 192 aristas, solo 5 tenían una comparación limpia.</p>"),
    ("prob", "av", 50, 450, "Dos problemas", "No se podía repetir la búsqueda, y faltaban datos de geometría e identidad",
     li("La búsqueda anterior mezclaba consultas libres y no se podía repetir.", "<b>18 papers</b> no tenían un origen justificable. Quedaron fuera de la ampliación; sin ellos, las 5 aristas se mantienen.", "Seguir citas nos devolvía a lo que ya conocíamos: 992 candidatos tocaban el redondeo, y apenas 31 la geometría y 27 la identidad.")),
    ("citas", "ok", 22, 610, "Vía 1: citas", "61.847 papers, 2.849 candidatos, 2.252 pasan",
     "<p>Partimos de 34 papers que ya conocíamos (<b>semillas</b>) y vimos a quién citan y quién los cita.</p>" + li("Se revisaron por título y resumen los que tenían 3 o más citas con las semillas: 2.849.", "Pasaron 2.252 y se descartaron 597.", "Como eran demasiados, se priorizaron 241: los que anunciaban una comparación o trataban las piezas 2 o 6.")),
    ("cons", "ok", 78, 610, "Vía 2: consultas", "16 consultas fijas, 352 papers nuevos, 301 pasan",
     "<p>Consultas escritas de antemano sobre las dos piezas con menos datos: geometría e identidad exacta.</p>" + li("Hasta 30 papers nuevos por consulta.", "De los 301 que pasaron, se priorizaron 214.")),
    ("leer", "ok", 50, 760, "Lectura del texto", "291 leídos de 455 prioritarios",
     "<p>Cada paper recibió una de cuatro salidas: limpia, confundida, solo uso o nada.</p>" + li("116 no tenían texto disponible y 48 quedaron fuera para no alargar la búsqueda.", "Un segundo lector volvió al texto en 69 comparaciones que parecían limpias, y una más se revisó aparte. <b>Quedaron 29</b>.")),
    ("mapa2", "ok", 22, 910, "Mapa ampliado", "28 combinaciones usadas y 14 aristas con comparación limpia",
     li("Otras 7 combinaciones son provisionales.", "De las 29 restantes, 26 tienen un sentido dudoso según la rúbrica.", "<b>Conclusión:</b> casi todo lo que tiene sentido ya se usó en alguna parte. Lo que falta son comparaciones.")),
    ("ctx", "av", 78, 910, "Tu idea: mirar el contexto", "La identidad exacta casi no aparece en control: 4 de 96",
     "<p>Propusiste buscar no solo qué combinación falta, sino <b>dónde</b> falta.</p>" + li("Programas: 35 de 39 papers usan identidad exacta.", "Búsqueda y exploración: 19 de 31.", "Modelos de mundo y control: <b>4 de 96</b>.") + "<p>Dos modelos etiquetaron el contexto por separado y coincidieron en el 95 %.</p>"),
    ("eleg", "a", 50, 1060, "Dirección elegida: A", "Identidad exacta en un modelo de mundo, primero la versión simple",
     "<p>Un <b>modelo de mundo</b> predice qué pasará después de cada acción. La idea es que pueda reconocer si llegó a un estado que ya había visto.</p>" + li("<b>A simple:</b> <code>100010</code> → <code>100011</code>.", "<b>A completa:</b> <code>111110</code> → <code>111111</code>, más parecida a los modelos actuales.")),
    ("corta", "ok", 50, 1210, "Búsqueda corta sobre A", "702 papers, 190 pasan, 110 leídos",
     "<p>¿Alguien ya lo hizo? Las reglas se escribieron antes de revisar nada.</p>" + li("Cinco consultas, las citas de los dos trabajos más cercanos y los 164 prioritarios que no habíamos leído.", "Dos modelos filtraron los 702 por separado. Coincidieron en el 90 %, y pasó todo lo que cualquiera creyó posible.", "Se consiguió texto para 110 de los 190. Los otros 80 son 79 sin copia accesible y 1 repetido.", "Un segundo revisor volvió al texto de los 71 más cercanos.")),
    ("hall", "av", 50, 1360, "Lo que apareció", "A simple ya se usa, pero no hallamos una comparación limpia de «igual» y «parecido»",
     li("<b>7 papers</b>, de 5 líneas de trabajo, ya usan identidad exacta con estados aprendidos por una red. Todos buscan llegar a una meta; ninguno es control con recompensa.", "Usarla ya no es novedad por sí solo.", "<b>No encontramos</b> un experimento que cambie solo la regla, de «igual» a «parecido».") + "<p>El límite de esta frase: 79 papers quedaron sin leer.</p>"),
    ("sig", "p", 50, 1510, "Hacia dónde vamos", "Un mismo modelo, tres reglas: nada, igual y parecido",
     "<p>La pregunta queda más precisa: <b>¿hace falta que dos estados sean iguales, o basta con que sean parecidos?</b></p>" + li("Un modelo de mundo discreto, entrenado una sola vez.", "Tres versiones que solo cambian la regla para reconocer estados repetidos.", "Primero en una tarea de llegar a una meta, donde hay con qué compararse. Después con recompensa, donde no encontramos nada.", "Cuidado con el tamaño del código: si es enorme, dos estados casi nunca coinciden; si es mínimo, «igual» y «parecido» son lo mismo.")),
]
ENLACES = [("preg", "piezas", "se ordena con"), ("preg", "corpus", "se busca en"), ("piezas", "mapa1", "dan un código a"), ("corpus", "mapa1", "llenan"), ("mapa1", "prob", "deja ver"),
           ("prob", "citas", "se responde con"), ("prob", "cons", "y además con"), ("citas", "leer", "aporta 241"), ("cons", "leer", "aporta 214"), ("leer", "mapa2", "actualiza"),
           ("leer", "ctx", "se cruza con"), ("mapa2", "eleg", "faltan comparaciones"), ("ctx", "eleg", "falta en control"), ("eleg", "corta", "¿ya existe?"), ("corta", "hall", "muestra que"), ("hall", "sig", "por eso probaremos")]
CONTROLES = [
    ("Filtro por título y resumen", "Papers que ya sabíamos útiles, escondidos en los lotes", "No se perdió ninguno: pasaron 63 de 63 en la vía de citas y 31 de 31 en las consultas."),
    ("Papers descartados", "Otro modelo revisó a ciegas 150 descartados al azar", "No puso ninguno en «sí», pero habría dejado 21 en «duda». El filtro pierde algunos casos dudosos."),
    ("Lectura", "Un script busca cada cita literal en el texto del paper", "Las citas de los 291 papers existen en su texto."),
    ("Comparaciones limpias", "Un segundo modelo vuelve al texto e intenta refutarlas", "De 70 revisadas quedaron 29. El error típico era comparar dos sistemas completos como si cambiara una sola pieza."),
    ("Combinaciones raras", "Segundo revisor sobre los casos que las sostienen", "De 29 casos, confirmó 17, corrigió 6 y dejó 6 sin decidir. Una combinación bajó a provisional porque dos revisiones no coincidían."),
    ("Dirección A", "Dos lectores en el filtro y otro revisor en los 71 más cercanos", "De 59 marcados como «la usan», 40 bajaron de categoría: muchos solo llamaban a un planificador externo o validaban datos."),
    ("Revisión humana", "Tú clasificas 10 papers sin ver las respuestas", "Pendiente. Es el único control que no depende de un modelo de lenguaje."),
]
CERCANOS = [
    ("DeepCubeAI (2024)", "https://rlj.cs.umass.edu/2024/papers/RLJ_RLC_2024_225.pdf", "<b>Igual.</b> Redondea cada predicción y compara dos vectores binarios.", "No prueba el mismo modelo sin esa regla ni con una aproximada. Se compara con otros sistemas."),
    ("STRIPS-WM (2026)", "https://arxiv.org/abs/2606.06832", "<b>Ambas.</b> Una variante busca el código exacto de la meta; otra elige el más cercano. Usan el mismo modelo.", "También cambia la forma de buscar. Las cifras de esas variantes solo están en una figura."),
    ("PPGS (2021)", "https://arxiv.org/abs/2110.06149", "<b>Parecido.</b> Dos estados son el mismo si están a menos de cierta distancia.", "Compara con y sin reconocer estados, y reconocerlos ayuda. No prueba la igualdad exacta."),
    ("EKR (2026)", "https://arxiv.org/abs/2611.22470", "<b>Ambas</b>, sobre un modelo continuo. Por casillas exactas casi no mejora (41,3 % a 40,7 % en FourRoom); por parecido llega a 62,7 %.", "Los dos métodos difieren en más que la regla, y los estados no son discretos por sí mismos."),
    ("VQ-WM (2026)", "https://arxiv.org/abs/2610.25600", "<b>Igual.</b> Busca en anchura sobre los códigos de su diccionario.", "No quita ni reemplaza la regla."),
    ("Latplan (2017 en adelante)", "https://arxiv.org/abs/1705.00154", "<b>Igual.</b> Aprende símbolos binarios desde imágenes y planifica con ellos.", "No quita la regla. Una versión posterior muestra que los códigos inestables hacen la búsqueda más larga."),
]
CTX = {"modelos_mundo_control": "control", "imagen_video": "imagen y vídeo", "lenguaje": "lenguaje", "programas_simbolos": "programas", "exploracion_busqueda": "búsqueda", "memoria_sueno": "memoria y sueño",
       "trayectorias_series": "trayectorias", "estimacion_supervisada": "estimación", "audio_voz": "audio", "recomendacion_recuperacion": "recomendación", "representacion": "representación", "ciencia": "ciencia", "otro": "otro"}


def main(sal):
    V = {r["bits"]: [r["nivel"], int(r["trabajos"]), r["dudoso"], ", ".join(f"{CTX[c]} {r[c]}" for c in sorted(CTX, key=lambda c: -int(r[c])) if r[c] != "0")] for r in leer(B / "contextos" / "cruce.csv")}
    pro = {r["paper_id"]: r for r in leer(B / "procedencia.csv")}
    cor = defaultdict(list)
    for r in leer(B.parent / "auditoria" / "hipercubos" / "orig_union_completo" / "condiciones.csv"):
        if r["bits"] not in cor[r["paper_id"]]:
            cor[r["paper_id"]].append(r["bits"])
    P = [[pro[k]["titulo"] if k in pro else k, "1. Corpus inicial", "Incluido", " ".join(b[:5]), pro[k]["enlace"] if k in pro else ""] for k, b in cor.items()]
    tit = {}
    for r in leer(B / "prioritarios.csv"):
        tit[r["arxiv"].replace("/", "_") or "s2_" + r["s2"][:12]] = tit["s2_" + r["s2"][:12]] = r["titulo"]
    url = lambda k: "https://www.semanticscholar.org/search?q=" + tit.get(k, k).replace(" ", "+").replace('"', "") if k.startswith("s2_") else "https://arxiv.org/abs/" + k.replace("_", "/")
    ok = {r["id"].split("#")[0] for r in jl(B / "lectura" / "verificacion", "juicio_*.jsonl") if r["veredicto"] == "limpia"}
    nom = {"solo_uso": "Solo uso", "confundida": "Comparación confundida", "nada": "Nada codificable"}
    F = jl(B / "lectura" / "fichas", "*.jsonl")
    for f in F:
        # «limpia» solo si la confirmó la segunda revisión
        r = "Comparación limpia" if f["clave"] in ok else nom.get(f["salida"], "Comparación confundida")
        P.append([tit.get(f["clave"], f["clave"]), "2. Ampliación", r, " ".join(dict.fromkeys(c["bits"] for c in f.get("condiciones", []))), url(f["clave"])])
    for t in leer(A / "textos.csv"):
        tit[t["clave"]] = t["titulo"]
    R = {r["clave"]: r for r in jl(A, "revision.jsonl")}
    nom = {"comparado": "La compara, con otros cambios", "usado": "La usa", "cercano": "Cercano", "no": "No corresponde", "precedente": "Precedente"}
    G = jl(A, "fichas_?.jsonl")
    for f in G:
        r = R.get(f["clave"], f)
        P.append([tit[f["clave"]], "3. Dirección A", nom[r["categoria"]], " ".join(dict.fromkeys(b for b in (r.get("bits_con"), r.get("bits_sin")) if b and len(b) == 6)), url(f["clave"])])
    P.sort(key=lambda p: (p[1], p[0].lower()))
    fin = Counter(R.get(f["clave"], f)["categoria"] for f in G)
    print(len(cor), len(F), len(G), "categorías finales de A:", fin, "| red+aprendidos+exacta:",
          [k for k, r in R.items() if (r["modelo"], r["estados"], r["igualdad"]) == ("red", "aprendidos", "exacta") and r["categoria"] in ("usado", "comparado")])
    uso = [f["clave"] for f in G if f["categoria"] == "usado"]
    print("usado según lector 1:", len(uso), "->", Counter(R[k]["categoria"] for k in uso), "| limpias:", len(ok))
    h = (B / "mapa_plantilla.html").read_text(encoding="utf-8")
    js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    for k, v in {"NODOS": js([dict(zip(("id", "c", "x", "y", "t", "s", "d"), n)) for n in NODOS]), "ENLACES": js(ENLACES), "VERTICES": js(V), "PAPERS": js(P),
                 "CONTROLES": "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in CONTROLES),
                 "CERCANOS": "".join(f'<tr><td><a href="{u}">{a}</a></td><td>{b}</td><td>{c}</td></tr>' for a, u, b, c in CERCANOS),
                 "INTRO_CERCANOS": "Estos trabajos ya reconocen estados dentro de un modelo de mundo aprendido. La última columna muestra el espacio que queda.",
                 "INTRO_TABLA": f"Son {len(P)} lecturas de texto completo en tres etapas. Algunos trabajos aparecen en más de una. Un <code>?</code> marca una pieza que el texto no permite decidir."}.items():
        h = h.replace(f"@{k}@", v)
    Path(sal).write_text(h, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
