# Criterio de la revisión de A11, escrito antes de correr

Se usan las semillas 20–29 (los mismos modelos y tareas de A11), no semillas nuevas. Solo se miró antes una prueba de 6 tareas con la semilla 0.

1. **Repetir.** Semilla 20, ocho situaciones, 13 reglas, modelos entrenados de nuevo. Debe coincidir fila por fila con `final.csv`.
2. **Más presupuesto.** Tope por 4 en las ocho situaciones y por 16 en Llaves; 30 primeras tareas de cada semilla; cinco reglas: igual, tolerar 1, tolerar 2, aplazar 2, espera 2 2.
   - Medida principal: con el tope por 4, promedio de ocho situaciones, espera 2 2 y aplazar 2 menos igual y menos tolerar 1.
   - El negativo **cae** si alguna forma de aplazar supera a las dos con ambos intervalos del 95 % sobre cero, en el promedio. Habría que confirmarlo con semillas nuevas.
   - En una situación suelta solo cuenta si además supera a tolerar 2, y se informa como pista: son 8 + 5 situaciones por 2 formas.
   - «Lo que falta es presupuesto» se sostiene si igual y tolerar 1 suben claramente con más tope.
3. **Imán.** Control que falta: tolerar 1 que además tolera 1 en la meta. Si imán menos ese control incluye el cero, la ventaja de 3,3 puntos no se puede atribuir a corregir el código.
