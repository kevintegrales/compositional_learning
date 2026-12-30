# S9 · La misma pregunta, de día y de noche. Plan del piloto

29 de diciembre de 2026, **antes de correr nada**. S9 llega hasta el piloto (semillas 0–4) y la propuesta de plan final para A19 y A20. No se corren las semillas 20–29 ni las 100–149.

## Qué decidiría el resultado
1. En qué momento pesa más la regla: al guardar de día, al aceptar un sueño o al decidir.
2. Qué tolerancia fija va al experimento central, y si la automática funciona ahí.
3. Cuántas semillas y cuánto tiempo hacen falta, y qué hay que decidir antes de correr.

## Variantes que se pensaron
1. Las 64 combinaciones de la ficha. Descartada como medida principal: con cinco semillas alguna gana por suerte.
2. **La elegida:** una perilla por vez con las otras dos en «igual», más el cruce día × noche, que es la conjetura de la ficha («flexible de día, estricto de noche»).
3. Solo la perilla de la noche. Más simple, pero no responde la pregunta.

## Algo que ya vimos al leer el código
`91_experimento_central.md` dice que al decidir la regla queda en «igual». **A3 y S1 no hacían eso**: para ubicarse en el mapa usaban el lugar más parecido, sin límite de distancia. Aquí se prueban las dos formas, «igual» y «el más parecido».

## Mitad 1: el mapa (*Llaves*, A simple)
Como S1: paseos de 8 pasos, código de 32 casillas, ruido 0,1, modelo entrenado con esos mismos paseos. 800 paseos es el centro; 400 y 1.600, los extremos. 300 metas.

| Perilla | Valores |
|---|---|
| Día: ¿este lugar ya está en el mapa? | nada, igual, tolerar 1, tolerar 2, automática |
| Noche: ¿este sueño cae en un lugar del mapa? | nada (equivale a no soñar), igual, tolerar 1, tolerar 2, automática |
| Decidir: ¿dónde estoy y dónde está la meta? | igual, tolerar 1, tolerar 2, automática, el más parecido sin límite. «Nada» no se corre: sin ubicarse no hay camino |

Todas las reglas de la noche gastan las mismas P predicciones. Con «nada» de día el mapa tiene más lugares y P crece: se informa y no se compara como igual.

**Despierto:** `esfuerzo.pensar` con `cupo_igualado`, M = 100 metas, y la curva para otros M.

## Mitad 2: la libreta (*Resbalón*, A complejo)
Como S1: 16×8, el modelo aprende de las mismas transiciones que guarda el que repasa, sueños desde lo vivido, 10.000 correcciones, 3 repeticiones, 2.000 episodios de prueba. 500 y 2.000 datos. Cuatro temblores: ruido 0,2, 0,3, 0,35 y 0,4.

| Perilla | Valores |
|---|---|
| Día: ¿esta situación ya tiene fila? | nada, igual, tolerar 1, 2, 4, automática |
| Noche: ¿el sueño cae en una fila? | los mismos |
| Decidir: ¿qué fila leo? | los mismos; «nada» es actuar al azar |

**Despierto:** repasar, y repasar y pensar (el rival de D3 en S1), con las predicciones al decidir **ajustadas para gastar de verdad 10.000**. **Referencia:** una red en lugar de la libreta, con los mismos sueños.

## La tolerancia automática
La de A8 y A9, calculada **solo con la experiencia de ese agente**: las mismas transiciones y una segunda foto de cada llegada. En el mapa, como en A8, no pasa de 2.

## Comprobaciones en el código
- El programa se detiene si una versión no hace exactamente 10.000 correcciones, o si una noche no gasta exactamente P.
- Con la regla de S1, el mapa y la libreta deben repetir sus números del piloto.
- Por modelo se anota: pasos exactos, la peor acción, lugares con código propio, y las contradicciones que el propio agente puede ver (el mismo lugar y la misma acción llevan a dos sitios).

## Qué se mide y cómo se decide
- Mapa: metas alcanzadas. Libreta: recompensa. Siempre la diferencia con «todo igual» dentro de la semilla.
- **Peso de una perilla** = distancia entre la mejor y la peor de sus reglas (igual, tolerancias, automática), en el promedio de las cinco semillas. Tiende a exagerar, y lo hace igual en las tres.
- **Tolerancia fija para el final** = la de mayor promedio en la perilla de la noche, con las otras en «igual», sobre todas las situaciones. Si dos quedan a menos de 1 punto (mapa) o 0,05 (libreta), la menor.
- **Semillas necesarias** = se calculan con la variación entre semillas de cada comparación que decide.
- Con cinco semillas **no se declara ninguna regla ganadora**.

## Predicción
- La noche pesa más que el día en la libreta. En el mapa pesará más decidir: si no se ubica con exactitud, no hay camino.
- Con 400 paseos, tolerar de noche gana por poco; con 1.600, «igual».
- Con poco temblor gana «igual»; con mucho, tolerar.
- «Flexible de día, estricto de noche» no supera a «todo igual» por más de 5 puntos.

## Cuándo se abandona
No se abandona. Si algo contradice el diseño del experimento central, se le plantea al autor con opciones.

---
## Cambios antes de correr el piloto de la libreta (29 de diciembre)
Al comprobar el programa (semillas 0 y 1; una situación más con ruido 0,4):

- **Las cifras de S1 se repiten.** El mapa, exactas. En la libreta, corriendo el programa de S1 con el mismo sorteo sale el mismo número (1,316).
- **La suerte al soñar pesa mucho:** con el mismo modelo y los mismos datos, tres noches dieron 1,3, 1,8 y 2,0, y otra de S1, 2,7. Se pasa de 3 repeticiones de 2.000 episodios a **5 de 1.000**.
- **Con ruido 0,4 y «igual» al decidir, más de la mitad de las veces el agente no encuentra ninguna fila.** Eso puede tapar lo que haga la noche. Se agrega la perilla de la noche con otras dos formas de decidir: tolerar 2 y tolerar 4.
- **El que piensa gasta números enteros** de predicciones. Se informan dos versiones, una que gasta algo menos que el sueño y otra algo más.

## Cambio después del piloto del mapa (exploración)
De noche, tolerar 2 fue lo mejor en 400 y 800 paseos, y era el borde de lo probado. Para no elegir una tolerancia por falta de alternativas se agrega `tres_mapa.py ancho`: de noche, tolerar 0 a 12, con las mismas semillas 0–4 y las mismas metas. También se mide cuán separados están los códigos de lugares distintos. La regla para elegir la tolerancia fija no cambia.

## Segunda exploración del mapa
Ni tolerar 12 rompe el mapa. Causa probable: con 800 paseos el agente ya pisó el 98 % de los lugares, y con 400 el 89 %. Casi no queda un lugar desconocido con el que un sueño se pueda confundir. Se agrega `tres_mapa.py poco`, con 100 y 200 paseos, para ver si ahí tolerar sí hace daño. Es la quinta situación del mapa y se cuenta como exploración.

## Cambio después del piloto de la libreta (exploración)
- La perilla de decidir pesó mucho: con ruido 0,4 y «igual», el agente no halla fila en 59 a 74 % de las decisiones. El que piensa usa el modelo justo en esos casos y por eso le gana al que sueña. Falta la comparación pareja: **los dos con la misma forma de decidir**. Se agrega `tres_libreta.py decidir`, con los mismos modelos y semillas 0–4.
- Se agrega también guardar de día con tolerancia **y** decidir con tolerancia: si solo se tolera de día, las filas unidas ya no se encuentran al decidir con «igual», y parte del daño sería eso.
- La regla escrita para la tolerancia fija da **2 en el mapa y 1 en la libreta** (0,70 y 0,68 están a menos de 0,05: gana la menor).
