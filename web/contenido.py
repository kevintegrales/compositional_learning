"""Textos escritos a mano que acompañan a los datos. Las cifras de los gráficos no van aquí: las calcula generar.py desde los CSV."""

# v: versión; e: estado; j: (novedad, costo, riesgo) de 1 a 3, juicio nuestro previo a los pilotos; x: qué aprendimos; c: trabajos cercanos
IDEAS = [
    {"n": 1, "t": "No volver sobre los pasos", "v": "A simple", "e": "En el diseño final", "j": [2, 1, 1],
     "q": "Al buscar un plan, ¿conviene descartar los estados que ya visitamos?",
     "h": "El modelo imagina caminos hacia la meta y lleva una lista de estados visitados. Si llega a uno que «ya conoce», no lo vuelve a abrir. La regla decide qué significa conocerlo.",
     "x": "Reconocer estados multiplicó el éxito. «Igual» y una tolerancia pequeña empataron; tolerar demasiado fue tan malo como no reconocer nada.", "c": "DeepCubeAI, PPGS, Latplan"},
    {"n": 2, "t": "¿Ya llegué?", "v": "A simple", "e": "En el diseño final", "j": [2, 1, 1],
     "q": "¿Qué tan parecido a la meta tiene que ser un estado para darla por alcanzada?",
     "h": "La misma perilla, aplicada solo a la comparación con la meta. La lista de visitados queda fija en «igual».",
     "x": "Tolerar 1 en la meta ayudó apenas. Tolerar 4 hizo que el modelo creyera llegar cuando no era cierto.", "c": "STRIPS-WM, VQ-WM"},
    {"n": 3, "t": "Coser recuerdos en un mapa", "v": "A simple", "e": "Conexión con el sueño", "j": [2, 2, 2],
     "q": "¿Puede el modelo unir paseos cortos en un mapa grande mientras duerme?",
     "h": "De día guarda paseos y los une donde comparten un estado. De noche imagina pasos nuevos, y solo los agrega si caen en un estado conocido.",
     "x": "Agregar la noche casi duplicó las metas alcanzadas con 800 paseos. Falta saber si fue por dormir: el agente que solo vive tampoco usa su modelo al decidir. El experimento central agrega ese control.", "c": "SoRB, Value Memory Graph, CSCG"},
    {"n": 4, "t": "Un árbol que reconoce resultados", "v": "A complejo", "e": "En el diseño final", "j": [3, 2, 2],
     "q": "Cuando el futuro tiene azar, ¿dos sorteos parecidos son el mismo resultado?",
     "h": "El modelo sortea futuros por capas y junta los que considera repetidos. Así aprovecha mejor un número fijo de predicciones.",
     "x": "La mejor regla cambia con el temblor: con código estable conviene «igual»; cuando tiembla, conviene tolerar.", "c": "MCGS, CMCGS, PTSA; falta leer Stochastic MuZero"},
    {"n": 5, "t": "Curiosidad que cuenta", "v": "A complejo", "e": "Piloto terminado", "j": [2, 2, 2],
     "q": "Para explorar, ¿hay que contar estados exactos o zonas parecidas?",
     "h": "El agente recibe un premio por ir a estados que ha visitado poco. La regla decide si una visita cuenta como nueva.",
     "x": "Se repitió el patrón de la idea 4: contar exacto funciona mientras el código no tiemble demasiado.", "c": "#Exploration, NGU, EKR, Go-Explore"},
    {"n": 6, "t": "La libreta del sueño", "v": "A complejo", "e": "Segunda prueba del diseño", "j": [3, 2, 2],
     "q": "Si el modelo anota lo que sueña, ¿con qué clave debe buscarlo después?",
     "h": "Mientras duerme, imagina situaciones y anota cuánto valen. Al despertar busca en la libreta el estado en que está.",
     "x": "Con código estable, la libreta con «igual» aprendió antes que una red. Más adelante la red la alcanzó.", "c": "MFEC, NEC, Memoised Wake-Sleep"},
    {"n": 7, "t": "Igual por partes", "v": "Puente", "e": "Queda como extensión", "j": [3, 3, 3],
     "q": "Si el estado completo nunca se repite, ¿se repiten sus partes?",
     "h": "En lugar de comparar el tablero entero, compara solo la zona que cambia y reutiliza lo que pasó ahí.",
     "x": "Mirar por partes ayudó mucho frente a mirar el cuadro entero. Pero una red que mira las mismas partes generalizó mejor.", "c": "DreamCoder, CoDA"},
    {"n": 8, "t": "Mejores formas de reconocer", "v": "A simple", "e": "Comparación final", "j": None,
     "q": "¿Hay una regla más lista que «igual» y que cualquier tolerancia fija?",
     "h": "Imán, casillas confiables, siesta, voto y otras reglas compiten en ocho situaciones: pocos o muchos datos, dos mundos y más ruido.",
     "x": "Primero quedó la siesta con el imán: 62 % de metas contra 52 % de «igual». No es una victoria clara, porque la diferencia cambia mucho entre semillas (10 ± 10 puntos). Los controles explican buena parte: tolerar una diferencia y corregir también la meta ya da 57 %, y entrenar más sin soñar rinde lo mismo que la siesta. El voto de tres no compensa su costo. Las casillas, primeras con azar, aquí quedaron últimas.", "c": ""},
    {"n": 9, "t": "Mejores formas de reconocer, con azar", "v": "A complejo", "e": "Comparación final", "j": None,
     "q": "Cuando hay azar y recompensa, ¿sirve que la regla se ajuste sola?",
     "h": "Las reglas nuevas compiten con cuatro niveles de temblor. La medida es la recompensa que se pierde frente a la mejor decisión posible.",
     "x": "Las tres reglas que se ajustan solas ganaron en promedio: casillas, tolerancia automática y familias. La ventaja sobre «igual» es clara; sobre la mejor tolerancia fija es pequeña. El imán falló, porque junta estados distintos.", "c": ""},
]

# Las casillas de la tabla que cumplen las cuatro señales. n: 3 elegida, 2 siguiente candidata, 1 para mirar después. Todo es conjetura nuestra.
APUESTAS = {
    "111111|modelos_mundo_control": {"n": 3, "t": "Reconocer estados en un modelo de mundo moderno", "q": "Agregar la comprobación «¿es el mismo estado?» a un modelo que sortea futuros, como los de la familia Dreamer.",
                                     "p": "La base ya existe en control y la comparación directa casi no se ha hecho. Es nuestro A complejo.", "r": "Si el código es grande, dos estados casi nunca coinciden y la pieza no hace nada."},
    "100011|modelos_mundo_control": {"n": 3, "t": "La misma idea, sin azar", "q": "Un código compacto y redondeado, sin sorteo ni clasificación, que además comprueba si ya vio un estado.",
                                     "p": "Es la versión más simple: cada error se puede contar. Es nuestro A simple.", "r": "Siete trabajos de la búsqueda sobre A ya usan igualdad con estados aprendidos, todos para llegar a una meta. Usarla no es novedad; comparar solo la regla, sí parece serlo."},
    "111010|modelos_mundo_control": {"n": 2, "t": "¿Hace falta sortear el futuro?", "q": "Quitar el sorteo a un modelo de mundo discreto: clasifica el próximo código, pero se queda con uno solo.",
                                     "p": "Se compararía con una base muy usada en control, y el modelo de A complejo ya está construido.", "r": "En mundos con azar puede perder por una razón obvia y enseñar poco."},
    "101010|modelos_mundo_control": {"n": 2, "t": "Clasificar en vez de promediar", "q": "Entrenar el modelo de A simple para elegir el próximo código, en lugar de acercarse a él.",
                                     "p": "Clasificar suele ayudar en otros problemas, y aquí cambia una sola pieza de un modelo que ya tenemos.", "r": "El efecto de clasificar es la pieza más estudiada: aportaría menos novedad."},
    "110011|programas_simbolos": {"n": 1, "t": "Programas guardados como índice", "q": "Entregar cada símbolo como un número de una lista propia, y no como un vector con distancias.",
                                  "p": "Identidad exacta y programas van casi siempre juntos: 35 de 39 trabajos.", "r": "Hay pocos casos fuera de programas, y son de tareas muy distintas."},
    "100010|programas_simbolos": {"n": 1, "t": "Programas sin comprobar repetidos", "q": "Quitar la igualdad exacta a un sistema que construye programas y ver cuánto se pierde.",
                                  "p": "Es el espejo de nuestra dirección A, en el dominio donde la igualdad es costumbre.", "r": "Puede que nadie lo publique porque el resultado se da por sabido."},
    "100000|memoria_sueno": {"n": 1, "t": "Memorias comprimidas, sin redondear", "q": "Limitar cuánta información guarda cada recuerdo sin convertirlo en un código discreto.",
                             "p": "Separaría dos cosas que suelen ir juntas: comprimir y discretizar.", "r": "En 26 de los 50 trabajos de memoria no pudimos decidir la capacidad. Este cero es poco confiable."},
    "100000|exploracion_busqueda": {"n": 1, "t": "Buscar con estados comprimidos", "q": "Explorar usando un código continuo pero con capacidad limitada.",
                                    "p": "La base sin comprimir es común en exploración.", "r": "Sin igualdad exacta, no es claro qué ganaría la búsqueda."},
}

NOTAS_HUECO = {
    "101100": "Nadie la usa en lo que revisamos. Es más difícil de construir de lo que parece: habría que sortear un valor continuo.",
    "101111": "Memoised Wake-Sleep probablemente ya la usa, pero no lo confirmamos.",
    "110111": "WorldCoder probablemente ya la usa, pero no lo confirmamos.",
    "101011": "Hay un solo caso y las dos revisiones no coinciden.",
}

# Estado del modelo y próximos pasos. "idea8" se marca sola como lista cuando el CSV está completo. g: tamaño estimado, de 1 a 3; q: de qué depende.
PASOS = {
    "modelo": [
        ["Construir", [["Tres mundos pequeños con la verdad conocida", "listo"], ["Modelo de A simple", "listo"], ["Modelo de A complejo, con azar", "listo"], ["La perilla: nada, igual o parecido", "listo"], ["Medir temblor y separación del código", "listo"]]],
        ["Probar en pequeño", [["Siete pilotos", "listo"], ["Diseño de los dos experimentos", "listo"], ["Reglas nuevas con azar (idea 9)", "listo"], ["Reglas nuevas sin azar (idea 8)", "idea8"], ["Poner sueño-vigilia en el centro", "listo"], ["Comprobar que soñar gana al mismo esfuerzo despierto", "falta"], ["Elegir las reglas que pasan al final", "falta"]]],
        ["Confirmar", [["Plan escrito y cerrado antes de correr", "falta"], ["Experimento central, sin azar", "falta"], ["Experimento central, con azar", "falta"], ["Mundos más grandes", "falta"], ["Escribir los resultados", "falta"]]],
    ],
    "pasos": [
        {"id": "idea8", "t": "Terminar la comparación de A simple", "d": "Faltan las últimas corridas de la idea 8. Con ella tendremos el orden final de las reglas nuevas.", "g": 1, "q": "Solo cómputo"},
        {"id": "ola1", "t": "Probar muchas ideas en paralelo", "d": "Hay 38 ideas por probar. La primera tanda son seis, y tres tratan de sueño-vigilia: comprobar si el hueco del sueño es real, comparar soñar con practicar lo mismo sin soñar y botar los sueños malos.", "g": 2, "q": "Varios agentes a la vez"},
        {"id": "control", "t": "Comprobar que soñar sirve", "d": "Comparar al agente que sueña con otro que gasta el mismo esfuerzo despierto. Sin esto, una mejora podría venir solo de trabajar más.", "g": 2, "q": "Horas de cómputo"},
        {"id": "regla", "t": "Elegir las reglas finalistas", "d": "Quedarse con pocas: igual, una tolerancia fija y la tolerancia automática. Mientras más reglas se comparan, más fácil es que una gane por suerte.", "g": 1, "q": "Una decisión nuestra"},
        {"id": "leer", "t": "Cerrar las lecturas pendientes", "d": "Leer Stochastic MuZero, que es cercano a la versión con azar, y completar la revisión humana de diez papers.", "g": 2, "q": "Lectura humana"},
        {"id": "plan", "t": "Fijar el plan definitivo", "d": "Dejar por escrito el método, la medida principal y el criterio para decidir, antes de ver un resultado nuevo.", "g": 1, "q": "Depende de las finalistas"},
        {"id": "simple", "t": "Correr la mitad sin azar", "d": "El agente completa un mapa de noche y después busca metas en Llaves. Con lo que varían los pilotos harían falta unas 35 semillas para bajar el margen de error a 5 puntos.", "g": 2, "q": "Horas de cómputo"},
        {"id": "complejo", "t": "Correr la mitad con azar", "d": "El agente anota lo que sueña en una libreta. Si coincide con la otra mitad, la conclusión no depende de un solo algoritmo.", "g": 2, "q": "Horas de cómputo"},
        {"id": "grande", "t": "Probar en mundos más grandes", "d": "Ver si la regla del hueco también vale fuera de los mundos de juguete. Es la parte más incierta.", "g": 3, "q": "Depende de lo que salga"},
        {"id": "escribir", "t": "Escribir y comparar con lo publicado", "d": "Reunir los resultados, sus límites y la diferencia con los trabajos cercanos.", "g": 3, "q": "Escritura y revisión"},
    ],
}
