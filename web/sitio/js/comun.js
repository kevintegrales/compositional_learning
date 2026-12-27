/* Piezas que comparten todas las páginas: el hilo de capítulos, el dibujo de los códigos y los gráficos de barras. */
const CAP = [["index", "Inicio", "La portada y el resumen"], ["pregunta", "La pregunta", "Qué cambia cuando un modelo discretiza"], ["busqueda", "La búsqueda", "Cómo reunimos y revisamos los papers"], ["mapa", "El mapa", "64 combinaciones y todo lo que se ha comparado"],
  ["huecos", "Los huecos", "Dónde casi nadie ha mirado"], ["apuesta", "La apuesta", "¿Iguales o parecidos?"], ["ideas", "Las ideas", "Nueve pruebas y lo que mostraron"], ["apunte", "El apunte", "Cada idea explicada desde cero, con sus figuras"], ["proximos", "Lo que viene", "En qué va el modelo y qué falta"]];
const PZ = [["Capacidad", "¿El código es compacto?", "un código compacto"], ["Geometría", "¿Se entrega como índice, y no como vector?", "entregado como índice"], ["Pérdida", "¿Aprende clasificando?", "aprendido por clasificación"],
  ["Modos", "¿Conserva varias alternativas?", "con varios futuros posibles"], ["Redondeo", "¿Lo que avanza se ajusta a un código válido?", "redondeado en cada paso"], ["Identidad", "¿Comprueba si dos cosas son iguales?", "con comprobación de igualdad"]];
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const num = (x, d = 0) => Number(x).toLocaleString("es-CL", { minimumFractionDigits: d, maximumFractionDigits: d, useGrouping: "always" });
const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
const cod = (b, l = 16, cambia = -1) => `<span class="cod" style="--l:${l}px" role="img" aria-label="código ${b}">${[...b].map((c, i) => `<i style="--c:var(--p${i + 1})" class="${c == "1" ? "on" : c == "?" ? "q" : ""}${i == cambia ? " cambia" : ""}"></i>`).join("")}</span>`;
const frase = b => { const a = PZ.filter((_, i) => b[i] == "1").map(p => p[2]); if (!a.length) return "Un estado continuo, sin ninguna de las seis piezas."; const s = a.length > 1 ? a.slice(0, -1).join(", ") + " y " + a.at(-1) : a[0]; return (b[0] == "1" ? "" : "Un estado ") + (b[0] == "1" ? s[0].toUpperCase() + s.slice(1) : s) + "." };
const enlace = p => /^https?:/.test(p.u) ? `<a href="${esc(p.u)}" target="_blank" rel="noopener">${esc(p.t)}</a>` : esc(p.t);
const aqui = document.body.dataset.p, pos = CAP.findIndex(c => c[0] == aqui);

$("header.barra").innerHTML = `<a class="marca" href="index.html" aria-label="Seis piezas, inicio">${cod("110101", 9)}<span>Seis piezas</span></a><nav class="hilo" aria-label="Capítulos">${CAP.slice(1).map((c, i) =>
  `<a href="${c[0]}.html" ${i + 1 == pos ? 'aria-current="page"' : i + 1 < pos ? 'class="ya"' : ""}>${c[1]}</a>`).join("")}</nav>`;
{ const h = $(".hilo"), a = $("[aria-current]", h); if (a) h.scrollLeft = a.offsetLeft - h.offsetLeft - h.clientWidth / 2 + a.clientWidth / 2 }
{ const s = $("#sigue"), n = CAP[pos + 1] || CAP[0], a = CAP[pos - 1];
  if (s) { s.className = "band noche"; s.innerHTML = `<div class="sig"><div><p class="s" style="margin:0 0 6px">${CAP[pos + 1] ? "Sigue el hilo" : "Vuelve al principio"}</p><a class="g" href="${n[0]}.html">${n[1]}</a><p class="s" style="margin:8px 0 0">${n[2]}</p></div>${a ? `<a class="b" href="${a[0]}.html">Volver ${("a " + a[1].toLowerCase()).replace(/^a el /, "al ").replace(/^a inicio/, "al inicio")}</a>` : ""}</div>` } }
{ const f = $("footer"); if (f) f.innerHTML = `Investigación de pregrado sobre aprendizaje composicional y sueño-vigilia. Datos actualizados el ${window.RESUMEN ? new Date(RESUMEN.fecha).toLocaleDateString("es-CL", { day: "numeric", month: "long", year: "numeric" }) : "—"}. Casi toda la lectura la hicieron modelos de lenguaje con controles; que no encontráramos un paper no significa que no exista.` }

/* Palabras que se explican al tocarlas. Se marca sola la primera aparición en cada bloque. [expresión, nombre, definición] */
const GLO = [
  ["evidencias? firmes?", "Evidencia firme", "Al menos un experimento usa esa combinación y pudimos responder las seis preguntas con el texto del paper. Si el paper es de la ampliación, además lo confirmó una segunda revisión. No dice que la combinación funcione bien."],
  ["comparaci(?:ón|ones) limpias?", "Comparación limpia", "Dos versiones de un sistema que difieren en una sola pieza. Todo lo que se podía dejar igual quedó igual, así que la diferencia de resultado viene de esa pieza."],
  ["modelos? de mundo", "Modelo de mundo", "Una red que aprende cómo cambia el mundo con cada acción. Con ella el agente puede imaginar qué pasaría antes de actuar."],
  ["modelos de lenguaje", "Modelo de lenguaje", "Un programa como Claude o ChatGPT, que lee y escribe texto. Aquí se usaron para filtrar y leer papers."],
  ["identidad exacta|igualdad exacta", "Identidad exacta", "El sistema comprueba si dos cosas son idénticas, no solo parecidas. Por ejemplo, para saber si ya visitó un lugar."],
  ["discretizar?|discretizan", "Discretizar", "Cambiar un valor continuo, con infinitos decimales, por uno de una lista finita. Como pasar de «mide 1,7342 m» a «talla M»."],
  ["sueño-vigilia", "Sueño-vigilia", "Una forma de aprender en dos turnos. En vigilia se aprende de lo que llega del mundo; en el sueño, sin datos nuevos, se aprende de lo imaginado o de recuerdos."],
  ["dominios?", "Dominio", "La clase de problema que estudia un paper: imágenes, lenguaje, programas, control de un agente."],
  ["temblor|tiembla", "Temblor", "Cuánto cambia el código de un mismo lugar de una vez a otra, por ruido en la imagen o por errores al imaginar."],
  ["tolerancia|tolerar", "Tolerancia", "Cuánta diferencia entre dos códigos se acepta para considerarlos el mismo estado. Con tolerancia 0 deben ser iguales."],
  ["semillas?", "Semilla", "El número que fija todo el azar de una corrida. Repetir con varias muestra si el resultado depende de la suerte."],
  ["pilotos?", "Piloto", "Una prueba pequeña y rápida. Sirve para encontrar errores y elegir el diseño, no para sacar conclusiones."],
  ["recompensas?", "Recompensa", "Los puntos que recibe el agente. Su objetivo es juntar la mayor cantidad."],
  ["presupuesto", "Presupuesto", "Cuántas predicciones puede hacer el modelo antes de decidir. Es el mismo para todas las reglas."]];
const glosar = () => { const U = "[^\\p{L}]", R = GLO.map(g => new RegExp(`(^|${U})(${g[0]})(?=$|${U})`, "iu")), papers = aqui == "busqueda";
  for (const c of $$("main .band, main .ide")) { const vis = new Set(), pl = new Map(); if (c.matches(".band") && $(".ide", c)) continue;
    for (const e of $$("p, li, td", c)) { if (e.closest("a,button,summary,label,.pest,[aria-live]")) continue; const d = e.closest("details:not([open])"), ya = d ? pl.get(d) || pl.set(d, new Set()).get(d) : vis;
      const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT, n => n.parentElement.closest("a,button,code,summary,h2,h3,h4,.gl,.eti") ? 2 : 1), N = []; while (w.nextNode()) N.push(w.currentNode);
      for (let n of N) GLO.forEach((g, i) => { if (ya.has(i) || vis.has(i) || papers && g[1] == "Semilla") return; const m = n.data.match(R[i]); if (!m) return; ya.add(i);
        const t = n.splitText(m.index + m[1].length), r = t.splitText(m[2].length), s = document.createElement("span"); s.className = "gl"; s.tabIndex = 0; s.setAttribute("role", "button"); s.setAttribute("aria-describedby", "tip"); s.dataset.i = i; s.textContent = t.data; t.replaceWith(s);
        if (r.data.trim()) N.push(r) }) } } };
addEventListener("DOMContentLoaded", glosar);
const tip = document.body.appendChild(Object.assign(document.createElement("div"), { id: "tip", role: "tooltip" }));
const verTip = (e, h) => { tip.innerHTML = h; tip.style.display = "block"; const w = tip.offsetWidth, x = e.clientX + 16; tip.style.left = Math.max(8, x + w > innerWidth - 8 ? e.clientX - w - 12 : x) + "px"; tip.style.top = Math.max(8, Math.min(e.clientY + 14, innerHeight - tip.offsetHeight - 8)) + "px" };
const noTip = () => tip.style.display = "none";
addEventListener("scroll", noTip, { passive: true });
{ const abre = e => { const s = e.target.closest?.(".gl"); if (!s) { if (e.type == "click") noTip(); return } const g = GLO[s.dataset.i], q = s.getClientRects()[0]; verTip({ clientX: q.left - 16, clientY: q.bottom - 6 }, `<b>${g[1]}</b><br>${g[2]}`) }, sale = e => { if (e.target.closest?.(".gl")) noTip() };
  for (const t of ["click", "mouseover", "focusin"]) document.addEventListener(t, abre); for (const t of ["mouseout", "focusout"]) document.addEventListener(t, sale); addEventListener("keydown", e => { if (e.key == "Escape") noTip(); if ((e.key == "Enter" || e.key == " ") && e.target.matches(".gl")) { e.preventDefault(); abre(e) } }) }

/* Reglas de reconocimiento: nombre visible, qué hace y a qué familia pertenece (c1 igual, c2 parecido, c3 nuevas, gris controles) */
const REGLA = { nada: ["nada", "Nunca reconoce un estado.", "gris"], igual: ["igual", "Los dos códigos deben coincidir en todo.", "c1"], "parecido 1": ["parecido, tolera 1", "Acepta una diferencia de 1.", "c2"], "parecido 2": ["parecido, tolera 2", "Acepta una diferencia de 2.", "c2"], "parecido 4": ["parecido, tolera 4", "Acepta una diferencia de 4.", "c2"],
  "igual, meta 1": ["igual, meta tolera 1", "Control: igualdad al visitar, tolerancia 1 solo en la meta.", "gris"], "parecido 1, meta 1": ["tolera 1, también en la meta", "Control: tolerancia 1 en todas partes.", "gris"], automatica: ["tolerancia automática", "Mide cuánto tiembla el código y elige sola cuánto aceptar.", "c3"],
  casillas: ["casillas confiables", "Aprende qué casillas tiemblan y les da menos peso.", "c3"], "iman 1": ["imán, alcance 1", "Lleva el código imaginado al recuerdo frecuente más cercano, a distancia 1 como máximo, y después exige igualdad.", "c3"], "iman 2": ["imán, alcance 2", "Igual que el anterior, con más alcance.", "c3"], "iman 4": ["imán, alcance 4", "Igual que el anterior, con mucho más alcance.", "c3"],
  "iman auto": ["imán automático", "El alcance lo elige la tolerancia automática.", "c3"], consecuencias: ["mirar las consecuencias", "Dos códigos cercanos son el mismo si sus futuros coinciden.", "c3"], voto: ["voto de tres", "Tres modelos predicen y gana el valor del medio. No paga el costo extra.", "c3"], "voto pagado": ["voto de tres, con costo", "Lo mismo, contando las tres predicciones.", "gris"],
  siesta: ["siesta", "Antes de planificar practica con sus propias predicciones torcidas.", "c3"], estudio: ["estudio", "Control de la siesta: el mismo entrenamiento extra, sin sueños.", "gris"], "siesta + iman 1": ["siesta e imán", "Combina las dos.", "c3"], "siesta + parecido 1": ["siesta y tolerancia 1", "Combina las dos.", "c3"],
  familias: ["familias", "De noche agrupa los recuerdos que llevan a futuros parecidos.", "c3"], vecinos: ["vecinos", "Promedia los recuerdos más cercanos, sin una regla de igualdad.", "gris"], red: ["red de referencia", "Una red neuronal en lugar de la regla.", "gris"],
  "cuadro entero, igual": ["cuadro entero, igual", "Compara el tablero completo.", "gris"], "cuadro entero, parecido": ["cuadro entero, el más parecido", "Busca el tablero más parecido.", "gris"], "cuadro entero, red": ["red sobre el cuadro entero", "Una red que mira todo el tablero.", "gris"],
  "por partes, igual": ["por partes, igual", "Compara solo la zona que cambia.", "c1"], "por partes, parecido 1": ["por partes, tolera 1", "Igual, aceptando una diferencia de 1.", "c2"], "por partes, parecido 2": ["por partes, tolera 2", "Igual, aceptando 2.", "c2"], "por partes, parecido 4": ["por partes, tolera 4", "Igual, aceptando 4.", "c2"] };

/* Barras ordenadas para un caso. filas: [regla, [valor por caso]] */
function barras(caja, g, caso = 0) {
  const F = g.d.filter(r => r[1][caso] != null).map(r => [r[0], r[1][caso]]).sort((a, b) => g.sube ? b[1] - a[1] : a[1] - b[1]);
  const todo = g.d.flatMap(r => r[1]).filter(x => x != null), lo = Math.min(0, ...todo), hi = g.u == "%" ? 1 : Math.max(...todo) * 1.02, W = hi - lo, z = -lo / W * 100;
  const dec = Math.max(...todo) > 10 ? 0 : 2;
  caja.innerHTML = `<div class="bar">${F.map(([r, v]) => { const R = REGLA[r] || [r, "", "gris"], w = Math.abs(v) / W * 100;
    return `<div class="n">${esc(R[0])}</div><div class="r" data-r="${esc(r)}" style="background:linear-gradient(90deg,transparent ${z}%,var(--line) ${z}%,var(--line) calc(${z}% + 1px),transparent 0)"><i style="--c:var(--${R[2]});width:${w}%;left:${v < 0 ? z - w : z}%;border-radius:${v < 0 ? "5px 0 0 5px" : "0 5px 5px 0"}"></i></div><div class="v">${g.u == "%" ? num(v * 100) + " %" : num(v, dec)}</div>` }).join("")}</div>`;
  for (const e of $$(".r", caja)) { e.onmousemove = ev => { const R = REGLA[e.dataset.r] || [e.dataset.r, ""]; verTip(ev, `<b>${esc(R[0])}</b><br>${esc(R[1])}`) }; e.onmouseleave = noTip }
}
