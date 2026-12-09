// Funciones
#import "/math_functions.typ": *
#import "/notalmar.typ": *
#include "/notalmar.typ"

#let Phibar = $overline(Phi)$

== ¿Qué Gana y qué Pierde un Modelo al Discretizar?
<discretizar>
#notat[Fuente][
  Resumen del documento propio _"¿Qué gana y qué pierde un modelo al discretizar?"_ (semanas 10 y 11), que reúne la literatura sobre la pregunta, junto con el catálogo de pros y contras compartido por el profesor (Petrache, 2026), usado solo como pista para encontrar papers.
]

En @aporte_discretizacion dejamos anotada una hipótesis: la discretización parece una mejora natural en problemas composicionales, porque pensamos "en bloques". El caso que la motivaba era el salto de LPN a NLI. Este capítulo resume lo que estudiamos al tomarnos esa hipótesis en serio y preguntarnos: ¿es necesariamente el discretizar lo que mejora los algoritmos, o es algún principio subyacente que la discretización pone en práctica?

=== La Pregunta Está Mal Planteada

NLI no cambia una sola cosa respecto de LPN. Sus símbolos son discretos, *y además* sus programas tienen largo variable, *y además* el decoder es un intérprete que lee símbolo por símbolo. Cualquiera de esos cambios podría explicar la mejora.

Lo mismo pasa en general. Si un encoder produce $z in RR^d$ y un cuantizador $q$ lo reemplaza por uno de $K$ códigos, no cambia una cosa, sino un *paquete* de cosas que casi siempre viajan juntas. Por eso la pregunta "¿discreto o continuo?" está mal planteada; la pregunta útil es *¿qué pieza del paquete necesita este problema, y se puede obtener sin las demás?*

==== El Paquete de Seis Piezas

#figure(
  caption: [Las seis piezas que cambian a la vez al discretizar.]
)[
  #image("../figures/f01_paquete.svg", width: 90%)
]

+ *Capacidad.* Un código de $K$ entradas lleva como máximo $log_2 K$ bits, mientras que un vector continuo puede llevar muchos más. Discretizar impone un *cuello de botella de información*.
+ *Geometría.* El código se le puede entregar a la red siguiente como un vector _one-hot_ (todos los códigos equidistantes) o como el vector del diccionario $e_k$ (hay códigos cercanos y lejanos).
+ *Pérdida.* Si se predice un código, la pérdida natural es la entropía cruzada (clasificar) y no el error cuadrático (regresionar).
+ *Elegir entre modos.* Un predictor que entrega una distribución sobre códigos puede repartir probabilidad entre futuros distintos. Uno que entrega un vector tiende a entregar el *promedio* de ellos (que puede no ser ningún futuro posible).
+ *Redondeo.* Al proyectar al código más cercano, un error pequeño desaparece.
+ *Identidad exacta.* Dos estados son el mismo código o no lo son. Eso permite enumerar, reutilizar, comparar y componer sin tener que elegir una tolerancia arbitraria.

Cuando un paper reporta que "discretizar mejoró el resultado", casi nunca dice cuál de las seis piezas fue la responsable, porque cambió las seis a la vez.

=== La Evidencia a Grandes Rasgos

La creencia de que discretizar ayuda nació, en buena parte, de *DreamerV2* (el antecesor de @dreamer), que pasó de un latente gaussiano a 32 variables categóricas de 32 clases y mejoró en 42 de 55 juegos de Atari. Pero su ablación cambia varias piezas a la vez, así que muestra que _el paquete_ ayuda, no que la discreción en sí lo haga.

Los experimentos más limpios muestran ventajas *condicionales*:
- *Meyer et al. (2024)*: lo discreto ayuda sobre todo cuando el modelo del mundo tiene poca capacidad y cuando el entorno cambia (aprendizaje continuo). La ventaja desaparece con modelos grandes.
- *Stochastic MuZero, MoP-JEPA*: ayuda cuando el entorno tiene azar, es decir, cuando hay varios futuros posibles (pieza 4).
- *DCWM*: ayuda con la geometría adecuada; entregar _one-hot_ o etiquetas falla cuando importa el orden.

Y lo continuo gana en:
- *Generación de imágenes (MAR)*: tokens continuos con una pérdida de difusión superan a los tokens discretos, porque las texturas necesitan precisión fina.
- *Acciones latentes reales (Garrido et al.)*: un continuo con capacidad limitada por ruido o esparsidad supera al VQ.

#nota[Al revisar las cifras del catálogo contra los papers originales, casi todas eran correctas. La excepción: el _rotation trick_ mejora el FID de reconstrucción de VQGAN de 5,0 a 1,1, no a 1,6.]

=== Seguir el Error

Una frase que se repite es que la discretización "permite seguir el error" (_track errors_). La podemos desarmar en cuatro capacidades: *detectar*, *corregir*, *localizar* y *contar* errores.

En un espacio continuo, todo punto es un estado posible, así que un estado con error se ve igual que uno legítimo. Si la posición real de un robot es $1$ y el modelo predice $1,27$, nada en el valor delata el error. En cambio, si los únicos estados válidos son los enteros, caer en $1,27$ *delata* el error, y redondear a $1$ lo *borra*. La idea es la misma de los códigos correctores de errores de Shannon y Hamming: usar solo unos pocos mensajes válidos, separados entre sí.

==== Un Modelo Mínimo

Supongamos que el estado verdadero avanza de forma determinista y que, en cada paso, el modelo agrega un error $epsilon_t ~ "Normal"(0, sigma^2)$. Midamos todo en unidades de la separación $d$ entre códigos.

*En continuo*, los errores se suman:
$
  e_T = epsilon_1 + dots.c + epsilon_T, qquad "Var"(e_T) = T sigma^2,
$
así que el error típico crece como $sigma sqrt(T)$ (y si la dinámica amplifica las diferencias por un factor $L > 1$ por paso, crece como $L^T$).

*En discreto*, se redondea después de cada paso. Si el ruido de un paso mide menos que $d slash 2$, el redondeo lo borra y el error sigue siendo *exactamente cero*. Solo se salta a un código vecino con probabilidad
$
  p = P(abs(epsilon) > d slash 2) = 2 Phibar(d / (2 sigma)),
$
donde $Phibar$ es la cola de la normal. Así, el error discreto no es una suma de ruidos pequeños, sino una sucesión de ceros interrumpida, de vez en cuando, por un salto completo.

#figure(
  caption: [30 rollouts de 60 pasos con $sigma = 0,18 d$. En continuo el error se dispersa como $sigma sqrt(t)$; en discreto, la mayoría de los rollouts termina sin ningún error.]
)[
  #image("../figures/f17_trayectorias.svg", width: 90%)
]

Comparando la variabilidad que se agrega en cada paso ($sigma^2$ en continuo, aproximadamente $p d^2$ en discreto):
- Con $sigma = 0,1 d$, el error discreto crece unas 17 000 veces más lento. Es un *efecto umbral*: la cola gaussiana cae mucho más rápido que $sigma^2$.
- Desde $sigma approx 0,29 d$, *redondear empeora las cosas*: un salto de un código completo cuesta más que el ruido que reemplaza.

Además, con redondeo, la amplificación $L^T$ deja de importar mientras el error sea cero (un error nulo amplificado sigue siendo nulo): el redondeo *corta la cadena de amplificación*.

==== Localizar y Contar

Si cada estado intermedio de una cadena (un programa, un rollout) es un código, se puede comparar *exactamente* con el correcto, y aparece algo que en continuo no existe: *el primer paso en que la cadena se equivocó*. El error deja de ser una cantidad difusa y pasa a ser un *evento*. Esto permite depurar (como DreamCoder, que verifica un programa contra los ejemplos de forma exacta), asignar crédito al paso que falló y predecir cómo cae el rendimiento en cadenas más largas:
$
  P("cadena correcta") = product_(t=1)^T (1 - p_t) approx e^(-sum_t p_t).
$

==== El Precio

- *Errores silenciosos.* Si un error supera el margen, el sistema salta a otro código *con total confianza*.
- *Error de cuantización invisible.* Si el estado verdadero vive *entre* dos códigos, el sistema siempre se equivoca hasta en $d slash 2$ y nunca lo detecta.
- *Margen contra capacidad.* Más separación entre códigos significa que caben menos códigos en el mismo espacio.

#nota[Lo que realmente hizo falta fue (1) que los estados válidos ocupen solo una parte del espacio, con margen entre ellos, y (2) una forma de volver a esa parte. Lo discreto es la forma más simple de tenerlo, pero no la única: las redes de Hopfield (atractores), las proyecciones a restricciones conocidas y el filtro de Kalman (que lleva la cuenta de su propia incertidumbre) son alternativas continuas.]

=== Colapso y Error Acumulado

*¿Es más difícil el colapso con lo discreto?* Sí, pero no por la discreción. Como vimos en @vaes y en la sección de _posterior collapse_, en VQ-VAE la divergencia KL es constante ($log K$) gracias a la posterior determinista y la prior fija; un VAE categórico estocástico sí puede colapsar (Dreamer necesita _free bits_). Lo discreto, más bien, transforma el colapso en uno de *asignación* (el *colapso del diccionario*: de los $K$ códigos solo se usan unos pocos), que se puede contar y corregir. Este colapso aparece donde haya una elección entre $K$ opciones en la que el ganador recibe más señal ("el rico se hace más rico"): VQ-VAE, VQGAN (que llega a usar 2 % del diccionario), wav2vec 2.0, SwAV, DINO o las mezclas de expertos. FSQ lo evita por construcción, usando una grilla fija.

*¿Errores acumulados = colapso?* No son lo mismo, pero son los dos desenlaces de un mismo bucle de retroalimentación (una salida que vuelve a ser entrada u objetivo). Si el bucle *expande*, el error se acumula; si *contrae* demasiado, el sistema colapsa. El redondeo contrae dentro de cada celda y separa entre ellas.

=== ¿Es la Discretización, o un Principio Más Allá?

==== La Firma de cada Pieza

Cada pieza, si fuera la responsable de una mejora, dejaría una huella distinta:
- *Capacidad:* la ventaja desaparece al darle al continuo el mismo número de bits (por ejemplo, sumándole ruido calibrado).
- *Geometría:* el mismo código rinde distinto según se entregue como _one-hot_ o como vector.
- *Pérdida:* clasificar ayuda aunque el estado siga siendo continuo.
- *Modos:* la ventaja aparece solo en entornos con azar.
- *Redondeo:* la ventaja crece con el largo del rollout.
- *Identidad:* la ventaja aparece al buscar, reutilizar o componer, y no en predicción de un paso.

Un *confusor* es algo que cambia junto con la variable que nos interesa y que podría explicar el efecto por sí solo. En los experimentos de discretización se repiten siempre los mismos: la pérdida (Farebrother et al. muestran que clasificar con HL-Gauss en vez de regresionar mejora el RL profundo *sin discretizar ningún estado*), la capacidad, el tamaño del modelo, la arquitectura que acompaña a lo discreto (el largo variable de NLI), el estimador del gradiente y los hiperparámetros.

==== Un Diseño Factorial

Para desarmar el paquete se propuso un *diseño factorial*: cruzar representación (continua o discreta), capacidad (libre o igualada con ruido calibrado), pérdida (MSE o CE), entorno (con o sin azar) y horizonte (1 o 30 pasos). Cada hipótesis predice un patrón distinto de resultados.

#figure(
  caption: [El diseño factorial propuesto. Cada vértice del cubo es una variante del modelo.]
)[
  #image("../figures/f21_cubo.svg", width: 70%)
]

Aplicado a LPN y NLI, sugiere cuatro variantes: un LPN con largo variable, un NLI con largo fijo, un NLI con tokens continuos de capacidad igualada y un NLI que entrega sus tokens como vectores. La métrica sería el éxito al componer 2, 3 y 4 o más primitivas.

==== El Principio Candidato

Al revisar beneficio por beneficio si alguien lo obtuvo *sin* discretizar, la respuesta es *casi siempre sí*: elegir entre modos (difusión en MAR), limitar capacidad (Garrido), clasificar (HL-Gauss, _two-hot_ de DreamerV3) y, en parte, la esparsidad y la estabilidad. La única pieza sin sustituto continuo claro es la *identidad exacta*.

#notat[Respuesta tentativa][
  El principio no parece ser "discretizar", sino *invarianza dentro de cada clase, margen entre clases y cortes que coinciden con el mundo*. La discretización es su forma más barata y extrema. Lo único propio de lo discreto parece ser la identidad exacta: poder decir que dos estados son _el mismo_ símbolo, lo que permite enumerar, reutilizar y componer. (Conjetura.)
]

=== ¿Cuándo Conviene Discretizar?

*A favor*, cuando el problema:
- requiere buscar, enumerar, reutilizar o componer hipótesis (DreamCoder, NLI);
- tiene futuros que se ramifican (Stochastic MuZero, MoP-JEPA);
- encadena muchas predicciones con ruido por paso pequeño frente al margen ($sigma slash d lt.tilde 0,2$);
- vive en un mundo con "huecos": estados agrupados, categorías, saltos (como entrar a una habitación);
- tiene poca capacidad frente a la complejidad del mundo, o enfrenta un mundo que cambia (Meyer).

*En contra*, cuando el problema:
- necesita precisión fina en una variable continua y rica (MAR, Garrido);
- depende del orden o de interpolar (si se discretiza, mejor entregar vectores que _one-hot_);
- optimiza por gradiente dentro del latente en tiempo de prueba (LPN);
- tiene ruido por paso comparable al margen.

En resumen: conviene discretizar cuando la estructura relevante es *discreta o casi discreta* y el sistema *reutiliza sus propias salidas* (rollouts largos, búsqueda, composición). En el medio, lo que tiene más respaldo son los diseños *híbridos*: un estado continuo con una elección discreta, o con un objetivo discretizado, como DreamerV3.

#nota[Estos criterios se ordenaron como un árbol de decisión (de lo que solo lo discreto ofrece hacia lo que tiene alternativas continuas). En la semana 12 intenté ponerlo a prueba con un mundo sintético con una "perilla" por cada nodo, pero decidí no continuarlo para priorizar el hipercubo de la sección siguiente.]

#pagebreak()
== El Hipercubo del Paquete
<hipercubo>
#notat[Fuente][
  Revisión bibliográfica propia (semanas 12 y 13), realizada con apoyo de agentes de IA siguiendo una rúbrica fija. El código y los datos están en el repositorio `compositional_hipercube`.
]

Si discretizar es un paquete de seis piezas, la pregunta natural es: *¿qué combinaciones de piezas se han probado en la literatura, y qué cambió en cada una?* Esta sección resume la búsqueda que hicimos para responderla.

=== Planteamiento

Cada condición experimental de un paper (una variante de un modelo) se codifica como un vector de seis bits, en el orden
$
  underbrace(b_1, "Capacidad") space underbrace(b_2, "Geometría") space underbrace(b_3, "Pérdida") space underbrace(b_4, "Modos") space underbrace(b_5, "Redondeo") space underbrace(b_6, "Identidad") in {0,1}^6.
$
Así, cada condición es un *vértice* del hipercubo ${0,1}^6$, que tiene $2^6 = 64$ vértices. Por ejemplo, un VAE gaussiano común es $000000$.

Una combinación sola no tiene "efecto": el efecto aparece al compararla con otra. Por eso lo que se registra son *contrastes*, es decir, pares de condiciones que un paper compara numéricamente. Diremos que un contraste es una *ablación limpia* si los dos vértices están a *distancia de Hamming 1* (cambia exactamente una pieza) y no hay otras diferencias importantes (tamaño, arquitectura, hiperparámetros). En el hipercubo, una ablación limpia es una *arista*: hay $64 dot 6 slash 2 = 192$ aristas posibles.

#nota[Hay comparaciones que no cambian ninguna pieza, sino otra cosa: el entorno (con o sin azar), el horizonte, el estimador del gradiente o el tamaño del modelo. Se registran igual, pero con distancia 0. Una comparación que cambia "piezas" y termina a distancia 0 indica que todo lo que cambió son confusores.]

=== Criterios

- *Locus.* Un modelo puede discretizar cosas distintas: el estado, el azar, la acción, el objetivo de la pérdida, los tokens. Los bits se codifican respecto de un objeto concreto, el *locus*, y dos condiciones solo forman un contraste si comparten el locus.
- *Rúbrica de bits.* Cada bit tiene una definición operativa. Por ejemplo, el bit de capacidad vale 1 si hay un límite de información *explícito y deliberado*: un código de $K$ valores con $log_2 K <= 16$ bits por unidad, ruido calibrado, un objetivo de tasa o esparsidad impuesta. Un VAE gaussiano con KL estándar cuenta como 0, salvo que el paper lo use como control de capacidad.
- *El "?" es una respuesta válida.* Si el paper no permite decidir un bit, queda en "?" y el contraste no cuenta como limpio, aunque quizás lo sea.
- *Criterio de inclusión.* Entra un paper que reporte al menos una comparación numérica entre dos condiciones que difieran en alguna pieza. Se partió de las referencias del capítulo anterior y se amplió siguiendo citas.
- *Etiquetas de certeza.* *Establecido* (experimento controlado), *sugerido* (evidencia indirecta o con confusores) y *conjetura* (propuesta nuestra).
- *Verificación.* Cada cifra lleva su paper y su tabla. Luego, lectores independientes (que no habían visto las fichas) comprobaron las comparaciones contra el texto original. El cruce con el hipercubo lo hizo un programa determinista, sin modelos de lenguaje.

=== Resultados

En una primera ronda revisamos 106 papers y 59 traían comparaciones útiles; una segunda ronda, dirigida a tokenizadores, pérdidas, redondeo e identidad, agregó 20. De los 79 papers salieron 340 condiciones y 513 comparaciones. De las 191 comparaciones verificadas (de los primeros 59 papers), 190 coincidían con el texto original y en una estaba mal la tabla. El informe final del IPre (_¿Ayuda realmente discretizar?_, carpeta `Informe Final/`) desarrolla estos resultados.

*Lo principal: casi nadie ha desarmado el paquete.*
- Solo *14 de los 64 vértices* tienen una condición observada sin dudas; 36 solo se alcanzan con algún bit en "?" y 14 no tienen nada.
- Solo *5 de las 192 aristas* tienen una ablación limpia (una por pieza, salvo la identidad, que no tiene ninguna).
- DreamerV2 es el ejemplo típico: su mejora (0,25 frente a 0,19 sin latentes discretos) mezcla cinco bits a la vez.

#figure(
  table(
    columns: 4,
    stroke: none,
    align: (left, center, center, center),
    table.hline(stroke: 0.6pt),
    table.header([*Pieza*], [*Aristas con contraste directo*], [*Papers*], [*Aristas limpias*]),
    table.hline(stroke: 0.4pt),
    [1 Capacidad], [3], [8], [1],
    [2 Geometría], [1], [1], [1],
    [3 Pérdida], [1], [16], [1],
    [4 Modos], [1], [7], [1],
    [5 Redondeo], [1], [3], [1],
    [6 Identidad], [0], [0], [0],
    table.hline(stroke: 0.6pt),
  ),
  caption: [Cobertura de las aristas del hipercubo por pieza.],
)

Pieza por pieza:
- *Modos* es la evidencia más pareja: gana en 25 de 33 contrastes, en siete papers. El mejor aislado es MoP-JEPA, con 6 cabezas frente a 1 y parámetros igualados: el _Energy Score_ baja de 2,8426 a 2,0766 (establecido). Además, todos los vértices implicados tienen el estado continuo: *elegir entre futuros no exige discretizar*.
- *Pérdida* gana en 45 de 71 contrastes, pero depende del entorno. En RL en línea ayuda (54,2 frente a 49,6 en TD-MPC2). En RL _offline_ no es un cambio gratuito: con IQL, la entropía cruzada rinde 16,5 donde la regresión rinde 60,8 en una de las tablas de Tarasov et al. (establecido).
- *Capacidad* gana en 18 de 32 contrastes, pierde en 4 y empata o es mixta en 10. El caso más claro es la esparsidad en Meyer et al. (574 frente a 382 contra un autoencoder denso; sugerido).
- *Redondeo* casi no gana: 2 de 15 contrastes, con 8 en contra. Pero casi todo lo medido es reconstrucción o un paso, *no* rollouts largos, que es donde esperábamos el beneficio. El mejor indicio es Discrete-JEPA, que pierde a 10 pasos y gana a 1000 (LPIPS 0,0242 frente a 0,1554), aunque con otras cosas cambiadas a la vez (sugerido).
- *Geometría* no tiene un ganador universal y solo está medida a medias.
- *Identidad exacta* no tiene ninguna comparación. El único intento (conteo con SimHash) cambia además la capacidad. Es la pieza que considerábamos más propia de lo discreto, y por ahora es una *conjetura sin evidencia*.

También aparecieron matices respecto del capítulo anterior: Meyer et al. no aísla la geometría (cambia dos o tres bits); Garrido et al. aísla más el redondeo que la capacidad; el predictor angosto de I-JEPA es tamaño del modelo, no capacidad del latente; y "clasificar siempre ayuda" no sobrevive al RL _offline_.

=== Combinaciones que Parecen Imposibles

No todos los vértices son obviamente construibles. Hay tres familias que, a primera vista, parecen contradictorias:

+ *_One-hot_ sin códigos* (geometría 1, redondeo 0; 16 vértices). ¿Cómo se entrega un _one-hot_ si nunca se elige un código? Se puede construir con un "_one-hot_ blando": entregar el vector de probabilidades sobre los $K$ códigos sin elegir un vértice (softmax o Gumbel-Softmax a temperatura alta, capas de prototipos).
+ *Identidad exacta sin redondeo* (identidad 1, redondeo 0; 16 vértices). ¿Cómo se compara por igualdad exacta un estado continuo? Se puede comparar una *clave discreta auxiliar* (un hash, una celda) mientras el estado que se propaga sigue siendo continuo, como el conteo con SimHash o el archivo de celdas de Go-Explore.
+ *Redondeo sin cuello de botella* (redondeo 1, capacidad 0; 16 vértices). ¿Cómo se redondea a un conjunto finito sin limitar los bits? Con una retícula no acotada o muy fina (por ejemplo, redondear a enteros sin acotar): hay margen, pero no límite de bits.

En total, 40 de los 64 vértices caen en alguna de estas familias. Con una *lectura amplia* de la rúbrica (la que usamos), ninguna combinación es imposible. Con una *lectura estricta* (exigir códigos duros que se propagan para tener geometría _one-hot_ o identidad exacta), las familias A y B, que suman *24 vértices*, quedarían como "no definidas". Que dos vértices dudosos ($011110$ y $100001$) tengan evidencia firme en el corpus muestra que estas construcciones no son solo teóricas.

=== Combinaciones sin Evidencia que Valdría la Pena Probar

(Conjetura.) Hay 8 aristas cuyos dos extremos ya tienen evidencia firme por separado, pero sin ningún contraste directo. Como cada extremo ya está implementado, son las ablaciones más baratas de correr. Dos aíslan la identidad exacta:
- *$100000$–$100001$*: el conteo con SimHash cuenta visitas exactas a una clave binaria; el extremo sin identidad usaría, sobre la misma clave, un pseudo-conteo por similitud.
- *$110010$–$110011$*: los modelos de habla con unidades de $k$-medias que eliminan las unidades repetidas dependen de la igualdad exacta; el extremo sin identidad entregaría los mismos tokens sin esa operación.

Para el hueco principal, la propuesta es correr el diseño factorial sobre NLI frente a LPN con un brazo continuo con ruido calibrado y una clave discreta auxiliar para comparar por igualdad. Si ese brazo recupera la ventaja de NLI, la identidad exacta sobra; si no, queda como candidata.

=== Conclusiones

+ *Casi nadie ha desarmado el paquete.* Cinco aristas limpias de 192.
+ *La pérdida y los modos son lo que mejor sostiene la evidencia*, y no requieren discretizar el estado.
+ *Capacidad y redondeo, tal como están medidos, no muestran una ventaja clara de lo discreto*, pero la hipótesis de los rollouts largos sigue sin una prueba limpia.
+ *La identidad exacta es hoy una conjetura sin evidencia.* Si hay algo propio de lo discreto, es aquí.
+ *Falta reportar mejor.* En 101 de 340 condiciones no se pudo decidir algún bit: casi nadie dice cuántos bits lleva el código, cómo entra a la red siguiente o si se muestrea.

#nota[Límites: los vectores de bits los decidieron modelos de lenguaje siguiendo la rúbrica; solo las cifras tuvieron verificación independiente, así que conviene que una persona revise las combinaciones con evidencia firme. No se pudo leer Stochastic MuZero, y varios papers son de 2026, sin otras fuentes con las que contrastarlos.]

=== Preguntas
- ¿Qué pasa con la identidad exacta cuando se separa de las otras cinco piezas? ¿Cómo aislarla sin cambiar a la vez la capacidad ni la arquitectura?
- ¿La ventaja del redondeo crece con el horizonte en predicciones largas, y no solo en reconstrucción?
- ¿El efecto de la pérdida sigue siendo así fuera del aprendizaje por refuerzo?

=== Glosario
- *Confusor*: Variable que cambia junto con la que nos interesa y que podría explicar el efecto por sí sola.
- *Ablación*: Experimento que quita o cambia una componente de un modelo para medir su aporte.
- *Distancia de Hamming*: Número de posiciones en que difieren dos vectores de bits.
- *Rollout*: Secuencia de predicciones en la que la salida de cada paso es la entrada del siguiente.
- *FSQ (_Finite Scalar Quantization_)*: Cuantización que redondea cada coordenada a una grilla fija, sin diccionario aprendido.
