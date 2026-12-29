# S1 · Notas

## Qué se buscó en lo que ya conocemos (antes de programar)
- `sueno_vigilia/cruce/cmo.csv`: de 341 comparaciones con y sin sueño, 279 llevan `actualizaciones_no_igualadas`. Recontado: coincide.
- **van Hasselt, Hessel y Aslanides, 2019** (`hasselt2019parametric`, ya en el corpus) es lo más cercano a la libreta: compara soñar con repasar igualando las actualizaciones. Hacia adelante escalan parecido (figura 1, §2). En la versión en tabla, soñar aprende más lento al principio y alcanza lo mismo tras 2.000 episodios (figura 2, §3). Solo hay figuras, sin cifras. **Esto sale de nuestra ficha; no releímos el paper**: la red no deja abrir arXiv ni NeurIPS.
- **Clavera et al., 2020** (`clavera2020maac`) compara usar el modelo al actuar con aprender de lo imaginado: parecidos en la mayoría de las tareas (tabla 1, §5.4). No dice que iguale el cómputo.
- No encontramos en el corpus un trabajo que iguale las predicciones de un mapa soñado con las de decidir. «No encontrado» no es «no existe».

## Resultado, con semillas 20–29 (`python3 analizar.py final`)
| | Diferencia | Regla escrita antes |
|---|---|---|
| D1 mapa: sueño − despierto, 100 metas gastan P | +5,1 ± 1,5 puntos, 10/10 semillas | no alcanza (margen 5) |
| D2 libreta: sueño − repaso, 500 y 2.000 datos | +1,01 ± 0,27, 10/10 | gana el sueño (margen 0,2) |
| D3 libreta: sueño − repaso que además piensa | +0,34 ± 0,17, 9/10 | no alcanza |

Exploración: aun con 30.000 correcciones para el que repasa y piensa, el sueño con 10.000 sigue adelante por 0,22 ± 0,20.

## Decisiones y cambios
- **M = 100** decisiones entre las que se reparte el esfuerzo: venía de A3. Es la elección que más mueve el resultado; por eso va también la curva.
- **Tope ajustado al gasto real** (`cupo_igualado`). El tope se calcula mirando las 300 metas de la semilla: si algo, favorece al despierto.
- **El despierto olvida** lo que imaginó en cada meta. Si lo guardara, sería soñar según `02_sueno_vigilia.md`.
- **Error corregido en la libreta** (plan, versión 3): `repaso, solo lo probado` también soñaba. Las 2.520 filas de las otras versiones salieron idénticas al repetir. `libreta.py` ahora se detiene si una versión no hace exactamente N correcciones. La salida errónea está en `resultados/libreta_CON_ERROR_no_usar.csv`, solo para comprobarlo.
- En el piloto se contaron 7 versiones del mapa (el plan dice 6: faltó contar «primero lo vivido») y 12 de la libreta.

## Diagnóstico aparte, sugerido por C1 (exploración, `resultados/diagnostico.csv`)
Miramos en cada modelo del mapa, desde el código limpio de cada estado y con cada acción, si la predicción es exacta. Ninguna acción falla siempre: la peor acierta entre 75 % y 99 %.
La semilla 20 con 1.600 paseos es muy distinta del resto (21 % de metas con sueño; las demás, 87 % o más). En ella solo el 93 % de los estados tiene código propio: hay lugares distintos con el mismo código. No probamos que sea la causa. No se quitó.

## Para otras ideas
- **Todas las de sueño:** agreguen el `assert` del número de correcciones y miren los segundos. Así se descubrió nuestro error; el resultado equivocado parecía razonable.
- **S9, A19:** con margen 5 y promediando los tres tamaños, la comparación «soñar o despierto» puede volver a quedar justo en el borde. Con 800 paseos la diferencia es 9,4 ± 3,4. Hay que fijar M antes. Con 1.600 no hay nada que ver: casi todo camino ya está vivido o cuesta poco completarlo.
- **S9, A20:** entrenar el modelo con las mismas transiciones que guarda el que repasa (`libreta.py` las rehace con la semilla). Con 8.000 o más no hay diferencia; conviene quedarse entre 500 y 2.000.
- **S5, S9, A20:** soñar solo desde códigos vividos (`sonar_anclado`) rindió 0,51 ± 0,11 más que soñar también desde lo soñado, como en A6. Puede ser otra forma de botar sueños malos.
- **S2:** `esfuerzo.repasar` y `sonar_anclado` hacen la misma corrección; solo cambia de dónde sale el dato.

## Cómo repetir
`python3 mapa.py final` (unos 11 minutos con 4 núcleos), `python3 libreta.py final` (unos 20), `python3 analizar.py final`, `python3 figuras.py`. Si se corta, el mismo comando sigue donde iba. Para revisar rápido, cambiar `range(20, 30)` por una semilla.

## Revisión escéptica (posterior al plan)
Informe y datos en `resultados/replica_30_39/`. Veredicto: se sostiene con reservas. Recalculamos sus cifras desde sus CSV y coinciden.

| | 20–29 | 30–39, corridas por el revisor |
|---|---|---|
| D1 | 5,1 ± 1,5, 10/10 | 5,1 ± 1,2, 10/10 |
| D2 | 1,01 ± 0,27, 10/10 | 0,91 ± 0,32, 10/10 |
| D3 | 0,34 ± 0,17, 9/10 | 0,38 ± 0,31, 8/10 |

Se confirmaron y corrigieron sus cuatro puntos en el apunte: modelos malos (semillas 20 y 37 con 1.600 paseos), 2.000 datos por separado (8 de 10), el despierto casi no piensa con 8.000 y 32.000 datos, y en el mapa la ventaja es guardar y reutilizar.

**Para S9 y A19:** más semillas no resolverán D1, porque la ventaja está justo en el margen. Con 800 paseos da 9,4 en las dos tandas. **Las semillas 30–39 ya están usadas.**
