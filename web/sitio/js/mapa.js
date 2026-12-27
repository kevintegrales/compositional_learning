/* El mapa: una función pura estado(t) dice qué hay en el momento t de la búsqueda, y dibujar() lo muestra.
   Por eso la animación se puede pausar, retroceder o saltar a cualquier etapa. */
{
  const { P, X, V, E } = MAPA, NS = "http://www.w3.org/2000/svg", svg = $("#g"), pn = $("#pn"), T = [...Array(64).keys()].map(i => i.toString(2).padStart(6, "0"));
  const ET = [["Corpus general", "Los primeros papers, reunidos en noviembre desde la bibliografía del capítulo."], ["Sueño-vigilia", "Entran los papers de sueño-vigilia. Traen programas y memoria, pero ninguna comparación limpia nueva."], ["Seguir citas", "Seguimos las citas de 34 papers. Todo lo nuevo entra como provisional."],
    ["Consultas dirigidas", "16 consultas sobre geometría e identidad, las piezas con menos datos."], ["Segunda revisión", "Un segundo lector vuelve al texto: confirma, corrige y descarta. Aquí aparecen nueve líneas nuevas."], ["Dirección A", "Búsqueda corta para saber si alguien ya hizo nuestra comparación. Se marca con un anillo azul."]];
  const DOM = { modelos_mundo_control: "Mundo y control", imagen_video: "Imagen y vídeo", lenguaje: "Lenguaje", programas_simbolos: "Programas", exploracion_busqueda: "Búsqueda", memoria_sueno: "Memoria y sueño", trayectorias_series: "Trayectorias", estimacion_supervisada: "Estimación", audio_voz: "Audio y voz", recomendacion_recuperacion: "Recomendación", representacion: "Representación", ciencia: "Ciencia", otro: "Otro" };
  const LOC = { estado: "El estado", objetivo: "El objetivo que se predice", tokens_imagen: "Los trozos de una imagen", tokens_entrada: "Los trozos de la entrada", accion: "La acción", otros: "Otros" };

  // --- tiempo: cada paper ocupa una unidad; la segunda revisión, 70
  const dur = MAPA.n.map((n, i) => i == 4 ? 70 : n), ini = [0]; dur.forEach((d, i) => ini.push(ini[i] + d));
  const FIN = ini[6], cuenta = [0, 0, 0, 0, 0, 0], tp = P.map(p => ini[p.e] + ++cuenta[p.e]), az = i => ini[4] + 1 + (i * 37) % 66;
  const U = X.map((x, i) => ({ p: x[0], b: x[1], t: x[2] == 4 ? az(i) : tp[x[0]], s: x[3] == 4 ? az(i) : Infinity, c: x[4] != x[5] ? az(i) : 0, a: x[4], z: x[5], g: x[6] }));
  const A = T.flatMap(u => [0, 1, 2, 3, 4, 5].filter(i => u[i] == "0").map(i => { const v = u.slice(0, i) + "1" + u.slice(i + 1), id = u + "-" + v; return { id, u, v, i, cs: (E[id] || []).map((c, k) => ({ p: c[0], t: c[1] == 4 ? az(k + c[0]) : tp[c[0]], l: c[2], g: c[3], w: c[4], r: c[5], k })) } }));
  let t = FIN, corre = 0, sel = null, forma = innerWidth < 760 ? "rejilla" : "capas", color = "estado";
  const F = { c: "", d: "", l: "", p: "" };
  const pasa = (p, g) => { const q = P[p]; return (!F.c || (F.c == "sv" ? q.s == "sv" || q.s == "ambos" : F.c == "general" ? q.s == "general" || q.s == "ambos" : q.s == F.c)) && (!F.d || q.c.includes(F.d)) && (!F.l || g.includes(F.l)) };

  const estado = (t, filtra = true) => {
    const S = {}; for (const b of T) S[b] = { n: 0, a: 0, q: 0, ps: new Set() };
    for (const u of U) if (u.t <= t && t < u.s && (!filtra || pasa(u.p, u.g))) { const s = S[u.b], id = P[u.p].m ?? u.p, e = t >= u.c && u.c ? u.z : u.c ? u.a : u.z; if (s.ps.has(id)) { if (e != "a" && e != "p" && e != "m") s.q = 2; continue } if (e == "a") s.a++; else if (e == "m") s.q = Math.max(s.q, 1); else { s.n++; s.q = Math.max(s.q, e == "p" ? 1 : 2) } s.ps.add(id) }
    return S };
  const linea = (a, t, filtra = true) => { let l = 0, d = 0, w1 = 0, w0 = 0; for (const c of a.cs) if (c.t <= t && (!filtra || pasa(c.p, [c.g]))) { c.l ? l++ : d++; const g = c.w && c.w[a.i]; if (g == "1") w1 += c.l ? 100 : 1; else if (g == "0") w0 += c.l ? 100 : 1 } return { l, d, w1, w0 } };

  // --- formas
  const activas = b => [...b].filter(c => c == "1").length, GR = ["000", "001", "011", "010", "110", "111", "101", "100"];
  let W = 0, H = 0, pos = {}, meta = {};
  const colocar = f => { const q = {}, m = 34;
    if (f == "capas") { const C = {}; for (const b of T) (C[activas(b)] ||= []).push(b); for (const k in C) { C[k].sort().reverse(); C[k].forEach((b, i) => q[b] = [m + 26 + (W - 2 * m - 26) * ((i + .5) / C[k].length), H - 44 - k * (H - 84) / 6 + (k == 3 ? (i % 2 ? 11 : -11) : k == 2 || k == 4 ? (i % 2 ? 7 : -7) : 0)]) } }
    else if (f == "rejilla") for (const b of T) q[b] = [m + (W - 2 * m) * (GR.indexOf(b.slice(3)) + .5) / 8, m - 8 + (H - 2 * m) * (GR.indexOf(b.slice(0, 3)) + .5) / 8];
    else { const w = W - 110, h = H - 100, D = [[.0, -.5], [.56, 0], [.24, -.2], [.0, -.155], [.145, 0], [.08, -.032]]; for (const b of T) { let x = 0, y = 0; D.forEach((d, i) => { if (b[i] == "1") { x += d[0]; y += d[1] } }); q[b] = [50 + x * w, H - 50 + y / .905 * h] } }
    return q };

  // --- elementos
  const el = (n, c, p) => { const e = document.createElementNS(NS, n); if (c) e.setAttribute("class", c); p.appendChild(e); return e }, fil = el("g", "", svg), gE = el("g", "", svg), gP = el("g", "", svg), gV = el("g", "", svg);
  for (const a of A) a.e = el("path", "e", gE); for (const a of A) { a.h = el("path", "h", gE); a.h.onclick = () => elegir(a.id); a.h.onmousemove = ev => { const s = linea(a, t); verTip(ev, `<b>${PZ[a.i][0]}</b>: ${cod(a.u, 11)} y ${cod(a.v, 11)}<br>${s.l ? s.l + (s.l == 1 ? " comparación limpia" : " comparaciones limpias") : "Sin comparación limpia"}${s.d ? `, ${s.d} con dudas` : ""}`) }; a.h.onmouseleave = noTip }
  const N = {}; for (const b of T) { const g = el("g", "v", gV), o = N[b] = { g, x: el("circle", "x", g), a: el("circle", "a", g), k: el("circle", "k", g), n: el("text", "n", g), t: el("text", "t", g) }; o.t.textContent = b; g.onclick = () => elegir(b);
    g.onmousemove = ev => { if (!corre && !F.p) foco([b, ...A.filter(a => a.u == b || a.v == b).flatMap(a => [a.u, a.v])], b); const s = S0[b]; verTip(ev, `${cod(b, 12)} <b>${b}</b><br>${frase(b)}<br>${s.n} ${s.n == 1 ? "trabajo" : "trabajos"}${s.a ? `, y ${s.a} en la búsqueda sobre A` : ""}`) }; g.onmouseleave = () => { noTip(); if (!F.p) foco(null) } }
  const foco = (L, c) => { svg.classList.toggle("foco", !!L); if (L) { for (const b of T) N[b].g.classList.toggle("hl", L.includes(b)); for (const a of A) a.e.classList.toggle("hl", c ? a.u == c || a.v == c : false) } };
  let S0 = {}, ant = {};
  const pon = (e, k, v) => { const c = e._c ||= {}; if (c[k] !== v) { c[k] = v; e.setAttribute(k, v) } };
  const radio = n => n ? 5.5 + Math.sqrt(n) * (W < 600 ? .8 : 1.15) : 5;

  const dibujar = () => {
    const S = S0 = estado(t); let mueve = false;
    for (const b of T) { const p = pos[b] ||= [...meta[b]], m = meta[b]; for (const i of [0, 1]) { if (Math.abs(m[i] - p[i]) > .4 && !quieto) { p[i] += (m[i] - p[i]) * .14; mueve = true } else p[i] = m[i] }
      const s = S[b], o = N[b], r = radio(s.n), q = s.q || (s.a ? 1 : 0); ant[b] = r;
      pon(o.g, "transform", `translate(${p[0].toFixed(1)} ${p[1].toFixed(1)})`); pon(o.g, "class", "v" + (s.q == 2 ? " u" : q ? " p" : "") + (sel == b ? " s" : "") + (busca.has(b) ? " b" : "") + ($("#vr").checked && V[b].d ? " du" : "") + (o.g.classList.contains("hl") ? " hl" : ""));
      pon(o.k, "r", r.toFixed(1)); pon(o.a, "r", s.a ? (r + 4).toFixed(1) : 0); pon(o.x, "r", (r + 8).toFixed(1)); pon(o.t, "y", (r + (s.a ? 18 : 15)).toFixed(1)); const n = s.n >= 9 && r > 9 ? s.n : ""; if (o.n._v !== n) { o.n._v = n; o.n.textContent = n } pon(o.n, "y", 4.5) }
    let L = 0;
    for (const a of A) { const s = linea(a, t), [x, y] = pos[a.u], [z, w] = pos[a.v]; if (s.l) L++;
      let d = `M${x.toFixed(1)} ${y.toFixed(1)}`; const lejos = forma == "rejilla" && Math.hypot(z - x, w - y) > Math.max(W, H) / 6; if (lejos) { const v = Math.hypot(z - x, w - y), k = v * .16; d += `Q${((x + z) / 2 + (w - y) / v * k).toFixed(1)} ${((y + w) / 2 - (z - x) / v * k).toFixed(1)} ${z.toFixed(1)} ${w.toFixed(1)}` } else d += `L${z.toFixed(1)} ${w.toFixed(1)}`;
      pon(a.e, "d", d); pon(a.h, "d", d); const c = s.l ? "l" : s.d ? "d" : ""; pon(a.e, "class", "e " + c + (sel == a.id ? " sel-e" : "") + (a.e.classList.contains("hl") ? " hl" : ""));
      const ver = s.l || (s.d ? $("#vd").checked : $("#vn").checked); pon(a.e, "display", ver ? "" : "none"); pon(a.h, "display", ver ? "" : "none");
      const g = s.w1 > s.w0 ? "var(--c1)" : s.w0 > s.w1 ? "var(--c2)" : "var(--gris)", st = (s.l ? `stroke-width:${3 + Math.log2(s.l) * .9}px;` : "") + (c && color == "pieza" ? `stroke:var(--p${a.i + 1})` : c && color == "gana" ? `stroke:${g}` : ""); pon(a.e, "style", st) }
    // papers en vuelo: van desde el borde hacia las combinaciones que usan
    const vuelo = 24, Q = corre ? U.filter(u => u.t > t && u.t - t < vuelo && u.t - 0 && pasa(u.p, u.g)).slice(0, 90) : [];
    while (gP.childNodes.length < Q.length) el("circle", "pt", gP); [...gP.childNodes].forEach((e, i) => { const u = Q[i]; if (!u) { pon(e, "r", 0); return } const k = 1 - (u.t - t) / vuelo, z = k * k * (3 - 2 * k), [x, y] = pos[u.b], f = P[u.p].e, x0 = f % 2 ? W + 10 : -10, y0 = H * (.1 + ((u.p * 53) % 80) / 100); pon(e, "cx", (x0 + (x - x0) * z).toFixed(1)); pon(e, "cy", (y0 + (y - y0) * z - Math.sin(k * 3.14) * 40).toFixed(1)); pon(e, "r", 4.5) });
    const leidos = tp.filter((x, i) => x <= t && (!F.c && !F.d || pasa(i, [F.l]))).length;
    $("#cif").innerHTML = [[num(leidos), "papers leídos"], [T.filter(b => S[b].q == 2).length, "combinaciones con evidencia firme"], [L, "líneas con comparación limpia"]].map(c => `<div><b>${c[0]}</b><span>${c[1]}</span></div>`).join("");
    const e = Math.min(5, ini.findLastIndex(x => x < t)); $("#cap").innerHTML = t < 1 ? "<b>Antes de empezar.</b> 64 combinaciones posibles y ninguna revisada." : `<b>${ET[Math.max(0, e)][0]}.</b> ${ET[Math.max(0, e)][1]}`; $$("#hi button").forEach((b, i) => b.setAttribute("aria-pressed", i == Math.max(0, e)));
    $("#ti").value = t; pon(cab, "x", (t / FIN * cw).toFixed(1)); return mueve };

  // --- curva de combinaciones usadas
  const cv = $("#cv"); let cw = 0; const area = el("path", "", cv), lin = el("path", "", cv), cab = el("rect", "", cv), txt = el("text", "fila", cv), cur = []; for (let i = 0; i <= FIN; i += 3) { const s = estado(i, false); cur.push([i, T.filter(b => s[b].q == 2).length]) }
  area.style.fill = "var(--campo)"; lin.style.cssText = "fill:none;stroke:var(--ac);stroke-width:2"; cab.style.fill = "var(--ink)"; cab.setAttribute("width", 2); cab.setAttribute("height", 74);
  const curva = () => { cw = cv.clientWidth; const d = cur.map(([x, y]) => `${(x / FIN * cw).toFixed(1)} ${(74 - y / 30 * 62).toFixed(1)}`); lin.setAttribute("d", "M" + d.join("L")); area.setAttribute("d", `M0 74L${d.join("L")}L${cw} 74Z`); txt.textContent = "Combinaciones con evidencia firme"; txt.setAttribute("x", 6); txt.setAttribute("y", 13) };

  // --- ciclo
  let activo = false; const pinta = () => { if (!activo) { activo = true; let m0 = performance.now(); const g = m => { if (corre) { t = Math.min(FIN, t + Math.min(60, m - m0) * corre); if (t >= FIN) parar() } m0 = m; const s = dibujar(); if (corre || s) requestAnimationFrame(g); else activo = false }; requestAnimationFrame(g) } };
  const parar = () => { corre = 0; $("#ju").textContent = t >= FIN ? "Ver cómo creció" : "Seguir" };
  $("#ju").onclick = () => { if (corre) return parar(), pinta(); if (t >= FIN) t = 0; corre = .021; $("#ju").textContent = "Pausar"; foco(null); $(".zona").scrollIntoView({ block: "start", behavior: quieto ? "auto" : "smooth" }); pinta() };
  $("#ti").max = FIN; $("#ti").oninput = e => { parar(); t = +e.target.value; $("#ju").textContent = t >= FIN ? "Ver cómo creció" : "Seguir"; pinta() };
  $("#hi").innerHTML = ET.map((e, i) => `<button style="width:${dur[i] / FIN * 100}%" data-i="${i}" data-n="${i + 1}" aria-label="${e[0]}">${e[0]}</button>`).join(""); $("#hi").onclick = e => { if (e.target.dataset.i) { t = ini[+e.target.dataset.i + 1]; parar(); pinta() } };

  const grupo = (id, L, act, f) => { $(id).innerHTML = L.map(x => `<button data-v="${x[0]}">${x[1]}</button>`).join(""); const m = v => $$("button", $(id)).forEach(b => b.setAttribute("aria-pressed", b.dataset.v == v)); m(act); $(id).onclick = e => { if (e.target.dataset.v) { m(e.target.dataset.v); f(e.target.dataset.v) } } };
  const filas = () => { fil.innerHTML = ""; if (forma == "capas") for (let k = 0; k < 7; k++) { const e = el("text", "fila", fil); e.setAttribute("x", 2); e.setAttribute("y", H - 40 - k * (H - 84) / 6); e.textContent = k ? k : "0" } svg.classList.toggle("sinl", W < (forma == "capas" ? 860 : forma == "rejilla" ? 480 : 620)) };
  const medir = () => { W = svg.clientWidth; H = svg.clientHeight; svg.setAttribute("viewBox", `0 0 ${W} ${H}`); meta = colocar(forma); filas(); curva() };
  grupo("#fo", [["capas", "Por cantidad de piezas"], ["cubos", "Cubo de cubos"], ["rejilla", "Rejilla"]], forma, v => { forma = v; meta = colocar(v); filas(); pinta() });
  const LEY = { estado: `<span><i style="--c:var(--ac)"></i>línea con comparación limpia</span><span><i style="--c:var(--gris)"></i>comparada con dudas</span>`, pieza: PZ.map((p, i) => `<span><i style="--c:var(--p${i + 1})"></i>${i + 1} ${p[0]}</span>`).join(""), gana: `<span><i style="--c:var(--c1)"></i>gana tener la pieza</span><span><i style="--c:var(--c2)"></i>gana no tenerla</span><span><i style="--c:var(--gris)"></i>empate o mixto</span>` };
  const leyenda = () => $("#ley").innerHTML = LEY[color] + `<span><i style="--c:var(--ink);border-radius:50%"></i>usada, más grande con más papers</span><span><i style="background:var(--campo);border:1.5px dashed var(--ink);border-radius:50%"></i>provisional</span><span><i style="background:none;border:2.5px solid var(--c1);border-radius:50%"></i>también en la búsqueda sobre A</span>`;
  grupo("#co", [["estado", "Qué se comparó"], ["pieza", "Qué pieza cambia"], ["gana", "Quién gana"]], color, v => { color = v; leyenda(); pinta() }); leyenda();

  // --- filtros
  const ops = (id, L) => $(id).innerHTML = L.map(x => `<option value="${x[0]}">${x[1]}</option>`).join("");
  ops("#fc", [["", "Todos"], ["general", "Corpus general"], ["sv", "Sueño-vigilia"], ["ampliacion", "Ampliación"], ["a", "Dirección A"]]); ops("#fd", [["", "Todos"], ...Object.entries(DOM)]); ops("#fl", [["", "Cualquier cosa"], ...Object.entries(LOC)]);
  $("#lp").innerHTML = P.filter(p => !p.o).map(p => `<option value="${esc(p.t)}">`).join(""); let busca = new Set();
  const buscar = () => { const q = F.p.toLowerCase(); busca = new Set(q.length > 2 ? U.filter(u => u.s == Infinity && P[u.p].t.toLowerCase().includes(q)).map(u => u.b) : []); foco(busca.size ? [...busca] : null) };
  for (const [i, k] of [["#fc", "c"], ["#fd", "d"], ["#fl", "l"], ["#fp", "p"]]) $(i).addEventListener("input", e => { F[k] = e.target.value; if (k == "p") buscar(); pinta(); panel() });
  for (const i of ["#vd", "#vn", "#vr"]) $(i).onchange = pinta; $("#li").onclick = () => { for (const i of ["#fc", "#fd", "#fl", "#fp"]) $(i).value = ""; for (const k in F) F[k] = ""; $("#vd").checked = $("#vn").checked = true; $("#vr").checked = false; buscar(); pinta(); panel() };

  // --- panel
  let CO = null; const cargar = f => { if (window.COMP) return f(); const s = document.createElement("script"); s.src = "datos/comparaciones.js"; s.onload = f; s.onerror = () => { const z = $("#cs"); if (z) z.textContent = "No se pudieron cargar las comparaciones. Recarga la página." }; document.body.append(s) };
  const elegir = x => { sel = x; history.replaceState(null, "", "#" + x); panel(); pinta(); if (innerWidth <= 1080) pn.scrollIntoView({ block: "start", behavior: quieto ? "auto" : "smooth" }) };
  const NV = ["No la encontramos sin dudas", "Provisional: depende de un lector o de un criterio dudoso", "Usada, con evidencia firme"];
  const nodo = b => { const s = estado(FIN)[b], v = V[b], ps = [...s.ps].map(i => P[i]).sort((a, b) => a.t.localeCompare(b.t)), C = {}; for (const p of ps) for (const c of p.c) C[c] = (C[c] || 0) + 1; const L = Object.entries(C).sort((a, b) => b[1] - a[1]), mx = L[0]?.[1];
    pn.innerHTML = `<h2>Combinación <code>${b}</code></h2><div class="sw" role="group" aria-label="Cambia una pieza para moverte">${[...b].map((c, i) => `<button style="--c:var(--p${i + 1})" class="${c == "1" ? "on" : ""}" aria-pressed="${c == "1"}" data-i="${i}" title="${PZ[i][0]}">${i + 1}</button>`).join("")}</div><p class="ch s" style="margin:4px 0 12px">Cambia una pieza para caminar a la combinación vecina.</p><p><b>${frase(b)}</b></p>
    <p><span class="eti ${s.q == 2 ? "f" : ""}">${NV[s.q]}</span></p><p>${s.n} ${s.n == 1 ? "trabajo" : "trabajos"}${s.a ? ` y ${s.a} más en la búsqueda sobre A` : ""}${F.c || F.d || F.l ? ", con los filtros puestos" : ""}.${v.d ? ` A primera vista parece contradictoria, y se puede construir así: ${esc(v.j)}.` : ""}</p>
    ${L.length ? `<h3>Dónde se usa</h3><div class="do">${L.map(([c, n]) => `<span>${DOM[c]}</span><i style="width:${n / mx * 100}%"></i><b class="num">${n}</b>`).join("")}</div>` : ""}
    <h3>Sus seis vecinas</h3><div class="vec">${A.filter(a => a.u == b || a.v == b).map(a => { const s = linea(a, FIN); return `<button data-a="${a.id}"><i style="--c:var(--p${a.i + 1})"></i><span>${a.u == b ? "Agregar" : "Quitar"} ${PZ[a.i][0].toLowerCase()}</span><span class="s">${s.l ? s.l + (s.l == 1 ? " limpia" : " limpias") : s.d ? s.d + " con dudas" : "sin comparar"}</span></button>` }).join("")}</div>
    ${ps.length ? `<h3>Papers</h3><ul>${ps.slice(0, 8).map(p => `<li>${enlace(p)}</li>`).join("")}</ul>${ps.length > 8 ? `<p><button class="b" id="mas">Ver los ${ps.length}</button></p>` : ""}` : ""}`;
    $(".sw", pn).onclick = e => { if (e.target.dataset.i) { const i = +e.target.dataset.i; elegir(b.slice(0, i) + (1 - b[i]) + b.slice(i + 1)); $$(".sw button")[i].focus({ preventScroll: true }) } }; $(".vec", pn).onclick = e => { const k = e.target.closest("[data-a]"); if (k) elegir(k.dataset.a) };
    const m = $("#mas"); if (m) m.onclick = () => { $("ul", pn).innerHTML = ps.map(p => `<li>${enlace(p)}</li>`).join(""); m.remove() } };
  const arista = a => { const s = linea(a, FIN), cs = a.cs.filter(c => pasa(c.p, [c.g])).sort((x, y) => y.l - x.l);
    pn.innerHTML = `<h2>Cambia ${PZ[a.i][0].toLowerCase()}</h2><div class="vec" style="margin-top:10px">${[a.u, a.v].map(b => `<button data-b="${b}" style="grid-template-columns:auto minmax(0,1fr)">${cod(b, 20, a.i)}<code>${b}</code></button>`).join("")}</div><p>${PZ[a.i][1]}</p><p><span class="eti ${s.l ? "a" : ""}">${s.l ? s.l + (s.l == 1 ? " comparación limpia" : " comparaciones limpias") : "Sin comparación limpia"}</span></p>
    <p>${s.d ? `${s.d} con dudas: ${s.d == 1 ? "cambia" : "cambian"} algo más o el texto no permite decidir una pieza.` : cs.length ? "" : "No encontramos ningún paper que compare estas dos combinaciones."}</p><div id="cs">${cs.length ? "Cargando comparaciones…" : ""}</div>`;
    $(".vec", pn).onclick = e => { const k = e.target.closest("[data-b]"); if (k) elegir(k.dataset.b) };
    if (cs.length) cargar(() => { const z = $("#cs"); if (!z || sel != a.id) return; let n = 6; const r = () => { z.innerHTML = `<h3>Qué comparó cada paper</h3>` + cs.slice(0, n).map(c => { const d = COMP[a.id][c.k], g = d[6]; return `<div class="co"><h4>${enlace(P[c.p])}</h4><p>${c.l ? '<span class="eti a">Limpia</span>' : '<span class="eti">Con dudas</span>'} ${({ a: "Gana la primera", b: "Gana la segunda", "=": "Empate", m: "Resultado mixto" })[g]}</p><dl>${[[4, 8, 10, "a"], [5, 9, 11, "b"]].map(k => `<dt>${cod(d[k[0]], 11, a.i)}</dt><dd>${g == k[3] ? `<b>${esc(d[k[1]])}</b>` : esc(d[k[1]])}${d[k[2]] ? `<br><span class="s">${esc(d[k[2]])}</span>` : ""}</dd>`).join("")}</dl><p class="s">${esc(d[7])}. ${esc(d[12])}</p>${d[13] ? `<p class="s"><b>También cambia:</b> ${esc(d[13])}</p>` : ""}</div>` }).join("") + (cs.length > n ? `<button class="b" id="mas">Mostrar más (${cs.length - n})</button>` : ""); const m = $("#mas", z); if (m) m.onclick = () => { n += 12; r() } }; r() }) };
  const panel = () => { const a = A.find(a => a.id == sel); a ? arista(a) : nodo(T.includes(sel) ? sel : sel = "100010") };
  const h = location.hash.slice(1); sel = T.includes(h) || A.some(a => a.id == h) ? h : "100010-100011"; addEventListener("hashchange", () => { const h = location.hash.slice(1); if (h != sel && (T.includes(h) || A.some(a => a.id == h))) { sel = h; panel(); pinta() } });
  medir(); panel(); pinta(); let w0 = W; new ResizeObserver(() => { if (svg.clientWidth != w0) { w0 = svg.clientWidth; medir(); pinta() } }).observe(svg);
}
