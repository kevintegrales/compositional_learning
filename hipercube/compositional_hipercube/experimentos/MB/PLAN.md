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
