# ¿Cuáles de los leídos son de sueño-vigilia?

2 de enero de 2027. Criterio en `sueno.md`, subido antes de clasificar. Lista completa con citas en `sueno.csv`.

**Respuesta.** De los 125 textos leídos, 8 son de sueño-vigilia: 6 estrictos y 2 que aprenden de lo que imaginan. Otros 8 están en la frontera.
**Ninguno de los 29 trabajos que ocupan una celda verde sueña.** Dos de ellos, VQ-WM y CASTLE, están en la frontera y fuera del dominio de su celda.

| Trabajo | Qué aprende dormido | Con qué | Piezas según los dos lectores |
|---|---|---|---|
| DreamCoder (2006.08381) | La red que guía la búsqueda | Programas inventados y repasados | `111111` / `1?1111` |
| Memoised Wake-Sleep (2007.03132) | El generador y la red que reconoce | Programas guardados; inventarlos es una variante | `111111` |
| Hybrid Memoised Wake-Sleep (2107.06393) | Igual | Ideas guardadas y, opcional, inventadas | `111111` |
| Dream Decompiler (2306.07856) | La red que guía la búsqueda | Programas inventados y repasados | `10?111` |
| **Template Programs** (2403.15476) | La red que pasa de **imagen** a programa | Programas inventados y dibujados | `111111` |
| **Learning to Edit Visual Programs** (2406.02383) | La red que escribe el programa y la que lo corrige | Programas inventados y dibujados | `111111` |
| DeepCubeAI (`s2_0367b1f4541e`) | Una red que estima cuánto falta | Pasos dados dentro del modelo aprendido | ver S8 |
| Rectified Language Flow (2610.33811) | El propio modelo de texto | Textos que él mismo generó | `101110` |

Los seis estrictos trabajan con programas, y cinco caen en `111111` según al menos un lector. Con eso, **Memoised Wake-Sleep ya no parece ocupar `101111`**:
los dos lectores leen que sus piezas se entregan como categoría.

## Qué dice para imagen y video
- Los tres que ocupan `100100` en imagen (Unified Latents, KATok y Denoising Multi-Beta VAE) **no sueñan**. Purrception, el más cercano a `101100`, tampoco.
- En el mapa de sueño que ya teníamos (`experimentos/S8/resultados/tabla_fase.csv`), `100100` y `101100` tienen **0 usos al dormir**, también contando dudosos.
- El vecino más próximo que sí sueña con imágenes es `000100`: le falta solo la capacidad limitada. Ahí están DIAMOND y los que repasan con imágenes generadas, como
  Shin et al. (dudoso), Memory Replay GANs y Spens y Burgess (ver `sueno_vigilia/extraccion/`).
- Hay una segunda vía: Template Programs, Learning to Edit Visual Programs y una parte de Hybrid Memoised Wake-Sleep sueñan con **programas que dibujan imágenes o escenas**.

**La combinación con sueño en imágenes sigue sin aparecer, aunque la combinación sola ya exista en `100100`.**

## Cuánto creerle
- Los dos lectores coincidieron en el 97 % (kappa 0,85). Tres de los cuatro desacuerdos no tocan trabajos que ocupan celdas; el cuarto (1912.05492) no cambia la conclusión
  en ningún sentido, porque a lo más sería frontera.
- Tres veredictos difieren de lo que S8 había anotado o de los lectores; cada uno tiene su motivo en `nota`.
- La búsqueda **no estaba hecha para encontrar trabajos de sueño**: 8 de 125 no dice qué parte de la literatura sueña, y que no aparezcan en imagen es una señal, no una prueba.
- Un trabajo está dos veces en la lista (2501.00296 y `s2_e7fd62576c2a` son el mismo texto): son 124 distintos. No sueña ni ocupa una celda.
