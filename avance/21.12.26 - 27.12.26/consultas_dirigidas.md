# Consultas dirigidas a las piezas 2 y 6

26 de diciembre de 2026 · **Propuesta: no se ha ejecutado ninguna.** La lista que usa el script es
`busqueda/consultas_dirigidas.csv`.

## Por qué estas piezas
- La búsqueda por citas trajo pocos candidatos de la pieza 2 (31) y de la 6 (27), de 2.849.
- Las consultas apuntan a 40 vértices: los 32 con la pieza 6 activa y otros 8 con la pieza 2 activa y sin redondeo. Uniendo los dos
  corpus, **solo 5 de esos 40 tienen evidencia firme**. Los otros 35 tienen solo condiciones ambiguas.

## Cómo se leen
`|` es «o», `+` es «y», y las comillas piden la frase exacta. Cada paréntesis es una idea con sus sinónimos. Se busca en título y resumen.

### Pieza 2 · `?0??1?` frente a `?1??1?`

**A1. El mismo código como one-hot o como vector del diccionario**
```text
("one hot" | onehot) + (codebook | "discrete codes" | "discrete representation" | "discrete latent" | "vector quantized" | "vector quantization")
```
**A2. Vectores del diccionario o índices con tabla propia**
```text
("codebook vectors" | "codebook embeddings" | "code embeddings" | "code indices" | "token indices") + (quantized | quantization | codebook) + (compare | versus | instead | ablation)
```
**A3. Etiqueta entera o one-hot**
```text
("label encoding" | "integer encoding" | "ordinal encoding") + ("one hot" | onehot) + ("neural network" | "deep learning" | latent | "reinforcement learning")
```

### Pieza 2 sin redondeo · `?1??0?`

**B1. Código blando frente a código duro**
```text
("gumbel softmax" | "concrete distribution" | "continuous relaxation") + ("discrete latent" | "discrete representation" | "categorical latent")
```
**B2. Vectores de probabilidad por grupos, sin redondear**
```text
(simplex | simplicial) + ("latent representation" | "representation learning" | "latent state" | "world model") + (softmax | categorical | discrete | sparse)
```
**B3. Entregar la distribución completa en vez de una muestra**
```text
("categorical distribution" | "probability vector" | "soft tokens" | "expected embedding") + ("world model" | "latent dynamics" | "discrete latent")
```

### Pieza 6 con estado continuo · `????01`

**C1. Contar visitas con una clave discreta**
```text
(hashing | "hash codes" | "visit counts" | "visitation counts" | "count based") + (exploration) + ("reinforcement learning")
```
**C2. Guardar y retomar estados por celda**
```text
(archive | cells | "discretized states") + ("hard exploration" | "sparse rewards" | "deep exploration") + ("reinforcement learning")
```
**C3. Tabla que se consulta por estado**
```text
("episodic control" | "episodic memory" | "lookup table") + ("state representation" | "latent state" | "discrete states" | "state abstraction") + ("reinforcement learning")
```
**C4. Fusionar estados iguales al planificar**
```text
(transposition | "identical states" | "duplicate states" | "state merging" | "state aggregation" | "state abstraction" | "acyclic graph") + ("tree search" | mcts | "graph search")
```

### Pieza 6 con redondeo · `????11`

**D1. Buscar en un grafo de estados discretos aprendidos**
```text
("graph search" | "shortest path" | "graph planning" | "search algorithm") + ("discrete latent" | "discrete representation" | "latent graph" | "discrete world model" | "discrete states") + (learned | learning)
```
**D2. Eliminar programas repetidos al buscar**
```text
("observational equivalence" | "equivalent programs" | "program equivalence" | "redundant programs" | "semantically equivalent") + ("program synthesis" | "program induction")
```
**D3. Reutilizar piezas identificadas**
```text
("library learning" | "learned library" | "reusable abstractions" | "learning abstractions") + ("program synthesis" | "program induction" | "inductive synthesis")
```

### Piezas 2 y 6 · `?1???1`

**E1. Símbolos aprendidos que usa un planificador clásico**
```text
("symbolic planning" | "classical planning" | "classical planner" | pddl) + (images | pixels | "raw observations") + (autoencoder | latent | "discrete representation" | symbols)
```
**E2. Planificación por tabla sobre códigos aprendidos**
```text
(tabular | "value iteration" | "dynamic programming" | "markov chain") + ("discrete codes" | "discrete latent" | "discrete representation" | "vector quantized" | "discrete abstraction") + ("reinforcement learning" | planning | "world model")
```
**E3. Red recurrente convertida en autómata**
```text
("finite state machine" | automaton | automata) + ("recurrent neural network" | "recurrent network" | "recurrent policy" | "recurrent policies") + (extract | extraction | quantized | discretization)
```

## Qué las hace reproducibles
1. **Condición exacta, no ranking.** El buscador masivo de Semantic Scholar devuelve todos los papers que cumplen la condición. No
   dependemos de su orden de relevancia, que cambia y no se puede explicar.
2. **Fecha de corte:** 26-12-2026. Lo publicado después no entra.
3. **Orden propio:** un paper suma 3 puntos por cada término en el título y 1 por cada uno en el resumen. Los empates se ordenan por
   identificador.
4. **Tope igual para todas:** se criban los primeros 30 papers nuevos de cada consulta. Los que quedan fuera se anotan como «sobre el
   tope», con su número. Una consulta con más de 5.000 resultados no se usa: se acota y se registra con otro número.
5. **Todo queda guardado:** consulta, fecha, lista completa, orden y destino de cada paper. El script rechaza una consulta que haya
   cambiado después de ejecutarse.
6. **Mismo camino después:** cribado con la misma pauta y luego texto completo. No se exigen 3 citas con semillas, porque estos papers
   se buscan justo donde las citas no llegan.

Lo que no controlamos: Semantic Scholar agrega y corrige registros. Otra persona obtendría casi la misma lista, y la nuestra guardada
permite ver la diferencia.

## Qué probé sin buscar nada
Simulé las consultas sobre los 67.072 artículos que ya teníamos descargados. Calzan 127. Ajusté cuatro consultas (B3, C2, C4 y E2)
antes de fijarlas: B3 traía papers de otro tema y las otras tres eran muy estrechas.

- Recuperan papers conocidos: DCWM con A1, `#Exploration` con C1 y *Monte-Carlo Graph Search* con C4. **No es una prueba
  independiente:** yo ya conocía esos papers, y a C4 le agregué el término que recupera el suyo.
- A3 y E2 no encontraron nada en esa muestra, que viene de las citas. En el buscador completo pueden traer resultados.

## Huérfanos
El paper de `100001` (`#Exploration`) volvería por C1. Quedaría con vía «búsqueda dirigida» y con la nota de que ya lo conocíamos.

## Qué podremos decir después
- Que buscamos estas dos piezas con reglas fijas, y qué encontramos.
- **No** que un vértice puntual está vacío: las consultas no fijan las piezas 1, 3 y 4. Cuando elijas uno, hará falta una búsqueda propia.

## Costo
La búsqueda no gasta tokens. Cribar da a lo más 480 papers, unos 390.000 tokens (unos 800 por paper, según el nivel 1).
