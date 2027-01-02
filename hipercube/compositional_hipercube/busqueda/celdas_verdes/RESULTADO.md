# Búsqueda dirigida a las cinco celdas verdes: resultado

1 de enero de 2027. Reglas en `PROTOCOLO.md`; todos los casos, con su punto débil, en `ocupantes.csv`.

**Respuesta.** Cuatro de las cinco celdas tienen al menos un trabajo que las ocupa; `101011`, solo con códigos de dos valores. El 0 de la tabla significaba «no lo habíamos encontrado, o lo teníamos con
una duda», no «nadie lo hace». Solo `101100` en imagen y video sigue sin un caso, y por muy poco.

| Celda | Estado | Trabajos en el dominio: más de dos valores / dos valores | Ejemplo más claro | Cuánto creerle |
|---|---|---:|---|---|
| `101011` · Programas | ocupada **solo con códigos de dos valores** | 0 / 9 | Latplan (2107.00110), STRIPS-WM (2606.06832) | Alto para los de dos valores, con la pieza 2 indistinguible; «0» es «no encontrada» |
| `101111` · Programas | ocupada | 1 / 0 (y 6 dudosos) | Latent Programmer (2012.00377) | Medio: su «igualdad» es que el haz enumera códigos |
| `101100` · Imagen y video | no encontrada | 0 / 0 (3 en texto) | Más cercano: Purrception (2510.01478) | Medio: a Purrception solo la separa un redondeo al final |
| `100100` · Imagen y video | ocupada | 3 / 0 (y 2 dudosos) | Unified Latents (2602.17270) | Alto |
| `110111` · Audio y voz | ocupada, con una reserva | 6 / 0 (y 2 dudosos) | Kamper et al. (1606.06950) | Medio: son modelos bayesianos; dos piezas casi no aplican |

## Celda por celda

**`101011`, Recetas.** Los 9 son planificadores sobre símbolos verdadero/falso aprendidos o predichos por un modelo. Los 9 usan **códigos de dos valores**. La rúbrica dice
que eso se codifica según la forma de entrega, y un 0/1 suelto da geometría `0`. Pero dos valores siempre están a la misma distancia, así que ahí la pieza 2 no distingue nada.
**El autor decidió (02-01-2027) contarlos aparte.** Con códigos de más de dos valores, como los de Recetas, no encontramos ningún caso en programas.
Fuera del dominio hay uno que no depende de esa duda: **VQ-WM** (2610.25600, control de robots). Aprende un diccionario de estados, predice el siguiente con
entropía cruzada, se queda con el más probable y busca en anchura sobre códigos. Es el pariente más cercano de Recetas en la forma del código.
Ninguno de ellos aprende dormido; VQ-WM está en la frontera (`RESULTADO_SUENO.md`).

**`101111`, Contar.** Latent Programmer predice un plan de códigos y guarda varios con una búsqueda en haz. De DreamCoder no se pudo decidir la forma de entrega:
sus detalles están en un suplemento que no leímos. Memoised Wake-Sleep se leyó como `111111`, así que no cuenta aquí.

**`101100`, Escondite.** Los tres casos son de texto: difusión continua que se entrena clasificando palabras (2605.05629, 2605.07013, 2608.06529). En imagen, Purrception
clasifica códigos y se mueve siempre en continuo, pero redondea una vez antes de dibujar (su algoritmo de muestreo termina en `Decoder(Quantize(z))`). Por eso los dos lectores le pusieron `101110`.

**`100100`, Enfoque.** Unified Latents pone ruido fijo al código para controlar cuántos bits pasan, y encima una difusión. También están 2507.06613 y 2608.24293.

**`110111`, Balbuceo y Primeras palabras.** Hay una familia conocida que descubre palabras en el habla: muestrea a qué palabra pertenece cada trozo y cuenta
repeticiones. No tienen una red que reciba el código ni una pérdida que lo prediga, así que esas dos piezas se asignaron por regla y no por evidencia.

## De 2621 a 29

| Paso | Trabajos |
|---|---:|
| Registros bajados o anotados | 2621 |
| Distintos | 1745 |
| Descartados por título y resumen | 969 |
| Pasan | 776 |
| Leídos completos, dos veces (un trabajo estaba repetido: 124 distintos) | 125 |
| Sin copia accesible | 43 |
| Guardados sin leer | 608 |
| Revisados por el tercer lector | 63 |
| Ocupan alguna celda, dentro o fuera de su dominio | 29 |

## Cuánto creerle
- **Acuerdo entre los dos lectores.** En el cribado, 81 % (kappa 0,59). Al leer: identidad 0,98, pérdida 0,94, modos 0,93, geometría 0,87, redondeo 0,81 y
  capacidad 0,62, contando solo los casos en que ninguno puso `?`. Las seis piezas coinciden en 72 de 125. **Capacidad es la pieza peor definida.**
- **Citas.** Las 2701 citas de los tres lectores existen en los textos, según un script. Eso no prueba que respalden bien la pieza.
- **Lo que se escapa.** Las consultas solas recuperan 2 de los 5 controles conocidos. De los 11 ocupantes que halló la búsqueda independiente, la
  vía fija ya tenía 6. Chapman estima unos 593 trabajos relevantes (intervalo del 95 %: 428 a 758) y tenemos 293: **falta cerca de la mitad.** Es una estimación gruesa.
- Por eso los conteos son mínimos. «Ocupada» se sostiene con un solo caso; «no encontrada» es débil.
- **Todos los lectores son modelos de la misma familia.** Falta la revisión humana: 20 textos en `muestra_humana.csv`.
- Que una combinación esté ocupada no dice si funciona, ni si alguien la comparó cambiando una sola pieza.

## Qué se cambió en el camino
Está en `PROTOCOLO.md`, sección Cambios. Lo más importante: pasaron muchos más trabajos de lo previsto y se fijó un cupo de lectura por celda después de cribar y antes de leer.

## Cómo repetirla
```bash
python3 buscar.py --ejecutar && python3 buscar.py --citas && python3 buscar.py --agregar && python3 buscar.py --juntar
python3 evaluar.py --cribado && python3 evaluar.py --textos && python3 evaluar.py --lectura && python3 evaluar.py --resultado
```
Las cuentas se rehacen igual desde los archivos guardados. Las consultas traerán trabajos nuevos con el tiempo, y otros modelos pueden leer distinto: por eso se guardan
`candidatos.csv`, `registro.csv` (fecha y huella de cada respuesta), y las respuestas de cada lector.
Cribado y lecturas: Claude Sonnet y Claude Opus; tercer lector y vía independiente: Claude Opus.
