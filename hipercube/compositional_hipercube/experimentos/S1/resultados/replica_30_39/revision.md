# Revisión escéptica de S1

Rama `kevintegrales/project-thread-xuzmdv`, versión `ef02228`. No se cambió nada en ella.

**Veredicto: se sostiene con reservas.** Intenté derribarla con diez semillas nuevas (30–39) y los tres resultados salieron casi iguales. Las reservas son sobre cómo se cuenta, no sobre las cifras.

## La prueba nueva

El criterio se escribió antes de ver estos resultados (`S1_repeticion/criterio.md`). Se usó el mismo programa y los mismos márgenes.

| Sueño menos despierto | S1, semillas 20–29 | Nuevas, 30–39 | Según la regla del plan |
|---|---|---|---|
| D1, mapa (puntos) | 5,1 ± 1,5 (10 de 10) | 5,1 ± 1,2 (10 de 10) | no alcanza, las dos veces |
| D2, contra repasar | 1,01 ± 0,27 (10 de 10) | 0,91 ± 0,32 (10 de 10) | gana el sueño, las dos veces |
| D3, contra repasar y pensar | 0,34 ± 0,17 (9 de 10) | 0,38 ± 0,31 (8 de 10) | no alcanza, las dos veces |

Juntando las 20 semillas, D1 da 5,1 ± 0,9 y D3 da 0,36 ± 0,16. Juntarlas no estaba en el plan: es exploración.

## Los puntos débiles declarados

1. **Plan de tres versiones y D2 ya conocida: resuelto.** GitHub registró cada subida: versión 2 a las 19:11:22, versión 3 a las 20:00:16 y resultados a las 20:22:30 (UTC). D2 no era una predicción a ciegas en 20–29, pero se repite en 30–39, que nadie había visto.
2. **`cupo_igualado`: correcto.** Con 400 y 800 paseos el despierto gasta en promedio entre 97 % y 99 % de lo que gasta el sueño. Con 1.600 gasta menos en algunas semillas porque ya no le queda nada que buscar. El tope se calcula mirando las 300 metas, lo que favorece al despierto.
3. **El despierto gastó menos en D3: no cambia el resultado.** Con 2.000 datos le subí el gasto de unas 3.150 a unas 9.500 predicciones y su recompensa pasó de 1,76 a 1,78. Aun con 25.700 queda en 1,77. Con el gasto lo más parejo posible, D3 da 0,37 ± 0,31.
4. **Depende de repartir entre 100 metas: cierto y bien dicho.** Con 30 metas la ventaja casi desaparece; con 300 crece. Es una condición del resultado, no un detalle.
5. **La semilla 20 con 1.600 paseos: no mueve D1, pero no es un caso único.** Sin esa celda, D1 da 5,3 ± 1,4. En las nuevas, la semilla 37 falla igual: 18 % de metas con sueño. Son 2 modelos malos de 20.

## Hay que corregir en el apunte

1. **Contar los modelos malos.** La semilla 20 está en `NOTAS.md`, pero no en `S1.md`. Baja los promedios de la fila de 1.600 paseos.
2. **Separar 500 de 2.000 datos.** «En las diez semillas» vale para el promedio. Con 2.000 datos solos fueron 8 de 10, y 0,71 ± 0,57 no pasa la regla del propio plan. En las nuevas sí pasa: 0,65 ± 0,38, 9 de 10.
3. **Las filas de 8.000 y 32.000 no comparan el mismo esfuerzo.** Ahí «repasar y pensar» gastó unas 16 y 0 predicciones, contra 10.000 del sueño. Es casi solo repasar. El apunte avisa del caso de 2.000, no de estos.
4. **Decir qué se mide en el mapa.** Los dos usan el mismo modelo y el mismo filtro. La diferencia es que el sueño guarda lo imaginado y el despierto lo olvida, por definición. Sin tope de gasto quedan casi iguales (diferencia de 0,4 ± 0,7 puntos). La ventaja es **guardar y reutilizar**, no imaginar mejor.

## Conviene agregar

- **Repasar es un rival flojo con 500 datos**: queda en −0,20, cerca de no corregir nada extra (−0,32). Actuar al azar da −1,47, así que algo aprendió. Por eso D3 es la comparación más exigente, y ahí el sueño no alcanza.
- **La primera corrida con el error no se subió.** No pude comprobar que las 2.520 filas restantes salieran idénticas.

## Lo que aguantó

- **Repetición exacta:** rehíce las semillas 20 y 21 entrenando los modelos de nuevo. Coinciden las 360 filas de la libreta (500 y 2.000 datos) y las 7.200 del mapa.
- **Cifras:** corrí `analizar.py` y las tablas del apunte salen de los CSV. También 0,51 ± 0,11 (soñar desde lo vivido), 0,04 ± 0,13 (todo o mitad), 0,22 ± 0,20 (30.000 correcciones) y 279 de 341 comparaciones.
- **El error corregido:** la condición nueva está bien y el programa se detiene si alguien no hace N correcciones.
- **Los datos:** el modelo de la libreta aprende de las mismas transiciones que guarda el que repasa.

## Para S9 y A19

- **Más semillas no resolverán D1.** La ventaja está justo sobre el margen de 5 puntos. Hay que elegir antes una condición donde sea mayor, como 800 paseos: 9,4 ± 3,4 y 9,4 ± 3,6 en las dos tandas.
- **Decidir antes de correr qué se hace con un modelo malo.** Aparecen cerca de 1 de cada 10 con 1.600 paseos.

## Lo que no pude comprobar

- El paper de van Hasselt: arXiv está bloqueado aquí. Lo que dice el apunte coincide con nuestra ficha.
- Las filas de 8.000 y 32.000 datos: revisé sus cifras contra el CSV, pero no las volví a correr.

Archivos de la repetición: `S1_repeticion/` (programas, criterio y CSV). Las semillas 30–39 quedan usadas.
