# Plan de A10: predecir la regla ganadora antes de correr

Versión 1, 29 de diciembre de 2026, escrita **antes de correr nada**. El piloto puede cambiarla; cada cambio queda abajo, en «Cambios», y la versión final se sube antes de la comparación.

## Qué decidiría el resultado
- Si la apuesta pierde menos que usar siempre la misma tolerancia, el temblor y la separación explican cuándo conviene «igual» y cuándo «parecido».
- Si empata, basta una tolerancia fija y medir el código no aporta.
- Si pierde, nuestra explicación de por qué gana cada regla está mal o incompleta.

## Qué ya se sabía
La función `tolerancia` de la idea 8 ya elige una tolerancia midiendo el código. En la idea 9 perdió 0,530 contra 0,577 de «tolerar 2» (`experimentos_a/resultados/idea9_final.csv`), pero en cuatro situaciones de un solo mapa, y se ajustó mirando ese mismo mapa. Aquí se prueba como **predicción**: apuestas escritas antes, y situaciones que no se usaron para ajustar.

## Las tres variantes pensadas
1. **Un paso** (la que ya existe): temblor entre dos fotos del mismo momento, o entre lo predicho y lo visto a un paso.
2. **Muchos pasos**: el temblor después de imaginar varios pasos. Sin azar: imaginar un paseo real y comparar con lo que se vio. Con azar: dos imaginaciones que parten de dos fotos del mismo momento, con las mismas acciones y la misma suerte.
3. **Fórmula con un solo número ajustado**: apostar por la r que minimiza `P(temblor > r) + λ · P(separación <= r)`, con λ elegida en el piloto (hoy vale 10, puesta a mano).

El piloto elige **una** combinación (temblor de un paso o de muchos, y λ) por mundo. Esa sola compite.

## Situaciones
Cambian la cantidad de datos, el ruido, el tamaño del código y el mundo. Dos familias, que se informan por separado porque se miden distinto:
- **Sin azar** (*Llaves* y *Rompecabezas*): metas alcanzadas.
- **Con azar** (*Resbalón*): recompensa perdida por episodio frente a la mejor decisión.

La comparación incluye situaciones **que el piloto no vio**, entre ellas un mapa nuevo de cada mundo. El número final se fija con el tiempo que mida el piloto, para no pasar de 8 horas.

## Reglas que se corren
`r` = 0 («igual»), 1, 2, 3 y 4, todas con el mismo modelo, las mismas tareas y el mismo tope de predicciones. La apuesta es siempre una de las cinco, así que no hace esfuerzo extra al planificar. La comparación con la meta queda en «igual».

## Contra qué se compara
1. Apostar siempre por «igual».
2. **Apostar siempre por la misma tolerancia, la mejor del piloto.** Es el rival principal.
3. La mejor tolerancia fija de la propia comparación, elegida mirando los resultados (el rival más duro).
4. Elegir al azar entre las cinco.
Como referencia, la mejor regla de cada situación.

## Orden de los pasos
1. Entrenar los modelos de las semillas 20–29 y medir su código (`medidas.csv`).
2. Escribir `apuestas.csv` y **subirlo a la rama**.
3. Recién entonces planificar.

## Medida principal y criterio
Diferencia entre seguir la apuesta y el rival 2, promediada sobre las situaciones dentro de cada semilla, con 10 semillas e intervalo t. Son dos comparaciones, una por familia, así que cada intervalo es del 97,5 %.
- **La apuesta sirve** en una familia si su intervalo queda completo a favor.
- También se informa cuántas situaciones acierta: aquellas en que, en promedio, pierde a lo sumo 2 puntos (sin azar) o 0,05 de recompensa (con azar) frente a la mejor regla. El mismo criterio se aplica a los rivales.

## Predicción
Con azar, la apuesta gana al rival 2. Sin azar esperamos un empate: en los datos previos «igual» y «tolerar 1» casi no se separan.

## Cuándo se abandona
Si no supera al rival 2 en ninguna de las dos familias, la idea se cierra como `no ayudó`, con su explicación.

## Semillas
0–4 para el piloto, 20–29 para la comparación. 100–149 no se tocan.

## Cambios
**Versión 2, 29 de diciembre, con el piloto terminado (semillas 0–4, 21 situaciones, 105 modelos) y antes de entrenar ningún modelo de las semillas 20–29.** Todo lo de arriba sigue en pie; esto lo completa.

- **Apuesta elegida, sin azar:** temblor de muchos pasos y λ = 30. **Con azar:** temblor de un paso y λ = 10, que es la fórmula que ya existía. Se probaron 12 combinaciones por familia (2 temblores × 6 λ); la tabla está en `resultados/piloto_ajuste.txt`.
- **Rival principal** (la mejor fija del piloto): tolerar 1 sin azar, «igual» con azar.
- **Situaciones finales:** 34, en `situaciones.py` (`FINAL`): 14 sin azar y 20 con azar; 19 no estuvieron en el piloto. Se informan juntas (medida principal) y separadas en vistas y nuevas (exploración). La mezcla la elegimos nosotros: con otra, la mejor fija podría ser otra. Por eso se informa también la mejor fija mirando los resultados.
- **Mapas nuevos:** `llaves2` y `resbalon2`, con las mismas piezas y otra distribución.
- **Predicción más precisa.** Con azar, la apuesta gana: en el piloto perdió 0,81 contra 0,94 de «igual», y sigue ganando al dejar fuera una situación (+0,18). Sin azar, empate: ganó por 0,5 puntos con la fórmula ajustada ahí mismo, y perdió por 0,7 al dejar fuera una situación.
- **Lo que mide de más.** Sin azar, el temblor de muchos pasos usa 500 paseos reales de 10 pasos que el modelo no vio al entrenar. La apuesta es un pronóstico y no compite por datos, pero es un costo.
- **Diagnóstico aparte** (`falla_siempre`), por un hallazgo del piloto de C1: qué parte de los pares código-acción vistos 3 veces o más falla siempre. No entra en la apuesta. Es exploración.
- **Tiempo:** unas 4 horas para la comparación.
- **Arreglo técnico:** un núcleo por proceso, porque JAX abría cuatro hilos en cada uno y se estorbaban.
