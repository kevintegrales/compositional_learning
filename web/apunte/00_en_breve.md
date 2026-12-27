---
titulo: En breve
---

## La pregunta y las primeras siete ideas

Un **modelo de mundo** es una red que aprende a predecir qué pasará si hago tal cosa. Con él, un agente puede imaginar antes de actuar. Pero al imaginar pasa muchas veces por los mismos lugares, y casi ninguno de los modelos de mundo que revisamos lo aprovecha. Nuestra pregunta es qué necesita para notarlo:

::: nota

¿Hace falta que dos estados sean iguales, o basta con que sean parecidos?

:::

La respuesta se prueba con **una sola perilla**. El modelo guarda códigos; cuando llega uno nuevo, la perilla $r$ dice cuánta diferencia se tolera.

![La perilla $r$. El modelo, las tareas y el presupuesto son idénticos; solo cambia cuándo se dice «es el mismo».](figuras/perilla.svg)

En la búsqueda sobre esta dirección (702 candidatos, 110 textos leídos) encontramos 7 papers que ya usan igualdad exacta sobre estados aprendidos por una red, pero ninguno que cambie solo esa regla dentro del mismo modelo. Eso es lo que proponemos medir. Hay siete lugares donde un agente podría usar la respuesta, y cada uno es una idea:

| | Idea | Dónde se pregunta «¿es el mismo?» | Área que la inspira | Versión |
|---|---|---|---|---|
| [[A1]] | No volver sobre los pasos | Al llegar a un estado mientras se busca un camino | Búsqueda y planificación | A simple |
| [[A2]] | ¿Ya llegué? | Al comparar el estado con la meta | Símbolos aprendidos | A simple |
| [[A3]] | Coser recuerdos en un mapa | Al unir paseos distintos en un solo mapa | Mapas cognitivos | A simple |
| [[A4]] | Un árbol que reconoce resultados | Al sortear el futuro varias veces | Búsqueda en árbol | A complejo |
| [[A5]] | Curiosidad que cuenta | Al decidir si un lugar es nuevo | Exploración | A complejo |
| [[A6]] | La libreta del sueño | Al leer un valor anotado | Memoria episódica | A complejo |
| [[A7]] | Igual por partes | Al comparar solo un trozo del estado | Composición | Puente |

**Lo que ya vimos en pequeño**. Con un buen modelo, {{igual}} y una tolerancia pequeña casi empatan; cuando el código de un mismo estado cambia, suele convenir tolerar un poco. Lo que decide es si la tolerancia cabe entre lo que cambia un mismo estado y lo que separa a dos distintos. Y en uno de nuestros mundos, dormir casi duplicó las metas alcanzadas.
