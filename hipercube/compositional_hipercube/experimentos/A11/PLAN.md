# A11 · Aplazar en vez de descartar: plan

Escrito el 29 de diciembre de 2026, antes de correr nada nuevo. Semillas 0–4 para ajustar, 20–29 para comparar.

## Qué decide el resultado
- Si aplazar iguala siempre a la mejor tolerancia, ya no hay que elegirla bien: equivocarse solo cuesta tiempo.
- Si no la iguala, el problema no es botar estados buenos, sino que se acaba el presupuesto. Entonces lo que importa es reconocer mejor.
- No es sueño: nada aprende con lo imaginado.

## Qué cambia
Al buscar, un código igual a uno anotado se descarta. Uno a distancia de 1 a r pasa a una segunda fila, que se abre de a un estado, el más antiguo, cuando la primera se vacía. Todo lo demás es la búsqueda de la idea 8, con meta exacta.

## Por construcción
Mientras la primera fila no se vacía, «aplazar r» hace **exactamente** lo mismo que «tolerar r». Que gane a «tolerar r» no es un hallazgo. Los rivales de verdad son `igual` y `tolerar 1`.

## Lo que ya se sabe (idea 8, semillas 10–14, `experimentos_a/resultados/idea8_final.csv`)
«Tolerar 2» vacía su fila sin hallar la meta en 0 a 21 % de las tareas, según la situación; «tolerar 1», en 0 a 5 %. Por eso r = 2 es la versión principal: con r = 1 la segunda fila casi nunca se abriría. Esta elección ya miró esos datos.

## Reglas
| Regla | Para qué |
|---|---|
| igual; tolerar 1, 2 y 4 | rivales |
| **aplazar 2** | la versión principal |
| aplazar 1 y 4 | ¿importa elegir bien r? El 4 es a propósito una mala elección |
| azar 2 | control: aplaza la misma proporción de estados, elegidos al azar |
| reintentar 2 | control aburrido: tolerar 2 y, si se vacía la fila, empezar de cero con igual y el presupuesto restante |
| iman 1 | la mejor regla sin entrenamiento extra de la idea 8 |
| espera 2 2, espera 2 4 | solo en el piloto: el dudoso vuelve a la fila tras 2 o 4 pasos, aunque la primera no esté vacía |

Tras el piloto se elige **una** forma de aplazar. Si una «espera» supera a la pura por 3 puntos o más en promedio, reemplaza a «aplazar 2» como principal.

## Mismo trato
Mismo modelo congelado, mismas 60 tareas y mismo tope de predicciones (4.000 en Llaves, 20.000 en Rompecabezas) para todas. Las ocho situaciones son las de la idea 8, para poder comparar.

## Medida principal
Metas alcanzadas al ejecutar el plan en el mundo real. Se resta dentro de la misma semilla; intervalo t del 95 %.
1. Aplazar 2 menos igual, y aplazar 2 menos tolerar 1, promedio de las ocho situaciones.
2. En cada situación, cuánto queda aplazar 2 bajo la mejor entre igual, tolerar 1 y tolerar 2. «Muy por debajo» es más de 5 puntos.

También: en cuántas tareas se abre la segunda fila, cuándo, y cuántas metas se hallan después de abrirla.

## Predicción
Aplazar 2 supera a igual por 2 a 5 puntos en promedio, empata con tolerar 1 y no queda más de 5 puntos bajo la mejor en ninguna situación, salvo quizá Rompecabezas con muchos datos, donde se pierde presupuesto. Reintentar 2 queda cerca.

## Cuándo se abandona
Si en ninguna situación supera a la vez a igual y a tolerar 1, con el intervalo del 95 % de ambas diferencias sobre cero. Son ocho situaciones: una sola que apenas lo logre se informa como posible suerte.
