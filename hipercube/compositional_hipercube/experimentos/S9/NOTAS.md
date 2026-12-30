# S9 · Notas

## Qué se buscó en lo que ya conocemos
- **Separar la regla de guardar de la de leer ya existe** en la libreta despierta: Neural Episodic Control (1703.01988) corrige una fila solo si la clave es idéntica y al leer promedia vecinas parecidas (página de A6, tomado de nuestra ficha). Es la misma forma que ganó aquí. No la prueba dormida.
- **Memoised Wake-Sleep** (2007.03132, nuestra ficha): quita repetidos idénticos al guardar; no compara con parecidos.
- **PTSA** (2310.06513) y **DeepCubeAI**: los más cercanos, según S8. Ninguno mueve la regla por separado de día, de noche y al decidir. No se hizo una búsqueda nueva: «no encontrado» no es «no existe».
- **Resultados propios:** A3 cambiaba la regla de día y de noche a la vez. Ver «Lo más importante».

## Lo más importante
**La conjetura del experimento central mezclaba dos efectos opuestos.** La tabla de `91_experimento_central.md` (−6, 0 y +9 a favor de «igual» sobre tolerar 2, con 400, 800 y 1.600 paseos) viene de mover día y noche juntos. Aquí, juntos, sale −6,5, −0,9 y +7,1: lo mismo. Por separado, con «el más parecido» al decidir:

| Tolerar 2 menos «igual» | 400 | 800 | 1.600 |
|---|---|---|---|
| solo de noche | +13,5 | +14,1 | +1,6 |
| de día, 800 paseos, con noche tolerar 2 | | −13,2 | |

Tolerar de noche ayuda y de día daña. «Con mucha experiencia conviene ser exigente» venía del día, no de la noche.

## Decisiones y cambios
- El plan se subió a las 21:08 UTC, antes de correr. Todos los cambios están fechados en `PLAN.md`.
- **Programas con otro nombre.** Con `mapa.py`, los procesos en paralelo cargaban el de S1. Se detectó porque el programa se cayó.
- **Comprobación contra S1:** el mapa repite sus cifras exactas en las seis corridas probadas. En la libreta, el programa de S1 con el mismo sorteo da el mismo 1,316.
- **Tolerancia fija**, con la regla escrita antes: 2 en el mapa, 1 en la libreta.
- El que repasa y piensa gasta entre 11.700 y 15.600 predicciones frente a 10.000 del sueño, porque se reparten en números enteros. Es a su favor. La otra versión gasta menos (2.800 a 7.800) y rinde casi igual.
- Se detuvo una espera en segundo plano por tiempo; no era una corrida y no se perdió nada.

## Cuántas cosas se probaron
84 combinaciones de reglas con sueño y 6 del despierto en el mapa; 66 con sueño y 13 sin él en la libreta. Semillas 0–4. No se usaron 20–29 ni 100–149. De S1 se releyeron los CSV de 20–39 para estimar la variación.

## Límites
- Cinco semillas, y muchas combinaciones: esto orienta, no prueba.
- «Peso de una perilla» exagera un poco: toma la mejor y la peor regla vistas.
- *Llaves* tiene 640 lugares y con 800 paseos ya se pisó el 98 %. Un sueño casi no tiene lugar desconocido con el que confundirse.

- **No unir nada de día también funciona en el mapa**, si después se tolera: 85,1 % frente a 84,1 % con «igual» (800 paseos, noche tolerar 2, el más parecido al decidir). Pero la noche gasta 29.600 predicciones en vez de 1.663: no es el mismo esfuerzo.

## Para otras ideas
- **Coordinador:** la tabla de `91_experimento_central.md` y «qué respuesta esperamos» deben corregirse. También dice que al decidir la regla es «igual», y A3 y S1 usaban el lugar más parecido.
- **S1:** su resultado contra «repasar y pensar» usa «igual» al decidir y ruido 0,2. Con más ruido se da vuelta; con tolerancia al decidir vuelve a ganar el sueño.
- **S5:** en el mapa, tolerar de noche no filtra mejor: recupera sueños buenos que «igual» botaba por una o dos casillas. Coincide con su piloto (ayuda la pega, no el filtro).
- **A15:** su conjetura, flexible al unir y estricto con los sueños, sale al revés.
- **A13, A14:** en la libreta, el temblor hace mucho daño al decidir. Mirar dos veces podría valer más ahí (conjetura).
- **Todas las de libreta:** con el mismo modelo, dos noches difieren en 0,30 por pura suerte. Repetir la noche es más barato que agregar semillas.

## Cómo repetir
`python3 tres_mapa.py control|piloto|ancho|poco`, `python3 tres_libreta.py control|piloto|decidir`, `python3 analizar.py`, `python3 figuras.py`. El mapa tarda unos 5 minutos y la libreta unos 35 por tanda, con 4 núcleos.
