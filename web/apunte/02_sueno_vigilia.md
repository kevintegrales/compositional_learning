---
titulo: ¿Dónde entra sueño-vigilia?
---

## Qué cuenta como sueño-vigilia

Un sistema es de sueño-vigilia si tiene dos fases:

1. **De día** aprende de datos que vienen de afuera.
2. **De noche**, separado del mundo, **entrena alguna de sus partes** con datos que no llegan en ese momento: los inventa con su modelo o repite recuerdos guardados^[Repetir recuerdos reales solo cuenta si el trabajo lo plantea como sueño o consolidación. Si no, casi cualquier agente con memoria sería de sueño-vigilia.].

La palabra clave es **entrenar**. Imaginar caminos antes de actuar no es soñar: el agente piensa, decide y no aprende nada de lo que imaginó. Si guarda o corrige algo gracias a lo imaginado, sí.

## Entonces, ¿la dirección A lo usa?

En parte. A simple y A complejo son **modelos**, y un modelo no es de día ni de noche: depende de para qué se use.

| Idea | ¿Sueña? | Por qué |
|---|---|---|
| [[A1]], [[A2]], [[A4]] | No | Imaginan para planificar, pero no aprenden de lo imaginado |
| [[A5]] | No | Predice adónde irá para medir la novedad; cuenta solo lo que visita |
| [[A7]] | No | Reutiliza experiencia real por pedazos |
| [[A3]] | **Sí** | De noche imagina pasos y los agrega al mapa |
| [[A6]] | **Sí** | La libreta se llena solo con sueños. Es el caso más claro |
| [[A8]] | En parte | La siesta entrena con predicciones propias; las demás reglas no |
| [[A9]] | En parte | Las familias se arman de noche; las demás reglas no |

## Lo que se nos pasó

La búsqueda sí incluyó trabajos de sueño-vigilia: 101 de los que están en el mapa. Pero al buscar los rincones menos explorados, el sueño fue solo un tema más, «memoria y sueño», al lado de imágenes o audio. No preguntamos qué piezas se usan **mientras** el sistema duerme.

Al contarlo ahora, el hueco es más grande que el que habíamos marcado:

::: barras Combinaciones claras (24 en total) según se usan o no en los trabajos de sueño-vigilia
se usan en la fase de sueño | 6 *
no aparecen en la fase de sueño | 18
:::

Entre las que no aparecen están `100010` y `100011`, las dos puntas de A simple, y `111111`, la meta de A complejo. La base de A complejo, `111110`, sí aparece en 8 trabajos.

La igualdad exacta se usa al dormir sobre todo con **programas**. Con estados de un mundo encontramos dos trabajos, y en los dos los estados son casillas ya dadas. **Ninguno, sin dudas, la usa sobre estados que aprendió una red.**

::: nota
**Cuidado con este cero.** Solo cubre 101 trabajos. A los que agregamos después no les anotamos si la pieza se usa de día o de noche, y varios casos quedaron con piezas dudosas. Por eso la primera tarea es [[S8]]: comprobar que el hueco es real.
:::

## Qué cambia en el plan

**Decidido el 27 de diciembre: sueño-vigilia va en el centro del experimento definitivo.** La pregunta sigue siendo {{igual}} o {{parecido}}, pero medida en lo que aprende dormido: el mapa ([[A19]]) y la libreta ([[A20]]). Otro agente hace el mismo esfuerzo despierto, para no confundir soñar con trabajar más. El diseño está al final, en «El experimento central».
