---
titulo: Lo mínimo para entender las ideas
---


## Cómo imagina un modelo de mundo

El modelo tiene dos partes. Un *codificador* convierte lo que se ve en una lista corta de números, el **código**. Una *dinámica* recibe el código y una acción, y predice el código siguiente. Repitiendo la segunda parte se imaginan muchos pasos seguidos. Un ejemplo temprano y muy claro es *World Models* (Ha y Schmidhuber, 2018): su agente llega a entrenarse «en sueños», dentro del juego que él mismo aprendió a imaginar.

![Un modelo de mundo y el lugar exacto de nuestra pregunta.](figuras/modelo.svg)

## Dos formas de escribir un código

Para poder decir «es el mismo código», el código debe ser **discreto**: tener un número finito de valores posibles. Usaremos dos formas.

![Izquierda: redondeo por niveles (FSQ, Mentzer et al., 2023). Derecha: variables categóricas, como las de DreamerV2 (Hafner et al., 2021), que usa 32 preguntas de 32 opciones.](figuras/codigos.svg)

La diferencia entre **A simple** y **A complejo** está en qué piezas de la discretización están encendidas. La pieza 6 es la única que cambia:

| | Pieza | Pregunta | A simple | A complejo |
|---|---|---|---|---|
| **1** | Capacidad | ¿El código es compacto? | 1 | 1 |
| **2** | Geometría | ¿Se entrega como opción marcada (*one-hot*^[*One-hot*: vector lleno de ceros con un solo uno, en la posición de la opción elegida. Así ninguna opción queda «más cerca» de otra.]) y no como número? | 0 | 1 |
| **3** | Pérdida | ¿Aprende clasificando (entropía cruzada^[Entropía cruzada: castigo que crece cuando el modelo le dio poca probabilidad a la opción correcta. Sirve para elegir entre opciones, no para estimar cantidades.]) y no acercándose a un número? | 0 | 1 |
| **4** | Modos | ¿Conserva varios futuros posibles? | 0 | 1 |
| **5** | Redondeo | ¿Lo que avanza cae siempre en un código válido? | 1 | 1 |
| **6** | Identidad | ¿El algoritmo comprueba si dos códigos son iguales? | **0 → 1** | **0 → 1** |

A simple es determinista: cada acción tiene un solo resultado, y la tarea es llegar a una meta. A complejo admite azar: el modelo sortea entre varios futuros, y la tarea es juntar recompensa. En los términos de la pieza 6, {{nada}} y {{parecido}} valen 0; solo {{igual}} vale 1.

## Los dos errores que importan

Toda regla para reconocer estados puede fallar de dos maneras. Aflojar la perilla reduce un error y aumenta el otro.

![Los dos errores. {{igual}} no junta códigos distintos, pero depende de que cada estado reciba siempre el mismo código. {{parecido}} perdona pequeñas variaciones, pero puede confundir estados.](figuras/errores.svg)

De ahí sale nuestra **hipótesis general**: {{igual}} debería convenir cuando los códigos son estables, y {{parecido}} cuando el ruido o los errores del modelo los hacen variar. No lo damos por cierto: es lo que los experimentos deben confirmar o desmentir.

## El tamaño del código puede decidirlo todo

Si el código tiene muchas casillas, basta que falle una para que dos estados iguales dejen de coincidir. Hay evidencia directa de esto en el área de exploración: en *#Exploration*, un agente que cuenta códigos tiende a mejorar al afinar el código hasta 256 bits y se desploma con 512, cuando casi todo le parece nuevo.

![Izquierda: datos de Tang et al. (2017), suplemento, tabla 5 (Frostbite, 50 millones de pasos). Derecha: cálculo nuestro, $p^n$, suponiendo que las casillas fallan de forma independiente.](figuras/tamano.svg)

Otro dato en la misma línea: un agente que anotaba lo que veía se reencontró con estados exactamente iguales entre un 10 % y un 60 % de las veces en cinco juegos de Atari, pero menos de un 0,1 % en un mundo 3D (Blundell et al., 2016, §4.1 y §4.2). Por eso los dos diseños finales varían el tamaño del código, y la idea 7 busca una salida si la igualdad completa deja de aparecer.

::: nota

**Un aviso para A complejo.** En DreamerV2 el estado no es solo el código discreto $z$: también incluye una memoria continua $h$ con el resumen de lo ocurrido. Dos momentos con el mismo $z$ pueden tener distinto $h$, así que compararlos por $z$ sería una fusión falsa encubierta. Para probar la pieza 6 de verdad, **todo el estado debe ser discreto**. Es una decisión de diseño que tomamos desde el comienzo.

:::
