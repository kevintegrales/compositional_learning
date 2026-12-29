# S8 · Completar el mapa del sueño: plan

29-12-2026. Escrito y subido antes de clasificar ningún paper. Los cambios posteriores se anotan al final.

## Qué decidiría
1. Si alguien ya usa `100010`, `100011` o `111111` mientras duerme, A19 y A20 deben citarlo y cambiar lo que dicen de nuevo.
2. Si nadie iguala, dormido, estados que aprendió una red, el experimento central conserva su motivo.
3. Si el vacío depende de los casos dudosos o de un criterio, hay que decirlo antes de proponerlo.

## Qué mejoramos de la idea
Tres variantes: (a) anotar la fase solo en los papers nuevos; (b) solo buscar papers nuevos; (c) las dos cosas y además resolver los
dudosos de los 101 originales. **Elegimos (c)**, con un agregado: anotar si los estados los **aprendió** el sistema o venían **dados**. Sin
eso, un cero en la tabla no dice si falta la combinación o falta el caso que nos importa.

## Qué se clasifica
- Los trabajos del mapa que no tienen fase: los de `extraccion/` y `busqueda/lectura/fichas/` que no están en los 101.
- Los 110 leídos de `busqueda/direccion_a/`. No están en las cuentas del mapa; se informan aparte.
- Los casos con `?` de los 101 que podrían ser `100010`, `100011` o `111111`.
- Lo que aparezca en la búsqueda dirigida.

## Criterio (de `sueno_vigilia/rubrica_sv.md`, sección 0, sin cambios)
Hay sueño si, aparte de aprender de datos externos, algo **aprende** con datos que el sistema inventa, o con recuerdos reales si el paper lo
llama sueño o consolidación. Planificar sin guardar nada no es sueño. Para casos que la rúbrica no nombra:

| Caso | Decisión |
|---|---|
| Política o valor entrenados con pasos imaginados | `sí` |
| Tabla de valores calculada con un modelo aprendido y usada después para actuar (Dyna, iteración de valores) | `sí`; si es un barrido exacto, sin muestrear, `frontera` |
| Mapa o grafo que guarda pasos predichos y no vividos | `sí` |
| Búsqueda en el modelo cuyo resultado entrena la red en estados reales (MuZero) | `frontera`, como en la rúbrica |
| Simulador real en lugar de modelo aprendido | `no` |
| Autoetiquetado sobre datos reales presentes, destilación común, GAN | `no` |

Por condición, `fase` es `sueño`, `ambas` o `vigilia`, según dónde se usa ese *locus*. Los seis bits **no se vuelven a decidir** en los
papers ya leídos; si uno parece mal, se anota aparte.

## Procedimiento
1. **Textos.** Copia pública de arXiv en Google Cloud. Los que no estén quedan como `sin_texto`, no como `no`.
2. **Filtro por palabras**, para no leer a mano lo que claramente no sueña. Se prueba con los 101 de sueño-vigilia: debe reconocer todos los
   que tengan texto. Además se leen 30 de los descartados al azar (semilla 0). Si aparece uno que sueña, el filtro se amplía y se repite.
3. **Lectura** de los pasajes de cada paper que pasa el filtro. Cada `sí`, `frontera` y `duda` lleva cita literal, que un script comprueba.
4. **Piloto:** 20 papers al azar (semilla 0) de los que pasan el filtro. Se puede cambiar el criterio, y se anota.
5. **Tabla completa** con el criterio fijo.
6. **Segundo lector:** otro agente, sin ver la primera respuesta, con todos los `sí`, `frontera` y `duda`, y 15 `no` mezclados. Si no
   coinciden, vale lo que se pueda mostrar con una cita; si no se puede, queda `duda`.
7. **Búsqueda dirigida:** las 10 consultas de `datos/consultas.csv`, con la primera página de resultados de cada una, más los títulos ya
   recolectados en `busqueda/` que nombran sueño, imaginación o Dyna. No se agregan consultas después de ver resultados.

## Medida principal
Trabajos con uso **firme** (sin `?`, confirmado por el segundo lector) al dormir, en `100010`, `100011` y `111111`, separados en estados
aprendidos y dados. La tabla entrega las 24 combinaciones claras.

## Qué esperamos
- `100010`: entre 1 y 5 trabajos.
- `100011` y `111111` sobre estados aprendidos por una red: entre 0 y 2 en total.
- La mayoría de los papers nuevos no sueña.

## Cómo se concluye
- Uno o más casos firmes: el hueco **no es real** en esa combinación.
- Cero firmes, pero con dudosos sin resolver: «no encontrado, con N dudosos».
- Cero y sin dudosos: «no encontrado con esta búsqueda». Nunca «no existe».

**Cuándo se abandona:** no se abandona.

## Límites conocidos
Los dos lectores son modelos de lenguaje. Solo cuenta lo que un paper dice en su texto. La búsqueda no es exhaustiva.

## Cambios después de subir el plan
Ninguno se hizo para obtener un resultado; el criterio de la tabla no cambió después del piloto.
1. **El filtro dejó pasar una familia.** No reconoció a Latplan (1903.11277 y 1912.05492). Se agregó una segunda red de palabras (`2b_filtro_ampliado.py`), que
   marcó 54 de los 233 descartados; solo esos dos importaban.
2. **La revisión de 30 descartados fue débil:** se leyó solo título y resumen. 1912.05492 estaba en esa muestra y se nos pasó.
3. **Títulos ya recolectados.** La regla escrita daba 1348, casi todos de imágenes médicas. Se pidió además un término de igualdad o de códigos: 195.
4. **Piloto.** Se aclararon dos cosas: una pérdida auxiliar de modelo del mundo no es sueño, y lo que solo sale en la bibliografía no cuenta.
5. **Segundo lector:** se agregaron 5 dudosos de los 101 y se le preguntó también si, dormido, el sistema iguala estados.
6. **Bits de los papers nuevos.** Los puso un solo lector. El segundo confirmó el sueño, no los bits.
7. **DeepCubeAI** no está en arXiv y su sitio estuvo bloqueado hasta el final. Se leyó después, con acceso; lo confirmaron por separado el primer lector y la revisión.
8. **Bits de dirección A.** El plan decía no volver a decidirlos, pero hay dos lecturas previas que a veces difieren. La primera versión usó una sin avisar; tras la
   revisión escéptica, donde difieren queda `?`.
9. **Conteo de búsqueda.** De los resultados y títulos se bajaron 33 papers. Quedaron fuera por no poder abrirlos MIRAGE y Steckelmacher y Nowé (2024).
