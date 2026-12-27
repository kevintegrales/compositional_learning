// Bitácora del modelo. Para actualizar la página basta cambiar este archivo.
const DATOS = {
  actualizado: "2026-12-27T17:19:00Z",
  ahora: "Probamos ocho maneras nuevas de reconocer un estado repetido, antes de fijar el experimento definitivo.",
  pasos: [
    ["Pregunta", "listo", "Revisamos papers hasta encontrar qué falta por medir."],
    ["Diseño", "listo", "Una perilla decide cuándo dos estados son «el mismo»."],
    ["Pilotos", "ahora", "Siete ideas corridas; ahora probamos otras."],
    ["Fijar el plan", "falta", "Dejar por escrito método, medidas y criterio."],
    ["Experimento", "falta", "Correr con semillas nuevas, sin cambiar nada."],
    ["Análisis", "falta", "Ver qué se sostiene y por qué."],
    ["Escribir", "falta", "Mundos más grandes, comparaciones y texto."]
  ],
  // [nombre, estado, detalle]
  corridas: [
    ["Idea 8 · seis formas nuevas de reconocer (A simple)", "corriendo", "Ajuste terminado. Corre la comparación final: 5 semillas nuevas en 8 situaciones."],
    ["Idea 9 · cuatro formas nuevas con azar (A complejo)", "terminada", "Las tres reglas que se ajustan solas superaron a «igual» y a la mejor tolerancia fija, en promedio. El imán falló."]
  ],
  nuevas: [
    ["Tolerancia automática", "Mide cuánto tiembla el código y elige sola cuánta diferencia aceptar.", "en prueba"],
    ["Casillas confiables", "Aprende qué casillas del código tiemblan y les da menos peso.", "en prueba"],
    ["Imán", "Lleva cada código imaginado al recuerdo frecuente más cercano y después exige igualdad.", "en prueba"],
    ["Mirar las consecuencias", "Dos códigos cercanos son el mismo si sus futuros coinciden.", "en prueba"],
    ["Voto de tres", "Tres modelos predicen y decide el valor del medio.", "en prueba"],
    ["Siesta", "Antes de planificar, el modelo practica con sus propias predicciones torcidas.", "en prueba"],
    ["Siesta e imán juntos", "Combina las dos anteriores.", "en prueba"],
    ["Familias", "De noche agrupa los recuerdos que llevan a futuros parecidos. Solo para A complejo.", "sirve"]
  ],
  // [fecha, decisión, por qué, "vigente" | "cambiada" | "abierta"]
  decisiones: [
    ["2026-12-27", "Dejar por escrito cómo elegiremos la mejor idea, antes de correr", "Las reglas quedaron fijas tras el ajuste. Cada una se compara con «igual» y con la mejor tolerancia fija, que es la rival más dura.", "vigente"],
    ["2026-12-27", "Agregar controles para la siesta y el imán", "Así sabemos si ayuda soñar o solo entrenar más, y si el imán ayuda por reconocer estados o solo por corregir la meta.", "vigente"],
    ["2026-12-27", "Probar más formas de reconocer antes de fijar el plan", "Los pilotos mostraron que ni «igual» ni «parecido» gana siempre. Quizá una regla más lista gane en los dos casos.", "vigente"],
    ["2026-12-27", "Guardar semillas nuevas para comparar", "Las semillas viejas sirven solo para corregir errores. Así no elegimos una idea por suerte.", "vigente"],
    ["2026-12-27", "En A simple, variar la cantidad de datos", "Con mucho ruido en la imagen fallaron todas las reglas, y así no se puede comparar. Con pocos datos sí aparecen diferencias.", "vigente"],
    ["2026-12-27", "En A simple, variar sobre todo el ruido de la imagen", "Era el plan original. Lo reemplazó la cantidad de datos.", "cambiada"],
    ["2026-12-27", "En A complejo, planificar con un mapa de futuros por capas", "El árbol Monte Carlo clásico no distinguió las reglas. Este cambio se hizo después de ver datos, así que hay que confirmarlo.", "vigente"],
    ["2026-12-27", "Usar la libreta del sueño como segunda prueba de A complejo", "Si dos algoritmos distintos coinciden, la conclusión no depende de uno solo.", "vigente"],
    ["2026-12-27", "Dejar «igual por partes» como extensión", "Comparar por partes ayudó, pero una red que mira las mismas partes generalizó mejor.", "vigente"],
    ["2026-12-27", "Entrenar un modelo, congelarlo y cambiar solo la regla", "Si todo lo demás es idéntico, la diferencia viene de la regla.", "vigente"],
    ["2026-12-27", "Hacer primero A simple y después A complejo", "A simple no tiene azar: cada error se puede contar.", "vigente"],
    ["2026-12-27", "Elegir la dirección A: ¿iguales o parecidos?", "La identidad exacta es común en programas y búsqueda, pero casi no se usa en modelos de mundo.", "vigente"],
    ["2026-12-27", "¿Es nueva la idea del árbol con azar?", "Falta leer Stochastic MuZero, que es cercano.", "abierta"]
  ],
  resultados: [
    { t: "Con azar, ajustar la regla supera a elegirla a mano", n: "Recompensa que se recupera frente a no reconocer nada, promedio de 4 niveles de ruido, 8 semillas nuevas", b: [["igual", 48, "a"], ["parecido 2", 59, "n"], ["automática", 63, "g"], ["casillas", 64, "g"], ["familias", 63, "g"]] },
    { t: "Reconocer es indispensable", n: "Metas alcanzadas en Llaves, modelo bien entrenado, 5 semillas", b: [["nada", 14, "g"], ["igual", 96, "a"], ["parecido 1", 96, "n"], ["parecido 4", 11, "n"]] },
    { t: "Con pocos datos conviene tolerar un poco", n: "Metas alcanzadas en Llaves, 6.000 transiciones, 3 semillas", b: [["igual", 67, "a"], ["parecido 1", 81, "n"], ["parecido 2", 79, "n"]] },
    { t: "Con mucho ruido no gana nadie", n: "Metas alcanzadas en Llaves, ruido 0,2 en la imagen, 3 semillas", b: [["igual", 17, "a"], ["parecido 1", 21, "n"], ["parecido 2", 19, "n"]] },
    { t: "Dormir ayuda a unir recuerdos", n: "Metas alcanzadas con 800 paseos y la regla «igual», 5 semillas", b: [["solo de día", 39, "g"], ["día y noche", 72, "a"]] }
  ],
  limites: ["Son mundos pequeños y pocas semillas: sirven para elegir el diseño, no para concluir.", "Que no encontráramos un paper no significa que no exista."]
};
