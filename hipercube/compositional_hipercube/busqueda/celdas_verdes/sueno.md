# ¿Cuáles de los leídos son de sueño-vigilia?

2 de enero de 2027. Se sube antes de clasificar. Encargo del autor: ver cuáles de los 125 trabajos de la búsqueda dirigida son de sueño-vigilia.

**Criterio**, sin cambios: sección 0 de `../../sueno_vigilia/rubrica_sv.md` y la tabla de casos de `../../experimentos/S8/PLAN.md`. En corto: además de aprender de datos
de afuera, algo **entrena** con datos que el sistema inventa, o con recuerdos reales si el artículo lo llama sueño o consolidación. Imaginar para
planificar no es soñar.

| `veredicto` | Cuándo |
|---|---|
| `estricto` | Cumple, y además hay dos fases que se alternan y el artículo lo presenta como sueño, fantasía o *wake-sleep* |
| `aprende_de_lo_imaginado` | Cumple, sin esas fases o sin llamarlo así (política con pasos imaginados, tabla Dyna, entrenar con muestras del propio modelo) |
| `frontera` | Cumple a medias: la búsqueda en el modelo entrena la red en estados reales; iteración de valores exacta; negativos generados |
| `no` | Planifica, genera o aprende solo con datos reales; destilación común; autocondicionarse con la propia predicción; un simulador real |
| `duda` | El texto no permite decidir |

Cuida dos casos: (1) entrenar un generador en los latentes o códigos de un autoencoder con **datos reales** no es soñar; (2) muestrear variables
ocultas dado un dato real presente (Gibbs, inferencia) es vigilia. Se clasifica el método propio del artículo; si solo una variante o una
línea base sueña, va `no` y se anota.

Procedimiento: dos lectores de modelos distintos, sin verse; cita literal en todo lo que no sea `no` (un script comprueba que exista); un tercer lector revisa todo lo que alguno no
marcó `no`. Lo que S8 ya había clasificado se compara al final, y las diferencias se informan.

Salida, un JSON por línea:
`{"clave": "...", "veredicto": "...", "que_aprende": "qué parte se entrena con lo inventado, o vacío", "de_donde": "de dónde salen esos datos", "cita": "literal, 5 a 40 palabras, o vacío si es no", "nota": "máximo 20 palabras"}`

**Nota de ejecución.** Una primera pasada se cortó sin entregar nada. Para la segunda, cada lector recibe por artículo el comienzo del texto y los pasajes con palabras de sueño,
generación o entrenamiento, y abre el texto completo cuando eso no alcanza.
