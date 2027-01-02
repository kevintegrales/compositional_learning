# Modelos de imágenes que sueñan: resultados

Comparación con semillas 20–25 (Escondite 4 pasos y Collage) y 20–24 (los otros tres mundos de Escondite). El plan permitía hasta la 29; se acabó el tiempo. Sin corridas fallidas. Explicación completa: `pdf/imagenes.pdf`.

| Regla de PLAN.md | Resultado |
|---|---|
| Escondite: la noche iguala a 64 recorridos en 3 de 4 mundos y gana a 2.000 recorridos reales | **Se cumple en 4 de 4**: +4 a +10 puntos frente a 64 |
| Escondite: clasificar gana a las ramas en 2 de 4 | **No se cumple en ninguno.** Las ramas ganan en distancia en los 4. La pieza 3 se suelta: pasa a `100100` |
| Collage: mezclar gana a repasar en 2 de 3 cantidades de datos | **Se cumple en 3 de 3**: +8 a +10 puntos al completar |
| Collage: mezclar gana a soñar recuerdos enteros | **Se cumple en 3 de 3**: +6 a +8 puntos al completar |
| Collage: el ruido (pieza 1) gana en 2 de 3 | **No se cumple**: gana solo sin límite de datos (+3,5) |

Exploratorio, visto después de mirar los datos: la noche rinde más cuando cada mitad del código guarda una figura. El ruido ayuda a eso, pero no siempre lo logra. Es la próxima prueba.

Rehacer el PDF: `python3 tablas.py; python3 figura.py; cd pdf; python3 armar.py; pdflatex imagenes` (dos veces).

## Segunda vuelta: que cada parte guarde una sola figura

Semillas 20–29 completas, sin corridas fallidas. Análisis: `tablas3.py` y `figura3.py`.

| Regla de PLAN2.md | Resultado |
|---|---|
| 1. Las dos ayudas separan mejor que nada | **No se cumple** (0 de 3). Cambia demasiado entre semillas: +24±43, +3±27, −6±15 |
| 2. Mejoran «completa» tras soñar mezclas | **Se cumple** (2 de 3): +7,2±3,7 con 800 y +2,7±2,2 con 3.000 |
| 3. La pieza 1 gana con las dos ayudas | **No se cumple** (0 de 3). La pieza 1 se suelta: Collage pasa a `000100` |
| 4. Soñar mezclas gana a repasar | **Se cumple** (3 de 3): +13,2, +9,9 y +8,5 |

Exploratorio: separar y completar van juntos (correlación 0,87 a 0,92 dentro de la misma receta; no prueba causa). El ruido solo sube «separa» entre 32 y 45 puntos, pero «completa» apenas 1 o 2. La ayuda que trabaja es el reparto. Descartar malos sueños no sirve.

**Novedad.** `101100`: nadie encontrado en imágenes; pierde 1–3 puntos en tres mundos de Escondite y 7 con pocos ejemplos. `100100`: existe en imágenes, nadie encontrado que sueñe con ella. `000100`: ya la usan soñando DIAMOND, DDVI y MyGO. Detalle en `pdf/novedad.tex`. La dirección final la elige el autor.

Rehacer: `python3 tablas.py; python3 tablas3.py; python3 figura.py; python3 figura3.py; cd pdf; python3 armar.py; pdflatex imagenes` (dos veces).

## Tercera vuelta: el ruido en Escondite con pocos ejemplos

Semillas 20–29 completas, sin fallos. Análisis: `tablas4.py`. Regla de PLAN3.md: **no se cumple** (0 de 3). Con ruido menos sin ruido, en «atrapa»: +5,4±7,5 con 500 ejemplos, +2,2±3,9 con 2.000 y −3,2±1,9 con 10.000. La pieza 1 se suelta también en Escondite: queda `000100`. La pista de 18 puntos valía solo para la versión que clasifica.

Control: sin ruido, la noche gana a 64 recorridos en las 3 cantidades, y a 256 con 500 y 2.000 ejemplos.
