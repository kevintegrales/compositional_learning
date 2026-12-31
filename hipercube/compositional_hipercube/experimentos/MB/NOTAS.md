# Notas de MB

## Decisiones, con su motivo
- **Dos modelos por dominio**: las cinco celdas verdes del informe caen en tres dominios (imagen, programas, audio).
- **Mundos con verdad conocida**, para poder contar cada error.
- **Escondite.** El rival `100100` es una mezcla de 8 gaussianas (castiga distancia y conserva ramas), más fuerte que varias cabezas sin pesos. Para medir la nube se sortean 256 pelotas, no 16.
- **Balbuceo.** El «oído interno» que recibe el número del gesto es una tabla: una capa lineal sobre un índice es exactamente eso.
- **Contar.** El cajón cuenta en el esfuerzo: sin cajón se proponen 5 programas más por día.

## Cambios durante el piloto (semillas 0–4)
| Modelo | Antes | Después | Por qué |
|---|---|---|---|
| Recetas | 8 casillas, ruido 0,3, 8.000 pasos, 600 predicciones | 12 casillas, ruido 0,2, 12.000 pasos, 800 predicciones | con lo primero, 4–7 % de las posiciones compartían código |
| Recetas | la noche solo junta instrucciones | se agrega otra noche: repasar los árboles imaginados y aprender qué instrucción conviene primero («intuición») | juntar instrucciones **empeoró** (0,24 contra 0,55, semilla 0): más opciones por paso y el mismo presupuesto |
| Recetas | — | se agrega «despierto»: recibe en cada tarea las predicciones que costó la noche | regla del proyecto: mismo esfuerzo |
| Recetas | 12 casillas, castigo de borde 8 | 16 casillas, castigo 2 | tercer y último ajuste: posiciones con código propio, de 98,8 % a 99,9 % en promedio (semillas 0–4) |
| Contar | costo de la recursión 8 | 25, y se informan 8 y 0 | cálculo a mano: con 8 la recursión se justifica casi desde el primer día |
| Primeras palabras | el rival que clasifica usaba entropía | usa la misma señal que el modelo: cuánto se separan las opciones | la entropía sube cuando una sílaba quedó partida en dos unidades; la comparación era injusta **a favor nuestro** |

La medida principal de Primeras palabras es con ruido 0,35 (el nivel medio), y la de Balbuceo, con 100 intentos. Se fijó antes de comparar.

**Un error mío.** La primera vez que comparé esos castigos, una variable pisó la semilla y todo corrió con la 242, fuera de las semillas de ajuste. No está entre las reservadas ni entre las de comparación. Lo repetí con 0–4 antes de elegir.

## Para otras ideas
- Una señal basada en **distancia** entre opciones aguanta unidades repetidas; una basada en contar o en entropía, no.
- Buscar con instrucciones compuestas puede empeorar si el presupuesto se cuenta en predicciones.

## Segunda vuelta (semillas 30–39, exploratoria)

- **Recetas.** Con intuición 99,9 % de metas; de día 60,4 % (+39,5 ± 3,5); despierto con el mismo esfuerzo 98,1 % (+1,8 ± 1,9, no concluye); sin recordar por dónde pasó y con meta parecida 63,1 % (+36,8 ± 4,2, cambia dos cosas a la vez). «Parecido» empata con «idéntico» (60,4 %): la pieza 6 no quedó demostrada.
- **Contar.** Completo 0,754; solo sueños 0,876 (−0,121 ± 0,152, no concluye); solo repaso 0,178 (+0,577 ± 0,161); sin cajón 0,766 (no concluye); al azar 0,543 (+0,212 ± 0,184). Etapas en orden: 5 de 10, y 3 de 10 en la primera vuelta.
- **Recomendación:** seguir con Recetas, y Contar como alternativa. Falta leer completo STRIPS-WM, un mundo más grande y fotos más ruidosas.

## Noche en mundos más complejos (31-12-2026)

Cambios del ensayo, antes de comparar:

- **Contar.** La primera versión difícil solo tenía más palabras y era fácil: proponer al azar acertaba en 3 días. Ahora hay de 9 a 64 recursiones posibles y 120 días.
- **Rompecabezas de 8 piezas.** Las metas a 4–20 pasos al azar quedaban muy cerca (88 % de día). Ahora son caminatas de 8 a 24 pasos sin devolverse.
- **Fotos ruidosas.** Con ruido 0,45 el código se repetía solo el 69 % de las veces y fallaban todos; se bajó a 0,35. En Primeras palabras, de 0,35 a 0,3.
- **Recetas.** Se duplicó el entrenamiento salvo con 5 discos y se agregaron 10 noches, la noche única y los rivales `cuanto_falta` y `vivido`.
- Los ensayos usan otros ajustes que la corrida final: no se comparan entre sí.

**Lectura.** STRIPS-WM (v2, CoRL 2026) se leyó completo desde el espejo público de arXiv en Google. No tiene noche ni guía aprendida: busca a ciegas, en anchura. Su rival WM-BFS (sección 6) busca en códigos FSQ con un predictor entrenado con error cuadrático: es casi nuestra versión `100011` de día. DeepCubeAI (RLJ 2024) sí aprende una guía solo con pasos imaginados y compara estados por igualdad exacta. **Es el pariente más cercano de Recetas y faltaba en el PDF.**
- **Error propio en `d3` (07:26 UTC).** Una sangría mal puesta hacía caer las primeras corridas de Recetas al medir al rival despierto. Lo anterior a ese punto vale. La repetición reconstruye las mismas redes, comprueba que reproduce el resultado de día y mide solo los despiertos.

## Resultados de los mundos complejos (parcial, mañana del 31-12)

- La máquina se apagó entre las 8:50 y las 10:30 UTC; la cola se retomó. Informe parcial con 6 semillas (3 en Escondite y Enfoque).
- Regla de decisión de Recetas: se cumple en 4 de 5 mundos (falla en 5 discos, donde clasificar no se distingue de distancia).
- En contra: con 6 y 7 discos, pensar más de día con el costo de 10 noches alcanza más metas que dormir. En el rompecabezas gana dormir. «Idéntico» y «parecido» empatan en los cinco.
- Contar: repasar lo propio estorba (claro en 30 palabras). Contra azar con igual esfuerzo solo gana con claridad en 30.
- Tablas del PDF: `python3 tablas_pdf.py` y recompilar.

**Final (14:00 UTC).** Recetas 10 semillas por mundo; Contar 10 (7 en «20, oyendo mal»); los otros cuatro, 6. Quedaron 35 corridas sin hacer por la hora tope. La regla de Recetas se cumple en los 5 mundos (en 5 discos, clasificar por poco: +5 ± 5). Con fotos ruidosas «parecido» gana a «idéntico» por 1,1 ± 0,9 puntos. Contar soñando gana a azar en 20 y 30 palabras.
