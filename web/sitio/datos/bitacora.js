// Bitácora del modelo. Para actualizar la página basta cambiar este archivo.
const DATOS = {
  actualizado: "2026-12-31T05:10:00Z",
  ahora: "Terminó la primera tanda de ideas. Soñar gana a repasar recuerdos cuando se ha vivido poco; frente a pensar más al decidir, la ventaja es chica y no alcanza para concluir. Todo está revisado; falta responder siete preguntas y fijar el plan final.",
  pasos: [
    ["Pregunta", "listo", "Revisamos papers hasta encontrar qué falta por medir."],
    ["Diseño", "listo", "Una perilla decide cuándo dos estados son «el mismo»."],
    ["Pilotos", "ahora", "Primera tanda y ensayo general terminados y revisados. Faltan las decisiones del autor."],
    ["Fijar el plan", "falta", "Dejar por escrito método, medidas y criterio."],
    ["Experimento", "falta", "Correr con semillas nuevas, sin cambiar nada."],
    ["Análisis", "falta", "Ver qué se sostiene y por qué."],
    ["Escribir", "falta", "Mundos más grandes, comparaciones y texto."]
  ],
  // [nombre, estado, detalle]
  corridas: [
    ["S1 · ¿Soñar o solo practicar más?", "terminada", "Con pocos datos, soñar gana a repasar recuerdos. Frente a pensar lo mismo despierto queda adelante, pero no alcanza para declararlo ganador. Se repitió con semillas nuevas."],
    ["S8 · Completar el mapa del sueño", "terminada", "El hueco era más chico: 9 de 24 combinaciones se usan al dormir, no 6. DeepCubeAI ya iguala estados aprendidos. No encontramos a nadie que compare igual con parecido dormido."],
    ["A10 · Predecir la regla ganadora", "terminada", "Con azar, medir el código elige mejor que usar siempre «igual», pero no mostró acertar más que copiar lo que ganó en pruebas previas. Sin azar, empata con tolerar 1."],
    ["S5 · Botar los sueños malos", "terminada", "Guardar solo lo que cae en un lugar conocido no rinde más que botar al azar. En la libreta ayudó el voto de tres modelos, pero con el esfuerzo igualado no alcanza para concluir."],
    ["C1 · El banco de las seis perillas", "terminada", "Las 24 combinaciones entrenan. Sirve para comparar banco contra banco; frente a A complejo original es peor."],
    ["A11 · Aplazar en vez de descartar", "terminada", "No superó a «igual» ni a tolerar 1, tampoco con cuatro veces más presupuesto. Cerrada el 31 de diciembre."],
    ["S9 · Ensayo general del experimento central", "terminada", "Solo piloto, repetido con diez semillas por la revisión. De día conviene «igual»; de noche, en el mapa, conviene tolerar un poco. En la libreta depende del temblor y de cómo se decide."],
    ["Idea 8 · seis formas nuevas de reconocer (A simple)", "terminada", "Primero quedó la siesta con el imán: 62 % de metas contra 52 % de «igual». La ventaja cambia mucho entre semillas y no alcanza para declararla ganadora."],
    ["Idea 9 · cuatro formas nuevas con azar (A complejo)", "terminada", "Las tres reglas que se ajustan solas superaron a «igual» y a la mejor tolerancia fija, en promedio. El imán falló."]
  ],
  nuevas: [
    ["Tolerancia automática", "Mide cuánto tiembla el código y elige sola cuánta diferencia aceptar.", "sirve"],
    ["Casillas confiables", "Aprende qué casillas del código tiemblan y les da menos peso.", "solo con azar"],
    ["Imán", "Lleva cada código imaginado al recuerdo frecuente más cercano y después exige igualdad.", "solo sin azar"],
    ["Mirar las consecuencias", "Dos códigos cercanos son el mismo si sus futuros coinciden.", "no ayudó"],
    ["Voto de tres", "Tres modelos predicen y decide el valor del medio.", "no ayudó"],
    ["Siesta", "Antes de planificar, el modelo practica con sus propias predicciones torcidas.", "igual que entrenar más"],
    ["Siesta e imán juntos", "Practica con sus predicciones y luego lleva cada código al recuerdo cercano.", "solo sin azar"],
    ["Familias", "De noche agrupa los recuerdos que llevan a futuros parecidos. Solo para A complejo.", "sirve"]
  ],
  // [fecha, decisión, por qué, "vigente" | "cambiada" | "abierta"]
  decisiones: [
    ["2026-12-31", "Cerrar la idea de aplazar (A11)", "No superó a «igual» ni a tolerar 1, tampoco con más presupuesto. Queda sin probar en una búsqueda que estime cuánto falta para la meta.", "vigente"],
    ["2026-12-30", "¿Cómo queda el plan del experimento definitivo?", "El ensayo general dejó siete preguntas. La principal es cómo encuentra el agente su lugar al decidir, porque eso cambia quién gana.", "abierta"],
    ["2026-12-29", "Un código de ceros y unos no cuenta como capacidad limitada", "Es la regla que ya usaba la rúbrica de sueño-vigilia. Solo cuenta si el trabajo usa el número de unidades para limitar información.", "vigente"],
    ["2026-12-27", "Poner sueño-vigilia en el centro del experimento definitivo", "La mayoría de las ideas de A planifican, y planificar no es soñar. La pregunta sigue siendo igual o parecido, pero medida en lo que aprende dormido: el mapa y la libreta.", "vigente"],
    ["2026-12-27", "Comparar el sueño con el mismo esfuerzo despierto", "En nuestro piloto, el agente que no duerme tampoco usa su modelo. La mejora de 39 % a 72 % puede venir de eso y no de dormir.", "vigente"],
    ["2026-12-27", "Usar más de 10 semillas en el experimento definitivo", "Con lo que varían los pilotos, 10 semillas dejan un error de hasta 10 puntos. Sin azar harían falta unas 35.", "vigente"],
    ["2026-12-27", "Probar muchas ideas en paralelo con varios agentes", "Cada idea tiene su archivo, su plan escrito antes de correr y una revisión aparte. Las semillas 100 a 149 quedan reservadas para el final.", "vigente"],
    ["2026-12-27", "Seguir el apunte en la web y no en el pdf", "Así cada idea se amplía sin rehacer el documento: primero en pocas palabras y después el detalle.", "vigente"],
    ["2026-12-27", "Llevar solo tres reglas al experimento definitivo", "Igual, una tolerancia fija y la tolerancia automática. Con menos reglas es más difícil que una gane por suerte. La siesta con el imán queda fuera, porque cambia el modelo y no solo la regla.", "vigente"],
    ["2026-12-27", "¿Dejamos fuera el voto de tres y mirar las consecuencias?", "Lo proponemos: el voto no compensa correr tres modelos, y mirar las consecuencias quedó un poco por debajo de «igual».", "abierta"],
    ["2026-12-27", "Dejar por escrito cómo elegiremos la mejor idea, antes de correr", "Las reglas quedaron fijas tras el ajuste. Cada una se compara con «igual» y con la mejor tolerancia fija, que es la rival más dura.", "vigente"],
    ["2026-12-27", "Agregar controles para la siesta y el imán", "Así sabemos si ayuda soñar o solo entrenar más, y si el imán ayuda por reconocer estados o solo por corregir la meta.", "vigente"],
    ["2026-12-27", "Probar más formas de reconocer antes de fijar el plan", "Los pilotos mostraron que ni «igual» ni «parecido» gana siempre. Quizá una regla más lista gane en los dos casos.", "vigente"],
    ["2026-12-27", "Guardar semillas nuevas para comparar", "Las semillas viejas sirven solo para corregir errores. Así no elegimos una idea por suerte.", "vigente"],
    ["2026-12-27", "En A simple, variar la cantidad de datos", "Con mucho ruido en la imagen fallaron todas las reglas, y así no se puede comparar. Con pocos datos sí aparecen diferencias.", "vigente"],
    ["2026-12-27", "En A simple, variar sobre todo el ruido de la imagen", "Era el plan original. Lo reemplazó la cantidad de datos.", "cambiada"],
    ["2026-12-27", "En A complejo, planificar con un mapa de futuros por capas", "El árbol Monte Carlo clásico no distinguió las reglas. Este cambio se hizo después de ver datos, así que hay que confirmarlo.", "vigente"],
    ["2026-12-27", "Usar la libreta del sueño como segunda prueba de A complejo", "Era una prueba de apoyo. Ahora es la mitad con azar del experimento central.", "cambiada"],
    ["2026-12-27", "Dejar «igual por partes» como extensión", "Comparar por partes ayudó, pero una red que mira las mismas partes generalizó mejor.", "vigente"],
    ["2026-12-27", "Entrenar un modelo, congelarlo y cambiar solo la regla", "Si todo lo demás es idéntico, la diferencia viene de la regla.", "vigente"],
    ["2026-12-27", "Hacer primero A simple y después A complejo", "A simple no tiene azar: cada error se puede contar.", "vigente"],
    ["2026-12-27", "Elegir la dirección A: ¿iguales o parecidos?", "La identidad exacta es común en programas y búsqueda, pero casi no se usa en modelos de mundo.", "vigente"],
    ["2026-12-27", "¿Es nueva la idea del árbol con azar?", "Falta leer Stochastic MuZero, que es cercano.", "abierta"]
  ],
  resultados: [
    { t: "La mayor parte de la mejora no es por dormir", n: "S1. Metas alcanzadas con 800 paseos y el mismo esfuerzo, 10 semillas nuevas", b: [["nada extra", 39, "g"], ["despierto", 67, "n"], ["sueño", 77, "a"]] },
    { t: "Sin azar, el imán y la siesta van adelante, pero sin ventaja segura", n: "Metas alcanzadas, promedio de 8 situaciones, 5 semillas nuevas", b: [["igual", 52, "a"], ["parecido 1", 54, "n"], ["automática", 55, "g"], ["tolera 1 y meta", 57, "n"], ["imán", 60, "g"], ["siesta e imán", 62, "g"]] },
    { t: "Con azar, ajustar la regla supera a elegirla a mano", n: "Recompensa que se recupera frente a no reconocer nada, promedio de 4 niveles de ruido, 8 semillas nuevas", b: [["igual", 48, "a"], ["parecido 2", 59, "n"], ["automática", 63, "g"], ["casillas", 64, "g"], ["familias", 63, "g"]] },
    { t: "Reconocer es indispensable", n: "Metas alcanzadas en Llaves, modelo bien entrenado, 5 semillas", b: [["nada", 14, "g"], ["igual", 96, "a"], ["parecido 1", 96, "n"], ["parecido 4", 11, "n"]] },
    { t: "Con pocos datos conviene tolerar un poco", n: "Metas alcanzadas en Llaves, 6.000 transiciones, 3 semillas", b: [["igual", 67, "a"], ["parecido 1", 81, "n"], ["parecido 2", 79, "n"]] },
    { t: "Con mucho ruido no gana nadie", n: "Metas alcanzadas en Llaves, ruido 0,2 en la imagen, 3 semillas", b: [["igual", 17, "a"], ["parecido 1", 21, "n"], ["parecido 2", 19, "n"]] },
    { t: "Agregar la noche ayuda a unir recuerdos", n: "Metas alcanzadas con 800 paseos y la regla «igual», 5 semillas. La comparación con el mismo esfuerzo despierto es S1", b: [["solo de día", 39, "g"], ["día y noche", 72, "a"]] }
  ],
  limites: ["Son mundos pequeños y pocas semillas: sirven para elegir el diseño, no para concluir.", "Que no encontráramos un paper no significa que no exista."]
};
