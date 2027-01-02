# Búsqueda dirigida a las cinco celdas verdes

Versión 1, 1 de enero de 2027. Se sube **antes** de pedir un solo resultado. Todo cambio se anota al final, con fecha y motivo.

## 1. Pregunta
La tabla del informe de avance marca en verde cinco casillas donde contamos 0 trabajos: combinación de piezas × dominio.
**¿Están vacías de verdad, o no las habíamos encontrado? ¿Cuál es el trabajo más parecido?**

| Prioridad | Combinación | Dominio |
|---|---|---|
| 1 | `101011` | Programas |
| 2 | `101111` | Programas |
| 3 | `101100` | Imagen y video |
| 4 | `100100` | Imagen y video |
| 5 | `110111` | Audio y voz |

Las piezas se definen en `rubrica/rubrica.md`. El verde es una conjetura de un modelo de lenguaje; esta búsqueda no dice si la combinación *sirve*.

## 2. Fuentes
1. **Consultas** (`consultas.csv`) sobre título y resumen en Semantic Scholar y, con la misma condición, en OpenAlex.
2. **Citas**, en ambos sentidos, de las semillas de `semillas.csv` (un nivel).
3. **Vía independiente:** agentes que buscan en la web sabiendo solo la definición de las piezas, sin ver consultas, semillas ni resultados.
   Esta parte no es repetible al pie de la letra. Sirve para medir cuánto se le escapa a 1 y 2.

Corte: publicado hasta el 31 de diciembre de 2026. Las consultas describen piezas y dominio; «no clasifica» o «se entrega como vector» casi
nunca aparece en un resumen, así que esas piezas no se buscan: se deciden leyendo.

**Ajuste de consultas.** Antes de bajar resultados solo se mira *cuántos* hay. Si una consulta trae más de 500, se acota y recibe otro número.
Después de bajar, no se cambian.

## 3. Cribado por título y resumen
Dos lectores de modelos distintos revisan todo por separado. Pasa lo que al menos uno marque `si` o `duda`.
- `si`: aprende o usa una representación en la que están en juego al menos dos piezas de la celda buscada.
- `duda`: podría, pero el resumen no alcanza.
- `no`: sin experimentos propios, o trata de otra cosa.

## 4. Lectura del texto completo
Dos lectores de modelos distintos codifican las seis piezas por separado. **No se les dice qué combinación buscamos.** Cada pieza lleva una cita
literal del texto; un script comprueba que la cita exista. Sin cita, la pieza queda en `?`.
Si difieren, un tercer lector decide viendo ambas citas, sin saber qué combinación buscamos. Si no se puede decidir, `?`.
Si pasan más de 120 textos, se leen por prioridad de celda y, dentro de ella, primero los que ambos marcaron `si`. Lo no leído se cuenta aparte.

## 5. Cómo se concluye
| Estado | Condición |
|---|---|
| `ocupada` | Al menos un trabajo del dominio con las seis piezas respaldadas por cita y acordadas |
| `ocupada en otro dominio` | Lo mismo, fuera del dominio |
| `quizá ocupada` | El mejor caso es compatible, pero tiene una o dos piezas en `?` |
| `no encontrada` | Nada de lo anterior. **Nunca se escribe «vacía»** |

Siempre se informa el trabajo más cercano: el que difiere en menos piezas.

## 6. Cuándo se para
Si aparece un trabajo que ocupa una celda, se siguen también sus citas (segunda ronda). Como máximo dos rondas. Si se corta antes por
tiempo, se dice; no se presenta como búsqueda agotada.

## 7. Cuánto creerle
- **Controles conocidos** (`controles.csv`): trabajos cercanos que ya teníamos y que no son semillas. Se informa cuántos recuperan las consultas por sí solas.
  Los conocíamos al escribirlas, así que es una cota optimista.
- **Vía independiente:** qué parte de sus trabajos relevantes ya estaba en 1 y 2. Con el estimador de Chapman para dos fuentes se calcula cuántos
  faltarían. Supone fuentes independientes, lo que aquí se cumple solo a medias.
- **Acuerdo** entre lectores: porcentaje y kappa, en el cribado y por pieza.
- **Revisión humana:** quedan 20 textos sorteados con semilla fija para que el autor los codifique sin ver las respuestas. Hasta que lo haga, todos los
  lectores son modelos de la misma familia y pueden compartir errores. Esto se declara.

## 8. Qué se guarda
Consulta exacta, fecha, número de resultados y huella (SHA-256) de cada respuesta; lista completa de candidatos con su vía; decisiones de cada lector;
citas textuales; y un diagrama con cuántos entran y salen en cada paso. Los resúmenes y textos de los papers no van en git.

Para el informe: PRISMA-S (Rethlefsen et al., 2021, doi:10.1186/s13643-020-01542-z) ordena cómo reportar búsquedas. Para declarar el uso de modelos de
lenguaje existe la lista PRISMA-trAIce (Holst et al., 2025, JMIR AI, e80247). Miembros del comité de PRISMA han dicho que no la respaldan, así que se usa solo como guía.

## Cambios
**Antes de bajar resultados** (solo se habían visto las cantidades). `P2`, `P3`, `R1` y `R2` traían entre 8 y 28 trabajos, así que se agregaron `P4` y `R3`.
Ninguna consulta pasó de 500. La vía independiente ya había terminado, pero no se abrió su contenido para escribirlas.

**Durante la descarga, antes de cribar.**
- OpenAlex exige clave para paginar con cursor: se usa `page=`, que da los mismos resultados.
- Entran al cribado, con su vía anotada, los trabajos de la vía independiente y 26 que el proyecto ya había leído con piezas en `?` compatibles con
  una celda (`previos.csv`). Estos últimos pasan directo a la lectura.
- Al reunir `previos.csv` se vio que casi toda la familia Latplan figura como `1?1011`: la duda es si un código de bits cuenta como número (`0`) o como
  one-hot (`1`). Por eso la pauta de lectura pide marcar los códigos binarios, y el resultado se informa con las dos lecturas.

**Después de cribar, antes de leer.** Pasaron 776 trabajos, muchos más que los 120 previstos. La regla original habría gastado todo el cupo en las primeras
celdas y dejado las otras sin leer. Se cambia por un cupo de textos leídos por celda: 40 para `101011`, que es la que el autor está decidiendo, y 20 para cada una de las demás.
Orden: previos, los que ambos lectores marcaron `si`, los que marcó uno; dentro de cada grupo, al azar con semilla fija. Si uno no tiene copia
accesible, entra el siguiente. Lo que queda fuera del cupo se informa como «guardado sin leer».

**Tras la primera lectura (116 textos).**
- Para `101100` los trabajos compatibles eran de texto, no de imagen. Se lee todo lo que quedaba de esa celda marcado `si` por algún lector.
- El tercer lector no ve solo los desacuerdos: revisa **todo** trabajo que algún lector codificó como compatible con una celda, para no dar una celda por ocupada
  solo porque dos modelos coinciden. Anota además el dominio. Tampoco sabe qué combinaciones buscamos.
- No se siguen las citas de los trabajos que ocupan celdas (segunda ronda): ya no cambiarían el estado de esas celdas.

**Al cerrar.** El tercer lector revisó 63: 54 compatibles de la primera tanda y los 9 textos agregados. «Acordada» se aplicó así: el tercer lector da la combinación
exacta y al menos uno de los dos primeros la leyó compatible. Se corrigió el cupo de `101100`, de 20 a 40, para leer lo que quedaba.

**02-01-2027, por decisión del autor, con los resultados a la vista.** Los códigos de dos valores por unidad se cuentan aparte. No cambia ninguna codificación: solo cómo se informa.
