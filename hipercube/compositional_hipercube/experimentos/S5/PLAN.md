# S5 · Botar los sueños malos. Plan

29 de diciembre de 2026. Escrito con el piloto a la vista (semillas 0–2) y **antes de correr las semillas 20–29**.

## Qué decidiría el resultado
Si reconocer un lugar conocido sirve para saber qué sueño creer. La regla de la noche del experimento central («se guarda solo si cae en un lugar conocido») supone que sí.

## Qué cambia: el filtro
| Filtro | Qué sueño se guarda |
|---|---|
| ninguno | todos |
| igual | el que cae en un lugar ya anotado |
| cerca | el que cae a r o menos de uno anotado; r lo elige sola la experiencia (tolerancia automática de A8 y A9) |
| voto | el que tres dinámicas predicen igual (mapa) o que las otras dos creen posible (libreta) |
| confianza (solo libreta) | el que el propio modelo cree probable. No gasta nada extra; separa «tres modelos» de «botar lo improbable» |
| azar | **control**: la misma fracción que cada filtro, al azar |
| oráculo | techo: solo los verdaderos |

La **pega** se separa del filtro: si hay un lugar conocido a r o menos, el sueño se une a él en vez de abrir uno nuevo. La tolerancia automática del experimento central filtra y pega a la vez; sin separarlos no se sabe cuál de las dos ayuda.

De día y al decidir la regla es siempre «igual». Así solo se mueve la noche.

## Dónde
- **Mapa** (*Llaves*, A simple, como A3): 200, 400, 800 y 1.600 paseos; el modelo se entrena con esos mismos. Noche de 3.000 predicciones como máximo. 100 metas. Aparte, un mapa de 800 paseos con modelos que vieron 200, 400, 800 o 1.600: cambia la calidad del modelo y no la del mapa.
- **Libreta** (*Resbalón*, A complejo, como A6): ruido 0,3; modelos con 1.500, 5.000 y 200.000 pasos; 5 episodios de día; 10.000 predicciones.

## Mismo esfuerzo
Todas las noches gastan las mismas predicciones; un sueño botado también se paga. El voto entrena tres dinámicas en vez de una: se informa además `voto pagado`, que gasta tres predicciones por sueño. El entrenamiento extra no se iguala, y se dice.
**Despierto:** en el mapa, las mismas predicciones al buscar cada camino, con el tope por meta ajustado para que las 100 metas gasten de verdad ese total (forma de S1, con una búsqueda más simple que la suya). En la libreta, las mismas correcciones con recuerdos reales. En la libreta solo se eligen acciones ya corregidas (también de S1).

## Las cuatro comparaciones que deciden
| | Filtro menos su control al azar | Dónde | Margen |
|---|---|---|---|
| D1 | cerca + pegar | mapa, promedio de los cuatro niveles de paseos, 3.000 | 5 puntos |
| D2 | igual | ídem | 5 puntos |
| D3 | igual | libreta, promedio de los tres modelos, 10.000 | 0,2 |
| D4 | voto | ídem | 0,2 |

Los márgenes son los de `91_experimento_central.md` y S1. Se resta dentro de la semilla; intervalo t del 95 %. Como son cuatro, se exige además que el intervalo del 98,75 % no toque el cero.
**Gana** quien tenga el intervalo del 95 % completo más allá del margen. **Empate** si queda completo dentro. Si no, «no alcanza para concluir».
Todo lo demás es exploración: noches de 9.000 y de otros tamaños, cada nivel por separado, la calidad del modelo, la pega y el oráculo.

## Predicción
- D1: en contra del filtro o empate (piloto: −4 ± 5). D2: empate. D3: el filtro pierde con claridad (piloto: −1,3). D4: gana el voto (piloto: +1,2).
- La ficha esperaba filtrar mucho al comienzo y menos después. **El piloto apunta a lo contrario**: con poca experiencia, botar lo desconocido bota los descubrimientos.

## Corrida
Semillas 20–29. `python3 mapa.py final 20 30` y `python3 libreta.py final 20 30`. Los despiertos del mapa se corren solo con 3.000 predicciones, porque son lentos; su versión final se probó en 1 o 2 semillas del piloto (`mapa_piloto_despierto.csv`).

## Cuándo se abandona
La ficha dice: si botar al azar rinde lo mismo. Se aplica a cada filtro por separado. La idea tiene fruto 3: se informa, no se cierra sin el autor.

## Qué se cambió en el piloto (semillas 0–2)
1. Primera versión: la tolerancia automática unía y filtraba a la vez y parecía un buen filtro. Con la pega aparte, lo que ayudaba era la pega.
2. En la libreta, una acción nunca corregida valía 0 y parecía buena. Ahora solo compiten las ya corregidas. Hay tres repeticiones por semilla, con distinta suerte.
3. Se agregó `confianza`. El despierto gasta ahora de verdad el total.

Se corre una vez. Nada se cambia después de ver las semillas 20–29.
