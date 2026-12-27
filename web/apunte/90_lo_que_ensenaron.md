---
titulo: Qué enseñaron los primeros pilotos
---

## Cómo se comparan las ideas

Novedad, costo y riesgo son un juicio nuestro, hecho antes de los pilotos; no son una medición. La última columna resume lo que salió en pequeño.

| | Idea | Novedad | Costo | Riesgo | Qué mostró el piloto |
|---|---|---|---|---|---|
| [[A1]] | No volver sobre los pasos | 2 de 3 | 1 de 3 | 1 de 3 | Reconocer multiplicó el éxito. {{igual}} y una tolerancia pequeña empataron. |
| [[A2]] | ¿Ya llegué? | 2 de 3 | 1 de 3 | 1 de 3 | Tolerar 1 en la meta ayudó apenas; tolerar 4 la arruinó. |
| [[A3]] | Coser recuerdos | 2 de 3 | 2 de 3 | 2 de 3 | Dormir casi duplicó las metas alcanzadas con 800 paseos. |
| [[A4]] | Árbol con azar | 3 de 3 | 2 de 3 | 2 de 3 | La mejor regla cambió con el temblor. El árbol clásico no la distinguió. |
| [[A5]] | Curiosidad | 2 de 3 | 2 de 3 | 2 de 3 | El mismo patrón que la idea 4, con los intervalos más nítidos. |
| [[A6]] | Libreta del sueño | 3 de 3 | 2 de 3 | 2 de 3 | Con código estable aprendió antes que una red; después la red la alcanzó. |
| [[A7]] | Igual por partes | 3 de 3 | 3 de 3 | 3 de 3 | Mirar por partes ayudó, pero una red que hace lo mismo generalizó mejor. |

## Lo que enseñaron los pilotos

Corrimos las siete ideas en pequeño. Más que decir qué regla gana, los pilotos dicen **cuándo** gana cada una. Todo se entiende con dos medidas del código: el *temblor*, cuánto cambia el código de un mismo estado (por ruido en la foto o por errores del modelo al imaginar), y la *separación*, cuánto se distinguen los códigos de dos estados distintos.

![La tolerancia $r$ debe caber entre el temblor y la separación. Con $r$ a la izquierda del hueco hay fusiones perdidas; a la derecha, fusiones falsas.](figuras/d8_hueco.svg)

En la idea 1 se ven los tres casos posibles:

- **Hueco amplio y casi sin temblor: empate.** En *Llaves* la separación mínima es de 3 o 4 pasos de nivel; tolerar 0, 1 o 2 da el mismo éxito (96 %), y tolerar 4 lo hunde. En *Rompecabezas* la separación mínima es 2; tolerar 0 o 1 resuelve 90 %, y tolerar 2 ya cae a 30 %.

- **Hueco con algo de temblor: gana una tolerancia pequeña.** Pasa con el modelo que aprendió con pocos datos, que a veces imagina un código casi correcto.

- **Sin hueco: pierden todas.** Con mucho ruido la separación mínima llega a 0, es decir, hay estados distintos con el mismo código.

Las ideas 4, 5 y 6 muestran un caso intermedio. Allí la separación es de una sola casilla, así que toda tolerancia funde algún estado vecino. Aun así, cuando el código tiembla mucho, tolerar compensa: fundir vecinos cuesta menos que no reconocer casi nada.

![Ventaja de {{igual}} sobre {{parecido}} (tolerancia 2) en las tres ideas de A complejo. Cada punto compara las dos reglas dentro de la misma semilla; las barras son intervalos del 95 % con 5 semillas.](figuras/resumen.svg)

**Tres consecuencias para el diseño.**

- **La pregunta «¿igual o parecido?» necesita una condición.** Sin temblor, {{igual}} y una tolerancia pequeña casi empatan. Lo interesante es cómo cambia la respuesta cuando el código tiembla, así que esa será la variable principal.

- **{{igual}} tiene una ventaja que no es de puntaje**: no hay que elegir $r$. Una tolerancia mal elegida puede ser tan mala como no reconocer nada.

- **Hay que medir temblor y separación antes de comparar.** Si predicen bien el mejor $r$, tendremos una regla útil para otros modelos, y no solo una tabla de ganadores.
