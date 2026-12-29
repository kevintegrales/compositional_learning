# S8 · Notas

## Resultado
El hueco no era como lo contamos. Al dormir: `100010` 1 trabajo firme (SIESTA), `100011` 0, con 9 dudosos (entre ellos DeepCubeAI), `111111` 0, con 5 dudosos. De 6 a 9
combinaciones claras. Si K = 2 cuenta como capacidad limitada: `100010` 15, `100011` 1 (DeepCubeAI) y 10 combinaciones. Decidido: no cuenta (ver abajo). No se encontró una comparación igual/parecido durante el sueño que cambie solo esa regla.

## Cómo repetirlo
`1_textos.py` → `1b_deepcubeai.sh` → `2_filtro.py` → `2b_filtro_ampliado.py` → `4_titulos.py` → `5_clasificar.py` → `6_segundo_lector.py` → (lectura) → `7_tabla.py` → `8_figura.py`.
Los textos no se suben. Las respuestas a mano están en `5_clasificar.py` (primer lector) y `datos/lector2.csv` (segundo).

## Cuántas cosas se probaron
- 499 trabajos; 10 consultas; 195 títulos revisados; 33 candidatos nuevos bajados (1 no estaba).
- 2 redes de palabras: la primera falló con dos papers de Latplan.
- 8 desacuerdos de 57, con su motivo en `datos/desacuerdos.csv`.
- No se logró: abrir MIRAGE (sitio bloqueado) y Steckelmacher y Nowé (2024). DeepCubeAI estuvo bloqueado al principio y se leyó después, desde la revista. Antes se intentó bajar su programa desde PyPI; el control de permisos lo rechazó y no se insistió.

## Decisiones y su motivo
- Repaso exacto de una tabla hecha con pasos reales = `frontera`. Está en el plan; si se contara como sueño, VaST sería el caso más fuerte de igualdad sobre estados aprendidos.
- **Decisión del autor, 29-12-2026: K = 2 no cuenta como «capacidad limitada»**, salvo que el paper use el número de unidades para limitar información. Sigue la regla de latentes
  Bernoulli de `rubrica_sv.md`. Quedan 9 combinaciones, `100010` con 1 trabajo y `100011` con 0. La otra lectura (15, 1 y 10) se muestra solo como aclaración. Vale para otras ideas.
- Cuatro dudosos de los 101 se sacaron de las cuentas de dudosos: la acción de hafner2020dreamerv1 y sekar2020plan2explore, y el estado de meo2025gitstorm y
  nijjer2026dreamrehearsal. Son variantes de Dreamer o acciones, con muestreo y sin igualdad. Lo decidió un solo lector; no toca los conteos firmes.

- **Bits de dirección A.** Hay dos lecturas previas, `fichas_*.jsonl` y `revision.jsonl`, que a veces no coinciden. La primera versión usó la segunda sin decirlo. Ahora, donde
  no coinciden se pone `?`. Afecta a DeepCubeAI, RAMP, IE-Dyna, 1705.00154 y 1903.11277; en 2610.25600 no cambia nada (ya tenía `?`). Ninguna casilla firme cambia, salvo `100011`.

## Correcciones tras la revisión escéptica
- `100011`: de 1 a 0 firmes; total de 10 a 9. Dudosos: `100011` de 6 a 9, `111111` de 4 a 5.
- La revisión contó 7 dudosos en `100011` porque usó solo `fichas_*.jsonl`; al unir ambas lecturas entran también los dos de Latplan.
- Los dudosos por K = 2 son 14, no 16: `singh2022cls` y `marinari2026dreaming` tienen además otra pieza dudosa.
- Se declaran 8 trabajos sin piezas (5 sueñan, 3 frontera) y la diferencia de criterio entre los 101 y los nuevos.
- IRIS (2407.19532) sigue en duda y los tres de Dreamer en `sí` porque en IRIS los lectores no coincidieron y en los otros sí. Quitar los tres deja las mismas 9 combinaciones.
- **DeepCubeAI, leído después.** El código se entrega como vector de ceros y unos (geometría 0) y se predice con error cuadrático (pérdida 0). Solo queda en duda la capacidad: `?00011`.
- Se guardó el encargo del segundo lector en `datos/lector2_encargo.md`.

## Para otras ideas
- **PTSA (2310.06513) es el antecedente más cercano a «igual contra parecido»** (tabla 2). Compara valores dentro de una búsqueda, no códigos dormido. Deben citarlo 91, S9, A19 y A20.
- **`02_sueno_vigilia.md` (línea 41) necesita corrección.** Dice que ninguno iguala, dormido, estados aprendidos. DeepCubeAI lo hace: aprende con pasos de su modelo
  (sección 4.2) e iguala bit a bit «during training and search» (sección 5). También cambian sus conteos: de 6 a 9 combinaciones. No lo edité.
- **91 y S9:** la novedad es la comparación, no el uso de la igualdad al dormir.
- **A20 y A6:** VaST (1802.04325) es casi la libreta: códigos binarios aprendidos y valores en tabla. Usa el promedio de vecinos solo en pares no vistos. DAC-MDP (2010.08891)
  hace lo contrario: une por vecinos cercanos. Entre los dos está nuestra comparación, sin que nadie la haga dentro de un mismo sistema.
- **A19:** RAMP (2502.13006) acorta caminos con el modelo aprendido y se los enseña al agente. GoBI (2308.13661) guarda huellas exactas de estados predichos. Latplan
  descarta de lo inventado lo ya conocido por igualdad exacta. MIRAGE, por su resumen, une zonas separadas del grafo con caminos imaginados: hay que abrirlo.
- **A3, A8:** 2502.01591 crea un código nuevo solo si el vecino más cercano está demasiado lejos: tolerancia fija, por parche de imagen, en un agente que sueña.
- **2306.17204 y 2206.04384** unen estados por parecido sin sueño claro; sirven de antecedentes de la tolerancia.
