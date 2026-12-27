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

## Ideas 8 y 9: reglas nuevas
Reglas y criterio fijados antes de correr en `PLAN_8_9.md`; el orden sale de `python comparar.py`. Diferencias dentro de la misma semilla, intervalo t del 95 %.

8. **Mejores formas de reconocer** (A simple, 5 semillas, 8 casos, % de metas). `siesta + iman 1` 62,0; `iman 1` 59,9; `parecido 1, meta 1` 57,4; `estudio` 56,9; `siesta` 56,8;
   `automatica` 54,8; `parecido 1` 54,0; `igual` 51,7; `casillas` 48,3. La primera supera a `igual` por 10,4 ± 10,3: apenas excluye el cero, así que no se declara ganadora.
   Frente a su control (`parecido 1, meta 1`) el imán gana 2,5 ± 6,6, y la siesta no se distingue de `estudio` (−0,1 ± 1,2). `idea8_reconocer.py`
9. **Mejores formas de reconocer, con azar** (A complejo, 8 semillas, 4 niveles, recompensa perdida). `casillas` 0,518; `automatica` 0,530; `familias` 0,531; `parecido 2` 0,577; `igual` 0,739.
   Las tres primeras superan a `igual` (por ejemplo, −0,210 ± 0,036 `automatica`) y poco a `parecido 2`. `idea9_reconocer_azar.py`
