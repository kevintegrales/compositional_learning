# Búsqueda corta sobre la dirección A: resultado

27 de diciembre de 2026. Pregunta y reglas en `PROTOCOLO.md`.

**Respuesta:** no encontramos un trabajo que, sobre un modelo de mundo aprendido, cambie solo la regla de identidad exacta. Usar identidad
exacta en esos modelos sí existe, así que por sí solo no sería una novedad.

| Paso | Papers |
|---|---:|
| Candidatos únicos | 702 |
| Pasan el filtro de dos lectores | 190 |
| Con texto, sin contar un repetido | 110 |
| Sin copia accesible | 79 |
| Revisados por un segundo lector | 71 |

Categorías finales: 0 `precedente`, 6 `comparado`, 18 `usado`, 60 `cercano` y 26 `no`. Entre los 71 revisados hay cuatro textos con dos claves.

## Identidad exacta con estados aprendidos por una red
Son 7 papers de 5 líneas de trabajo. Todos buscan llegar a una meta; ninguno es de control con recompensa.

| Trabajo | Qué hace | Por qué no responde la pregunta |
|---|---|---|
| DeepCubeAI (`s2_0367b1f4541e`) | Redondea y compara vectores binarios al buscar | No prueba el mismo modelo sin la regla ni con una aproximada |
| STRIPS-WM (2606.06832) | Meta por código exacto o por código más cercano, con el mismo modelo | Cambia también el algoritmo de búsqueda |
| EKR (2611.22470) | Conteo por casillas exactas o memoria por parecido, sobre un modelo continuo | Cambia también la forma de usar la memoria; el conteo apenas se describe |
| VQ-WM (2610.25600) | Búsqueda en anchura sobre códigos predichos | No quita la regla |
| Latplan (1705.00154, 1903.11277, 2107.00110) | Planifica con símbolos binarios aprendidos | No quita la regla |

PPGS (2110.06149) sí compara con y sin reconocer estados, pero los reconoce por distancia, no por igualdad.

## Límites
- 79 papers no se pudieron leer, y la primera lectura fue dirigida (por secciones y palabras), no de principio a fin.
- Las consultas no recuperan dos trabajos cercanos que ya conocíamos: 2012.11045, que usa un simulador real, y 2301.11490.
- Todos los lectores son modelos de lenguaje. El segundo revisor bajó de categoría 40 de los 59 marcados como `usado`.

## Cómo repetirlo
`buscar.py`, `juntar.py`, `textos.py` y `otras_copias.py`; lecturas en `fichas_*.jsonl` y segunda revisión en `revision.jsonl`. El mapa se
arma con `../hacer_mapa.py`.
