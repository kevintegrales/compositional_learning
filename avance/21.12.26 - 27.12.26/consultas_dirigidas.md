# Consultas dirigidas a las piezas 2 y 6

26 de diciembre de 2026 · **Propuesta, versión 2: no se ha ejecutado ninguna.**

## Por qué estas piezas
- La búsqueda por citas trajo pocos candidatos de la pieza 2 (31) y de la 6 (27), de 2.849.
- En el corpus general, **14 de los 64 vértices no tienen ninguna evidencia, y los 14 tienen la pieza 6 activa y la 1 apagada**.
- Al unirlo con el corpus de sueño-vigilia no queda ninguno sin evidencia, pero 47 tienen solo evidencia ambigua; 28 de esos
  tienen la pieza 6 activa.
- Las 16 consultas apuntan a 40 vértices: los 32 con la pieza 6 y otros 8 con la pieza 2 activa y sin redondeo.

## Qué cambió respecto de la versión 1
Antes se miraban los primeros 30 resultados «por relevancia», un orden que decide el buscador y que nadie puede repetir. Ahora
cada consulta es una **condición lógica**: un paper cumple o no cumple. Se lee así:

- `+` es «y», `|` es «o»; las comillas buscan la frase completa y `*` acepta cualquier final (`hash*`: *hashing*, *hashes*).
- Se busca en el título y el resumen. Las consultas describen la idea; no nombran papers ni métodos.

## Las consultas

### Pieza 2 · `?0??1?` frente a `?1??1?`

**A1. El mismo código entregado como one-hot o como vector del diccionario**
```text
("one hot" | "multi hot") + (codebook | "discrete latent" | "discrete representation" | "discrete codes" | "vector quantized" | "vector quantization")
```

**A2. Tabla de embeddings propia o vectores del VQ**
```text
("token embeddings" | "embedding table" | "embedding layer") + (codebook | "vector quantized") + ("from scratch" | initializ* | reuse | "codebook vectors" | "codebook embeddings")
```

**A3. Etiqueta entera o niveles ordenados frente a one-hot**
```text
("one hot" | categorical) + ("label encoding" | "integer encoding" | "ordinal encoding" | "scalar quantization") + ("reinforcement learning" | "world model" | "latent dynamics" | "dynamics model" | latent)
```

### Pieza 2 sin redondeo · `?1??0?`

**B1. One-hot blando frente a código duro**
```text
("gumbel softmax" | "concrete distribution" | "continuous relaxation" | "soft quantization") + ("discrete latent" | "categorical latent" | "discrete representation" | codebook) + (hard | "straight through")
```

**B2. Vectores de probabilidad por grupos, sin redondear**
```text
(simplicial | simplex) + (embedding | latent | representation) + (softmax | normalization) + ("self supervised" | "reinforcement learning" | "world model" | "latent dynamics" | "dynamics model")
```

**B3. Entregar la distribución completa en vez de una muestra**
```text
("categorical distribution" | "soft tokens" | "token probabilities" | "expected embedding") + ("world model" | "latent dynamics" | "dynamics model")
```

### Pieza 6 con estado continuo · `????01`

**C1. Contar visitas con una clave discreta**
```text
("count based" | "visit count" | "visitation count" | "state count" | "pseudo count") + (hash* | discretiz* | "state abstraction") + exploration
```

**C2. Guardar y retomar estados por celda**
```text
archive + (cells | discretiz* | "state abstraction") + exploration + "reinforcement learning"
```

**C3. Tabla que se consulta por igualdad de estado**
```text
("episodic memory" | "episodic control") + (table | tabular | hash* | "exact match") + "reinforcement learning"
```

**C4. Fusionar estados iguales al planificar**
```text
(transposition | "graph search" | "state merging" | "merging states") + ("tree search" | "monte carlo") + (neural | learned)
```

### Pieza 6 con redondeo · `????11`

**D1. Buscar en un grafo de estados discretos aprendidos**
```text
("discrete latent" | "discrete representation" | "discrete codes" | "vector quantized" | "vector quantization" | "discrete world model") + ("graph search" | "tree search" | "shortest path" | "breadth first") + ("reinforcement learning" | "world model" | "latent dynamics" | "dynamics model" | planning)
```

**D2. Eliminar programas repetidos durante la búsqueda**
```text
("observational equivalence" | "equivalent programs" | "redundant programs" | "equality saturation") + ("program synthesis" | "program search" | "program induction")
```

**D3. Reutilizar piezas identificadas**
```text
("library learning" | "learned library" | "reusable abstractions" | "learning abstractions" | "learning libraries") + (program | programs)
```

### Piezas 2 y 6 · `?1???1`

**E1. Símbolos aprendidos que usa un planificador clásico**
```text
(propositional | symbolic | PDDL) + "classical planning" + (images | pixels | visual) + (autoencoder | latent)
```

**E2. Planificación por tabla sobre códigos aprendidos**
```text
(tabular | "value iteration" | "lookup table") + ("discrete latent" | "discrete representation" | "discrete codes" | "vector quantized" | "vector quantization" | "learned discretization" | "state discretization") + ("reinforcement learning" | planning)
```

**E3. Estados internos discretos tratados como un autómata**
```text
("finite state machine" | "finite state automata" | "finite automata" | automaton) + (recurrent | RNN) + (extract* | discretiz* | quantiz*)
```

## Reglas, fijadas antes de buscar
1. **Buscador:** búsqueda masiva de Semantic Scholar, papers publicados hasta el 26-12-2026, sin filtro de área.
2. **Primero contar:** la primera pasada guarda las listas y dice cuántos papers trae cada consulta. No gasta tokens. Ves los
   números antes de que se criben.
3. **Cuántos se criban:** todos, si son 40 o menos. Si son más, los primeros 40 según su identificador, que no tiene relación con el
   contenido: funciona como una muestra al azar que cualquiera puede repetir. Se informa qué fracción se miró.
4. **Registro:** se guardan la fecha, la consulta y la lista completa. La base cambia con el tiempo (agrega papers y corrige
   resúmenes), así que repetir la consulta puede dar algo distinto; repetir desde la lista guardada, no.
5. **Sin la regla de 3 citas:** estos papers se buscan justo porque las citas no llegan a ellos. Después siguen el mismo camino:
   cribado con la misma pauta y texto completo.
6. **Vía de entrada:** «búsqueda dirigida». Si vuelve un huérfano, entra por esta vía y se dice que ya lo conocíamos.
7. **Consultas nuevas o cambiadas:** llevan otro número y su motivo. No se borran las que den poco. Si una trae 0, se informa.

## Qué se probó y qué no
- **Probado:** las 16 tienen la forma correcta, y el script se niega a buscar mientras no estén marcadas como «aprobada».
- **No probado:** si encuentran lo que deben. Aquí solo hay títulos, sin resúmenes, y casi ningún paper cumple todas las
  condiciones en el título: solo D3 encontró algo (5, entre ellos DreamCoder). Los 0 de las demás no dicen nada.
- **Tampoco probado:** que el buscador interprete la sintaxis como se espera; se verá en la primera pasada.
- Falta correr la misma prueba donde están los resúmenes: `python busqueda/dirigidas.py --probar --detalle 8`.

## Qué podremos decir después
- Que buscamos estas dos piezas a propósito y qué encontramos.
- **No** que un vértice puntual está vacío: las consultas no fijan las piezas 1, 3 y 4. Cuando elijas un vértice, hará falta una
  búsqueda propia para él.

## Costo
Como máximo se criban 640 papers (16 × 40), unos 510.000 tokens a 800 por paper. Será menos si hay repetidos o ya cribados.
