# Notas de A10

## Qué se buscó en lo que ya conocemos
- **Fichas de papers y lecturas** (`experimentos_a/fichas_papers/`, `busqueda/lectura/fichas/`, `busqueda/direccion_a/`): busqué «umbral», «threshold», «tolera» y «estabil». Los umbrales aparecen fijados a mano o elegidos por tarea. El único caso de umbral que se busca solo es la ficha `2103.02554.md`: usa el método de Brent para tener el máximo de flechas sin pasar de un número de trozos desconectados. **No encontrado:** alguien que prediga, midiendo el código, si conviene igualdad o parecido.
- **Resultados propios:** ver la lista de abajo.

## Qué dicen los datos previos (semillas viejas, sin correr nada nuevo)
- Con azar (`idea4_arbol.csv`, 800 predicciones): la mejor r pasa de 0 (ruido 0,2) a 2 (0,3 y 0,35) y a 4 (0,4).
- Con azar, por tamaño (`idea4_tamano.csv`, 800): con 8 casillas gana «igual»; con 32 y 64, tolerar 1.
- Sin azar (`idea1_barrido.csv`): «igual» y tolerar 1 o 2 se separan solo con pocos datos (3.000 y 6.000 transiciones).

## Qué salió (semillas 20–29)
Cifras en `resultados/final_resumen.csv`; la explicación, en `web/apunte/A10.md`.
- **Con azar:** la apuesta pierde 0,173 ± 0,015 menos que «igual», la fija del piloto. Queda cerca de la mejor en 19 de 20 situaciones.
- **Sin azar:** empate con tolerar 1 (−0,4 ± 1,8 puntos).
- **Todo lo que se probó:** 24 fórmulas en el piloto; en la comparación, una apuesta por familia contra cuatro rivales. Después de ver los resultados (`explorar.py`, exploración): tres versiones de «copiar la mejor del piloto», las 12 fórmulas de cada familia sobre los datos finales y la relación con `falla_siempre`.

## Para otras ideas
- **Con azar, la tolerancia automática de siempre (un paso, λ = 10) quedó en pie sin reajustarla.** Sirve tal cual para la tercera regla del experimento definitivo en ese caso.
- **Sin azar, el rival a vencer es tolerar 1, no «igual».** Superar solo a «igual» dice poco.
- **La mejor regla fija depende de la mezcla de situaciones.** En el piloto con azar fue «igual»; en la comparación, tolerar 1. Conviene informar también la mejor elegida mirando los resultados.
- **Un control barato:** copiar la regla que ganó en la situación más parecida. Con azar empató con la apuesta (−0,001 ± 0,009).
- **Medir muchos pasos no mejoró con azar.** En los datos finales dio peor que un paso con λ de 3 a 100; con λ = 1 fue algo mejor y con 300, igual. Sin azar, la diferencia entre ambos fue de un punto o menos con λ de 10 en adelante.
- **Con 8 casillas, tolerar es peligroso** aunque haya mucho ruido: el código no alcanza a separar los estados.
- **Velocidad:** fijar un núcleo por proceso (`_fijar` en `correr.py`) evita que JAX se estorbe a sí mismo.
- **Mapas nuevos listos para usar:** `Llaves2` y `Resbalon2` en `situaciones.py`.
