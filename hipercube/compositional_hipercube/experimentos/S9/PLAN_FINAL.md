# Propuesta de plan final para A19 y A20

29 de diciembre de 2026. **Es una propuesta: nada se ha corrido.** Se cierra cuando Kev responda las cinco preguntas. Las cifras salen de `resultados/analisis.txt` (semillas 0–4) y de S1.

## Lo que ya se puede fijar
| | A19, el mapa | A20, la libreta |
|---|---|---|
| Mundo y modelo | *Llaves*, A simple | *Resbalón*, A complejo |
| De día | «igual» | «igual» |
| De noche | «igual», tolerar 2, automática; «nada» de referencia | «igual», tolerar 1, automática; «nada» de referencia |
| Datos | 400, 800 y 1.600 paseos | 500 y 2.000 pasos, los mismos para el modelo y para quien repasa |
| Temblor | ruido 0,1 | ruido 0,2, 0,3, 0,35 y 0,4 |
| Mismo esfuerzo despierto | las mismas predicciones, repartidas entre M metas | 10.000 correcciones con recuerdos reales y, además, unas 10.000 predicciones al decidir |
| Referencia | sin noche | sin noche, solo repasar, y una red |
| Repeticiones | 300 metas | 10 noches por modelo, 1.000 episodios cada una |
| Semillas | 100–149, las 50 | 100–149, las 50 |

**Dos comparaciones deciden en cada mitad:**
1. Soñar con «igual» contra el mismo esfuerzo despierto, con «igual».
2. De noche, «igual» contra la tolerancia fija.

Se resta dentro de la semilla. **Gana** quien tenga el intervalo del 95 % completo más allá del margen. **Empate** si queda completo dentro. Si no, «no alcanza para concluir». La automática y todo lo demás es exploración.

**Por qué 50 semillas y no 35.** Con lo que varió el piloto, y suponiendo mala suerte en esa medida, esta es la ventaja real que haría falta para declarar ganador 8 de cada 10 veces:

| Comparación | Margen | Vista | Hace falta, 35 semillas | Hace falta, 50 |
|---|---|---|---|---|
| Mapa: soñar − despierto, 800 | 5 | 9,4 (S1, 20 semillas) | 7,8 | 7,5 |
| Mapa: tolerar 2 − «igual», 800 | 5 | 14,1 (5 semillas) | 12,7 | 11,9 |
| Libreta: soñar − despierto, al decidir tolerar 2 | 0,2 | 0,35 (5 semillas) | 0,30 | 0,29 |
| Libreta: tolerar 1 − «igual», al decidir tolerar 2 | 0,2 | 0,14 (5 semillas) | 0,31 | 0,30 |

Las filas del mapa usan «el más parecido» al decidir. La última fila apunta a un empate, no a una regla ganadora.

**Tiempo estimado:** cerca de 1 hora el mapa y 3 a 4 la libreta, con 4 núcleos. Se mide con una semilla de ajuste antes de lanzar.

**Comprobaciones que detienen la corrida:** número exacto de correcciones y de predicciones de la noche; nombre del programa que carga cada proceso; una fila por semilla y condición.

**Apuesta de hoy.** Mapa: gana soñar, y tolerar 2 supera a «igual». Libreta: gana soñar si al decidir se tolera; entre reglas de la noche, empate.

## Lo que debe decidir Kev

### 1. ¿Cómo encuentra el agente su lugar al decidir?
**El problema.** El diseño dice «igual». Pero si el código tiembla, el agente no halla su fila y actúa casi a ciegas: con ruido 0,4 le pasa en 59 a 74 % de las decisiones. A3 y S1 usaban, en el mapa, el lugar más parecido.

| Opción | Qué implica |
|---|---|
| A. «Igual», como está escrito | La misma regla en todo. En la libreta el despierto gana por 0,29, porque usa su modelo justo cuando no halla la fila. Se mide en parte quién se pierde menos |
| B. El más parecido en el mapa y tolerar 2 en la libreta, para todos los agentes | Nadie se pierde al decidir, y se ve mejor la noche. Soñar gana por 0,35 en la libreta. La tolerancia 2 se eligió mirando este piloto |
| C. La automática, para todos | No se elige a mano. Soñar gana por 0,23. Mezcla el efecto de la noche con lo bien que se ajuste |

### 2. ¿Entre cuántas metas se reparte el esfuerzo del despierto?
**El problema.** El sueño se paga una vez y sirve siempre; pensar se paga en cada meta.

| Opción | Qué implica |
|---|---|
| A. Pocas, 1 a 30 | El despierto casi empata: 69,8 contra 70,0 con 800 paseos |
| B. 100 | La ventaja del sueño es de 9,4 puntos en S1 y 7,1 aquí |
| C. Muchas, 300 o más | El despierto baja a 52 % con 300. El sueño gana casi por definición |

### 3. ¿Qué tamaño decide en el mapa?
**El problema.** Con 1.600 paseos casi todo camino ya está vivido y no hay diferencia. Al promediar los tres tamaños, S1 dio 5,1, justo en el margen de 5.

| Opción | Qué implica |
|---|---|
| A. Promedio de los tres | Responde «en general», y es probable que no alcance para concluir |
| B. Solo 800; los otros se informan | Se puede concluir, pero vale para una experiencia intermedia, elegida porque ahí la diferencia es mayor |
| C. Promedio de 400 y 800 | Un punto medio: dice «cuando se ha vivido poco» |

### 4. ¿Qué se hace si un modelo sale malo?
**El problema.** Con 1.600 paseos, 2 de 20 modelos de S1 alcanzaron cerca de 20 % de las metas. Con 800 no hay un corte claro: van de 39 a 94 %. En el piloto ninguno falló así, de modo que **no pudimos probar un buen detector**.

| Opción | Qué implica |
|---|---|
| A. Se quedan todos | Nadie puede acusarnos de elegir. Sube la variación |
| B. Se reemplazan con un criterio fijado antes | Menos variación. El criterio no está probado y podría sacar modelos sanos |
| C. Se quedan todos y se informa también sin los marcados | Decide la cuenta completa; la otra muestra si el resultado depende de ellos |

### 5. ¿Qué hacemos con la automática en el mapa?
**El problema.** Ahí tiene un tope de 2, y eligió 2 en 13 de 15 modelos. Es casi la misma regla que la tolerancia fija.

| Opción | Qué implica |
|---|---|
| A. Dejarla con tope | Se respeta lo decidido, pero agrega poca información |
| B. Quitarle el tope | Elegiría 3 en 7 de 15 modelos. Se distingue algo más; en el piloto tolerar 2 y 3 rindieron casi igual |
| C. Sacarla solo del mapa | Más simple, pero las dos mitades ya no comparan las mismas tres reglas |

## Lo que podría derribar el resultado
- ***Llaves* es amable con tolerar.** Aun aceptando a 12 niveles de distancia, con 800 paseos solo 2,6 % de los sueños aceptados son falsos, porque el agente ya pisó casi todos los lugares. Con 100 y 200 paseos hay más falsos, pero casi no se alcanzan metas. Un resultado a favor de tolerar valdría para mundos chicos y casi recorridos.
- Son dos mundos pequeños y un tipo de modelo en cada uno.
- La tolerancia fija y la opción 1B se eligieron con cinco semillas.

---

## Nuestra recomendación (leer después de pensarlo)

1. **B.** Los dos agentes deciden igual de bien ubicados, y la noche queda a la vista. Informar «igual» como exploración.
2. **B**, con la curva completa al lado.
3. **B**, diciendo en el resultado que es para experiencia intermedia.
4. **C.**
5. **A.** Cambiar la regla ahora, después de ver el piloto, se presta a dudas.
