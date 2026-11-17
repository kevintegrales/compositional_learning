// Funciones
#import "/math_functions.typ": *
#import "/notalmar.typ": *
#include "/notalmar.typ"

#let LMT = $"LM"_cal(T)$
#let LMS = $"LM"_"exp"$
#let DDD = $cal(D)$

== Introducción: Sueño y Vigilia
<sueno_vigilia>

La idea de alternar una fase de *vigilia* (_wake_) y una de *sueño* (_sleep_) ya apareció en @dream_coder. Ahí, en la fase de vigilia se buscaban programas para las tareas, mientras que en el sueño se comprimían los programas encontrados en una librería (abstracción) y se entrenaba al modelo de reconocimiento con _replays_ y fantasías (_dreaming_).

El nombre viene del *algoritmo wake-sleep* de Hinton, Dayan, Frey y Neal (1995), propuesto para entrenar la *máquina de Helmholtz*, una red con un modelo de reconocimiento (de los datos a las causas latentes) y un modelo generativo (de las causas a los datos):
- *Vigilia:* el modelo de reconocimiento interpreta datos reales y, con esas interpretaciones, se ajusta el modelo generativo.
- *Sueño:* el modelo generativo "sueña" datos (fantasías) y, como se conocen sus causas, se ajusta el modelo de reconocimiento para recuperarlas.

Es decir, cada modelo entrena al otro, y el sueño permite entrenar con datos que nunca se vieron. Es la misma idea de las fantasías de DreamCoder y de la imaginación del modelo de mundo de @dreamer.

En este capítulo estudiamos dos papers recientes que retoman la metáfora con otro objetivo: el *aprendizaje continuo* (_continual learning_), es decir, aprender tareas nuevas sin olvidar las anteriores.

#notat[Olvido catastrófico][
  Las redes neuronales sufren de *olvido catastrófico* (_catastrophic forgetting_): al entrenar en una tarea nueva, su rendimiento en las tareas anteriores cae drásticamente, porque los mismos pesos se sobrescriben. Una forma clásica de evitarlo es el *ensayo* (_rehearsal_): mezclar datos antiguos con los nuevos. Su desventaja es que hay que guardar los datos antiguos o regenerarlos con un modelo generativo.
]

#pagebreak()
== Not Just After One: Sleep-Inspired Replay
#notat[Fuente][
  Contenido estudiado de _"Not Just After One: Sleep-Inspired Replay Prevents Catastrophic Forgetting After Sequential Tasks"_ de A. Bazhenov et al. (2026).
  #fuente_link("https://arxiv.org/abs/2606.08447", "arXiv:2606.08447")
]

Hay métodos que protegen las memorias antiguas, pero se aplican durante o inmediatamente después de cada tarea nueva. Los humanos, en cambio, aprenden varias cosas durante el día y las consolidan todas en una sola noche. El paper muestra que se pueden entrenar *varias tareas seguidas* y luego aplicar *una sola* fase de sueño no supervisada que recupera parte del rendimiento en todas.

=== Sleep Replay Consolidation (SRC)

El algoritmo de sueño que usan es *Sleep Replay Consolidation (SRC)* (Tadros et al., 2022), una forma de ensayo *no supervisado* que no necesita guardar datos antiguos. Después de entrenar la red con _backpropagation_:

+ *Convertir la red en una red de impulsos* (_spiking neural network_, SNN). La función de activación (ReLU) se reemplaza por una función de Heaviside (la neurona "dispara" o no), y los pesos se escalan por la máxima activación observada en cada capa, para que la red mantenga una actividad razonable.
+ *Fase hacia adelante.* Se generan trenes de impulsos con distribución de Poisson, cuyas tasas reflejan el promedio de los píxeles de entrada, y se propagan por la red.
+ *Fase de actualización.* Los pesos se modifican con una regla *hebbiana* simplificada:
  - si la neurona presináptica y la postsináptica se activan, el peso entre ellas *aumenta*;
  - si la postsináptica se activa pero la presináptica no, el peso *disminuye* (otra neurona fue la responsable de la activación).
+ *Volver a la red original.* Tras varios pasos, se quita el escalamiento y se vuelve a la ReLU.

#nota[La *regla de Hebb* se suele resumir como "las neuronas que disparan juntas se conectan". Es una regla local: cada peso se actualiza solo con la actividad de las dos neuronas que conecta, sin un error global que propagar.]

=== Experimentos y Resultados

Usan MNIST, Fashion-MNIST (redes totalmente conectadas con dos capas ocultas de 1200 unidades) y CIFAR-10 (una CNN pequeña), divididos en 5 tareas. Las tareas se entrenan en orden y el sueño se aplica *solo al final* de secuencias de 2, 3, 4 o 5 tareas.

- Entrenar cada tarea nueva produce un olvido casi completo de las anteriores. Por ejemplo, en MNIST, tras cinco tareas, el rendimiento promedio es cercano a 0,20 (solo la última tarea se resuelve).
- *Una sola fase de SRC recupera una parte importante* del rendimiento de todas las tareas: en el mismo caso, el promedio sube a 0,53.
- Las últimas tareas de la secuencia no son necesariamente las que más se recuperan. Cambiar el orden cambia el rendimiento de cada tarea, pero no tanto el promedio.
- Mientras más tareas se entrenen antes de dormir, menor es el rendimiento final, pero la caída es *gradual*.

==== ¿Qué hace el sueño?

Al mirar los cambios de los pesos durante el sueño, unos pocos pesos "críticos" aumentan, pero *la gran mayoría disminuye*. La interpretación es que SRC suprime selectivamente muchas sinapsis, volviendo a las neuronas ocultas menos sensibles a las características compartidas entre tareas. Así reduce la superposición entre tareas y deja que el modelo se concentre en las características más predictivas de cada una.

=== Conclusiones

El olvido en las redes neuronales es *gradual*: aunque la última tarea parece acaparar todo el rendimiento, la información de las anteriores *sigue presente* y se puede recuperar con un sueño no supervisado. Además, el daño no es acumulativo según la posición: depende más de la *interferencia* entre tareas (las tareas con menos superposición se recuperan mejor, sin importar cuándo se entrenaron).

#pagebreak()
== Language Models Need Sleep
#notat[Fuente][
  Contenido estudiado de _"Language Models Need Sleep: Learning to Self-Modify and Consolidate Memories"_ de A. Behrouz et al. (2026).
  #fuente_link("https://arxiv.org/abs/2606.03979", "arXiv:2606.03979")
]

Los LLMs son esencialmente estáticos después de entrenarse: tienen una fecha de corte de conocimiento y no pueden adquirir capacidades nuevas más allá de su contexto. Re-entrenarlos es caro, y hacer _fine-tuning_ repetido produce olvido catastrófico. El paper propone un paradigma de *sueño* que permite al modelo consolidar lo que aprendió y mejorarse a sí mismo.

=== Motivación

El *aprendizaje en contexto* (_In-Context Learning_, ICL) es una forma eficiente de aprendizaje continuo, pero está limitada a la ventana de contexto: al terminar la sesión, lo aprendido se pierde. Los autores lo comparan con la *amnesia anterógrada*: una persona que no puede formar memorias nuevas, pero conserva las antiguas. Un LLM conoce solo:
+ lo que cabe en su contexto (memoria de corto plazo), y
+ lo que quedó en sus capas MLP al terminar el preentrenamiento (memoria de largo plazo).

En humanos, la memoria de largo plazo se forma con dos procesos de *consolidación*:
- *Consolidación en línea*: ocurre durante la vigilia, al recordar activamente una memoria.
- *Consolidación fuera de línea*: ocurre durante el sueño, donde se repiten (_replay_) los patrones recientes y se reorganiza la memoria. El hipocampo (almacenamiento rápido y fiel) "dialoga" con el neocórtex (almacenamiento lento de reglas generales). No es una copia de los datos, sino una *destilación con pérdida* que extrae abstracciones.

#notat[Sueño NREM y REM][
  - *NREM (sueño de ondas lentas)*: reduce globalmente la fuerza de las sinapsis (homeostasis sináptica) y consolida las memorias recientes. Poda y comprime las experiencias del día.
  - *REM*: es la fase de los sueños. Fortalece selectivamente las sinapsis nuevas, integra la información nueva con la existente y se cree que simula escenarios futuros.
]

La tesis del paper es que, para un aprendiz continuo, *no existe la separación entre entrenamiento y prueba*. Lo que existe son dos estados: *activo* (vigilia), en que recibe datos y los procesa, y *sueño*, en que recibe poca o ninguna entrada y procesa lo que ya sabe.

=== Preliminares: Sistema de Memoria Continuo

El paper construye sobre *Nested Learning* (Behrouz et al., 2025). Ahí, un Transformer se interpreta como un sistema de memoria de dos niveles: la atención se "actualiza" con cada token (pero olvida todo al terminar el contexto) y las MLP no se actualizan nunca después del preentrenamiento. Son los dos extremos de un espectro de frecuencias.

#def[Frecuencia de actualización][
  La *frecuencia* $f$ de un componente es su número de actualizaciones por unidad de tiempo, donde la unidad de tiempo es un paso de actualización del componente más lento.
]

Un *Continuum Memory System* (CMS) es una cadena de bloques MLP, cada uno con su propia frecuencia:
$
  y_t = "MLP"^((f_k)) ("MLP"^((f_(k-1))) (dots.c "MLP"^((f_1)) (x_t))),
$
donde los parámetros $theta^((f_ell))$ del $ell$-ésimo bloque se actualizan solo cada $C^((ell))$ pasos (y quedan fijos el resto del tiempo). Los bloques rápidos son memorias de corto plazo y los lentos, de largo plazo. La arquitectura que implementa esto se llama *Hope*.

El problema es que, antes de actualizar un bloque, hay que *consolidar* su conocimiento en un bloque más estable, o se pierde. Esa es la función del sueño.

=== El Paradigma del Sueño

El sueño tiene dos etapas, inspiradas en NREM y REM: la *consolidación de memoria* y el *dreaming*.

==== Consolidación de Memoria: Expansión de Parámetros

El olvido catastrófico es, en el fondo, un problema de capacidad: hay que sobrescribir parámetros para guardar conocimiento nuevo. Inspirados en la *neuroplasticidad*, los autores dejan que el modelo *aumente su capacidad* en cada sueño.

Suponen que los bloques MLP son *mezclas de expertos* (_Mixture of Experts_, MoE) con un _router_. Para consolidar el bloque $ell - 1$ en el bloque $ell$ (más estable), se agrega a este último un nuevo *experto de bajo rango*, parametrizado por $A in RR^(d times d_"low")$ y $B in RR^(d_"low" times d)$ con $d_"low" << d$. Esos parámetros nuevos guardan el conocimiento transferido, sin interferir con lo que ya había.

#nota[En la práctica, los parámetros "nuevos" ya existen desde el inicio, pero están enmascarados hasta que se activan en algún sueño. Los autores lo relacionan con el cerebro, que tiene capacidad fija, pero forma nuevas conexiones a lo largo de la vida.]

El procedimiento es *calcular, consolidar, actualizar*:
+ *Calcular.* Se calcula la actualización pendiente del bloque emisor, $theta_"new"^((ell - 1))$, pero todavía no se aplica.
+ *Consolidar.* Se definen un *profesor* $LMT$ (el modelo antes de la actualización) y un *estudiante* $LMS$ (el modelo con la actualización y con el experto nuevo en el bloque $ell$). Se entrenan *solo* $A, B$ para que el estudiante imite al profesor.
+ *Actualizar.* Se aplica la actualización, se *reinician* los expertos de bajo rango que antes se habían agregado al bloque $ell - 1$ (análogo a la *poda sináptica*) y se activa el experto nuevo.

==== Knowledge Seeding

La transferencia anterior es una destilación poco común: el *estudiante es más grande que el profesor*. Los autores la llaman *knowledge seeding* (destilación hacia arriba). Tiene dos dificultades: entrenar al estudiante solo con datos del profesor desaprovecha su capacidad extra, y durante el sueño no hay acceso a datos externos.

Por eso construyen sobre la *destilación generalizada* (GKD), que mezcla datos generados por el profesor con datos generados por el propio estudiante (_on-policy_). Sea $DDD$ un conjunto de muestras del profesor. El objetivo de destilación es
$
  cal(L)_"OPD" = &(1 - lambda) EE_((x,y) ~ DDD) [F(LMT || LMS)(y|x)] \
  &+ lambda EE_(x ~ DDD) EE_(y ~ LMS (dot|x)) [F(LMT || LMS)(y|x)],
$
donde $F$ es una divergencia entre las distribuciones de salida y $lambda in [0,1]$ controla la fracción de datos generados por el estudiante.

Los autores observaron que, aunque el estudiante tenía el conocimiento, no sabía *usarlo* bien. Por eso agregan *Learning to Imitate* (LTI), un paso de RL: se toma un prefijo de cada "sueño" del profesor $y^((i))$, el estudiante lo completa con $hat(y)^((i))$ y recibe la recompensa
$
  r(hat(y)^((i)); y^((i))) = alpha r_"sem" + (1 - alpha) r_"abs",
$
donde $r_"sem" in {0,1}$ lo asigna un modelo de recompensa congelado (¿significan lo mismo?) y $r_"abs"$ mide la similitud a nivel de tokens con la distancia de Levenshtein $d_L$:
$
  r_"abs" = cases(
    1 - (d_L (hat(y)^((i)), y^((i)))) / (max{abs(hat(y)^((i))), abs(y^((i)))}) qquad &"si supera un umbral" delta_0,
    0 &"e.o.c."
  )
$
El objetivo final combina ambas cosas: maximizar la recompensa esperada y minimizar la divergencia con el profesor, con un parámetro $beta in [0,1]$ que pesa una contra la otra.

#nota[La *distancia de Levenshtein* entre dos secuencias es el número mínimo de inserciones, eliminaciones o sustituciones necesarias para transformar una en la otra.]

==== Dreaming

La consolidación se parece al sueño NREM. El *dreaming* se parece al REM: el modelo genera datos sintéticos (_sueños_) para mejorarse a sí mismo, con foco en el conocimiento recién adquirido. Construyen sobre *SEAL* (Zweiger et al., 2025), con tres cambios:
+ *Selección aleatoria de expertos.* Al generar los sueños, cada _router_ elige además un experto *al azar*, de modo que se mezcla conocimiento aparentemente no relacionado. Así se busca explorar *combinaciones nuevas* de memorias, y no solo muestrear lo que el modelo ya sabe.
+ *Selección de sueños por gradiente.* A cada sueño se le asigna un puntaje de importancia según el gradiente de la pérdida de lenguaje, y se quedan los $k$ mejores más algunos al azar (para mantener diversidad).
+ *Recompensa por mejora.* Con cada sueño se hace un _fine-tuning_ (con LoRA) de una copia aislada del modelo, y el sueño recibe recompensa 1 si la copia mejora en la tarea, y 0 si no. Se optimiza con ReST#super[EM].

=== Resultados

- *Aprendizaje continuo.* En clasificación incremental de clases (CLINC, Banking, DBpedia), Hope con consolidación supera a ICL, EWC e InCA. Al aprender en contexto dos idiomas nuevos de forma secuencial, ICL olvida casi todo, mientras que Hope con tres etapas de consolidación casi recupera su rendimiento de un solo idioma. Más etapas de consolidación siempre ayudaron.
- *Razonamiento matemático.* Con Qwen3-8B, el sueño sube AIME-24 de 73,8 (modelo base) a 79,2, por encima de SFT (75,5) y GRPO (76,4).
- *Incorporación de conocimiento* (SQuAD, sin el pasaje en contexto). El modelo base obtiene 31,9, SEAL 46,7 y el sueño 48,1 (48,9 con cuatro niveles de memoria). Quitar el _dreaming_ lo baja a 35,7.
- *Razonamiento abstracto con pocos ejemplos* (un subconjunto de ARC, con 8 tareas de evaluación). ICL resuelve 0 %, _test-time training_ 10 %, SEAL 72,5 % y el sueño 80 %.

#nota[Los resultados de ARC usan muy pocas tareas, así que las diferencias deben leerse con cuidado.]

=== Conclusiones

El sueño para LLMs tiene dos partes: el *knowledge seeding*, que destila el conocimiento de corto plazo hacia parámetros nuevos y más estables, y el *dreaming*, que genera datos propios para mejorarse controlando la interferencia. La idea central es que el aprendizaje continuo necesita *crecer* (expandir parámetros) y *consolidar* periódicamente, en vez de sobrescribir.

#pagebreak()
== Comparación entre Modelos de Sueño y Vigilia

#figure(
  table(
    columns: (1fr, 1.3fr, 1.3fr, 1.3fr),
    stroke: none,
    inset: (x: 4pt, y: 4pt),
    align: left,
    table.hline(stroke: 0.6pt),
    table.header([*Modelo*], [*Vigilia*], [*Sueño*], [*¿Con qué datos sueña?*]),
    table.hline(stroke: 0.4pt),
    [Helmholtz (1995)], [ajusta el modelo generativo con datos reales], [ajusta el modelo de reconocimiento], [fantasías del modelo generativo],
    [DreamCoder], [busca programas para las tareas], [comprime programas en una librería y entrena $Q_theta$], [_replays_ y fantasías de programas],
    [DreamerV3], [actúa en el ambiente y guarda trayectorias], [entrena actor y crítico imaginando], [rollouts del modelo de mundo],
    [SRC (Bazhenov)], [aprende tareas en secuencia con _backprop_], [regla hebbiana sobre una red de impulsos], [ruido de Poisson con las estadísticas de la entrada],
    [Sleep (Behrouz)], [aprende en contexto y en bloques rápidos], [destila a expertos nuevos y genera sueños], [muestras del propio modelo (profesor)],
    table.hline(stroke: 0.6pt),
  ),
  caption: [Qué ocurre en cada fase en los modelos de sueño y vigilia que hemos visto.],
)

Hay dos usos distintos del sueño:
- *Sueño para generalizar* (Helmholtz, DreamCoder, DreamerV3): se generan datos que nunca se vieron, para entrenar a un modelo con más ejemplos de los que entrega el mundo.
- *Sueño para no olvidar* (SRC, Sleep para LLMs): se reorganiza lo que ya se sabe para que el aprendizaje nuevo no destruya el antiguo.

En ambos casos, el sueño funciona sin datos externos: el modelo entrena con sus propias salidas.

#nota[*Relación con @discretizar.* DreamCoder es el único de estos modelos cuyo sueño produce *símbolos nuevos* (la fase de abstracción agrega funciones a la librería). Es justamente lo que, en el capítulo de discretización, quedó como la habilidad que ningún otro modelo tiene: *mover los cortes*, es decir, crear una categoría nueva cuando las antiguas fallan. Además, el sueño reutiliza las salidas del propio modelo, que es una de las condiciones en que la discretización parecía rendir más (por el redondeo y la identidad exacta). (Conjetura.)]

=== Preguntas
- En SRC, la mayoría de las sinapsis se debilita durante el sueño. ¿Se parece esto a la homeostasis sináptica del sueño NREM, o al colapso neuronal (invarianza dentro de cada clase, margen entre clases)?
- En Sleep para LLMs, la expansión de parámetros con expertos de bajo rango, ¿es la que evita el olvido, o la destilación? Las ablaciones muestran que ambas ayudan, pero no las separan del todo.
- ¿Podría el sueño de DreamCoder (abstracción) combinarse con la consolidación por expansión de parámetros, para que un modelo neuronal "cree vocabulario" mientras duerme?
- La selección aleatoria de expertos en el _dreaming_ busca combinaciones nuevas de conocimiento. ¿Tiene algo que ver con la generalización composicional?

=== Glosario
- *Aprendizaje continuo*: Aprender una secuencia de tareas sin olvidar las anteriores.
- *Red de impulsos (SNN)*: Red neuronal cuyas neuronas emiten señales binarias (impulsos) en el tiempo, más cercana a las neuronas biológicas.
- *Destilación de conocimiento*: Entrenar un modelo (estudiante) para imitar las salidas de otro (profesor).
- *On-policy*: Datos generados por el mismo modelo que se está entrenando (ver @dreamer).
- *LoRA*: Ajuste fino que solo entrena matrices de bajo rango agregadas a los pesos originales.
- *Mixture of Experts (MoE)*: Capa formada por varias subredes (expertos), de las cuales un _router_ elige unas pocas para cada entrada.
