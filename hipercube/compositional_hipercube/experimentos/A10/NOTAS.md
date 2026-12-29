# Notas de A10

## Qué se buscó en lo que ya conocemos
- **Fichas de papers y lecturas** (`experimentos_a/fichas_papers/`, `busqueda/lectura/fichas/`, `busqueda/direccion_a/`): busqué «umbral», «threshold», «tolera» y «estabil». Los umbrales aparecen fijados a mano o elegidos por tarea. El único caso de umbral que se busca solo es la ficha `2103.02554.md`: usa el método de Brent para tener el máximo de flechas sin pasar de un número de trozos desconectados. **No encontrado:** alguien que prediga, midiendo el código, si conviene igualdad o parecido.
- **Resultados propios:** ver la tabla de abajo.

## Qué dicen los datos previos (semillas viejas, sin correr nada nuevo)
- Con azar (`idea4_arbol.csv`, 800 predicciones): la mejor r pasa de 0 (ruido 0,2) a 2 (0,3 y 0,35) y a 4 (0,4).
- Con azar, por tamaño (`idea4_tamano.csv`, 800): con 8 casillas gana «igual»; con 32 y 64, tolerar 1.
- Sin azar (`idea1_barrido.csv`): «igual» y tolerar 1 o 2 se separan solo con pocos datos (3.000 y 6.000 transiciones).
