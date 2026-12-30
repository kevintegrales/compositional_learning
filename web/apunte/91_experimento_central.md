---
titulo: El experimento central: igual o parecido, mientras duerme
---

## La pregunta

Un agente vive un rato, después duerme y al final tiene que decidir. Mientras duerme imagina, y por cada sueño se pregunta: ¿esto cae en un lugar que ya conozco?

**¿Conviene que exija un lugar {{igual}}, o basta con uno {{parecido}}?** Y antes de eso: **¿soñar sirve más que usar el mismo esfuerzo despierto?**

![La regla que se compara es la de la noche. El agente que piensa más está para descartar que gane el sueño solo por trabajar extra.](figuras/S9_diseno.svg)

## Un aviso sobre nuestro propio resultado

En el piloto de [[A3]], agregar la noche subió las metas alcanzadas de 39 % a 72 %. Pero esa comparación no es justa: el agente que sueña usa su modelo para imaginar, y el que solo vive **no lo usa para nada**. La mejora puede venir de tener un modelo, y no de dormir.

Por eso el experimento central incluye a un agente que gasta las mismas predicciones despierto, al decidir. [[S1]] ya lo probó en pequeño: con el mismo esfuerzo, soñar queda adelante en el mapa por 5,1 ± 1,5 puntos, justo en el margen que habíamos fijado. Todavía no alcanza para decir que dormir ayuda.

## Las dos mitades

| | Sin azar ([[A19]]) | Con azar ([[A20]]) |
|---|---|---|
| **Modelo** | A simple | A complejo |
| **Mundo** | *Llaves* | *Resbalón* |
| **Qué aprende dormido** | Un mapa: de noche agrega pasos que nunca dio | Una libreta: de noche anota cuánto vale cada situación |
| **Mismo esfuerzo despierto** | Las mismas predicciones, usadas al buscar el camino | El mismo número de correcciones, con recuerdos reales en lugar de sueños. Además, usa el modelo al decidir |
| **Qué variamos** | Cuánto vivió: 400, 800 o 1.600 paseos | Cuánto tiembla el código: cuatro niveles |
| **Medida principal** | Metas alcanzadas | Recompensa tras 10.000 sueños |

La regla de la noche puede ser {{igual}}, una tolerancia fija elegida en el ajuste o la tolerancia automática. {{nada}} va como referencia. Son solo tres para que ninguna gane por suerte. La siesta con el imán quedó fuera porque cambia el modelo y no solo la regla. De día la regla queda fija en {{igual}}: en [[S9]] fue lo mejor en las dos mitades. Al decidir está por definirse: [[A3]] y [[S1]] ya usaban en el mapa el lugar más parecido, y en la libreta esa elección cambia quién gana.

## Qué respuesta esperamos

Antes creíamos que dependía de cuánto vivió el agente. Esa idea venía de [[A3]], que cambiaba la regla de día y de noche a la vez. [[S9]] las separó. Esta es la ventaja de {{igual}} sobre tolerar 2, en puntos:

| Paseos | Día y noche juntos | Solo de noche | Juntos, revisor | Solo de noche, revisor |
|---|---|---|---|---|
| 400 | −6,5 | −13,5 | −7,8 | −14,5 |
| 800 | −0,9 | −14,1 | +9,0 | −8,8 |
| 1.600 | +7,1 | −1,6 | +10,6 | −1,8 |

De noche, {{igual}} no gana en ningún tamaño: bota sueños buenos por una o dos casillas. La ventaja con mucha experiencia venía del día. En la libreta depende del temblor: si se decide con {{igual}}, tolerar de noche estorba con poco temblor y ayuda con mucho. Son 5 semillas nuestras y 10 del revisor. Sigue siendo un piloto: falta confirmarlo con las semillas reservadas.

## Cuántas veces hay que repetirlo

Pensábamos usar 10 semillas. **No alcanzan.** Con 50, la ventaja real tendría que ser de unos 7 puntos para soñar contra estar despierto, y de 8 a 9 entre reglas de la noche, con 800 paseos. Una menor quedaría como «no alcanza para concluir».

Con azar, la suerte de cada noche pesa mucho: conviene repetirla unas diez veces por modelo. Para declarar una regla ganadora haría falta una ventaja de unos 0,3, y lo visto entre reglas de la noche es 0,17. Las semillas **100 a 149** siguen reservadas.

## Cómo se decide

Solo dos comparaciones deciden, y se escriben antes de correr:

1. Soñar contra el mismo esfuerzo despierto, ambos con {{igual}}.
2. De noche, {{igual}} contra la mejor tolerancia elegida en el ajuste.

Se resta dentro de la misma semilla. Gana una opción si el intervalo del 95 % queda completo más allá del margen: 5 puntos sin azar; con azar, 0,2 de recompensa, el margen de [[S1]] (propuesto). Todo lo demás se informa como exploración.

## Qué falta antes de correrlo

[[S8]], [[S1]] y [[S9]] ya están hechas y revisadas. Falta responder las siete preguntas de `experimentos/S9/PLAN_FINAL.md` y cerrar el plan.
