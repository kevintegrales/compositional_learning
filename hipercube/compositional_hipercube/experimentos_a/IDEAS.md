# Contrato de las siete ideas (para que código y documento coincidan)

Pregunta: ¿hace falta que dos estados sean **iguales** o basta con que sean **parecidos**? Una sola perilla `r`: dos códigos son «el mismo» si la suma
de diferencias (niveles en A simple, casillas distintas en A complejo) es r o menos. `nada` (nunca reconoce), `igual` (r = 0), `parecido` (r >= 1).
El modelo de mundo se entrena una vez y se congela; las tres reglas usan el mismo modelo, tareas y presupuesto.

Dos errores posibles: **fusión falsa** (junta dos estados que son distintos) y **fusión perdida** (no reconoce un estado repetido porque su código cambió).
Hipótesis general: `igual` conviene cuando los códigos son estables; `parecido`, cuando el ruido o los errores los cambian; con códigos grandes `igual`
se apaga (ver #Exploration: k = 512 cae de 4683 a 1117; MFEC: 10–60 % de coincidencias exactas en Atari y menos de 0,1 % en Labyrinth).

A simple, `100010 → 100011`: FSQ, regresión, determinista, llegar a una meta. Mundos: `llaves` (4 piezas, 4 palancas, 4 puertas, 640 estados) y
`rompecabezas` (8 fichas, 181.440 estados), ambos con imágenes ruidosas.
1. **No volver sobre los pasos.** Lista de visitados al buscar en el modelo. Rama: búsqueda heurística y planificación desde imágenes. DeepCubeAI, PPGS, Latplan/ZSAE. `idea1_busqueda.py`
2. **¿Ya llegué?** La regla al comparar con la meta (cruzada con la 1). Rama: símbolos aprendidos para planificar. STRIPS-WM, VQ-WM. `idea1_busqueda.py`
3. **Coser recuerdos en un mapa.** Trayectorias cortas se cosen donde comparten un estado; de noche el modelo «sueña» flechas nuevas y solo se guardan si caen en un estado conocido. Rama: mapas cognitivos y memoria/sueño. SoRB, Value Memory Graph, CSCG. `idea3_mapa.py`

A complejo, `111110 → 111111`: G variables categóricas con K clases, one-hot, entropía cruzada, muestreo; control con recompensa y azar. Mundo: `resbalon`
(cuadrícula con azar, monedas y trampas).
4. **Un árbol que reconoce resultados.** Al muestrear el futuro, ¿dos muestras son el mismo resultado? Rama: MCTS. MCGS, CMCGS, PTSA (Stochastic MuZero solo se menciona). `idea4_arbol.py`
5. **Curiosidad que cuenta.** Bono por estados predichos poco visitados: conteo exacto o parecido. Rama: exploración. #Exploration, pseudo-conteos, NGU, EKR, Go-Explore. `idea5_curiosidad.py`
6. **La libreta del sueño.** Durante el sueño el modelo imagina y anota valores en una libreta; ¿con qué clave se lee? Rama: control episódico, hipocampo, Memoised Wake-Sleep. MFEC, NEC, MWS. `idea6_libreta.py`
7. **Igual por partes.** Con códigos grandes nunca coincide el estado completo, pero sí sus partes: comparar solo la vecindad de lo que cambia y reutilizar su efecto. Rama: composición, bibliotecas de programas, dinámicas locales. DreamCoder, CoDA. Puente entre A simple, A complejo y sueño-vigilia. `idea7_partes.py`

Figuras de resultados: `figuras.py` crea `avance/21.12.26 - 27.12.26/ideas_a/figuras/res_ideaN_{es,en}.pdf` (12 cm x 5 cm) desde `resultados/ideaN*.csv`.
