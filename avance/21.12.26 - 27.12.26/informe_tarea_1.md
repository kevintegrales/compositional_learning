# Tarea 1 · Ampliar los papers: qué hicimos y qué obtuvimos

26 de diciembre de 2026

## En breve
- Ahora la búsqueda parte de **34 papers que ya conocíamos** y avanza por citas, con scripts que se pueden repetir.
- **18 papers del corpus no tienen un origen justificable.** De ellos, 15 vienen de la ampliación de 20 papers del 22 de
  noviembre. Sin ellos, **las 5 aristas limpias del informe se mantienen**.
- Revisamos por título y resumen **2.849 candidatos nuevos**: descartamos 597 y quedan 2.252 para mirar su texto completo.
- Ejecutamos además 16 consultas dirigidas a las piezas 2 y 6, y **leímos 291 papers**. Las aristas limpias pasan de 5 a
  **14**. Los resultados y las opciones están en `resultados_y_opciones.md`.
- **El mapa ampliado va aparte:** no se mezcló con el corpus ni con las cifras del informe entregado.

## Palabras que uso
| Palabra | Qué significa |
|---|---|
| **Cribar** | Pasar por un colador: leer solo título y resumen para descartar lo que claramente no sirve. Lo que pasa se lee después completo. |
| **Semilla** | Paper que conocíamos antes de buscar. Es el punto de partida. |
| **Conectado** | No es semilla, pero se llega a él siguiendo citas desde una semilla, a través de papers del corpus. |
| **Huérfano** | No es semilla ni se llega a él por citas. |
| **Ya incluido** | Está en nuestro corpus desde las búsquedas de noviembre. No quiere decir que sea famoso. |
| **Candidato** | Paper nuevo encontrado por citas, aún sin revisar. |

## Qué hicimos
1. **Revisamos la búsqueda anterior.** Estaba anotada, pero no se podía repetir: mezclaba búsquedas web libres con listas de
   citas incompletas.
2. **Definimos las semillas.** Son 34: los 32 papers marcados como candidatos en la bibliografía de tu capítulo, fijada el 8 de
   noviembre antes de buscar, y los 2 de sueño-vigilia que entregaste tú. Un paper no se vuelve semilla por haber
   entrado después.
3. **Corregimos un error mío.** Al principio usé como semillas los 79 papers del corpus general, incluidos los agregados
   después, y dejé sueño-vigilia fuera del punto de partida. Ahora la base reúne ambos corpus (176 papers) y anota el
   origen de cada uno.
4. **Bajamos las citas en ambos sentidos:** a quién cita cada paper y quién lo cita.
5. **Verificamos los huérfanos con el texto de los papers.** Semantic Scholar no entrega algunas bibliografías: de los 23
   huérfanos iniciales, 5 no lo eran.
6. **Probamos el cribado** con 100 papers y un solo agente Sonnet.
7. **Cribamos los 2.849 candidatos** que tienen 3 o más citas con semillas, y otro modelo (Opus) revisó a ciegas una
   muestra de los descartados.

## Qué obtuvimos

### Origen de los papers que ya teníamos
| Corpus | Semilla | Conectado | Huérfano |
|---|---:|---:|---:|
| Solo general | 24 | 31 | 16 |
| Solo sueño-vigilia | 3 | 87 | 2 |
| En ambos | 2 | 6 | 0 |
| En ninguno (semillas que no se incluyeron, como LPN) | 5 | 0 | 0 |

**Los 18 huérfanos**
- *Ampliación del 22 de noviembre (15):* `czech2021mcgs`, `fu2018dorn`, `ghahremani2018age`, `gilles2021home`,
  `girase2021loki`, `hauri2021`, `liu2023etmvsnet`, `niu2016ordinalcnn`, `tang2021socialcollapse`, `wan2023socs`,
  `wang2018hcrnet`, `xing2017diagnosing`, `ye2023misc`, `zeng2021lanercnn`, `zhao2021tnt`. Casi todos tratan de estimar edad,
  profundidad o pose de objetos, o de predecir trayectorias.
- *Búsqueda sobre redondeo e identidad (1):* `tang2017simhash`.
- *Sueño-vigilia (2):* `shinde2026scm`, `zhao2024ssr`.

### Qué pasa si los sacamos
| | General, hoy | General, sin huérfanos |
|---|---:|---:|
| Papers | 79 | 63 |
| Vértices con evidencia firme | 14 | 13 |
| **Aristas con ablación limpia** | **5** | **5** |
| Ablaciones limpias | 56 | 44 |

- Las 12 ablaciones que se pierden son de la pieza 3 (pérdida), en una arista que conserva otras 34.
- Se pierde el vértice `100001`, que solo sostiene `tang2017simhash`. Ese paper está citado en el informe final: si te
  importa, la forma rigurosa de recuperarlo es una búsqueda dirigida sobre identidad exacta.

Los huérfanos quedan fuera **del corpus ampliado**. No borré nada ni cambié las cifras del informe entregado.

### Candidatos nuevos
Al exigir al menos 3 enlaces de cita, el resultado depende de contra qué se cuentan:

| Los 3 enlaces son con… | Por cribar | Ya incluidos que recupera | Tokens aproximados |
|---|---:|---:|---:|
| la base: semillas y conectados | 6.512 | 95 de 142 | 7 millones |
| solo las 34 semillas | 2.849 | 32 de 142 | 3 millones |

La segunda lista está contenida en la primera, así que partimos por ella sin perder trabajo.

### Prueba de cribado
Se sorteó con la lista anterior de candidatos, antes de cambiar las semillas.
- De 15 papers que sabíamos que servían, escondidos en el lote, **no descartó ninguno**: 10 «sí» y 5 «duda».
- De 75 candidatos, pasaron 51. El cribado es seguro, pero descarta poco.
- Gastó unos 109.000 tokens.

### Cribado de los 2.849
| | Sí | Duda | No |
|---|---:|---:|---:|
| Candidatos | 1.023 | 1.229 | 597 |
| 63 papers ya incluidos, escondidos como control | 55 | 8 | 0 |

- **No se perdió ningún control.**
- **Los más prometedores son 200:** su resumen anuncia una comparación.
- **Segunda revisión:** de 150 descartados al azar, Opus confirmó 129, dejó 21 en «duda» y no puso ninguno en «sí». Los «sí»
  perdidos serían a lo más cerca del 2 % de los descartados. Pero «duda» también pasa a la etapa siguiente: con el criterio de
  Opus habrían pasado cerca de 84 de los 597 (entre 9 % y 21 %).
- **Gasto:** unos 2,35 millones de tokens el cribado y 154.000 la segunda revisión.

### Consultas dirigidas y lectura
La vía de citas ampliaba sobre todo lo que ya conocíamos, así que agregamos 16 consultas fijas para las piezas 2 y 6
(`consultas_dirigidas.md`).

| Paso | Resultado |
|---|---:|
| Papers nuevos por cribar | 352 |
| Pasan el cribado / descartados | 301 / 51 |
| Controles escondidos que pasaron | 31 de 31 |
| Prioritarios entre las dos vías | 455 |
| Leídos / por recorte / sin texto | 291 / 48 / 116 |
| Comparaciones con segunda revisión | 70 |
| **Comparaciones limpias** | **29, de 22 papers** |

- **Recorte:** dejamos sin leer 48 papers de la vía de citas que no trataban las piezas 2 ni 6, para no alargar la búsqueda.
- **Segunda revisión:** otro modelo volvió al texto en 69 de las 70 comparaciones. Rechazó más de la mitad de las que el primer lector
  creía de un solo cambio, casi siempre porque comparaban dos métodos completos.
- **Sin calcular:** la información nueva por nivel del protocolo. Paramos por decisión práctica, no por saturación.

## Límites
- El cribado descarta solo 1 de cada 5 papers. Quedan demasiados para leerlos enteros con un modelo.
- Sonnet y Opus son modelos de la misma familia y pueden equivocarse en lo mismo.
- La regla de 3 enlaces **pierde papers**: con la base completa no recupera 47 de los 142 ya incluidos, sobre todo los muy
  nuevos o de otras áreas. Por eso hacen falta también búsquedas dirigidas a los vértices vacíos.
- El 3 es una decisión práctica nuestra, sin respaldo en la literatura.
- La lista trae papers muy citados pero ajenos al tema, como el optimizador Adam. El cribado debe sacarlos.

## Qué falta
1. **Tu revisión de 10 papers** en `revision_10_papers.md`: 7 son casos en que Sonnet y Opus no coincidieron.
2. **Una última búsqueda, solo sobre la dirección elegida** (opción A de `resultados_y_opciones.md`: primero `100010 → 100011`, después
   `111110 → 111111`), incluidos los guardados y los que no tienen texto. La búsqueda amplia está cerrada.
3. **Fijar los criterios dudosos** de la rúbrica, que son parte de la tarea 2.

## Dónde está todo
En `hipercube/compositional_hipercube/busqueda/`:

| Archivo | Contenido |
|---|---|
| `PROTOCOLO.md` | Las reglas completas y sus cambios |
| `base.csv`, `procedencia.csv` | Las semillas y el origen de cada paper |
| `candidatos_nivel1.csv.gz` | Todos los papers encontrados, con su número de enlaces |
| `resumen_nivel1.md` | Los recuentos |
| `cribado/` | El lote de prueba y, en `nivel1/decisiones.csv`, la decisión sobre cada candidato |
| `lectura/` | Las fichas de lectura, la segunda revisión y el mapa ampliado |
