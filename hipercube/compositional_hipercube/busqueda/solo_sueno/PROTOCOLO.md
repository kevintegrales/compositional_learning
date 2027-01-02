# La tabla, solo con trabajos de sueño-vigilia

2 de enero de 2027. Se sube **antes** de clasificar, buscar y contar. Los cambios se anotan al final. Encargo del autor: qué celdas habría que marcar en verde si solo miramos
trabajos de sueño-vigilia.

## 1. Qué trabajos entran
Criterio común con la otra línea de trabajo, sin cambios: `../celdas_verdes/sueno.md` (sección 0 de `rubrica_sv.md` y tabla de casos de S8).

| Grupo | Cuándo |
|---|---|
| `estricto` | Aprende de datos de afuera y, en otra fase que se alterna, de datos inventados (o de recuerdos, si el artículo lo llama sueño); y lo presenta como sueño, fantasía o *wake-sleep* |
| `aprende_de_lo_imaginado` | Aprende de lo inventado, sin esas fases o sin llamarlo así (Dreamer, MBPO, repaso generado en el mismo lote) |
| `frontera` | Cumple a medias. Incluye, como en la rúbrica, el sueño que parte solo de ruido y MuZero |
| `no` | El resto |

Tres aclaraciones, fijadas antes de contar:
- **«Se alternan»**: el artículo describe volver de una fase a la otra, al menos dos veces o una por tarea. Un único sueño al final no basta.
- **«Lo presenta como sueño»**: nombra así la fase de entrenamiento. Decir «imaginación» o usar «dream» en el título no basta.
- Se anota si lo soñado es **inventado** o **recordado**. Quien quiera la versión más dura, solo inventado, puede filtrarla.

## 2. De dónde salen
1. Los 101 de `sueno_vigilia/extraccion/`, los 41 de S8 (`sí`, `frontera`, `duda`) y los 16 de `celdas_verdes/sueno.csv` que no son `no`.
2. **Búsqueda nueva:** las nueve consultas de `consultas.csv` en Semantic Scholar y OpenAlex, hasta el 31-12-2026. De ellas solo se miró *cuántos* resultados traen; `V6` traía
   más de 900 y se acotó. Después de bajar no se cambian.
   Cribado por título y resumen: pasa lo que podría ser `estricto` o entrenar con lo inventado. Lectura del texto: primero los posibles `estricto`. Lo que no se lea se cuenta aparte.

Cada decisión lleva cita literal, comprobada por un script. Lo que no tenga texto disponible queda sin cita y se dice.

## 3. Qué se cuenta
Trabajos distintos por combinación y dominio, con las 24 combinaciones de sentido claro y los mismos dominios del informe.
- **Cuenta principal:** combinaciones usadas **mientras duerme** (fase `sueño` o `ambas`). Al lado, las usadas en cualquier fase.
- Dos tablas: `estricto`, y `estricto` + `aprende_de_lo_imaginado`. `frontera` y los casos con `?` se cuentan como dudosos.
- **Códigos de dos valores, aparte** (decisión del autor, 02-01-2027).
- Las piezas de trabajos ya leídos no se vuelven a decidir.

## 4. ¿Sirve la regla del verde con tan pocos trabajos?
Regla actual: tomar las cinco combinaciones menos usadas y marcar el dominio donde más se usan, en proporción, las que difieren en una pieza.
Se declara que **deja de servir** si ocurre una de estas cosas:
1. Las menos usadas empatan y no hay forma de elegir cinco (más de cinco en cero).
2. Al quitar un solo trabajo cambia alguna celda verde.

**Regla de reemplazo**, escrita antes de ver la tabla. Una celda es verde si cumple las tres:
1. **Nadie** de sueño-vigilia la usa al dormir en ese dominio, ni siquiera entre los dudosos.
2. **Al menos tres** trabajos de sueño-vigilia de ese dominio usan, al dormir, una combinación que difiere en una sola pieza. Así quitar uno no la borra.
3. Alguien **ya la usa despierto**, en cualquier dominio. Así sabemos que se puede construir, y lo nuevo es soñar con ella.

No se fuerzan cinco: pueden ser más, menos o ninguna. Se ordenan por el número de trabajos vecinos. Si se cae solo la tercera, se marca como «más arriesgada», no verde.

## 5. Límites conocidos
Los lectores son modelos de lenguaje. «0» significa «no lo encontramos». Ser verde no dice que vaya a funcionar: es una conjetura.

## Cambios
