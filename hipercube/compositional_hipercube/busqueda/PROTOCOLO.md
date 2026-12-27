# Protocolo de búsqueda · ampliación del corpus

Versión 4, 26-12-2026. Todo cambio se anota al final, con fecha y motivo.

## 1. Pregunta
¿Qué combinaciones de las seis piezas de [`rubrica/rubrica.md`](../rubrica/rubrica.md) se han usado, y cuáles se han
comparado de forma controlada?

## 2. Dos categorías de inclusión
| Categoría | Entra si… | Dónde se cuenta |
|---|---|---|
| **Contraste** | Reporta al menos una comparación numérica entre dos condiciones que la rúbrica distingue en al menos un bit, sobre el mismo *locus*. Es el criterio original, sin cambios. | En las cifras del corpus. |
| **Solo uso** | Ocupa un vértice con experimentos propios, pero no lo compara cambiando una pieza. | Aparte. Nunca se suma a las cifras del informe. |

La segunda categoría permite distinguir «nadie lo ha comparado» de «nadie lo ha usado».

## 3. Procedimiento
Es un *snowballing* por niveles (BFS), hacia atrás y hacia adelante, más búsquedas dirigidas.

1. **Base** (`base.py`): se fijan las semillas y se anota el origen de cada artículo ya incluido.
   - **Semilla:** artículo que conocíamos antes de buscar y que quedó anotado como tal. Son 34: los 32 marcados
     «candidato» en `corpus/semilla.csv` (bibliografía del capítulo, fijada el 08-11-2026) y los 2 obligatorios de
     `sueno_vigilia/plan.md`. Quedan fuera las referencias marcadas ahí como exclusión (teoría, métricas, colapso).
   - Un artículo **no** pasa a ser semilla por haber sido incluido después.
2. **Recolección** (`recolectar.py`): referencias y citantes, según Semantic Scholar, de las semillas y de los
   incluidos de los dos corpus. La API no entrega más de 9 999 citantes por artículo.
3. **Procedencia** (`enlaces_texto.py`, `candidatos.py`): cada artículo de la base es `semilla`, `conectado` (se llega a
   él desde una semilla por una cadena de citas entre artículos de la base) o `huérfano`. Las citas de Semantic
   Scholar se complementan buscando los títulos en el texto completo.
4. **Umbral de enlaces:** se criba un candidato si tiene **3 o más** enlaces de cita **con semillas** (columna
   `n_semillas`). La lista más amplia, con 3 o más enlaces con toda la base (`n_base`), la contiene y queda disponible.
   El 3 es una decisión práctica, no un valor de la literatura; su efecto está en `resumen_nivel1.md`.
5. **Cribado por título y resumen:** según `cribado/instrucciones_cribado.md`. Pasan `si` y `duda`.
6. **Texto completo, solo los prioritarios** (`prioritarios.py`): los `S1` y los `S2` de las piezas 2 o 6; en la vía dirigida, además
   todos los `S2` y las dudas marcadas con esas piezas. El resto queda «guardado sin leer», que no es descartado. Un modelo lee el
   extracto y consulta el texto completo según `lectura_instrucciones.md`. Cada artículo sale como `limpia`, `confundida`, `solo_uso`
   o `nada`; `evaluar_lectura.py` recalcula la salida desde los bits y comprueba las citas.
7. **Búsquedas dirigidas** (prioridad, porque los huecos están donde las citas no llegan): condiciones booleanas fijas en
   `consultas_dirigidas.csv`, ejecutadas con `dirigidas.py` sobre título y resumen, con fecha de corte 26-12-2026. Se guarda la lista
   completa; el orden se calcula con una regla propia y se criban los primeros 30 artículos nuevos de cada consulta. No se exige el
   umbral de enlaces. Una consulta cambiada recibe otro número.
8. **Elegir una arista y buscar a fondo solo esa.** Filtros, en orden: vértice factible; sin evidencia firme, o firme pero con la
   arista sin ablación limpia; al menos un vecino firme que sirva de referencia. Entre los finalistas decide el estudiante. La búsqueda
   a fondo fija los seis bits y se aplica también a **todos** los guardados sin leer, los pendientes sin texto y los huérfanos. La conclusión máxima
   es «no encontrado tras una búsqueda dirigida», nunca «vacío».

Cada artículo conserva su **vía de entrada**: semilla, referencia, citante o búsqueda dirigida.

## 4. Huérfanos
Un huérfano no era conocido de antes ni se alcanza por citas desde una semilla: no hay un camino reproducible que
explique por qué está en el corpus. **Queda fuera del corpus ampliado.**

- Una semilla nunca es huérfana, aunque nadie la cite: su origen está documentado.
- Se conserva en `procedencia.csv`, y puede volver si aparece por un camino documentado (un nivel posterior o una
  búsqueda dirigida del paso 7).
- El motivo es la trazabilidad, no la calidad ni la relevancia del artículo.
- Las cifras del informe entregado no se tocan. Se informa cuánto cambian sin los huérfanos.

## 5. Regla de parada
Tras cada nivel se calcula la **información nueva**:

> vértices con evidencia firme y aristas limpias que aporta el nivel ÷ los que ya había antes del nivel

y, aparte, lo mismo con los artículos incluidos.

- Se detiene cuando ambas razones son **≤ 5 %**.
- Se informa además si se llegó a **0 %**.
- Si se detiene antes por presupuesto, se dice así. No se presenta como saturación.

**Respaldo y límite.** Guest, Namey y Chen (2020, doi:10.1371/journal.pone.0232076) proponen los umbrales ≤ 5 % y 0 %
de información nueva para la saturación temática. Los presentan como puntos de referencia, reconocen que elegir el
umbral es subjetivo y advierten que cumplirlo no garantiza la saturación. Su método es para entrevistas: aquí se
**adapta**, no se hereda su validación. La regla habitual del *snowballing* equivale al 0 %: parar cuando no aparece
nada nuevo (Wohlin, 2014, doi:10.1145/2601248.2601268).

## 6. Control del error
- **Conocidos:** cada lote de prueba lleva, sin marcar, artículos ya incluidos y ya excluidos.
- **Revisión humana:** una persona clasifica 10 artículos sin ver las respuestas; 7 son casos en que dos modelos no
  coinciden. Sirve para detectar un criterio mal aplicado, no para estimar un acuerdo.
- **Descartados:** otro modelo revisa a ciegas 150 al azar, mezclados con 30 que pasaron. Con 0 relevantes, el
  límite superior del 95 % es cercano al 2 %.
- **Criterio para seguir:** ningún incluido conocido marcado `no`. Si falla, se corrigen las instrucciones y se usa un
  lote nuevo.

## 7. Uso de modelos de lenguaje
Hasta tres agentes Claude Sonnet a la vez, uno por lote de 200, y un agente Claude Opus para la segunda revisión. No recibe la vía de entrada ni sabe que hay controles. La recolección, el filtro
y las métricas no usan modelos de lenguaje.

## 8. Reproducir
Desde `hipercube/compositional_hipercube/`, con Python 3 y sin dependencias:

```bash
python busqueda/terminos.py --probar
python busqueda/base.py
python busqueda/recolectar.py --nivel 1     # se puede reanudar
python busqueda/enlaces_texto.py            # necesita auditoria/papers/
python busqueda/candidatos.py --nivel 1
python busqueda/armar_cribado.py            # lotes con controles ocultos
python busqueda/evaluar_nivel.py busqueda/cribado/nivel1/salidas
```

El script es determinista, pero Semantic Scholar cambia con el tiempo: una descarga posterior traerá más citantes. Por
eso se versiona `candidatos_nivel1.csv.gz`, con la lista exacta que se usó.

## Cambios
**Versión 2 (26-12-2026), por decisión del usuario tras el lote 1.**
- Las semillas pasan de «los 79 incluidos» a los 34 artículos conocidos de antemano.
- La base suma el corpus de sueño-vigilia, que antes solo servía para no repetir artículos.
- Los huérfanos que no son semilla quedan fuera. En la versión 1 se conservaban.
- El filtro de términos se reemplaza por el umbral de 3 enlaces: reconocía solo 52 de las 79 semillas de entonces.

El lote 1 se sorteó con la versión 1. Sus archivos se conservan, pero `candidatos.py` ya no lo regenera.

**Versión 3 (26-12-2026), tras elegir la lista del nivel 1.**
- Se criba primero la lista con 3 enlaces con semillas.
- La pauta de cribado pasa a su versión 2 (se precisa `S2` y se agrega `D3`). No cambió durante los 15 lotes.
- La revisión humana pasa de 100 a 10 artículos, y se agrega la segunda revisión con otro modelo.
- Los resúmenes de los artículos no van en git; se regeneran con los scripts.

**Búsquedas dirigidas (26-12-2026), antes de ejecutarlas.** Se adelantan a la lectura de textos completos y empiezan por las piezas 2
y 6, con pocos candidatos por citas. Se ajustaron 4 de las 16 consultas simulándolas sobre los artículos ya descargados.

**Versión 4 (26-12-2026), por decisión del usuario y tras una revisión independiente, antes de cribar y leer.**
- No se leen los 2 252 que pasaron el cribado, sino los prioritarios. No se hace otro nivel de citas: se busca a fondo una arista. La regla de
  parada de la sección 5 queda sin uso por ahora.
- El paso de lectura tiene cuatro salidas. Preguntar solo si «compara» habría excluido los de «solo uso», y un vértice usado
  parecería vacío.
- La pauta de lectura pasa a su versión 2 tras un lote piloto de 12 artículos. Toda comparación que cambie un solo bit la vuelve a juzgar
  otro modelo (Opus), sin ver el veredicto del primero.
- Resultados dirigidos sin arXiv: 108 de 214. Los que tienen copia abierta accesible se bajan aparte (`copias_abiertas.csv`).
- **Recorte, por decisión del usuario de no complicar la búsqueda:** no se leen los lotes 6, 10, 12 y 15 de la vía de citas (48 artículos sin
  las piezas 2 ni 6), que pasan a «guardado sin leer». Se decidió sin mirar esos lotes. No habrá más consultas ni niveles antes de
  elegir una dirección.

## Resultados
Ver `resumen_nivel1.md` y `procedencia.csv`.

**Sin los 18 huérfanos** (`hipercubo/construir.py` sobre copias de las extracciones):

| | General | General sin huérfanos | Unión | Unión sin huérfanos |
|---|---:|---:|---:|---:|
| Artículos | 79 | 63 | 172 | 154 |
| Vértices con evidencia firme | 14 | 13 | 17 | 16 |
| Aristas con ablación limpia | 5 | 5 | 5 | 5 |
| Contrastes limpios | 56 | 44 | 56 | 44 |

Los 12 contrastes limpios que se pierden son de la arista `000000`–`001000` (pérdida), que conserva 34. El vértice que
se pierde es `100001`.

**Lote 1** (100 artículos, un agente Claude Sonnet, unos 109 000 tokens; `evaluar_lote.py 1`): ninguno de los 15 incluidos
conocidos quedó en `no`; pasaron 51 de los 75 candidatos. Falta la revisión humana.

**Cribado del nivel 1** (2 849 candidatos y 63 controles, 15 lotes, unos 2,35 millones de tokens; `evaluar_nivel.py`):

| | sí | duda | no |
|---|---:|---:|---:|
| Candidatos | 1 023 | 1 229 | 597 |
| Controles (incluidos del corpus general, sin huérfanos) | 55 | 8 | 0 |

De los `sí`, 200 son `S1` (el resumen anuncia una comparación). El lote 09 usó más `duda` que el resto (128 de 200).

**Segunda revisión** (unos 154 000 tokens): de 150 descartados, el segundo modelo confirmó 129, puso 21 en `duda` y ninguno en
`sí`. El límite superior del 95 % para un `sí` perdido es cercano al 2 % de los descartados. Como `duda` también
avanza, con el criterio del segundo modelo habrían pasado cerca de 84 de los 597 (14 %; intervalo del 95 %: 9 a 21 %). Ambos revisores son modelos
Claude, así que pueden compartir errores.

**Cierre de la lectura (26-12-2026).**
- Se leyeron 291 artículos. El segundo revisor (Opus) juzgó 69 comparaciones en tres listas; una más la juzgó el orquestador.
- Si dos revisiones asignan bits distintos a la misma condición, el vértice que sostienen queda provisional.
- Se añadió el cruce con contextos, a petición del usuario: dos modelos etiquetaron por separado 460 trabajos con una lista cerrada
  (`contextos/instrucciones.md`); coincidieron en el 95 % (kappa 0,94). Los desacuerdos cuentan en ambos contextos.
- No se calculó la información nueva por nivel (sección 5): la búsqueda se detuvo por decisión práctica, no por saturación.
- Reproducir: `evaluar_lectura.py`, `mapa_ampliado.py`, `cruce_contextos.py`, `a_pdf.py`.

**Dirección elegida por el usuario (27-12-2026).** Identidad exacta en modelos de mundo y control: primero `100010 → 100011`, después
`111110 → 111111`. La búsqueda amplia queda cerrada; falta el paso 8, solo para esas dos aristas.
