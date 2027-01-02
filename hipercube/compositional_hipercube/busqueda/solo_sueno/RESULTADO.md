# ¿Qué celdas quedan en verde si solo miramos sueño-vigilia?

2 de enero de 2027. Reglas en `PROTOCOLO.md`, subidas antes de contar. Tablas en `tablas.pdf`; cada trabajo con su cita en `trabajos.csv`.

**Respuesta.** Con los 35 trabajos de sueño-vigilia estricto, **la regla anterior del verde deja de servir**: 18 de las 24 combinaciones empatan en cero. Con la regla de reemplazo, cuatro
celdas salen verdes tanto en la tabla estricta como en la ampliada y son firmes en la ampliada, todas en **Imagen y video**: `100100`, `001100`, `100000` y `001000`.
La que recomiendo es `100100`.

## Los trabajos

| | Trabajos | Combinaciones usadas al dormir |
|---|---:|---:|
| Estricto: dos fases que se alternan, y lo presenta como sueño | 35 | 6 de 24 |
| Aprende de lo imaginado, sin esas fases | 85 | |
| Los dos grupos juntos | 120 | 11 de 24 |
| En la frontera (sueño de puro ruido, MuZero y otros) | 56 | se cuentan como dudosos |

- De los 35 estrictos, 14 salieron de la búsqueda nueva. En 18 lo soñado es inventado, en 8 son recuerdos y en 9 hay de ambos.
- Solo 22 de los 35 tienen una combinación clara. Los demás quedan dudosos, usan códigos de dos valores o caen en combinaciones sin sentido claro.
- 11 de esos 22 son `000000`: sueñan sin discretizar nada.

## Por qué no sirve la regla anterior
Tomaba las cinco menos usadas y marcaba el dominio donde más se usan sus vecinas, las que difieren en una pieza. Aquí:
- hay **18 en cero**, así que elegir cinco sería arbitrario (en la tabla ampliada, 13);
- para 6 de esas 18 no hay ninguna vecina en ningún dominio, así que no hay de dónde sacar un verde;
- quitar un solo trabajo cambia el resultado en 15 de 35 casos (en la ampliada, en 20 de 120).

## La regla de reemplazo
Una celda es verde si (1) nadie la usa al dormir en ese dominio, ni siquiera con dudas; (2) al menos tres trabajos de ese dominio sueñan con una combinación vecina; y (3) alguien ya la usa
despierto. Lo nuevo sería entonces **soñar** con ella, no inventarla.

| Celda verde en las dos tablas | En qué consiste | Vecinos: estricta / ampliada | Quién la usa despierto |
|---|---|---|---|
| **`100100` · Imagen** | Comprime y conserva varios futuros | 3 / 5 | Tres en imagen, entre ellos Unified Latents (2602.17270) |
| `001100` · Imagen | Clasifica y conserva varios futuros, sin comprimir | 3 / 5 | 1, en otro dominio |
| `100000` · Imagen | Solo comprime | 6 / 7 | 11, de ellos 3 en imagen |
| `001000` · Imagen | Solo cambia la pérdida a clasificación | 4 / 5 | 24, ninguno en imagen |

Las demás verdes son **frágiles** o salen en una sola tabla:
- en las dos, pero apoyadas en tres trabajos justos: `110010` y `110111` en imagen, `100110` en memoria. `101010` en memoria llega a cuatro en la ampliada, pero se cae si se exige que lo soñado sea inventado, igual que `110010` y `100110`;
- solo en la estricta: `100000` en memoria;
- solo en la ampliada: `111010` y `100100` en control, `100100` en memoria, `001000` y `100000` en representación.

**Por qué `100100`.** Ya era verde en imagen en la tabla general. La búsqueda dirigida mostró que allí está ocupada, pero por trabajos que no sueñan. Sus vecinos que sí sueñan con
imágenes (`000100`) son la máquina de Helmholtz con código distribuido (1805.11051), DDVI (2401.02739) y MyGO (2508.21296): les falta solo limitar la capacidad. En control y memoria hay otros 13 usos vecinos.
`100000` y `001000` tienen más vecinos, pero casi todos son `000000`, es decir, sistemas que no discretizan nada: es una señal más pobre.

## Qué pasó con las cinco verdes de antes

| Antes | Con sueño-vigilia |
|---|---|
| `100100` · Imagen | **Sigue verde** en las dos tablas |
| `101100` · Imagen | No: en la estricta ninguna vecina se usa al dormir; en la ampliada, solo dos trabajos y fuera de imagen. No la encontramos, pero tampoco hay de dónde partir |
| `101011` · Programas | No: sin vecinas suficientes, y Latplan y VQ-WM quedan como dudosos |
| `101111` · Programas | No: la usaría LAPS (con una pieza discutida), y DreamCoder y Memoised Wake-Sleep son compatibles |
| `110111` · Audio | No: no hay trabajos estrictos de audio. Aparece en imagen, frágil |

## La búsqueda
De 10 consultas salieron 2196 trabajos distintos; un filtro por palabras dejó 564. Por título y resumen se eligieron 61. De ellos, **22 no tenían texto accesible desde aquí**, 13 se descartaron al ver los pasajes y
26 se leyeron dos veces por separado. Los dos lectores dieron el mismo veredicto en 23 de 26 y la misma pieza en 154 de 162.

## Cuánto creerle
- **Falta gente importante.** Entre los 22 sin texto están los fundadores: Hinton y otros (1995) y Dayan y otros (1995). El de 1995 de Hinton da nombre a la familia, así que sería estricto. No se les puso piezas sin leerlos.
- **Ningún trabajo estricto de audio ni de búsqueda**: esas columnas no dicen nada.
- Son conteos chicos: tres trabajos bastan para un verde frágil. En la tabla estricta, `100100` y `001100` también se apoyan en tres justos; su firmeza viene de la ampliada.
- El cribado por título lo hizo un solo lector, y todos los lectores son modelos de la misma familia.
- Lo estricto depende de tres aclaraciones nuestras (sección 1 del protocolo). La que más pesa: Dreamer **no** es estricto, porque habla de imaginar y no de dormir. Está en la tabla ampliada.
- Una cita estricta no se pudo copiar por falta de texto (Spens y Burgess). Otras 33 entradas sin cita no son estrictas; casi todas vienen de fichas antiguas de la frontera.
- La regla de reemplazo tenía un error en su justificación, y el resumen «en las dos tablas» se agregó después de ver los resultados. Está en los cambios del protocolo.
- Verde significa «hay de dónde partir y no encontramos a nadie». No dice que funcione.

## Cómo repetirlo
```bash
python3 buscar.py --ejecutar && python3 juntar.py && python3 filtrar.py   # las consultas traerán trabajos nuevos con el tiempo
python3 contar.py && python3 tabla_pdf.py                                  # las cuentas salen igual desde los archivos guardados
```
Sin los textos, que no se suben, `contar.py` marca sus citas como `sin_texto`.
