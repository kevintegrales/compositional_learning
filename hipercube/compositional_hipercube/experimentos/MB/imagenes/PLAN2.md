# Que cada parte del código guarde una sola figura: plan

Escrito el 2 de enero de 2027, antes de comparar. Código: `e3_partes.py`. Mismo mundo que Collage (`e2_collage.py`). Ajuste con las semillas 0–2; comparación con 20–29. Nada de 100–149.

## De dónde viene

En la prueba anterior soñar mezclas ayudó, pero muchas veces las figuras quedaban repartidas entre las dos mitades del código y los sueños salían imposibles. Esa explicación la vimos después de mirar los datos. Aquí la ponemos a prueba.

## Qué se prueba

De día, sin etiquetas:

- **nada**: como antes.
- **siestas**: desde temprano, mezcla mitades de dos recuerdos, las dibuja y exige poder volver a leerlas. Usa la mitad del tiempo de cada paso.
- **reparto**: las dos mitades no deben pintar los mismos puntos, y cada una pone al menos un quinto de la tinta.
- **reparto_siestas**: las dos cosas.

Cada una con ruido (`100100`) y sin ruido (`000100`), y con 800, 3.000 o infinitas imágenes. De noche: ninguna, mezcla, repaso (solo en «nada» y «reparto_siestas») y mezcla con filtro (solo en «nada»): descarta la mitad de los sueños que peor sobreviven a ser leídos y dibujados de nuevo.

Medida nueva, **separa**: mezclando dos recuerdos con figuras distintas, % de sueños que traen la izquierda de uno y la derecha del otro. «Válido» no bastaba: si una mitad guarda todo, el sueño es válido pero no es una mezcla.

## Reglas

Siempre en parejas nuevas, diferencia con la misma semilla e intervalo del 95 %. «Gana» significa que el intervalo no toca el cero.

1. **¿Separa?** «reparto_siestas» gana a «nada» en `separa`, con ruido, en al menos 2 de 3 cantidades de datos.
2. **¿Sirve separar?** Después de soñar mezclas, «reparto_siestas» gana a «nada» en `completa_8` en al menos 2 de 3, sin perder en `reconoce`.
3. **¿Se queda la pieza 1?** Con «reparto_siestas» y mezcla, `100100` gana a `000100` en `completa_8` en al menos 2 de 3, sin perder en `reconoce`. Si no, **la pieza 1 se suelta** en Collage y el modelo es `000100`.
4. **¿Hace falta la noche además de las siestas?** Con «reparto_siestas», mezcla gana a repaso en `completa_8` en al menos 2 de 3.
5. Exploración: filtro contra mezcla; «siestas» y «reparto» por separado.

Son 12 comparaciones principales y unas 20 exploratorias. Cola de 4 procesos, tope de 7,5 h, por tandas de semillas.

## Ensayo (semillas 0–2)

Se probaron 4 ajustes. Prohibir solo que pinten lo mismo falló: una mitad terminó pintando todo. Con peso 1 en esa regla se reconocía mal; quedó en 0,2. Siestas: peso 3. Con 800 imágenes y ruido, antes de dormir, «separa» pasó de 0,12–0,18 a 0,77–0,99 y «reconoce» de 0,67–0,72 a 0,91–0,95. Sin ruido, «separa» quedó entre 0,35 y 1,00.
