# Revisión escéptica de S9

Rama `kevintegrales/project-thread-o4lq5a`, versión `2a0d44a`. No se cambió nada en ella.

**Veredicto: se sostiene con reservas.** Lo central aguanta: A3 mezclaba el efecto del día con el de la noche, y la ventaja de «igual» con mucha experiencia venía del día. Se repitió con diez semillas nuevas. Las reservas: en el mapa, que el día sea «lo que más pesa» depende de cómo se decide; en la libreta, la noche no «da casi lo mismo»; y al plan final le faltan datos para que Kev elija bien.

## La repetición

Criterio escrito antes de correr, pero después de ver las cifras de S9 (`S9_repeticion/criterio.md`). Todos los ± son del 95 % entre semillas.

- **Mapa, semillas 0 y 1, con modelos entrenados de nuevo:** 636 de 636 filas idénticas.
- **Libreta:** en la situación que comprobé (500 datos, ruido 0,4, semilla 0, una noche), las 20 cifras salen idénticas si se respeta el orden de S9. Al cambiar el orden de las combinaciones, las cifras se mueven un poco, porque los empates al decidir se rompen con un azar que el programa no fija. Es menor: ningún promedio por combinación cambió más de 0,012.
- **Semillas nuevas 40–49:** mapa con 400, 800 y 1.600 paseos, y las ocho situaciones de la libreta.

## Los tres puntos del encargo

1. **Fechas: correctas.** GitHub registró las subidas (UTC, 29 de diciembre): plan 21:08, piloto del mapa 21:18, piloto de la libreta 21:54. Cada prueba agregada («ancho», «poco», «decidir») se anunció antes de sus resultados. «Decidir» se pensó después de ver el piloto, y la página lo dice.
2. **Cifras: salen de los CSV.** `analizar.py` reproduce `analisis.txt` exacto. La única que no está en ningún archivo es «el 98 % de los lugares»; la recalculé y es cierta.
3. **Mismo esfuerzo: sí de noche, con dos avisos.**
   - Todas las reglas de la noche gastan lo mismo: 60 de 60 casos en el mapa, y 10.000 correcciones exactas en la libreta. El problema de S5, quedarse sin sueños antes de gastar la cuota, aquí no ocurre.
   - Las reglas **del día** no gastan lo mismo en el mapa. Con 1.600 paseos, «igual» hace 2.055 predicciones y tolerar 2 hace 187, porque al unir lugares queda menos por soñar. No es un error, pero la página no lo dice.

## Lo que aguanta

**El día y la noche estaban mezclados en A3.** En el código de idea3 una sola tolerancia fija las dos. Ventaja de «igual» sobre tolerar 2, en puntos, con semillas nuevas:

| | 400 paseos | 800 | 1.600 |
|---|---|---|---|
| Día y noche juntos | −7,8 ± 6,5 | +9,0 ± 13,1 | +10,6 ± 13,9 |
| Solo de noche | −14,5 ± 6,4 | −8,8 ± 3,7 | −1,8 ± 2,6 |
| Solo de día | +4,8 ± 2,8 | +15,4 ± 11,0 | +13,2 ± 13,3 |

- Con 1.600 el efecto del día roza el cero en esta tabla. Si se decide con «igual», es claro: +23,8 ± 10,5.
- Que S9 «repita A3» no es una confirmación aparte: usa las mismas semillas y los mismos modelos.

**La conjetura de A15 sale al revés**, para las tolerancias que se probaron: flexible de día y estricto de noche pierde contra todo «igual» por 10 puntos con 800 y 1.600 paseos (semillas de S9). Las otras reglas de A15 no se probaron.

**De día conviene «igual».** En las semillas nuevas supera a tolerar 2 en 10 de 10 en la libreta y en 9 o 10 de 10 en el mapa.

## Observaciones para S9: la página

1. **«Importa más de día» no es firme en el mapa.** Es cierto si se decide con «igual». Con «el más parecido», que es lo que S9 recomienda, sus propias semillas dan 8,0 para el día y 9,7 para la noche; las nuevas dan 11,1 y 8,4. En la libreta sí pesa más el día que la noche.
2. **En la libreta, la noche no «da casi lo mismo».** El promedio esconde dos cosas:
   - *Depende del ruido.* Decidiendo con «igual», tolerar 2 de noche resta 0,24 ± 0,27 con ruido 0,2 y suma 0,29 ± 0,09 con ruido 0,4. Las semillas de S9 mostraban lo mismo (−0,21 y +0,31), el plan lo esperaba y la página no lo cuenta.
   - *Depende de cómo se decide.* Decidiendo con tolerar 2, tolerar 1 de noche suma 0,18 ± 0,07, en 10 de 10 semillas. Es una ventaja real, aunque pequeña.
3. **La ventaja de tolerar de noche en el mapa parece exagerada.** Con 800 paseos S9 vio +14,1; las semillas nuevas dan +8,8 ± 3,7. La dirección se mantiene.
4. **Falta decir de dónde viene esa ventaja.** En el mapa, los sueños que no calzan se botan siempre. Tolerar solo une más; nunca bota más. La explicación de S9 es buena: entre 93 y 98 % de los sueños que se agregan son correctos.
5. **El rival de la libreta no es el más fuerte cuando se tolera al decidir.** Uno que mira siempre un paso adelante queda más cerca. Soñar con «igual» le gana por:

| Rival, ambos deciden con tolerar 2 | Predicciones | Ventaja de soñar |
|---|---|---|
| Repasa y piensa (el de S9) | 13.470 | +0,34 ± 0,12 |
| Mira siempre, una vez por acción | 8.000 | +0,29 ± 0,11 |
| Mira siempre, dos veces por acción | 16.000 | +0,20 ± 0,10 |

Soñar sigue adelante en las tres. Pero contra el último, que gasta más que el sueño, la ventaja queda justo en el margen de 0,2.

## Observaciones para S9: el plan final

Los cálculos de semillas están bien; redondean hacia el lado seguro. Se respetan las tres reglas ya decididas. Las opciones 5B y 5C las cambiarían, pero están puestas como pregunta.

1. **La opción 3C (promedio de 400 y 800) no recibe un trato justo.** La tabla solo muestra lo que hace falta para la opción recomendada, 3B. Con el mismo cálculo y 50 semillas:

| Tamaño que decide | Soñar − despierto: vista en S1 | Hace falta | ¿Se podría concluir? |
|---|---|---|---|
| 3A, los tres | 5,1 | 5,9 | casi seguro que no |
| 3B, solo 800 | 9,4 | 7,3 | sí |
| 3C, 400 y 800 | 7,5 | 6,3 | sí |

   3C concluye igual de bien, abarca más y no elige el tamaño con la mayor diferencia. Kev debería verlo antes de elegir.
2. **«Entre reglas de la noche, empate» no es lo más probable.** Con todas las semillas juntas (0,17 a favor de tolerar 1), habría empate entre 4 y 6 de cada 10 veces. Con las nuevas solas, 2 o 3 de cada 10. Lo demás sería «no alcanza para concluir».
3. **Se perdería la pregunta de A20**: «igual» cuando el código es estable, tolerar cuando tiembla. Conviene informar por ruido, no solo el promedio.
4. **Falta decir qué pasa con un sueño que cae en un lugar desconocido.** En el mapa se bota; en la libreta se aprende con futuro cero, y tolerar además promedia filas vecinas. La misma palabra hace cosas distintas. Es la duda que S5 dejó para Kev.
5. **La decisión 2 está escrita de forma despareja.** De repartir entre muchas metas dice que el sueño gana «casi por definición». Con pocas, el despierto piensa casi sin límite y el empate también viene dado; eso no se dice.
6. **La decisión 1 se apoya en el rival de la libreta.** Si se elige 1B, conviene agregar el rival que mira siempre.

## Límites de esta revisión

- Diez semillas nuevas y muchas comparaciones: sirven para poner a prueba a S9, no para declarar reglas ganadoras.
- La separación por ruido y el rival que mira dos veces dan intervalos anchos.
- No se repitieron las pruebas «ancho» y «poco» ni la regla automática en la libreta.
- No se usaron las semillas 20–29 ni 100–149.

Programas y resultados: `S9_repeticion/`.
