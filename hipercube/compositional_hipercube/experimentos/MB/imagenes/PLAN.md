# Modelos de imágenes que aprenden de noche: plan

Escrito el 2 de enero de 2027, antes de comparar. Pedido del autor: «céntralo en el caso de imágenes y ahí profundizamos con ideas y experimentos que corran mientras tanto». Ajuste con la semilla 0; comparación con 20–29. Nada de 100–149.

## Por qué estos dos

La búsqueda dirigida encontró `100100` en imagen (Unified Latents y otros dos), pero ninguno sueña. `101100` no apareció en imagen. Nuestras pruebas anteriores dijeron que en Escondite clasificar no aportaba y que Enfoque apenas mejoraba. Por eso ahora **la noche hace un trabajo que de día no se puede hacer**.

| | Escondite nocturno (`101100`) | Collage nocturno (`100100`) |
|---|---|---|
| De día | Ve un solo paso de la pelota | Ve 16 de las 64 parejas de figuras |
| De noche | Imagina recorridos largos detrás de la pantalla | Mezcla la mitad de un recuerdo con la mitad de otro y lo dibuja |
| Qué aprende dormido | Una intuición: dónde reaparecerá, de un vistazo | A reconocer y completar escenas que nunca vio |
| Cambio frente a la versión anterior | Mira dos veces: primero la zona y después el detalle | Agrega la noche; «crecer» queda como variante |

Parientes: γ-models (un paso largo aprendido de pasos cortos), PAD de Deperrois et al. (sueños que combinan recuerdos) y Wiedemer et al. (piezas mezcladas para entrenar al que reconoce, sin llamarlo sueño ni limitar la información).

## Escondite: `e1_escondite.py`

Mundos: 4 y 8 pasos ocultos; 4 pasos con solo 2.000 ejemplos de día; 4 pasos donde la pelota cae en un arco y no en esquinas. Medida principal, **atrapa**: qué tan buena es la mano que pone el modelo, en relación con la mejor posible. Además: distancia entre nubes, % de lugares imposibles, sorpresa ante un imposible.

1. **¿Sirve la noche?** Intuición (1 predicción) contra pensar de día con 1, 4, 16, 64 y 256 recorridos. Sirve si iguala o supera a 64 recorridos (diferencia > −0,02 con todo el intervalo) en al menos 3 de 4 mundos y gana a aprender de 2.000 episodios largos reales.
2. **¿Hace falta clasificar?** De noche, `101100_fino` contra `100100_115`, que entrega la misma cantidad de números. Sí, si gana en «atrapa» o en distancia, sin perder en la otra, en al menos 2 de 4 mundos. Si no, **la pieza 3 se suelta** y Escondite pasa a ser `100100`.
3. Exploración: una mirada contra redondear (`101110`, lo más cercano a Purrception), sin ruido (`001100`), una respuesta (`101000`) y 16 ramas.

## Collage: `e2_collage.py`

Datos de día: 800, 3.000 o sin límite. Cinco noches con los mismos pasos: ninguna; **repaso** (más fotos reales); **fiel** (dibuja un recuerdo entero); **mezcla** (mitades de dos recuerdos); **pega**, una ayuda humana que recorta las fotos por la mitad y sirve de techo. Medidas en parejas nuevas: **reconoce** (acierta ambas figuras) y **completa_8** (alguna de 8 ideas acierta la figura tapada). `completa` es el promedio de esas ideas.

1. **¿Sirve la noche?** Mezcla contra repaso, en parejas nuevas. Sí, si gana en ambas medidas en al menos 2 de 3 cantidades de datos. Sin límite de datos «reconoce» ya llega al techo en el ensayo (99,9 %), así que ahí cuenta solo «completa_8».
2. **¿Hace falta mezclar?** Mezcla contra fiel, igual criterio.
3. **¿Hace falta limitar la información (pieza 1)?** Con mezcla, `100100` (ruido 0,1) contra `000100` (sin ruido), igual criterio. Predicción: el ruido hace que más mezclas sean escenas posibles (`sueno_valido`).
4. Exploración: ruido 0,3, crecer (de 1 a 0,1), una sola respuesta (`100000`).

Intervalos del 95 % sobre la diferencia con la misma semilla. Son unas 40 comparaciones: se mira el patrón. Cola de 4 procesos, tope 7,5 h, primero 3 semillas de todo.

## Ensayo (semilla 0)

Bajamos el ruido de Collage de 0,3 a 0,1, porque con 0,3 no distinguía bien las figuras. El mundo del arco se agregó después de ver que clasificar y usar ramas empataban en las esquinas: es un intento deliberado de buscar dónde clasificar podría ganar.
