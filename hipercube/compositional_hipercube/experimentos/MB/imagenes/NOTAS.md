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
