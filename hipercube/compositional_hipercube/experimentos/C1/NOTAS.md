# Notas de C1

## Lo que ya conocíamos
- `modelo_simple.py` y `modelo_complejo.py` difieren en mucho más que las piezas: codificador, tamaño del código, red, pasos y forma de sortear. No sirven para comparar una pieza.
- **DCWM** (2503.00653, `extraccion/scannell2025dcwm.json`) es lo más parecido a un banco entre las fichas que miré: cambia pérdida, sorteo y forma del código en un mismo método (figuras 3, 4 y 9). Su ficha avisa que la versión con opciones marcadas (figura 4) solo cambia lo que reciben la recompensa y la política, porque al dárselas a la dinámica «el entrenamiento no aprendía» (§5.2). En nuestro banco la dinámica también las recibe.
- No busqué papers nuevos: C1 es una herramienta.

## Decisiones, con su motivo
- **Capacidad sin redondeo = ruido uniforme** de ancho igual a la separación entre L niveles. El valor cabe en un rango de 2 y el ruido mide 2/(L−1): el canal deja pasar a lo sumo log2(L) bits, lo mismo que L niveles. El ruido también está al imaginar; si no, el límite sería solo de entrenamiento.
- **Opción marcada y número con el mismo tamaño.** El número se repite L veces y se divide por √L. No agrega información y las dos redes tienen los mismos parámetros. Es la salida al problema que anuncia B1.
- **Las dos pérdidas usan la misma salida** de d×L números: la regresión los suma, la clasificación los toma como probabilidades.
- **Modos = mezcla de M alternativas** (8 al final) sobre el código completo. Con una sola, la fórmula se vuelve exactamente el error cuadrático o la entropía cruzada. Dentro de la alternativa sorteada se toma el nivel más probable de cada casilla.
- **Sin modos se pide una predicción por acción** y no tres: serían tres copias. Con el mismo presupuesto, esos modelos buscan más hondo.
- **La pieza 6 se apaga con «nada»** por defecto; `tolerancia=` da «parecido».
- **La recompensa** se aprende igual en las 24 (clasificando entre sus valores): no es parte de ninguna pieza.

## Cambios durante el piloto (semillas 0 y 1)
| Qué | Antes | Después | Por qué |
|---|---|---|---|
| Tamaño del código | 16 casillas | 32 | con 16 y redondeo, mirar dos veces el mismo estado daba el mismo código en 0,20–0,30 de los casos |
| Castigo por quedar cerca del borde entre niveles | 1 desde el inicio | 0 en la primera mitad y 10 en la segunda | subió esa cifra a 0,97 (semilla 0) |
| Ancho de la dinámica | 512 | 256 | más rápida, y la distancia a lo real a un paso bajó de 0,188 a 0,071 (`111111`, semilla 0) |
| Alternativas | 4 | 8 | segunda ronda, abajo |
| Pasos del codificador | 6.000 | 16.000 | segunda ronda, abajo |
| Pasos de la dinámica | 6.000 | 12.000 | ver abajo |

Se probaron 14 configuraciones del codificador y 4 de la dinámica con las semillas 0 y 1, más las rondas de abajo, siempre con semillas 0–4. Los ajustes se eligieron mirando `111111`, así que pueden favorecerla. Hay que tenerlo presente en C2.

### El primer piloto falló, y enseña algo
Con 6.000 pasos, A simple alcanzaba 40 % y 48 % de las metas en dos de cinco semillas (el original, 98 % y 100 %), aunque el modelo acertaba más del 99 % de los pasos (`resultados/repetir_piloto_v1.csv`).
- **Causa.** En la semilla 1, la acción «usar palanca» se equivocaba en **un nivel de una casilla** en 20 estados. Desde ese código la búsqueda armaba una copia entera del mapa: casi todos los nodos eran repetidos y se acababa el presupuesto.
- **Sospechas que descarté:** que la tolerancia al comparar con la meta confundiera estados (ninguno tiene un vecino a 2 niveles o menos), que el castigo de borde fuera la causa (con otros dos valores siguió fallando la semilla 1) y que el original corrigiera mejor los códigos movidos (corrige lo mismo, cerca de 0,4).
- **Arreglo.** 12.000 pasos, como A complejo: el error desaparece en las dos semillas probadas y vuelven al 100 %. También funcionó duplicar el ancho, pero en *Resbalón* eso empeoraba.

### Segunda ronda
Con lo anterior A simple se repite, pero A complejo quedaba 0,15 peor en costo con identidad (`resultados/repetir_piloto_v2.csv`). Probé cuatro cambios con las semillas 1, 2 y 4; costo medio con identidad:

| Cambio | Costo | Código estable |
|---|---|---|
| ninguno | 0,63 | 0,85 |
| 8 alternativas | 0,50 | 0,85 |
| 16.000 pasos del codificador | 0,53 | 0,97 |
| 400.000 transiciones | 0,55 | 0,85 |
| castigo de borde 30 y 16.000 pasos | 0,55 | 0,97 |

Con tres semillas esas diferencias pueden ser suerte. Me quedé con los dos primeros cambios juntos: uno baja el costo y el otro vuelve estable el código. **No se ajusta nada más.**

### El examen encontró una perilla que no hacía nada
La primera vez salieron 22 de 24. En `001100` y `101100` (clasificar sin redondear, con varias alternativas) la pieza 4 estaba prendida pero la mezcla ponía todo el peso en una alternativa: era el mismo modelo que sin la pieza.
- **Causa.** Repartía cada número entre sus dos casilleros vecinos, que es lo habitual. Con la mezcla, eso la llevaba a quedarse con una sola alternativa.
- **Arreglo.** Sortear uno de los dos casilleros; en promedio es el mismo número. La distancia a un paso bajó de 0,187 a 0,082 en `101100` (piloto corto, semilla 0). Suavizar la mezcla (dos valores) no sirvió. Tomar el casillero más cercano también funcionaba (0,072), pero cambia el número en promedio.
- **Alcance.** Solo cambian las cuatro combinaciones con clasificación y sin redondeo. En `111110`, `100010` y `000100` volví a entrenar y salieron idénticos bit a bit, así que la comparación con los originales, hecha antes, sigue valiendo.

### Resultado final de las pruebas 1 a 3 (semillas 0–4, con el arreglo)
- Examen: 24 de 24 en cinco semillas. Son 80 modelos distintos, no 120: la pieza 6 no cambia el modelo. Mide poco (ver «Tras la revisión»).
- Los 48 pares, con cinco semillas, cambian lo previsto, salvo pérdida sin redondeo (ver abajo). «Modos» suma 3.840 parámetros.
- Entrenan 160 de 160 modelos distintos (240 filas en `cubo.csv`). El peor caso predice un paso con 0,38 de la distancia de «no me moví» (`100010`, semilla 2, con azar).
- Los costos de `cubo.csv` son de semillas de ajuste: no sirven para concluir qué pieza ayuda.

### Tras la revisión escéptica
Comprobé los seis puntos con los modelos ya guardados, sin entrenar nada; los seis se confirman.
- **El examen ve que la perilla está conectada, no que la pieza funcione.** Con pesos al azar en la dinámica acierta 24 de 24 (semillas 0 y 1; la revisión, 23 en la 30). Geometría, pérdida e identidad se leen de funciones armadas con la etiqueta. Para identidad es lo natural, porque vive en el planificador. Cambiando la dinámica por la de la otra pérdida acierta 22 y 17, y los errores son en modos o redondeo.
- **Un matiz:** con la dinámica entrenada con «modos» al revés, la revisión obtuvo 24 de 24. A mí me da 19 y 20: a veces lo nota, pero no se puede contar con eso.
- **Pérdida sin redondeo:** en 4 de sus 12 pares cambia también el objetivo, por el sorteo entre casilleros. La huella se toma antes del sorteo y no lo ve.
- **A simple con «nada»:** el mapa real da las mismas metas en las diez semillas. No cuenta como repetición.
- **A complejo:** el error a un paso es 0,076 contra 0,035, peor en las diez semillas. No sé la causa.
- **Capacidad:** el límite es de 32 × 3 = 96 bits y hay 236 estados. Con redondeo, `111110` usa en promedio 1,6 y 1,7 niveles por casilla (semillas 0 y 1), y de 32 casillas, 19 y 15 no cambian nunca.

**Pendiente en el código (no se tocó):**
1. `examen.py`: medir también lo aprendido, por ejemplo el error a un paso y el peso de cada alternativa, y rechazar un modelo sin entrenar. Corregir su descripción.
2. `banco.py`: tomar una huella del objetivo después del sorteo, para que `solo_lo_suyo.csv` lo muestre.
3. `banco.py`, `revisar()`: los mensajes dicen que las otras 40 son imposibles. La rúbrica solo las llama dudosas.
4. Para C2: decidir si capacidad se estudia con menos casillas o menos niveles, para que el límite se sienta.

## Para otras ideas
- **A10, A11, S1, S5 y S9: el acierto a un paso no predice si «igual» funciona.** Con 99,4 % de pasos exactos, la búsqueda bajó al 40 %. Importa si algún error es *sistemático*, porque desde ahí nacen copias del mapa. Conviene medir, desde el código limpio de cada estado y con cada acción, si la predicción es exacta.
- **B, C y H: una pieza prendida puede no hacer nada, y la pérdida no avisa.** `examen.py` descubrió un caso extremo, pero no basta: no nota una pieza que casi no actúa ni un modelo sin entrenar. Hay que medir además el efecto de la pieza, como el error a un paso con y sin ella.
- **C2: la perilla de capacidad casi no aprieta** (96 bits para 236 estados). Que no cambie nada no probaría que la pieza no importa.
- **C2 y C3: los ajustes se eligieron mirando `111111`** y pueden favorecerla. Las piezas 1 y 5 también cambian el codificador.
- **Todas: comparar banco contra banco.** Con identidad, el banco es 0,115 peor en costo que A complejo original (27 % más), en las diez semillas.
