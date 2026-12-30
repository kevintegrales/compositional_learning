# Revisión escéptica de A11

Rama `kevintegrales/project-thread-gcnhex`, versión `1f8334b`. No se cambió nada en ella.

**Veredicto: se sostiene con reservas.** Aplazar no supera a la vez a «igual» y a tolerar 1 en el promedio, tampoco con otros modelos ni con cuatro veces más presupuesto. Lo que no se sostiene es la explicación: no falta presupuesto.

## Las pruebas nuevas

Criterio escrito antes de correrlas: `A11_repeticion/criterio.md`. Antes solo se miró una prueba de 6 tareas con la semilla 0.

Promedio de ocho situaciones, en puntos, con intervalo del 95 %:

| Diferencia | A11 | Repetición, 60 tareas | Tope por 4, 30 tareas |
|---|---|---|---|
| dos pasos − igual | +0,5 ± 0,9 | +0,6 ± 0,4 | +0,3 ± 0,3 |
| dos pasos − tolerar 1 | −1,4 ± 1,0 | −0,9 ± 0,8 | −0,3 ± 0,6 |
| al final − igual | −3,8 ± 3,5 | −4,4 ± 2,9 | −5,1 ± 3,4 |
| al final − tolerar 1 | −5,8 ± 3,0 | −5,9 ± 3,5 | −5,7 ± 3,6 |

«Dos pasos» es la versión principal y «al final», la original; ambas con tolerancia 2.

**La repetición no es exacta.** Usé las mismas semillas y versiones, pero los modelos entrenados aquí salieron distintos. En esta máquina, entrenar dos veces da lo mismo; la causa probable es el procesador, sin comprobar. Las tareas y los datos son los mismos. Por eso es una prueba con otros modelos, no una copia.

## Hay que corregir en el apunte

1. **«Lo que falta es presupuesto» no se sostiene.** Está en el veredicto, en «En pocas palabras» y en «Por qué no ayudó».
   - Con el tope por 4, «igual» sube 1,5 ± 0,8 puntos y tolerar 1, 0,9 ± 0,7. Con el tope por 16, «igual» en Llaves sube 2,3 ± 1,4. Siguen agotándolo 97 %, 96 % y 93 % de los fallos.
   - El tope alcanza si el modelo acierta: con modelo y reconocimiento perfectos, el máximo en 300 tareas fue 2.940 de 4.000 en Llaves y 14.740 de 20.000 en Rompecabezas.
   - En el CSV de A11, cuando «igual» falla, los códigos anotados que repiten un estado ya visto son 91 a 99 % en seis situaciones, 80 % en Rompecabezas con 200.000 datos y 26 % en Llaves con 200.000 y ruido 0,1.
   - Lectura propuesta: el presupuesto se va en códigos distintos del mismo estado. Es lo que `PLAN.md` ya anticipaba: «lo que importa es reconocer mejor». No probé cuánto viene de reconocer mal y cuánto de predecir mal.
2. **La ventaja del imán no se puede atribuir a «corregir el código».** Se repite: +3,9 ± 1,1 sobre tolerar 1. Pero faltaba un control: tolerar 1 que también tolera 1 en la meta. Ese control ya gana 2,8 ± 0,8, y el imán lo supera solo por 1,1 ± 0,8. La mayor parte parece venir de la meta. Afecta a A17.
3. **Quitar «con uno mucho mayor, la segunda fila tendría más tiempo»** como duda abierta: con el tope por 4 el resultado no cambia.

## Conviene agregar

- **El promedio junta dos mundos opuestos.** Es una mirada posterior, no una prueba planeada. Aplazar 2 al final, en puntos:

| | A11 | Repetición |
|---|---|---|
| Llaves, contra igual | +3,8 ± 2,2 | +3,0 ± 1,1 |
| Llaves, contra tolerar 1 | +1,4 ± 1,0 | +0,8 ± 0,7 |
| Rompecabezas, contra igual | −16,6 ± 8,6 | −16,7 ± 8,8 |
| Rompecabezas, contra tolerar 1 | −17,8 ± 8,3 | −17,0 ± 9,2 |

  En Llaves la ventaja sobre tolerar 1 es de cerca de un punto y sale sobre todo de 3.000 datos, donde aplazar 2 da lo mismo que tolerar 2, también en la repetición. No rescata la idea.
- **Tres situaciones casi no distinguen reglas de búsqueda:** Llaves con 1.500 datos y Rompecabezas con 5.000 (casi todas fallan), y Llaves con 200.000 y ruido 0,1 (casi todas aciertan). Sin ellas, el CSV de A11 da −2,2 ± 1,6 para dos pasos contra tolerar 1. El signo no cambia.
- **El cierre toca una regla del autor.** La ficha pasó de fruto 3 a 1 y a «no ayudó». Abandonar una idea de fruto 3 requiere su permiso.

## Lo que aguantó

- **Fechas.** Según GitHub (UTC, 29 de diciembre): plan 18:46, ajuste tras el piloto 19:22, resultados parciales 21:22, finales 22:42. El programa de búsqueda no cambió después del ajuste. Las 39.780 filas parciales están idénticas en el archivo final.
- **Cambio de versión principal.** Lo decidió una regla escrita antes del piloto: 9,5 y 9,0 puntos, contra los 3 exigidos.
- **Mismo esfuerzo.** Mismo tope y mismas tareas para todas; ninguna fila lo pasa. Los controles al azar aplazan casi la misma proporción: 25 % contra 24 %, y 27 % contra 27 %.
- **Cifras.** `analizar.py` reproduce `tablas_final.txt` sin diferencias, y las cifras del apunte que revisé coinciden.
- **Código.** Leí la búsqueda y no encontré errores. Sin aplazar, da lo mismo que la de la idea 8 en 4.800 de 4.800 búsquedas.
- **Cuenta de reglas.** Son 14: 12 del piloto y 2 agregadas; 6 son formas de aplazar. La conclusión principal no se apoya en una sola situación.
- **Trabajos previos.** Los dos existen y el apunte los describe bien según sus resúmenes. En el de 2019 la menor prioridad se aplica con una estimación de cuánto falta para la meta, que A11 no usa. El apunte ya lo avisa como límite.

## Lo que no se probó

- Tope por 16 con las cinco reglas, que estaba en el criterio: tardaba demasiado. Solo se corrió «igual» en Llaves.
- Búsqueda con estimación de distancia a la meta: sigue siendo la duda más seria sobre la idea.
- Los trabajos previos completos: tampoco los leí.
- La semilla 20 con las 13 reglas quedó en 7 de 8 situaciones por el límite de 2 horas. Las seis reglas principales sí están completas en las diez semillas.

No se usaron semillas nuevas ni las reservadas. Programas y CSV: `A11_repeticion/`.
