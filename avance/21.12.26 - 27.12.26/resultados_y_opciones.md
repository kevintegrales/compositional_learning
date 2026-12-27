# Resultados de la búsqueda y opciones para avanzar

26 de diciembre de 2026. Conclusiones superficiales: sirven para elegir una dirección, no para citarlas como resultado final.

## En breve
- **Casi todas las combinaciones con sentido claro ya se usaron en alguna parte.** Sin ningún caso quedan solo tres (`101100`,
  `101111`, `110111`), y dos de ellas probablemente ya existen.
- **El hueco más claro aparece al mirar el contexto.** La identidad exacta es habitual en programas (35 de 39 papers) y en búsqueda (19 de
  31), pero casi no se usa en modelos de mundo y control: **4 de 96**.
- **Recomendación:** llevar la identidad exacta a un modelo de mundo con latente discreto (`111110 → 111111`) y medir si hace falta que
  dos estados sean *iguales* o basta con que sean *parecidos*.

**Las seis piezas, en orden:** 1 capacidad (código compacto) · 2 geometría (se entrega como índice) · 3 pérdida (entropía cruzada) ·
4 modos (conserva varias alternativas) · 5 redondeo · 6 identidad exacta (compara si dos cosas son iguales).

## Qué encontramos
| | Antes | Ahora |
|---|---:|---:|
| Combinaciones usadas, con evidencia firme | 17 | 17 |
| Combinaciones usadas, agregadas con segunda revisión | – | 11 |
| Provisionales: dependen de un lector o de un criterio dudoso | – | 7 |
| Nadie las usa sin dudas en lo revisado | 47 | 29 |
| **Comparaciones que cambian una sola pieza (aristas limpias)** | **5** | **14, de 192** |

De esas 29, 26 ya estaban marcadas como dudosas en la rúbrica. Leímos 291 papers. Un segundo revisor volvió al texto en 69 comparaciones
que parecían cambiar una sola pieza, y yo revisé una más: **quedaron 29 limpias, de 22 papers**.

## Las menos exploradas, y dónde
Cantidad de trabajos que usan cada combinación. Solo aparecen combinaciones con sentido claro y contextos con más de 30 papers revisados;
en los demás, un cero diría poco. El total incluye todos los contextos.

| Combinación | Total | Modelos de mundo y control (96) | Imagen y vídeo (98) | Memoria y sueño (50) | Representación (42) | Programas (39) | Audio (38) | Búsqueda (31) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `101011` | 1* | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `101100` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `101111` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `110111` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `001100` | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `100100` | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| `100110` | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `100111` | 2 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| `110110` | 3 | 1 | 0 | 0 | 1 | 0 | 0 | 0 |
| `111011` | 3 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| `101000` | 5 | 1 | 0 | 0 | 2 | 0 | 1 | 0 |
| `110011` | 5 | 0 | 0 | 0 | 0 | 0 | 2 | 2 |
| `111010` | 6 | 0 | 0 | 1 | 1 | 2 | 1 | 0 |
| `101010` | 7 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| `111111` | 7 | 0 | 1 | 0 | 0 | 1 | 1 | 0 |
| `100000` | 11 | 4 | 3 | 0 | 2 | 0 | 1 | 0 |
| `101110` | 12 | 1 | 10 | 0 | 1 | 0 | 0 | 0 |
| `110010` | 19 | 3 | 1 | 1 | 3 | 0 | 6 | 0 |
| `100011` | 20 | 0 | 0 | 0 | 0 | 15 | 0 | 3 |

\* `101011` tiene un caso, clasificado en programas, pero las dos revisiones no coinciden. Un paper puede contar en dos contextos si los dos lectores lo etiquetaron
distinto; coincidieron en el 95 %.

**Lo que se ve**
- **`111111` y `100011` se usan en otros contextos, pero no en control.** Cinco de los siete trabajos con `111111` son de
  recomendación, y 15 de los 20 con `100011` son de programas.
- **La base para comparar sí existe en control:** `111110` aparece en 10 trabajos y `100010` en 7.
- **Memoria y sueño** tiene ceros en casi todo, pero en 26 de sus 50 papers la capacidad quedó dudosa. Ahí el cero es menos confiable.

## Qué dice cada pieza
Solo las 29 comparaciones limpias nuevas. «Gana» se refiere a la métrica de cada paper.

| Pieza | Aristas limpias | Qué se ve |
|---|---:|---|
| 1 Capacidad | 1 → 2 | Una comparación, débil: empate. |
| 2 Geometría | 1 → 4 | **Mixto.** A veces gana el vector y a veces el índice, incluso dentro de un mismo paper. |
| 3 Pérdida | 1 → 2 | Gana la entropía cruzada en las 4; en un paper depende de cuántas clases se usen. |
| 4 Modos | 1 → 2 | Mixto: gana 4 veces, pierde 2 y empata o depende 4. |
| 5 Redondeo | 1 → 1 | Nada nuevo. Casi siempre cambia junto con la capacidad. |
| 6 Identidad | 0 → 3 | 8 comparaciones, pero 6 quitan el mecanismo entero. **Solo 2 aíslan «igual» frente a «parecido»**, y apuntan en sentidos opuestos. |

## Opciones para avanzar

**Decisión (27 de diciembre):** opción A. Primero la versión simple, `100010 → 100011`; después la completa, `111110 → 111111`.

**Actualización tras la búsqueda corta sobre A (27 de diciembre):** entre 702 candidatos y 110 textos leídos, 7 papers ya usan identidad
exacta con estados aprendidos por una red, todos para llegar a una meta. Usarla no sería novedad por sí solo. No encontramos ninguno que
cambie solo la regla (nada, igual o parecido) en el mismo modelo, ni un caso así en control con recompensa. Faltan 79 textos por leer.

### A. Identidad exacta en un modelo de mundo (recomendada)
- **Combinación y contexto:** `111110 → 111111` en control. `100010 → 100011` es la versión más simple, sin muestreo ni entropía cruzada.
- **Qué se haría:** partir de un modelo de mundo con latente discreto y agregar una operación que use la igualdad, como reutilizar un estado
  ya visitado. Luego, cambiar solo la regla: igual, parecido o nada.
- **A favor:** hay referencias en el mismo contexto, la comparación directa casi no existe y conecta con la reutilización de programas en
  sueño-vigilia.
- **Lo más cercano que existe:** DeepCubeAI, STRIPS-WM (2606.06832), VQ-WM (2610.25600) y Latplan (1705.00154) usan igualdad exacta sobre
  estados aprendidos. STRIPS-WM compara con similitud, pero cambia también el algoritmo de búsqueda. PPGS (2110.06149) usa solo parecido.
- **Riesgo principal:** si el código completo es grande, dos estados casi nunca serán idénticos y la pieza no hará nada. El tamaño del
  código es la decisión de diseño clave.

### B. ¿Cuándo conviene entregar el índice y cuándo el vector?
- **Combinación:** `100010–110010`, o `100100–110100`, cerca de NLI y sin comparación limpia.
- **A favor:** cinco papers nuevos no coinciden. En 2608.03127 el índice gana hasta 1.024 códigos y pierde con 2.048.
- **Riesgo:** aporta más una explicación que un modelo nuevo, y es la opción con más trabajo previo.

### C. Construir una combinación que no encontramos
- **`101100`** (compacto, entropía cruzada, varias alternativas, **sin redondear**): es más difícil de lo que parece. Pasar el promedio de los
  códigos lleva a `101000`, que ya se usa; pasar todas las probabilidades lleva a `111100`, que es dudosa. Habría que sortear un valor
  continuo. Dos papers quedan a un bit dudoso (2010.08713 y 2211.15089).
- **`101111`:** Memoised Wake-Sleep probablemente ya la usa. **`110111`:** WorldCoder probablemente ya la usa.
- **Riesgo:** que nadie la use no significa que sirva. Sin una razón previa para que funcione, es una apuesta.

## Qué no podemos afirmar
- **Que algo esté vacío.** Solo que no lo encontramos. Quedan 116 papers prioritarios sin texto, 48 que dejamos fuera por recorte y miles
  que pasaron el cribado sin leerse. Para la opción A hicimos además una búsqueda corta, con 79
  papers que no se pudieron leer.
- **Que una pieza sea mejor en general.** Las tareas son distintas, y 6 de las 9 aristas nuevas dependen de un solo paper.
- **Que las lecturas sean definitivas.** Las hicieron modelos de la misma familia. El segundo revisor rechazó más de la mitad de las
  comparaciones que recibió, y no vio las que el primero ya había marcado con varios cambios.

## Criterios que hay que fijar (tarea 2)
1. **SimNorm** está codificado de una forma en TD-MPC2 y de otra en DCWM. De esto depende un uso de `010000`.
2. **Umbral de capacidad:** 2505.10562 usa 17 bits por código, justo sobre el límite de 16. De ahí sale `010010` y una arista limpia.
3. **Identidad solo al entrenar:** ¿cuenta como pieza 6? Mueve casos entre `100110` y `100111`, incluido el único de control.
4. **Esperanza más incertidumbre:** ¿es conservar varias alternativas? De eso depende un caso de `001100`.
5. **DreamCoder y Memoised Wake-Sleep** hay que codificarlos por dominio, porque su agregado mezcla casos.
6. **MCGS** (`czech2021mcgs`): antes lo marcamos como comparación con confusor y el segundo revisor la considera limpia. Sostiene la arista
   `000010–000011`.

## Dónde está todo
En `hipercube/compositional_hipercube/busqueda/`: `lectura/mapa_vertices.csv`, `lectura/mapa_aristas.csv` y `contextos/cruce.csv` (el mapa),
`lectura/verificacion/` (segunda revisión) y `lectura/fichas/` (lecturas con citas literales).
