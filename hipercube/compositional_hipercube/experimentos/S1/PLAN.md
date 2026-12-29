# S1 · ¿Soñar o solo practicar más? Plan

Versión 1, 29 de diciembre de 2026, **antes de correr nada**. La versión 2 fijará lo que decida el piloto, y se subirá antes de la comparación.

## Qué decidiría el resultado
- Si soñar gana con el mismo esfuerzo, el experimento central puede preguntar «¿igual o parecido?» sobre algo que sirve.
- Si empata o pierde, la mejora de 39 % a 72 % de A3 era por tener un modelo, no por dormir, y hay que replantear el centro.
- En ambos casos queda escrito cómo igualar el esfuerzo, para S2, S9, A19 y A20.

## Qué es «esfuerzo»
Se informan tres cantidades: **predicciones** del modelo, **correcciones** de lo aprendido y **segundos**. Se iguala la primera en el mapa y la segunda en la libreta, porque son las que gasta el sueño en cada caso.

Una dificultad que no estaba en la ficha: el sueño se paga una vez y sirve para todas las decisiones; pensar despierto se paga en cada una. «El mismo esfuerzo» depende entonces de **cuántas decisiones se toman, M**. Se fija M = 100 (las 100 metas que usaba A3) y se informa la curva para otros M.

## Variantes que se pensaron
1. Repetir el entrenamiento del modelo con datos reales (lo hizo A8 con la siesta: empate). No responde por el mapa ni por la libreta.
2. **La elegida:** en cada tarea, el gemelo despierto que gasta lo mismo. En el mapa, predicciones al decidir; en la libreta, correcciones con recuerdos reales.
3. Un agente despierto que además guarda lo que imagina. Se descarta: según nuestra definición, eso ya es soñar.

## Mitad 1: el mapa (*Llaves*, A simple)
Como A3: paseos de 8 pasos, código d = 32, ruido 0,1, regla «igual». El modelo se entrena solo con esos paseos. 400, 800 y 1.600 paseos.

| Versión | Qué hace |
|---|---|
| nada extra | mapa de día |
| sueño | predice las P acciones no probadas del mapa y guarda las que caen en un código conocido |
| despierto | mapa de día; en cada meta, si no hay camino vivido, gasta hasta P/100 predicciones para completarlo, con el mismo filtro, y luego las olvida |
| mitad y mitad | sueña la mitad de P y gasta la otra mitad al decidir |
| despierto con P por meta | referencia: 100 veces más esfuerzo que el sueño |

El despierto debe ser un buen rival: el orden en que gasta predicciones se elige en el piloto. Medida: metas alcanzadas. Margen: 5 puntos, el de `91_experimento_central.md`.

## Mitad 2: la libreta (*Resbalón*, A complejo)
Como A6, código 16×8, ruido 0,2, regla «igual», con un cambio: **el modelo se entrena con las mismas transiciones reales que guarda el que repasa**. En A6 el modelo había visto 200.000 y la libreta solo 100; así la comparación favorecería al sueño. Cantidades de datos: se eligen en el piloto.

Todas parten con una pasada por los datos reales. Después, N correcciones extra:

| Versión | Con qué corrige |
|---|---|
| nada extra | – |
| repaso | transiciones reales guardadas |
| sueño | transiciones inventadas desde un código conocido (como A6) |
| mitad y mitad | la mitad de cada una |
| repaso y mirar | repaso, y además gasta N predicciones al decidir, repartidas en 100 episodios de 20 pasos: iguala también las predicciones |

Medida: recompensa real con N = 10.000. También 1.000, 3.000, 30.000 y 100.000.

## Predicción
- Mapa: soñar gana con M = 100, porque reutiliza. Con P predicciones en cada meta, despierto empata. La ventaja se achica con 1.600 paseos.
- Libreta: soñar gana con pocos datos, porque prueba acciones que nadie probó; con muchos, empate.

## Semillas
Piloto 0–4. Comparación 20–29. Diferencia dentro de la semilla e intervalo t del 95 %.

## Cuándo se abandona
No se abandona: si no hay diferencia con ninguna cantidad de datos, ese es el resultado.
