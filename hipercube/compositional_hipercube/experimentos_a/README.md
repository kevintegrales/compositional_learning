# Experimentos de la dirección A

Una sola perilla, `r`, decide cuándo el algoritmo dice «este estado ya lo conozco»:

| `r` | Nombre | Regla |
|---|---|---|
| `None` | nada | nunca reconoce |
| `0` | igual | los códigos deben coincidir en todas sus casillas (pieza 6) |
| `1`, `2`, `4` | parecido | se acepta esa diferencia como máximo |

El modelo se entrena una vez por semilla y se congela. Todas las reglas usan ese mismo modelo, las mismas tareas y el mismo presupuesto.

| Archivo | Qué hace | Versión |
|---|---|---|
| `mundos.py` | Mundos pequeños en imágenes, con la verdad conocida para contar errores | – |
| `modelo_simple.py` | Código por niveles (FSQ), aprende por regresión | A simple `100010` |
| `modelo_complejo.py` | Código por opciones, aprende con entropía cruzada y sortea | A complejo `111110` |
| `reglas.py` | La memoria con la perilla `r` | – |
| `idea1_busqueda.py` | Ideas 1 y 2: no volver sobre los pasos, ¿ya llegué? | A simple |
| `idea3_mapa.py` | Coser recuerdos en un mapa, de día y de noche | A simple |
| `idea4_arbol.py` | Árbol que reconoce resultados sorteados | A complejo |
| `idea5_curiosidad.py` | Curiosidad que cuenta visitas | A complejo |
| `idea6_libreta.py` | Valores soñados anotados en una libreta | A complejo |
| `idea7_partes.py` | Igualdad por partes, con código ya dado | puente |
| `idea8_reconocer.py` | Reglas nuevas para reconocer, sin azar | A simple |
| `idea9_reconocer_azar.py` | Reglas nuevas para reconocer, con azar | A complejo |
| `comparar.py` | Orden de las ideas 8 y 9 con intervalos; el criterio está en `PLAN_8_9.md` | – |
| `resumen.py` | Junta las ideas 4, 5 y 6: cuánto gana «igual» según la estabilidad del código | – |
| `figuras.py` | Dibuja los resultados para el documento, en español e inglés | – |

Para repetir todo: `pip install -r requisitos.txt` y `bash correr_todo.sh`. Cada programa acepta `prueba` para una corrida corta.
Los modelos entrenados se guardan en `modelos/` (o en la carpeta de la variable `MODELOS_A`) y no se versionan; los datos quedan en `resultados/`.

La explicación de cada idea está en `avance/21.12.26 - 27.12.26/ideas_a/`, y las fichas de los papers en `fichas_papers/`.
