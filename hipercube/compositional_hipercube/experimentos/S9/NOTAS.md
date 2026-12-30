# S9 · Notas

## Qué se buscó en lo que ya conocemos
- **Separar la regla de guardar de la de leer ya existe** en la libreta despierta: Neural Episodic Control (1703.01988) corrige una fila solo si la clave es idéntica y al leer promedia vecinas parecidas (página de A6, tomado de nuestra ficha). Es la misma forma que ganó aquí. No la prueba dormida.
- **Memoised Wake-Sleep** (2007.03132, nuestra ficha): quita repetidos idénticos al guardar; no compara con parecidos.
- **PTSA** (2310.06513) y **DeepCubeAI**: los más cercanos, según S8. Ninguno mueve la regla por separado de día, de noche y al decidir. No se hizo una búsqueda nueva: «no encontrado» no es «no existe».
- **Resultados propios:** A3 cambiaba la regla de día y de noche a la vez. Ver «Lo más importante».

## Lo más importante
**La conjetura del experimento central mezclaba dos efectos opuestos.** La tabla de `91_experimento_central.md` (−6, 0 y +9 a favor de «igual» sobre tolerar 2, con 400, 800 y 1.600 paseos) viene de mover día y noche juntos. Aquí, juntos, sale −6,5, −0,9 y +7,1: lo mismo. Por separado, con «el más parecido» al decidir:

| Tolerar 2 menos «igual» | 400 | 800 | 1.600 |
|---|---|---|---|
| solo de noche | +13,5 | +14,1 | +1,6 |
| de día, 800 paseos, con noche tolerar 2 | | −13,2 | |

Tolerar de noche ayuda y de día daña. «Con mucha experiencia conviene ser exigente» venía del día, no de la noche.

## Decisiones y cambios
- El plan se subió a las 21:08 UTC, antes de correr. Todos los cambios están fechados en `PLAN.md`.
- **Programas con otro nombre.** Con `mapa.py`, los procesos en paralelo cargaban el de S1. Se detectó porque el programa se cayó.
- **Comprobación contra S1:** el mapa repite sus cifras exactas en las seis corridas probadas. En la libreta, el programa de S1 con el mismo sorteo da el mismo 1,316.
- **Tolerancia fija**, con la regla escrita antes: 2 en el mapa, 1 en la libreta.
- Las reglas del día no gastan lo mismo en el mapa: con 1.600 paseos, «igual» hace 2.055 predicciones y tolerar 2 hace 187.
- El que repasa y piensa gasta entre 11.700 y 15.600 predicciones frente a 10.000 del sueño, porque se reparten en números enteros. Es a su favor. La otra versión gasta menos (2.800 a 7.800) y rinde casi igual.
- Se detuvo una espera en segundo plano por tiempo; no era una corrida y no se perdió nada.

## Cuántas cosas se probaron
84 combinaciones de reglas con sueño y 6 del despierto en el mapa; 66 con sueño y 13 sin él en la libreta. Semillas 0–4. No se usaron 20–29 ni 100–149. De S1 se releyeron los CSV de 20–39 para estimar la variación.

## Límites
- Cinco semillas, y muchas combinaciones: esto orienta, no prueba.
- «Peso de una perilla» exagera un poco: toma la mejor y la peor regla vistas.
- *Llaves* tiene 640 lugares y con 800 paseos ya se pisó el 98 % (`resultados/cobertura.csv`). Un sueño casi no tiene lugar desconocido con el que confundirse.

- **No unir nada de día también funciona en el mapa**, si después se tolera: 85,1 % frente a 84,1 % con «igual» (800 paseos, noche tolerar 2, el más parecido al decidir). Pero la noche gasta 29.600 predicciones en vez de 1.663: no es el mismo esfuerzo.

## Para otras ideas
- **Coordinador:** qué cambiar en `91_experimento_central.md` está frase por frase al final de estas notas.
- **S1:** su resultado contra «repasar y pensar» usa «igual» al decidir y ruido 0,2. Con más ruido se da vuelta; con tolerancia al decidir vuelve a ganar el sueño.
- **S5:** en el mapa, tolerar de noche no filtra mejor: recupera sueños buenos que «igual» botaba por una o dos casillas. Coincide con su piloto (ayuda la pega, no el filtro).
- **A15:** su conjetura, flexible al unir y estricto con los sueños, sale al revés.
- **A13, A14:** en la libreta, el temblor hace mucho daño al decidir. Mirar dos veces podría valer más ahí (conjetura).
- **Todas las de libreta:** con el mismo modelo, dos noches difieren en 0,30 por pura suerte. Repetir la noche es más barato que agregar semillas.

## Cómo repetir
`python3 tres_mapa.py control|piloto|ancho|poco`, `python3 tres_libreta.py control|piloto|decidir`, `python3 analizar.py`, `python3 figuras.py`. El mapa tarda unos 5 minutos y la libreta unos 35 por tanda, con 4 núcleos.

## Revisión escéptica (30 de diciembre, posterior al plan)
Informe y datos en `resultados/revision_40_49/`. Veredicto: se sostiene con reservas. Las **semillas 40–49 quedan usadas**. Recalculamos cada punto con `python3 comprobar_revision.py`, sin correr experimentos; la salida está en `resultados/comprobar_revision.txt`.

| Observación | ¿Se confirma? | Qué se hizo |
|---|---|---|
| En el mapa, que pese más el día depende de cómo se decide | Sí: 8,0 el día y 9,7 la noche con «el más parecido»; 11,1 y 8,4 en las nuevas | Corregido |
| En la libreta, la noche no da casi lo mismo | Sí: con ruido 0,2 y 0,4, −0,21 y +0,31 en las nuestras; −0,24 y +0,29 en las nuevas | Corregido |
| Ventaja de noche exagerada en el mapa | Sí: 14,1 y 8,8 con 800 paseos. Con 400 no: 13,5 y 14,5 | Corregido |
| 3C concluye igual que 3B | Sí | Tabla nueva, y cambiamos la recomendación a C |
| El empate no es lo más probable | Sí: 0,42 a 0,57 con 15 semillas; 0,20 a 0,31 con las nuevas | Corregido; se informa por ruido |
| Falta decir qué pasa con un sueño desconocido | Sí, así está en el código | Pregunta 7 |
| Falta un rival más fuerte | Sí | Pregunta 6 |
| La pregunta 2 era despareja | Sí | Corregido |

**Un matiz, no un desacuerdo.** Que tolerar estorbe con poco temblor vale solo si se decide con «igual». Decidiendo con tolerar 2, con ruido 0,2 suma 0,12 ± 0,10 (15 semillas). Por eso, con la opción 1B desaparece el cruce que A20 quería mostrar, y conviene informar también el caso «igual».

## Qué cambiar en `web/apunte/91_experimento_central.md`
No se editó ese archivo. Lo que sigue se puede cambiar ya, sin esperar decisiones:

| Dice | Debería decir |
|---|---|
| «Hasta correrlo no podemos decir que dormir ayuda.» | «[[S1]] ya lo probó en pequeño: con el mismo esfuerzo, soñar queda adelante en el mapa por 5,1 ± 1,5 puntos, justo en el margen que habíamos fijado. Todavía no alcanza para decir que dormir ayuda.» |
| «El mismo número de correcciones, con recuerdos reales en lugar de sueños» (tabla, fila «Mismo esfuerzo despierto») | «El mismo número de correcciones, con recuerdos reales en lugar de sueños. Además, usa el modelo al decidir» |
| «De día y al decidir, la regla queda fija en {{igual}}; esas otras dos perillas se mueven aparte, en [[S9]].» | «De día la regla queda fija en {{igual}}: en [[S9]] fue lo mejor en las dos mitades. Al decidir está por definirse: [[A3]] y [[S1]] ya usaban en el mapa el lugar más parecido, y en la libreta esa elección cambia quién gana.» |
| «Los pilotos apuntan a que depende de cuánto vivió el agente. Con el mapa ya soñado, esta es la ventaja de {{igual}} sobre tolerar 2:» | «Antes creíamos que dependía de cuánto vivió el agente. Esa idea venía de [[A3]], que cambiaba la regla de día y de noche a la vez. [[S9]] las separó. Esta es la ventaja de {{igual}} sobre tolerar 2, en puntos:» |
| La tabla «Paseos / Diferencia / Con 5 semillas» (−6, 0, +9) | La tabla de abajo |
| «Tendría sentido: con poca experiencia hay que atreverse a unir, y con mucha conviene ser exigente.» | «De noche, {{igual}} no gana en ningún tamaño: bota sueños buenos por una o dos casillas. La ventaja con mucha experiencia venía del día. En la libreta depende del temblor: si se decide con {{igual}}, tolerar de noche estorba con poco temblor y ayuda con mucho.» |
| «**Es una conjetura nacida de mirar estos datos**, así que hay que probarla con semillas nuevas.» | «Son 5 semillas nuestras y 10 del revisor. Sigue siendo un piloto: falta confirmarlo con las semillas reservadas.» |
| «Con lo que varían los pilotos, sin azar el margen de error sería de hasta ±10 puntos. Con unas 35 bajaría a ±5. Aun así, solo podríamos declarar ganadora a una regla si la ventaja real ronda los 10 puntos o más; una menor quedaría como «no alcanza para concluir».» | «Con 50, la ventaja real tendría que ser de unos 7 puntos para soñar contra estar despierto, y de 8 a 9 entre reglas de la noche, con 800 paseos. Una menor quedaría como «no alcanza para concluir».» |
| «Con azar varía todavía más. Antes de fijar el plan hay que medir mejor cada corrida, con más episodios de prueba, y recalcular. Reservamos desde ya las semillas **100 a 149**.» | «Con azar, la suerte de cada noche pesa mucho: conviene repetirla unas diez veces por modelo. Para declarar una regla ganadora haría falta una ventaja de unos 0,3, y lo visto entre reglas de la noche es 0,17. Las semillas **100 a 149** siguen reservadas.» |
| «con azar, el margen se fija después del ajuste» | «con azar, 0,2 de recompensa, el margen de [[S1]] (propuesto)» |
| «1. [[S8]]: comprobar que el hueco del sueño es real.» y los puntos 2 y 3 | «[[S8]], [[S1]] y [[S9]] ya están hechas y revisadas. Falta responder las siete preguntas de `experimentos/S9/PLAN_FINAL.md` y cerrar el plan.» |

Tabla que reemplaza a la de −6, 0 y +9 (S9 al decidir usa el lugar más parecido, como A3):

| Paseos | Día y noche juntos | Solo de noche | Juntos, revisor | Solo de noche, revisor |
|---|---|---|---|---|
| 400 | −6,5 | −13,5 | −7,8 | −14,5 |
| 800 | −0,9 | −14,1 | +9,0 | −8,8 |
| 1.600 | +7,1 | −1,6 | +10,6 | −1,8 |

**Esperan una decisión de Kev** (no cambiarlas todavía): «ambos con {{igual}}» en «Cómo se decide» (pregunta 1), la fila «Cuánto vivió: 400, 800 o 1.600 paseos» en cuanto a qué tamaño decide (pregunta 3), y el rival despierto de la libreta (pregunta 6). Conviene agregar una frase sobre los sueños que caen en un lugar desconocido (pregunta 7).
