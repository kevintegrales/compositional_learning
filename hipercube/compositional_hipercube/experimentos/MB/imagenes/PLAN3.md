# ¿El ruido ayuda a Escondite con pocos ejemplos? Plan

Escrito el 2 de enero de 2027, antes de comparar. Código: `e4_ruido.py`, que reutiliza `e1_escondite.py` sin cambiar ningún ajuste.

**De dónde viene.** En la primera vuelta, con 2.000 ejemplos, quitar el ruido bajó «atrapa» unos 18 puntos en las 5 semillas. Lo vimos después de mirar, y en la versión que clasifica. Falta probarlo con las ramas, que es la versión recomendada.

**Qué se prueba.** `100100` contra `000100`, 115 ramas, 4 pasos en esquinas, con 500, 2.000 y 10.000 ejemplos de día. Semillas 20–29. Las semillas 20–24 ya se usaron para ver la pista con 2.000 ejemplos, así que también se informa el resultado solo con 25–29.

**Regla principal.** De noche, `100100` gana en «atrapa» (intervalo del 95 % sobre cero) en al menos 2 de 3 cantidades, sin perder en distancia en ninguna. Si no, **la pieza 1 se suelta** también en Escondite y el modelo es `000100`.

**Exploración.** Noche contra 64 y 256 recorridos en cada cantidad, y si el ruido ayuda de día o solo de noche.

Son 3 comparaciones principales y 3 de control. Tope: 4 horas.
