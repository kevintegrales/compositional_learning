# Propuesta de plan final para A19 y A20

30 de diciembre de 2026, versión 2, corregida tras la revisión escéptica. **Es una propuesta en pausa: nada se ha corrido.** Se cierra cuando Kev responda las siete preguntas. Las cifras salen de `resultados/analisis.txt` (semillas 0–4), de `resultados/comprobar_revision.txt` (semillas 40–49, del revisor) y de S1.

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
1. Soñar con «igual» de noche contra el mismo esfuerzo despierto. Los dos guardan de día con «igual» y deciden de la misma forma (pregunta 1).
2. De noche, «igual» contra la tolerancia fija.

Se resta dentro de la semilla. **Gana** quien tenga el intervalo del 95 % completo más allá del margen. **Empate** si queda completo dentro. Si no, «no alcanza para concluir». La automática y todo lo demás es exploración.

**En la libreta se informa también por nivel de temblor**, además del promedio. La pregunta de A20 es si «igual» conviene con código estable y tolerar cuando tiembla, y el promedio la esconde. Decidiendo con «igual», tolerar 2 de noche resta 0,23 ± 0,20 con ruido 0,2 y suma 0,30 ± 0,08 con 0,4 (15 semillas juntas). Decidiendo con tolerar 2 ese cruce desaparece: suma 0,12 ± 0,10 y 0,31 ± 0,09.

**Por qué 50 semillas y no 35.** Con lo que varió el piloto, y suponiendo mala suerte en esa medida, esta es la ventaja real que haría falta para declarar ganador 8 de cada 10 veces:

| Comparación | Margen | Vista | Hace falta, 50 semillas |
|---|---|---|---|
| Mapa: soñar − despierto, 800 paseos | 5 | 9,4 (S1, 20 semillas) | 7,3 |
| Mapa: tolerar 2 − «igual», 800 | 5 | 10,6 (15 semillas) | 8,6 |
| Libreta: soñar − repasar y pensar, al decidir tolerar 2 | 0,2 | 0,35 y 0,34 (5 y 10 semillas) | 0,29 |
| Libreta: tolerar 1 − «igual», al decidir tolerar 2 | 0,2 | 0,17 (15 semillas) | 0,30 |

Las filas del mapa usan «el más parecido» al decidir. En la segunda, el piloto solo había visto 14,1 y las semillas nuevas dan 8,8: el piloto probablemente exageraba. **La última fila no llegaría a declarar una regla ganadora.** Si la ventaja real es la vista, daría empate entre 4 y 6 de cada 10 veces, y «no alcanza» en el resto. Con las semillas nuevas solas, el empate baja a 2 o 3 de cada 10.

**Tiempo estimado:** cerca de 1 hora el mapa y 3 a 4 la libreta, con 4 núcleos. Se mide con una semilla de ajuste antes de lanzar.

**Comprobaciones que detienen la corrida:** número exacto de correcciones y de predicciones de la noche; nombre del programa que carga cada proceso; una fila por semilla y condición.

**Apuesta de hoy.** Mapa: gana soñar, y tolerar 2 supera a «igual». Libreta: soñar queda adelante si al decidir se tolera, aunque contra el rival más fuerte quizá no alcance; entre reglas de la noche, empate o «no alcanza», casi por igual.

## Lo que debe decidir Kev

### 1. ¿Cómo encuentra el agente su lugar al decidir?
**El problema.** El diseño dice «igual». Pero si el código tiembla, el agente no halla su fila y actúa casi a ciegas: con ruido 0,4 le pasa en 59 a 74 % de las decisiones. A3 y S1 usaban, en el mapa, el lugar más parecido.

| Opción | Qué implica |
|---|---|
| A. «Igual», como está escrito | La misma regla en todo. En la libreta el despierto queda adelante por 0,29 (0,39 en las semillas nuevas), porque usa su modelo justo cuando no halla la fila. Se mide en parte quién se pierde menos |
| B. El más parecido en el mapa y tolerar 2 en la libreta, para todos los agentes | Casi nadie se pierde al decidir, y se ve mejor la noche. Soñar queda 0,35 adelante en la libreta (ver también la pregunta 6). La tolerancia 2 se eligió mirando este piloto. Desaparece el caso en que «igual» conviene de noche |
| C. La automática, para todos | No se elige a mano. Soñar gana por 0,23. Mezcla el efecto de la noche con lo bien que se ajuste |

### 2. ¿Entre cuántas metas se reparte el esfuerzo del despierto?
**El problema.** El sueño se paga una vez y sirve siempre; pensar se paga en cada meta.

| Opción | Qué implica |
|---|---|
| A. Pocas, 1 a 30 | El despierto piensa casi sin límite y empata casi por definición: 69,8 contra 70,0 con 800 paseos |
| B. 100 | La ventaja del sueño es de 9,4 puntos en S1 y 7,1 aquí |
| C. Muchas, 300 o más | El despierto baja a 52 % con 300. El sueño gana casi por definición |

### 3. ¿Qué tamaño decide en el mapa?
**El problema.** Con 1.600 paseos casi todo camino ya está vivido y no hay diferencia. Al promediar los tres tamaños, S1 dio 5,1, justo en el margen de 5.

| Opción | Qué implica |
|---|---|
| A. Promedio de los tres | Responde «en general», y es casi seguro que no alcance para concluir |
| B. Solo 800; los otros se informan | Se puede concluir. Vale para una experiencia intermedia, elegida porque ahí la diferencia es mayor |
| C. Promedio de 400 y 800 | Se puede concluir igual que con B, abarca más y no elige el tamaño más favorable. Dice «cuando se ha vivido poco» |

Con 50 semillas y margen de 5 puntos:

| Opción | Soñar − despierto, vista (S1) | Hace falta | Tolerar 2 − «igual», vista (15 semillas) | Hace falta |
|---|---|---|---|---|
| A | 5,1 | 5,9 | 8,8 | 7,1 |
| B | 9,4 | 7,3 | 10,6 | 8,6 |
| C | 7,5 | 6,3 | 12,4 | 7,9 |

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

### 6. ¿Contra qué agente despierto se compara la libreta?
**El problema.** El nuestro piensa solo cuando le falta información. El revisor probó otro que mira siempre un paso adelante, y queda más cerca. Todos deciden aquí con tolerar 2; semillas 40–49. El sueño gasta 10.000 predicciones.

| Opción | Predicciones | Ventaja de soñar | Qué implica |
|---|---|---|---|
| A. Repasa y piensa | 13.470 | 0,34 ± 0,12 | El de S1. Más fácil de vencer |
| B. Mira siempre, una vez por acción | 8.000 | 0,29 ± 0,11 | Gasta algo menos que el sueño. La ventaja vista está justo en lo que haría falta |
| C. Mira siempre, dos veces por acción | 16.000 | 0,20 ± 0,10 | El más exigente, pero gasta más que el sueño. La ventaja vista queda en el margen: casi seguro que no alcanza |

Se elija el que se elija, se informan los tres.

### 7. ¿Qué pasa con un sueño que cae en un lugar desconocido?
**El problema.** «Tolerar de noche» no significa lo mismo en las dos mitades. En el mapa, ese sueño se bota: tolerar solo rescata más sueños. En la libreta no se bota: se aprende con futuro cero, y tolerar además promedia filas vecinas. S5 dejó la misma duda: aceptar un sueño y unirlo a un lugar son dos decisiones.

| Opción | Qué implica |
|---|---|
| A. Dejarlo así y decirlo | Todo lo medido hasta ahora sirve. Las dos mitades no responden exactamente la misma pregunta |
| B. Botarlo en las dos | Una sola definición. En la libreta no lo probamos, y el agente podría quedarse con menos correcciones; habría que reponerlas para no cambiar el esfuerzo |
| C. Aprenderlo en las dos: el mapa abre un lugar nuevo | Una sola definición y permite descubrir. En S5, guardar todo y unir lo cercano rindió 7,9 ± 2,1 puntos más que además botar lo lejano, pero gastando 3.000 predicciones contra unas 1.700. En el mapa, «igual» pasaría a ser «guardar todo»: cambia una regla ya decidida. Necesita otro piloto |

## Lo que podría derribar el resultado
- ***Llaves* es amable con tolerar.** Aun aceptando a 12 niveles de distancia, con 800 paseos solo 2,6 % de los sueños aceptados son falsos, porque el agente ya pisó casi todos los lugares. Con 100 y 200 paseos hay más falsos, pero casi no se alcanzan metas. Un resultado a favor de tolerar valdría para mundos chicos y casi recorridos.
- Son dos mundos pequeños y un tipo de modelo en cada uno.
- La tolerancia fija y la opción 1B se eligieron con cinco semillas.
- El rival que mira siempre y las semillas 40–49 los corrió el revisor; nosotros recalculamos sus cifras desde sus CSV.

---

## Nuestra recomendación (leer después de pensarlo)

1. **B.** Los dos agentes deciden igual de bien ubicados. Informar «igual» como exploración, porque solo ahí se ve el cruce por temblor.
2. **B**, con la curva completa al lado.
3. **C.** Antes recomendábamos B. La revisión mostró que C concluye igual de bien y no elige el tamaño más favorable.
4. **C.**
5. **A.** Cambiar la regla ahora, después de ver el piloto, se presta a dudas.
6. **B.** No gasta más que el sueño y queda algo más cerca que el nuestro. Con C, un «no alcanza» no diría si falló el sueño o si el rival trabajó más.
7. **A**, escrito con claridad en el resultado. B y C piden otro piloto.
