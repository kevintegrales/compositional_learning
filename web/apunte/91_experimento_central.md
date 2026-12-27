---
titulo: El experimento central: igual o parecido, mientras duerme
---

## La pregunta

Un agente vive un rato, después duerme y al final tiene que decidir. Mientras duerme imagina, y por cada sueño se pregunta: ¿esto cae en un lugar que ya conozco?

**¿Conviene que exija un lugar {{igual}}, o basta con uno {{parecido}}?** Y antes de eso: **¿soñar sirve más que usar el mismo esfuerzo despierto?**

![La regla que se compara es la de la noche. El agente que piensa más está para descartar que gane el sueño solo por trabajar extra.](figuras/S9_diseno.svg)

## Un aviso sobre nuestro propio resultado

En el piloto de [[A3]], agregar la noche subió las metas alcanzadas de 39 % a 72 %. Pero esa comparación no es justa: el agente que sueña usa su modelo para imaginar, y el que solo vive **no lo usa para nada**. La mejora puede venir de tener un modelo, y no de dormir.

Por eso el experimento central incluye a un agente que gasta las mismas predicciones despierto, al decidir. Hasta correrlo no podemos decir que dormir ayuda.

## Las dos mitades

| | Sin azar ([[A19]]) | Con azar ([[A20]]) |
|---|---|---|
| **Modelo** | A simple | A complejo |
| **Mundo** | *Llaves* | *Resbalón* |
| **Qué aprende dormido** | Un mapa: de noche agrega pasos que nunca dio | Una libreta: de noche anota cuánto vale cada situación |
| **Mismo esfuerzo despierto** | Las mismas predicciones, usadas al buscar el camino | El mismo número de correcciones, con recuerdos reales en lugar de sueños |
| **Qué variamos** | Cuánto vivió: 400, 800 o 1.600 paseos | Cuánto tiembla el código: cuatro niveles |
| **Medida principal** | Metas alcanzadas | Recompensa tras 10.000 sueños |

La regla de la noche puede ser {{igual}}, una tolerancia fija elegida en el ajuste o la tolerancia automática. {{nada}} va como referencia. Son solo tres para que ninguna gane por suerte. La siesta con el imán quedó fuera porque cambia el modelo y no solo la regla. De día y al decidir, la regla queda fija en {{igual}}; esas otras dos perillas se mueven aparte, en [[S9]].

## Qué respuesta esperamos

Los pilotos apuntan a que depende de cuánto vivió el agente. Con el mapa ya soñado, esta es la ventaja de {{igual}} sobre tolerar 2:

| Paseos | Diferencia, en puntos | Con 5 semillas |
|---|---|---|
| 400 | −6 | a favor de tolerar, sin alcanzar a concluir |
| 800 | 0 | empate |
| 1.600 | +9 | a favor de {{igual}}, sin alcanzar a concluir |

Tendría sentido: con poca experiencia hay que atreverse a unir, y con mucha conviene ser exigente. **Es una conjetura nacida de mirar estos datos**, así que hay que probarla con semillas nuevas.

## Cuántas veces hay que repetirlo

Pensábamos usar 10 semillas. **No alcanzan.** Con lo que varían los pilotos, sin azar el margen de error sería de hasta ±10 puntos. Con unas 35 bajaría a ±5. Aun así, solo podríamos declarar ganadora a una regla si la ventaja real ronda los 10 puntos o más; una menor quedaría como «no alcanza para concluir».

Con azar varía todavía más. Antes de fijar el plan hay que medir mejor cada corrida, con más episodios de prueba, y recalcular. Reservamos desde ya las semillas **100 a 149**.

## Cómo se decide

Solo dos comparaciones deciden, y se escriben antes de correr:

1. Soñar contra el mismo esfuerzo despierto, ambos con {{igual}}.
2. De noche, {{igual}} contra la mejor tolerancia elegida en el ajuste.

Se resta dentro de la misma semilla. Gana una opción si el intervalo del 95 % queda completo más allá del margen: 5 puntos sin azar; con azar, el margen se fija después del ajuste. Todo lo demás se informa como exploración.

## Qué falta antes de correrlo

1. [[S8]]: comprobar que el hueco del sueño es real.
2. [[S1]]: programar bien el «mismo esfuerzo despierto» y ver en pequeño si soñar gana.
3. [[S9]]: el ensayo general, con todas las perillas.
4. Escribir y cerrar el plan.
