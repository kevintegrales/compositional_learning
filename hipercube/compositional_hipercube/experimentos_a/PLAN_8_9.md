# Comparación final de las ideas 8 y 9 (escrito antes de correr)
27 de diciembre de 2026. Las reglas se depuraron con las semillas 0 (idea 8) y 0–1 (idea 9). Desde aquí no se cambian.

- **Semillas nuevas:** 10–14 en la idea 8 y 10–17 en la idea 9.
- **Medida principal, idea 8:** metas alcanzadas. Se promedia por semilla sobre los ocho casos y también se informa cada caso.
- **Medida principal, idea 9:** recompensa perdida (menos es mejor), promediada sobre los cuatro niveles de ruido.
- **Comparación:** cada regla contra `igual` y contra la mejor tolerancia fija (elegida mirando los resultados, es decir, la rival más dura), restando dentro de
  la misma semilla, con intervalo t del 95 %. Son muchas reglas: un intervalo que apenas excluye el cero no basta para declarar ganadora.
- **Controles:** `estudio` (entrenamiento extra sin sueños) para la siesta; `voto pagado` para el voto; `..., meta 1` para el imán, que también corrige la meta.
- **Lo que esperamos:** idea 8, gana el imán corto; el voto no compensa su costo. Idea 9, `automatica`, `casillas` y `familias` quedan cerca de la mejor regla
  fija en todos los niveles; el imán empeora, porque ahí estados distintos están a una casilla.
