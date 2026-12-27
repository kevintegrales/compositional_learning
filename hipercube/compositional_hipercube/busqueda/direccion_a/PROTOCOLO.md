# Búsqueda corta sobre la dirección A

27-12-2026. Escrito antes de cribar. Los cambios posteriores se anotan al final.

**Pregunta.** ¿Alguien ya puso identidad exacta (pieza 6) sobre los estados que predice un modelo de mundo **aprendido**, y midió qué aporta?

**1. Buscar** (`buscar.py`). Cinco consultas fijas (`consultas.csv`) en Semantic Scholar hasta el 26-12-2026; las citas de STRIPS-WM y Latplan, en
ambos sentidos; y los 164 prioritarios que habían quedado sin leer. Se criba todo, sin tope.

**2. Cribar por título y resumen.** Dos lectores independientes (dos modelos distintos) revisan todo. Pasa lo que cualquiera marque `si` o `duda`.
- `si`: hay un modelo aprendido que predice el estado siguiente, y el algoritmo cuenta, fusiona, busca, guarda o reutiliza por estado igual.
- `duda`: podría cumplir ambas cosas, pero el resumen no lo aclara.
- `no`: claramente falta el modelo aprendido o la operación por igualdad.

**3. Leer el texto completo** de los que pasan y asignar una categoría:

| Categoría | Condición |
|---|---|
| `precedente` | Modelo aprendido + estados predichos comparados por igualdad exacta + experimento que cambia solo eso |
| `comparado` | Lo mismo, pero la comparación cambia también otras cosas |
| `usado` | Lo usa sin compararlo |
| `cercano` | Le falta una condición: iguala con tolerancia, usa el simulador real, o la clave no viene del modelo |
| `no` | No corresponde |

Se anotan los seis bits con y sin la operación, y si la tarea es de control con recompensa, planificación hacia una meta u otra.

**4. Revisar.** Otro modelo vuelve al texto de todo lo marcado `precedente`, `comparado` o `usado`. Si no coinciden, vale lo que se pueda
mostrar con una cita literal.

**5. Decidir.** Con un `precedente` en control, la idea se cambia. Sin él, se dice «no encontrado con esta búsqueda».

## Notas de la ejecución
- Cribado: pasaron 190 de 702; los dos lectores coincidieron en el 90 % (kappa 0,73).
- Textos: 111 de 190. Se buscaron en arXiv, en la copia abierta de Semantic Scholar y en las que indica OpenAlex. OpenReview pide una
  verificación humana para descargar, así que no se intentó más. Los 79 restantes están en `textos.csv`.
- Lectura: 110 (uno de los 111 era un repetido). Fue dirigida, por secciones y palabras.
- Segunda revisión: además de `comparado` y `usado`, incluyó los `cercano` con alguna comparación: 71 en total.
- Se añadió una regla al revisar: usar solo un planificador externo, o solo validar datos, cuenta como `cercano`.
- Resultado en `RESULTADO.md`.
