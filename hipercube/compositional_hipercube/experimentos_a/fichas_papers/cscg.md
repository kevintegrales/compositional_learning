# Clone-Structured Cognitive Graphs (CSCG)

## 1. Datos
*Clone-structured graph representations enable flexible learning and vicarious evaluation of cognitive maps*. Dileep George, Rajeev V. Rikhye, Nishad Gothoskar, J. Swaroop Guntupalli, Antoine Dedieu, Miguel Lázaro-Gredilla. 2021, Nature Communications. https://doi.org/10.1038/s41467-021-22559-5

## 2. Rama
Neurociencia computacional: cómo el hipocampo forma «mapas cognitivos». El problema es el **alias**: situaciones que se ven iguales pero son distintas.

## 3. La idea en una frase
Dar a cada cosa observada varias copias («clones») y aprender cuál usar según lo que pasó antes.

## 4. Paso a paso
1. **Entra** una secuencia de pares (observación, acción); ambas son símbolos discretos.
2. A cada símbolo se le reservan de antemano varios estados ocultos (clones). Cada clon solo puede emitir su símbolo.
3. **Entrenar** con el algoritmo EM (alterna entre adivinar qué clon estaba activo y actualizar las probabilidades de transición), a veces con una pizca de probabilidad extra (pseudoconteo) y un refinado Viterbi (quedarse con la secuencia más probable).
4. **Usar:** el mismo modelo, por paso de mensajes (propagar probabilidades hacia delante y atrás), localiza, predice y planifica fijando inicio y meta.

## 5. Cómo decide que dos estados son el mismo
Sin umbral ni vecinos. La observación se compara de forma exacta (es un símbolo). El estado es el **clon**: dos momentos son el mismo estado si el modelo aprendido les asigna el mismo clon según su contexto (pasado y futuro); con duda, reparte probabilidad entre varios. El número limitado de clones obliga a compartir o separar. Ejemplo: 20 clones por observación, pseudoconteo 2·10⁻³, 1000 iteraciones EM.

## 6. Ejemplo concreto
Habitación de 6×8 casillas con solo 4 colores (Fig. 2a-b): tras 50 000 pasos al azar, el grafo de clones recupera la cuadrícula.

## 7. Resultado principal
- Métodos, sobre esa habitación: «when Viterbi decoded, only 48 distinct states are in use, which is the theoretical optimum on a 6 × 8 grid.»
- Corrección de observaciones corrompidas en habitaciones 5×5 (Métodos): 50 de 55.
- Planificación jerárquica (Métodos): 25 % menos pasos en promedio que buscar en el laberinto completo (n = 10).

## 8. Límites
Al crecer la habitación se degrada: en 9×11 no distingue algunas casillas centrales. Quedan nodos redundantes; los experimentos son mundos pequeños de cuadrícula o grafo con símbolos discretos. Sin acciones, el mapa se aprende solo en parte.

## 9. Figura sugerida
Una casilla «roja» duplicada en dos clones: «rojo viniendo de la izquierda» y «rojo viniendo de abajo», cada uno con su propia flecha de salida.
