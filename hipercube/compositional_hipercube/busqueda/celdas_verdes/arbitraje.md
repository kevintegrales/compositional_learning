# Instrucciones del tercer lector

Dos lectores codificaron cada artículo por separado. Tú decides, con el texto delante. Lee antes `../../rubrica/rubrica.md` y `lectura.md`. Ninguno de
los dos tiene prioridad, y **que coincidan no basta**: comprueba cada pieza en el texto. Intenta refutarla antes de aceptarla.

Por artículo, entrega las condiciones que de verdad se corrieron en experimentos (máximo 4), con sus seis piezas. Cuida estos errores frecuentes:
- **Geometría:** ¿qué recibe exactamente el módulo siguiente? Vector del diccionario o número, `0`; one-hot o índice con tabla propia libre, `1`.
- **Pérdida:** es la del predictor de ese mismo *locus*, no la de otro módulo (un clasificador que puntúa programas no predice el programa).
- **Capacidad:** una dimensión baja sin límite de bits, ruido ni esparsidad es `0`.
- **Redondeo:** ¿se reemplaza el valor que se propaga, o solo se redondea al final?
- **Identidad:** la usa el algoritmo, no la evaluación.

Salida, un JSON por línea:
`{"clave": "...", "dominio": "programas|imagen y video|audio y voz|texto|control y robots|otro", "condiciones": [{"descripcion": "breve", "locus": "...", "papel": "principal|variante|línea base", "bits": "101011", "binario": false, "citas": {"1": "...", ...}, "razones": {"6": "..."}, "seguridad": "alta|media|baja", "punto_debil": "la pieza más discutible y por qué, máximo 25 palabras"}]}`
`dominio`: admite dos separados por `;`. Programas incluye síntesis de programas, razonamiento simbólico y planificación con símbolos o predicados aprendidos.
Citas: literales, de 5 a 40 palabras. Pieza en `1` sin cita, `?`. Lo que no puedas decidir, `?`.
