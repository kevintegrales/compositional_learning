# Plan de C1: el banco de las seis perillas

Escrito el 29 de diciembre de 2026, antes de correr nada.

## Qué decide el resultado
Si el banco repite a A simple y A complejo y cada interruptor cambia solo lo suyo, B, C y parte de H pueden usarlo. Si no, se dice qué interruptor no es confiable.

## La versión elegida
Pensé en tres:
1. Unir los dos programas actuales con un «si». Descartada: entre ellos cambian el codificador, el tamaño y la red, no solo las piezas.
2. Un cubo de 64. Descartada: 40 combinaciones son dudosas según la rúbrica.
3. **Elegida: un solo modelo con las mismas redes, los mismos datos y el mismo orden de lotes para las 24 combinaciones claras.**

Un solo mundo, *Resbalón*, con el azar prendido o apagado: así «con azar» y «sin azar» no son dos mundos distintos. *Llaves* solo se usa para repetir a A simple.

## Cómo se prende cada pieza (la rúbrica manda)
| Pieza | Apagada | Prendida |
|---|---|---|
| 1 Capacidad | número continuo | cabe lo mismo que en L niveles: con redondeo, por los niveles; sin redondeo, por un ruido uniforme de ancho igual a la separación entre niveles |
| 2 Geometría | el valor, repetido L veces y achicado para tener el mismo largo | opción marcada entre L |
| 3 Pérdida | error cuadrático | entropía cruzada sobre L casilleros |
| 4 Modos | una alternativa | mezcla de M alternativas; se sortea una |
| 5 Redondeo | se propaga el número (la esperanza, si se clasificó) | se propaga un nivel válido |
| 6 Identidad | el planificador nunca funde estados | funde los exactamente iguales |

Las piezas 1 y 5 tocan el codificador; 2, 3 y 4, solo la dinámica; 6, solo el planificador.

## Pruebas
1. **Examen a ciegas.** Un programa que no lee la etiqueta mide el comportamiento de cada modelo y debe adivinar los seis interruptores. Pasa con 24 de 24.
2. **Solo lo suyo.** En los 48 pares que difieren en una pieza: mismos datos, lotes, pesos iniciales y, si la pieza no toca el codificador, el mismo codificador bit a bit. Se informa toda diferencia de parámetros.
3. **Entrenan sin fallar.** Las 24, con y sin azar, semillas 0–4. Falla = pérdida no finita, o predecir un paso peor que decir «no me moví».
   Uso las semillas de ajuste a propósito: comparar piezas es la pregunta de C2 y no quiero gastarle las 20–29.
4. **Repite a los originales** (semillas 20–29, diferencia dentro de la semilla, intervalo del 95 %):
   - A simple, en *Llaves*, con la búsqueda de la idea 1: metas alcanzadas, con {nada, igual}.
   - A complejo, en *Resbalón* con azar, con el planificador por capas de la idea 4: costo por episodio, con {nada, igual}.
   - **Repite** = el intervalo cabe entero dentro del margen. Sin azar, ±5 puntos (el margen del experimento central). Con azar, el margen se fija tras el piloto y antes de la comparación.
   - Si el intervalo no cabe ni excluye el cero: «no alcanza para concluir». Si excluye el margen: no repite.

### Fijado tras el piloto y antes de la comparación
- **Margen con azar: ±0,25 de costo.** Es cerca de un cuarto de lo que ayuda la identidad en el original (0,91 en el piloto): una diferencia menor no cambiaría una conclusión sobre piezas de ese tamaño. Es una elección práctica.
- Ajustes finales: 32 casillas, 8 alternativas, 16.000 pasos del codificador, 12.000 de la dinámica. Los motivos están en `NOTAS.md`.
- Medida que decide: los cuatro casos (dos modelos, con y sin identidad). También se informa si se repite cuánto ayuda la identidad.
- Prueba 3: cada combinación juega 60 episodios por semilla.

## Predicción
La prueba 1 y la 2 pasan. A simple se repite. A complejo es lo menos seguro: el banco usa otro codificador (niveles) y otra forma de sortear (mezcla).

## Qué la podría arruinar
- Que la mezcla use una sola alternativa: se mide la distancia entre lo imaginado y lo real.
- Que los mismos ajustes favorezcan a unas combinaciones: se anota, no se afina por combinación.

## Cuándo se abandona
Si un interruptor no se puede aislar, se escribe por qué y se marca en el banco. Si no repite a un original tras el piloto, se informa así.
