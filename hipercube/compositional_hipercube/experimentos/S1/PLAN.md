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

---

# Versión 2, tras el piloto y **antes de la comparación**

## Qué se aprendió y qué cambia
Se probaron 6 versiones en el mapa y 12 en la libreta, con semillas 0–4 (`resultados/*_piloto.csv`).

1. **El mapa repite a A3**: con 800 paseos, 39 % sin noche y 72 % con noche.
2. **Repartir P/100 por meta no iguala el esfuerzo.** Las metas fáciles no gastan su parte: el despierto usaba menos de la mitad que el sueño. Ahora el tope por meta se ajusta para que 100 metas gasten **de verdad** P (`esfuerzo.cupo_igualado`). La ventaja del sueño con 800 paseos baja de 17 a 8 puntos.
3. **Orden al pensar**: primero las acciones de los lugares más parecidos a los que ya llegan a la meta. Fue mejor que partir por lo cercano. Buscar solo con el modelo, sin mapa, fue peor.
4. **El que repasa jugaba con desventaja.** Una acción que nunca probó valía 0 en su libreta, y con pocos datos eso la hacía parecer mejor que las conocidas. Si elige solo entre lo ya probado, sube de −0,60 a 0,66 con 500 datos. Este es ahora el rival.
5. **Al sueño también se le da su mejor versión**: partir siempre de un código vivido («anclado») rindió más que partir también de lo soñado, como hacía A6. Se informa también la de A6.
6. Cada libreta se repite 3 veces por semilla con otra suerte, y se promedia, porque varía mucho.

## Las tres comparaciones que deciden
| | Sueño | Despierto | Dónde | Margen |
|---|---|---|---|---|
| D1 | mapa soñado | piensa en cada meta, 100 metas gastan P | promedio de 400, 800 y 1.600 paseos | 5 puntos |
| D2 | libreta, sueño anclado, N = 10.000 | repaso, solo lo probado, N = 10.000 | promedio de 500 y 2.000 datos | 0,2 |
| D3 | igual que D2 | además mira un paso adelante, N predicciones en 2.000 decisiones | igual que D2 | 0,2 |

- **Gana** quien tenga el intervalo del 95 % completo más allá del margen. **Empate** si el intervalo queda completo dentro del margen. Si no, «no alcanza para concluir».
- 0,2 es cerca del 5 % de lo mejor posible (4,16): una elección práctica, paralela a los 5 puntos del mapa.
- Con 10 semillas el margen de error esperado en la libreta es ±0,3: solo se vería una ventaja de 0,5 o más.
- Todo lo demás (cada cantidad de datos, 8.000 y 32.000, otros N, mitad y mitad, M de equilibrio = P / gasto medio sin tope) es exploración.

## Predicción
D1: gana el sueño por poco, 3 a 8 puntos, y nada con 1.600 paseos. D2: a favor del sueño, 0,2 a 0,5, quizá sin alcanzar. D3: empate o sin alcanzar.

## Corrida
Semillas 20–29. Mapa: 300 metas por semilla; el tope se calcula para M = 100. Libreta: 2.000 episodios de prueba. Nada más se cambia.

---

# Versión 3: un error en la libreta (29 de diciembre)

**Al mirar la primera corrida con semillas 20–29 encontramos un error nuestro.** La versión «repaso, solo lo probado», que era el rival de D2 y D3, además de repasar **soñaba** otras N veces, por una condición mal escrita en `libreta.py`. Hacía el doble de esfuerzo y no era un agente despierto. Lo delató la columna de segundos: 0,26 frente a 0,0005 del repaso simple.

- El error también estaba en el piloto, así que el punto 4 de la versión 2 (de −0,60 a 0,66) **no vale**.
- El mapa (D1) usa otro programa y no cambia.
- Se corrige la condición y se agrega una comprobación: el programa se detiene si una versión no hizo exactamente N correcciones.
- Se repite el piloto con 0–4. **El rival se elige con la misma idea, el mejor despierto del piloto con 500 y 2.000 datos**, y se escribe abajo antes de repetir 20–29.
- Las semillas 20–29 de la libreta quedan vistas a medias: las filas de «sueño» no cambian, solo las del rival. No se ajusta nada con ellas. Quien revise debe saberlo.
- Las medidas, el margen y N siguen iguales.

## Piloto repetido y elección del rival (antes de repetir 20–29)
Con el error corregido, elegir solo entre lo probado **no cambia nada** (con 500 y 2.000 datos y N = 10.000: 0,51 frente a 0,52 del repaso simple). La explicación aburrida que creíamos haber encontrado no existe.

- **Rival de D2: `repaso`** (0,52, el mejor de los dos por una diferencia mínima; el otro se informa también).
- **Rival de D3: `repaso, solo lo probado + mirar huecos`** (1,30, el mejor de los cuatro que piensan): lee la libreta y usa el modelo solo para las acciones que nunca probó. Su tope son 8.000 predicciones en 2.000 decisiones, y el sueño usa 10.000: con números enteros no se puede acercar más.
- **Aviso:** en la primera corrida ya vimos que el sueño supera a `repaso` en 20–29. D2 no es, entonces, una predicción a ciegas: la regla para elegir el rival es mecánica, pero el resultado se conocía. El rival exacto de D3 no se había visto sin error, aunque sí uno casi igual.
