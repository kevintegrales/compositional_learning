# Consultas dirigidas a las piezas 2 y 6

26 de diciembre de 2026 · **Propuesta: no se ha ejecutado ninguna.**

## Por qué estas piezas
- La búsqueda por citas trajo pocos candidatos de la pieza 2 (31) y de la 6 (27), de 2.849.
- Uniendo los dos corpus quedan **0 vértices sin ninguna evidencia, y todos tienen la pieza 6 activa y la pieza 1 apagada**:
  .
- Las 16 consultas apuntan a 40 vértices: los 32 con la pieza 6 y otros 8 con la pieza 2 activa y sin redondeo.

## Las consultas
Van en inglés y sin guiones, porque el buscador de Semantic Scholar los maneja mal. Describen la idea; no nombran papers ni
métodos conocidos, para no encontrar solo lo que ya buscábamos.

### Pieza 2 · `?0??1?` frente a `?1??1?`
| | Consulta | Qué busca |
|---|---|---|
| A1 | `one hot versus codebook embedding as input discrete latent codes` | El mismo código entregado como one-hot o como vector del diccionario |
| A2 | `token embeddings learned from scratch versus codebook vectors vector quantized` | Tabla de embeddings propia o vectores del VQ |
| A3 | `integer label encoding versus one hot encoding discrete latent state world model` | Etiqueta entera o one-hot en un modelo del mundo |

### Pieza 2 sin redondeo · `?1??0?`
| | Consulta | Qué busca |
|---|---|---|
| B1 | `gumbel softmax soft relaxation versus hard discrete latent variables comparison` | One-hot blando frente a código duro |
| B2 | `simplex latent representation softmax groups without quantization` | Vectores de probabilidad por grupos, sin redondear |
| B3 | `full categorical distribution instead of sampled one hot latent state dynamics model` | Entregar la distribución completa en vez de una muestra |

### Pieza 6 con estado continuo · `????01`
| | Consulta | Qué busca |
|---|---|---|
| C1 | `state hashing visit counts exploration deep reinforcement learning` | Contar visitas con una clave discreta |
| C2 | `archive of discretized cells return to state exploration` | Guardar y retomar estados por celda |
| C3 | `episodic memory table exact state lookup reinforcement learning` | Tabla que se consulta por igualdad de estado |
| C4 | `merging identical states transposition table tree search learned model` | Fusionar estados iguales al planificar |

### Pieza 6 con redondeo · `????11`
| | Consulta | Qué busca |
|---|---|---|
| D1 | `graph search planning over discrete latent states learned world model` | Buscar en un grafo de estados discretos aprendidos |
| D2 | `program synthesis observational equivalence pruning duplicate programs neural guided search` | Eliminar programas repetidos durante la búsqueda |
| D3 | `library learning reusable abstractions program synthesis ablation` | Reutilizar piezas identificadas |

### Piezas 2 y 6 · `?1???1`
| | Consulta | Qué busca |
|---|---|---|
| E1 | `learned propositional symbols from images classical planning autoencoder` | Símbolos aprendidos que usa un planificador clásico |
| E2 | `tabular planning on discrete codes learned from observations one hot` | Planificación por tabla sobre códigos aprendidos |
| E3 | `extracting finite state machine from recurrent network discrete hidden states` | Estados internos discretos tratados como un autómata |

## Reglas, fijadas antes de buscar
1. **Buscador:** Semantic Scholar, búsqueda por relevancia, sin filtro de año ni de área.
2. **Cuántos se miran:** los primeros 30 de cada consulta, en total a lo más 480. Si entre los puestos 21 y 30 hay 3 o más
   marcados «sí», se miran otros 30 de esa consulta, una sola vez.
3. **Registro:** se guardan la fecha, la consulta y la lista completa de resultados con su orden, incluidos los descartados. El
   orden del buscador cambia con el tiempo: lo repetible es partir de la lista guardada.
4. **Sin la regla de 3 citas:** estos papers se buscan justo porque las citas no llegan a ellos. El resto del camino es igual:
   cribado por título y resumen con la misma pauta, y después texto completo.
5. **Vía de entrada:** quedan marcados como «búsqueda dirigida». Si vuelve un huérfano, entra por esta vía y se dice que ya lo
   conocíamos. Le puede pasar al paper de `100001` con C1, porque la rúbrica ya nombraba el conteo por hash.
6. **Consultas nuevas o cambiadas:** se agregan con otro número y su motivo. No se borran las que den poco.

## Qué podremos decir después
- Que buscamos estas dos piezas a propósito y qué encontramos.
- **No** que un vértice puntual está vacío: las consultas cubren familias, no fijan las piezas 1, 3 y 4. Cuando elijas un vértice,
  hará falta una búsqueda propia para él.

## Costo
La búsqueda no gasta tokens. Cribar 480 papers costaría a lo más unos 390.000 (unos 800 por paper, según el nivel 1), y menos si
hay repetidos o ya cribados. La regla 2 podría aumentarlo.
