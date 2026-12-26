# Revisión externa de la metodología de búsqueda

26 de diciembre de 2026 · Revisor: un agente Claude Opus, sin participación en el trabajo. Es de la misma familia de
modelos que hizo el cribado, así que no reemplaza a un revisor humano.
**[C]** = lo comprobé en los archivos o con un cálculo. **[O]** = es mi opinión.

## 1. Veredicto
La búsqueda está ordenada, documentada y sirve como mapa para orientar ideas. Todavía **no permite decir que un vértice
está vacío**: busca mucho donde ya hay evidencia y muy poco donde están los huecos.

- **Para tu uso (guiar un modelo nuevo): 5,0.** Sube con los cambios de la sección 5.
- **Para publicarla como revisión sistemática: 3,3.**

## 2. Lo que está bien hecho
- Las semillas tienen una regla clara, y un paper no se vuelve semilla por haber entrado después. [C]
- Se siguen citas en ambos sentidos, y solo 2 de los 176 papers tienen la lista de citantes cortada por el límite de la API. [C]
- El cribado llevó 63 papers conocidos escondidos y no descartó ninguno. Con esa muestra, la pérdida de papers
  *parecidos a esos* sería a lo más 4,6 % (límite del 95 %). [C]
- Se informan los límites, los cambios de reglas y cuánto cambian las cifras sin los huérfanos. Eso es poco común. [O]

## 3. Problemas, del más grave al menos grave
Los datos de «Evidencia» son todos [C]; las consecuencias y los arreglos son [O].

**1. La búsqueda casi no mira las piezas 2 y 6.**
- *Evidencia:* según el cribado, de 2.849 candidatos 992 tocan la pieza 5 (redondeo), pero solo 31 la 2 (geometría) y 27 la 6
  (identidad exacta). El 55 % está enlazado con VQ-VAE; solo 9 candidatos, con DreamCoder.
- *Consecuencia:* la mitad de los vértices tiene la pieza 6 activa; ahí un hueco puede reflejar las semillas y no la literatura.
- *Arreglo:* adelantar las búsquedas dirigidas de esas piezas y sumar semillas de esos temas, anotando el motivo.

**2. «Vacío» no está bien definido, y excluir huérfanos puede crear vacíos falsos.**
- *Evidencia:* de los 64 vértices del corpus general, 14 tienen evidencia firme, **36 solo ambigua** y 14 ninguna. Sin los
  huérfanos, `100001` pierde su evidencia firme, aunque ya conocemos un paper que lo ocupa. Siete de los 14 dependen de un solo paper.
- *Consecuencia:* podrías proponer como novedad algo que ya existe.
- *Arreglo:* usar dos listas: la **trazable**, para las cifras, y la de **todo lo conocido**, con huérfanos, para decidir si
  algo está vacío. No contar los ambiguos como huecos.

**3. La regla de 3 enlaces deja fuera mucho, y nadie ha medido cuánto.**
- *Evidencia:* recupera 32 de los 142 incluidos que no son semilla (23 %); entre los conectados del corpus general, 22 de 37.
  Con solo semillas y papers que la cumplen, el corpus general conservaría sus 5 aristas limpias, pero perdería 3 de 14 vértices
  firmes. Quedan 3.663 candidatos con 3 enlaces con la base sin cribar.
- *Consecuencia:* encuentra comparaciones repetidas, no los casos raros que llenan vértices.
- *Arreglo:* cribar 100 al azar de esos 3.663 y 100 bajo el umbral: unos 220.000 tokens, según lo que costó el lote 1.

**4. El detector de texto completo no sirve para descartar por sí solo.**
- *Evidencia:* con umbral 2 encuentra 60 de 64 papers que comparan una pieza, pero se calibró con papers que ya estaban
  disponibles al escribirlo. Además, acierta a menudo por otra pieza: de 28 papers que cambian la 1 (a veces junto con otras), solo
  en 6 halla un pasaje de esa pieza. Los ejemplos negativos son de otro tema (sueño-vigilia).
- *Consecuencia:* el 94 % es optimista. Y como busca **comparaciones**, puede perder los papers que **usan** una combinación sin
  compararla, justo los que distinguen «no comparado» de «no usado».
- *Arreglo:* usarlo para ordenar la lectura, fijar el umbral antes de ver resultados y leer 30 textos al azar bajo él.

**5. El control del cribado es más débil de lo que parece.**
- *Evidencia:* pasa el 79 %. En el lote 1, de 10 papers antes **excluidos**, 8 salieron «sí»; el informe no lo dice (quizá se
  excluyeron al leer el texto, pero muestra que «sí» no significa «sirve»). En la segunda revisión, 21 de 150 descartados quedaron en
  «duda», y «duda» pasa a la etapa siguiente: un 14 % (entre 9 % y 21 %), unos **84 de los 597**. El «2 %» cuenta solo los «sí».
- *Arreglo:* informar ambas cifras y pasar los 597 por el segundo modelo para rescatar las dudas.

**6. La regla de parada no mide lo que promete.**
- *Evidencia:* hay 16 vértices firmes y 5 aristas limpias en la unión sin huérfanos. El 5 % de 21 es 1: esa parte de la regla
  equivale a «a lo más un hallazgo nuevo».
- *Consecuencia:* puede cumplirse por buscar en el lugar equivocado, o no cumplirse nunca por costo (este nivel: unos 2,5 millones
  de tokens).
- *Arreglo:* fijar antes un presupuesto de niveles y exigir que las búsquedas dirigidas no traigan nada nuevo.

**7. Se puede auditar, pero no repetir por completo.**
- *Evidencia:* `busqueda/` no está en git, así que las versiones 1 y 2 del protocolo no se pueden recuperar ahí. No figura la versión
  exacta de los modelos. El protocolo aún nombra `terminos.py` y no `detectar.py`. Faltan las referencias de dos semillas (LPN y
  Stochastic MuZero). De los 2.252 que pasaron, 356 (16 %) no tienen versión en arXiv.
- *Consecuencia:* otra persona no obtendría la misma lista, y esos 356 podrían perderse sin aviso.
- *Arreglo:* hacer un commit ahora, anotar modelos y fechas, guardar una copia de las descargas, agregar a mano esas dos
  bibliografías e informar los 356 como «no revisados» si no aparecen por otra vía.

**8. «Conectado» no significa «encontrado de forma reproducible».**
- *Evidencia:* 92 de los 124 conectados no cumplen la regla de 3 enlaces con semillas, y el registro muestra búsquedas web libres.
- *Consecuencia:* se excluye a los huérfanos por un origen que muchos conectados comparten.
- *Arreglo:* anotar cómo entró de verdad cada paper y presentar la conexión como comprobación posterior.

## 4. Qué se puede afirmar hoy
| Sí | No |
|---|---|
| «Partimos de 34 papers conocidos y seguimos sus citas con reglas escritas.» | «Encontramos todos los papers relevantes.» |
| «En nuestro corpus, estas 5 aristas tienen ablación limpia, y se mantienen sin los huérfanos.» | «Solo existen 5 aristas estudiadas.» |
| «No encontramos evidencia firme para este vértice en lo revisado.» | «Este vértice está vacío» o «nadie lo ha hecho». |
| «El cribado no descartó ninguno de 63 papers conocidos.» | «El cribado pierde a lo más un 2 %.» |

**Frente a las guías [O].** El orden general se parece al *snowballing* de Wohlin, pero él no usa un mínimo de enlaces.
Frente a PRISMA 2020, PRISMA-S y TARCiS faltan una segunda fuente (OpenAlex, por ejemplo), búsquedas por palabras clave y más
control humano. Cito el contenido de estas guías de memoria. Tus 10 papers sirven para detectar un criterio mal entendido,
no para validar el cribado.

## 5. Los tres cambios que haría primero
**Antes de leer los textos completos**
1. **Hacer ya las búsquedas dirigidas** para las piezas 2 y 6 y para los vértices que te interesan, con consultas fijas.
2. **Medir lo que se pierde:** las dos muestras de 100 del problema 3 y los 30 textos bajo el umbral del detector. Antes,
   hacer el commit que congela reglas y datos.

**Después, al interpretar los resultados**

3. **Cambiar «vacío» por cuatro estados:** *comparado*, *usado sin comparar*, *ambiguo* y *no encontrado tras una búsqueda
   dirigida*. Solo el último es candidato a hueco. Antes de diseñar tu modelo, revisa a mano ese vértice, incluidos los huérfanos.
