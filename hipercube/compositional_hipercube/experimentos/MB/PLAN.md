# MB · Seis modelos base: plan de pruebas

Pedido del autor (31-12-2026): dos modelos por cada dominio en verde del informe y pruebas para ver en qué dirección avanzar. La descripción está en `pdf/modelos_base.pdf`.

**Qué decide.** Cuál de los seis modelos conviene desarrollar. No declara que uno sea bueno en problemas reales.

**Reglas.** Se ajusta con semillas 0–4 y se compara con 20–29. Las 100–149 no se tocan. Cada rival usa los mismos datos y el mismo entrenamiento, y pierde una pieza. Se informa la diferencia dentro de la misma semilla con intervalo del 95 % (t, 10 semillas). Todo cambio del piloto se anota en `NOTAS.md`.

| Modelo | Mundo | Medida principal | Rivales (pieza que cambia) | Predicción |
|---|---|---|---|---|
| 1 Escondite `101100` | Pelota en imagen 16×16, 3 desvíos ocultos; hay zonas imposibles | Distancia entre la nube imaginada y la real (Wasserstein, menos es mejor). Además: % en zonas imposibles | `100100` ramas con distancia (3); `101000` promedio del histograma (4); `001100` sin ruido (1) | Gana claro a `101000`; empata o gana por poco a `100100` |
| 2 Enfoque `100100` | Caras de 16×16 dibujadas por regla; se ve la mitad de arriba | Distancia entre las bocas generadas y las reales (energía, menos es mejor). Además: % bien formadas | «adulto»: poco ruido fijo (misma combinación); `000100` sin ruido (1); `100000` una sola respuesta (4) | Gana a `100000`; contra «adulto» no sé |
| 3 Recetas `101011` | Torre de Hanói con 4 discos, en fotos con ruido | % de metas alcanzadas con presupuesto fijo de predicciones | `101010` sin comparar códigos (6); `100011` entrena con distancia (3); sin noche | La 6 es decisiva; la noche ayuda algo; la 3 empata |
| 4 Contar `101111` | Palabras de número con frecuencia decreciente y algo de error | Aciertos en «¿cuántos hay?» promediados sobre la cantidad de datos, con igual número de programas evaluados | `101110` sin cajón (6); `111111` vectores libres (2); propuestas al azar; sin noche | El cajón ayuda; la 2 empata |
| 5 Balbuceo `110111` | Boca simulada de 3 medidas donde gestos distintos suenan igual | Error del sonido al imitar vocales de adulto | `110011` una apuesta (4); `110110` sin libreta (6); libreta sola | Varias apuestas ganan a una; la libreta sola puede bastar |
| 6 Primeras palabras `110111` | 4 palabras inventadas de 3 sílabas, sin pausas y con ruido | F1 del vocabulario hallado | `110011` una apuesta y sorpresa (4); `110110` compara por parecido (6); `111111` clasifica (3) | No sé si varias apuestas ganan a una |

**Cuándo se considera prometedor.** (a) Resuelve su mundo; (b) la pieza que lo distingue mejora la medida principal con un intervalo que excluye el cero; (c) no hay un pariente que ya haga lo mismo. Un modelo que cumple (a) pero no (b) se informa como «funciona, pero no por su combinación».

**Se abandona** una versión si en el piloto no supera al azar después de tres ajustes.

**Cambios del piloto** (antes de comparar): ver la tabla de `NOTAS.md`. Medida principal: ruido 0,35 en Primeras palabras y 100 intentos en Balbuceo. En Recetas se agregan «intuición» y su rival despierto.

**Límites sabidos.** Son 6 modelos y unas 20 comparaciones: alguna saldrá por suerte. Los mundos los diseñé yo junto con los modelos, así que pueden favorecerlos.

## Segunda vuelta (escrita después de ver la primera y antes de correrla)

Con semillas 30–39, solo para los dos modelos que mejor salieron. Es exploratoria: la motivó lo que vimos.

- **Recetas:** ¿se repite que la noche de intuición gana a buscar sin ella y al despierto con el mismo esfuerzo? ¿La identidad sigue haciendo falta cuando ya hay intuición (`101010_intuicion`: no recuerda por dónde pasó y acepta una meta parecida)?
- **Contar:** ¿qué enseña la noche, los sueños inventados o el repaso del cajón? Versiones «solo sueños» y «solo repaso».

## Noche del 31-12-2026: mundos más complejos (escrito antes de comparar)

Pedido del autor: «Prueba los modelos en mundos mas complejos. Dejalos durante esta noche corriendo». Ajuste con la semilla 0 y 1; comparación con 20–29, que en estos mundos no se han visto. Código en `d1…d6`, cola en `noche.py` (tope 7,5 h, cada corrida menos de 2,5 h).

| Modelo | Qué se complica | Medida | Pregunta |
|---|---|---|---|
| 3 Recetas | Hanói de 5, 6 y 7 discos (243, 729 y 2.187 posiciones), 6 discos con fotos más ruidosas (0,35) y rompecabezas de 8 piezas (181.440). Siempre 800 predicciones. 20 % de las posiciones nunca se usan como meta en la noche | % de metas alcanzadas; aparte, metas reservadas | ¿La noche sigue sirviendo al crecer el mundo y con metas nuevas? ¿Clasificar sigue haciendo falta? ¿«Idéntico» gana a «parecido» con ruido? ¿Alternar 3 o 10 noches gana a una larga? |
| 4 Contar | 10, 20 y 30 palabras; recursiones de la forma «lo que digo para n−a, más b» (9, 36 y 64 posibles, una enseña a contar); 25 % de error al oír | Aciertos promedio en 120 días | ¿Sigue ganando la red? ¿A quien propone al azar con igual cantidad de programas (300 más por día)? ¿El repaso ayuda o estorba? |
| 6 Primeras palabras | 20 sílabas que se comparten entre 12 palabras de 2 a 4 sílabas, unas mucho más frecuentes; ruido 0,2 y 0,3 | F1 del vocabulario | ¿Varias apuestas ganan a una y a clasificar? |
| 5 Balbuceo | Boca de 6 medidas, sonido de 3, 1.000 gestos, 10 vocales; oído con ruido 0,02 y 0,08 | Error a 300 intentos | ¿La red gana a la libreta sola cuando no alcanza a probar todo? |
| 1 Escondite | Pelota en dos dimensiones, desvíos a cuatro esquinas según la pantalla; 3 y 6 pasos ocultos | Distancia entre nubes | ¿Clasificar gana a ramas con distancia? |
| 2 Enfoque | Caras de 24×24, ocho bocas, cuatro cejas; con datos sin límite y con 600 ejemplos | Energía | ¿Partir borroso gana a nítido, y al orden inverso? |

**Rivales nuevos de Recetas.** `cuanto_falta`: con los mismos caminos imaginados aprende cuántos pasos faltan, y busca con camino más lo que falta; con distancia (`100011_cuanto_falta`) es una versión simple de DeepCubeAI (Agostinelli y Soltani, 2024), no una reproducción. `vivido`: aprende de caminatas reales al azar, con igual cantidad de pasos. `despierto`: busca más, con las predicciones que costó dormir.

**Decisión.** Recetas sigue siendo la recomendada solo si, en al menos tres de los cinco mundos, (a) la noche gana a buscar de día y (b) clasificar gana a entrenar con distancia, ambas con la misma noche. Si (b) falla, lo que queda es DeepCubeAI con otro nombre. Intervalos del 95 % por semilla; son más de 40 comparaciones, así que se mira el patrón y no un resultado suelto.

**Orden de la cola.** Tres semillas de los seis modelos, después el resto. Si no alcanza, se informa con las que haya.
