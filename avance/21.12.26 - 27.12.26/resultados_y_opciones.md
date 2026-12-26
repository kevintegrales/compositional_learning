# Resultados de la búsqueda y opciones para avanzar

**Borrador: faltan 6 comparaciones y el cruce con contextos.** 26 de diciembre de 2026. Conclusiones superficiales: sirven para elegir una dirección, no para citarlas como resultado final.

## En breve
- **Casi todas las combinaciones con sentido claro ya se usaron.** De las que no son dudosas, solo tres siguen sin evidencia:
  `101100`, `101111` y `110111`. Dos de ellas probablemente ya existen.
- **Lo que falta son comparaciones, más que combinaciones.** Pasamos de 5 a **13 aristas limpias**, de 192.
- **La identidad exacta es la pieza menos aislada.** Solo dos comparaciones limpias cambian «igual» por «parecido» sin tocar nada
  más. Son pequeñas y apuntan en sentidos opuestos.
- **Mi recomendación:** la opción A, comparar identidad exacta con parecido dentro de un mismo modelo.

## Qué encontramos
| | Antes | Ahora |
|---|---:|---:|
| Vértices usados, con evidencia firme | 17 | 17 |
| Vértices usados, agregados y con segunda revisión | – | 12 |
| Vértices con un solo lector o confianza media | – | 6 |
| Vértices que nadie usa sin dudas en lo revisado | 47 | 29 |
| Aristas limpias | 5 | 13 |

De esos 29, 26 ya estaban marcados como combinaciones dudosas en la rúbrica. Las cifras del informe entregado no cambian.

Leímos 291 papers. Un segundo revisor (Opus) volvió al texto en 63 comparaciones que parecían cambiar una sola pieza; una más la
revisé yo. **Quedaron 28 limpias, de 21 papers.** De los 21, solo 7 llegaron por las consultas dirigidas, pero traen casi
toda la evidencia de identidad exacta.

### Qué dice cada pieza
Cuenta solo las 28 comparaciones limpias nuevas. «Gana» se refiere a la métrica de cada paper.

| Pieza | Aristas limpias (antes → ahora) | Qué se ve |
|---|---:|---|
| 1 Capacidad | 1 → 2 | Una comparación, débil: empate. |
| 2 Geometría | 1 → 4 | **Resultado mixto.** Entregar el vector gana en unos usos y el índice en otros, incluso dentro de un mismo paper. |
| 3 Pérdida | 1 → 2 | Gana la entropía cruzada en las 4, aunque en un paper depende de cuántas clases se usen. |
| 4 Modos | 1 → 2 | Mixto: gana 4 veces, pierde 2 y empata o depende 4. |
| 5 Redondeo | 1 → 1 | Nada nuevo. Casi siempre cambia junto con la capacidad. |
| 6 Identidad | 0 → 2 | 7 comparaciones, pero 5 quitan el mecanismo entero. Solo 2 aíslan la igualdad exacta. |

**Las dos que aíslan la igualdad exacta** están en `000000–000001`: contar casillas gana a estimar la densidad en un laberinto 2D
(1703.01260), y agrupar estados con tolerancia acelera un poco más que exigir igualdad (2310.06513), con una diferencia menor que
la variación entre corridas.

## Opciones para avanzar

### A. ¿Hace falta que sea *igual*, o basta con que sea *parecido*? (recomendada)
- **Arista:** `100010–100011`: latente compacto y redondeado, con y sin identidad exacta.
- **Qué se haría:** un solo modelo, y cambiar únicamente la regla que decide si dos estados son el mismo al reutilizar, buscar o contar.
- **Qué hay:** los dos extremos ya se usan, así que hay referencias. Las dos comparaciones limpias que existen ahí quitan el mecanismo
  completo; ninguna lo reemplaza por parecido.
- **A favor:** es la pregunta menos respondida, el experimento es barato y conecta con sueño-vigilia, donde se guardan y reutilizan
  programas.
- **Riesgo:** con códigos muy pequeños, «igual» y «parecido» casi coinciden. Hay que elegir un caso donde se separen.

### B. ¿Cuándo conviene entregar el índice y cuándo el vector?
- **Arista:** `100010–110010`, o `100100–110100`, que está cerca de NLI y no tiene comparación limpia.
- **Qué hay:** cinco papers nuevos con resultados que no coinciden. En 2608.03127 el índice gana hasta 1.024 códigos y pierde con 2.048.
- **A favor:** hay un desacuerdo real que explicar.
- **Riesgo:** aporta más una explicación que un modelo nuevo, y es la opción con más trabajo previo.

### C. Construir una combinación que no encontramos
| Vértice | En palabras | Vecinos usados | Advertencia |
|---|---|---:|---|
| `101100` | Compacto, entropía cruzada, conserva varias alternativas, **sin redondear** | 3 | La mejor de las tres. Dos papers quedan a un bit dudoso (2010.08713 y 2211.15089). |
| `101111` | Todo activo, pero entregando el vector | 5 | Tres condiciones están a un bit de distancia; Memoised Wake-Sleep probablemente ya la usa. |
| `110111` | Todo activo, salvo la entropía cruzada | 4 | WorldCoder y otro sistema con LLM probablemente ya la usan. |

- **A favor:** es lo más parecido a «un modelo nuevo».
- **Riesgo:** que nadie la use no significa que sirva. Sin una razón previa para que funcione, es una apuesta.

**A y C se pueden combinar:** partir por A y, si la regla importa, usarla para diseñar el modelo.

## Qué no podemos afirmar
- **Que una combinación esté vacía.** Solo que no la encontramos. Quedan 116 papers prioritarios sin texto, 48 guardados por recorte y
  miles que pasaron el cribado sin leerse.
- **Que una pieza sea mejor en general.** Las tareas y métricas son distintas, y 5 de las 8 aristas nuevas dependen de un solo paper.
- **Que las lecturas sean definitivas.** Las hicieron modelos de la misma familia. El segundo revisor rechazó más de la mitad de las
  comparaciones que el primero marcó con un solo cambio, y no revisó las que el primero ya había marcado con varios.

## Criterios que hay que fijar (tarea 2)
1. **SimNorm:** está codificado de una forma en TD-MPC2 y de otra en DCWM. De esto depende si `010000` cuenta como usado por TD-MPC2.
2. **Umbral de capacidad:** 2505.10562 usa 17 bits por código, justo sobre el límite de 16. De ahí sale `010010` y una arista limpia.
3. **Identidad solo al entrenar:** ¿cuenta como pieza 6 si al usar el modelo ya no se compara nada? Mueve casos entre `100110` y `100111`.
4. **Esperanza más incertidumbre:** ¿es conservar varias alternativas? De eso depende un caso de `001100`.
5. **DreamCoder y Memoised Wake-Sleep:** hay que codificarlos por dominio, porque su agregado mezcla casos.

## Dónde está todo
En `hipercube/compositional_hipercube/busqueda/lectura/`: `mapa_vertices.csv` y `mapa_aristas.csv` (el mapa), `verificacion/juicio_*.jsonl`
(segunda revisión) y `fichas/` (lecturas con citas literales). Los mapas conceptuales están en `mapas_busqueda.md`.
