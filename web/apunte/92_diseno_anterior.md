---
titulo: El diseño anterior, solo para planificar
---

## Por qué ya no es el principal

Este fue el diseño del primer documento. Mide {{igual}} contra {{parecido}} mientras el agente **planifica**, sin sueño. El 27 de diciembre decidimos poner sueño-vigilia en el centro. Lo dejamos aquí porque sigue siendo la referencia de la parte despierta, y de él vienen el modelo, los mundos y los niveles de temblor.

## A simple: ideas 1 y 2 juntas

**Pregunta.** Al planificar con un modelo discreto y determinista, ¿cuándo conviene exigir igualdad exacta y cuándo basta el parecido? ¿Se puede saber antes de probar, midiendo temblor y separación?

![El diseño de A simple. Todo lo que entra es común a las tres versiones.](figuras/d8_simple.svg)

| | |
|---|---|
| **Modelo** | Codificador con redondeo por niveles (FSQ) y dinámica por regresión. Se entrena una vez por semilla^[Semilla: número que fija todo el azar de una corrida. Repetir con varias semillas muestra si el resultado depende de la suerte.] y se congela. |
| **Mundos** | *Llaves* (640 estados) y *Rompecabezas* (181.440 estados), con imágenes ruidosas. |
| **Lo que comparamos** | Regla al visitar: {{nada}}, $r=0$, 1, 2 y 4. La regla de la meta queda fija en {{igual}} y se cruza aparte (idea 2). |
| **Lo que variamos** | **El temblor**, entrenando el modelo con 3.000, 6.000, 12.000 y 200.000 transiciones: con menos datos imagina peor. Aparte, el ruido de la imagen y el tamaño del código, para ver dónde se cierra el hueco. |
| **Predicción previa** | Con imágenes de ajuste medimos temblor y separación, y **anotamos qué $r$ debería ganar** antes de planificar. Después vemos cuántas veces acertamos. |
| **Controles** | Mismo modelo, mismas tareas, mismo tope de predicciones. El $r$ de {{parecido}} se elige en tareas de ajuste, distintas de las de prueba. |
| **Medida principal** | Fracción de tareas cuyo plan llega a la meta en el mundo real. |
| **Medidas de apoyo** | Predicciones usadas, fusiones falsas, fusiones perdidas. |
| **Repeticiones** | 10 semillas nuevas, distintas de las del piloto, y 100 tareas por semilla. |

::: nota

**Criterio fijado después del piloto y antes del experimento.** En cada nivel de temblor comparamos {{igual}} con el mejor {{parecido}} (elegido en las tareas de ajuste), restando éxitos en las mismas tareas y semillas, con un intervalo^[Intervalo de confianza: rango de valores compatibles con los datos. Lo calculamos remuestreando semillas y tareas muchas veces.] del 95 %.

- **Conviene exigir igualdad** si el intervalo queda completo por encima de $+5$ puntos.

- **Conviene el parecido** si queda completo por debajo de $-5$ puntos.

- **Da lo mismo** si queda completo entre $-5$ y $+5$ puntos.

- **No alcanza para concluir** en cualquier otro caso, y así se informa.

:::

## A complejo: idea 4, con la idea 6 como segunda prueba

**Pregunta.** Cuando el futuro tiene azar y hay recompensa, ¿la mejor regla para juntar futuros repetidos cambia con el temblor del mismo modo que en A simple?

| | |
|---|---|
| **Modelo** | Código de varias preguntas de opción múltiple, entregado como opción marcada, entrenado con entropía cruzada y sorteado al imaginar. **Todo el estado es discreto**: sin memoria continua. |
| **Mundo** | *Resbalón*: cuadrícula con resbalones, monedas y trampas. |
| **Planificador** | **Mapa de futuros por capas**: compara cada sorteo con todos los estados ya dibujados. El árbol Monte Carlo se informa aparte, porque en el piloto no distinguió las reglas. |
| **Lo que comparamos** | {{nada}}, {{igual}} y {{parecido}} ($r=1,2,4$), con los mismos sorteos y las mismas predicciones. |
| **Lo que variamos** | **El temblor**, con los cuatro niveles del piloto (estabilidad cercana a 100, 94, 45 y 11 %). Aparte, el tamaño del código. |
| **Medida principal** | Recompensa perdida por episodio frente a la mejor decisión posible, con 800 predicciones. |
| **Medidas de apoyo** | Fusiones falsas y perdidas, profundidad, fracción de códigos que no corresponden a ningún estado real. |
| **Segunda prueba** | El mismo modelo congelado con la libreta del sueño (idea 6) tras 10.000 sueños, junto a una red de referencia. Si ambas pruebas coinciden, la conclusión no depende de un solo algoritmo. |
| **Repeticiones y criterio** | 10 semillas nuevas. El mismo criterio de A simple, con un margen del 5 % de lo que separa al agente al azar del mejor posible (0,17 de recompensa). |

## En qué orden

1. **A simple en *Llaves*.** Allí se conocen todos los estados y cada error se puede contar.

1. **A simple en *Rompecabezas*.** Comprueba si la regla del hueco también vale con 181.440 estados.

1. **A complejo con el mapa por capas.** Si se repite el patrón, la conclusión ya no depende de que el mundo sea determinista.

1. **A complejo con la libreta.** Es la conexión más directa con sueño-vigilia, junto con el mapa de día y de noche de la idea 3.

La idea 7 queda como extensión: en el piloto, comparar por partes ayudó, pero una red que mira las mismas partes generalizó mejor.
