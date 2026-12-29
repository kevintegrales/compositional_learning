# S8 · Notas

## Resultado
El hueco no era como lo contamos. Al dormir: `100010` 1 trabajo firme (SIESTA), `100011` 1 sin segunda lectura (DeepCubeAI), `111111` 0. Con la lectura amplia de K = 2,
`100010` sube a 17. No se encontró una comparación igual/parecido durante el sueño que cambie solo esa regla.

## Cómo repetirlo
`1_textos.py` → `2_filtro.py` → `2b_filtro_ampliado.py` → `4_titulos.py` → `5_clasificar.py` → `6_segundo_lector.py` → (lectura) → `7_tabla.py` → `8_figura.py`.
Los textos no se suben. Las respuestas a mano están en `5_clasificar.py` (primer lector) y `datos/lector2.csv` (segundo).

## Cuántas cosas se probaron
- 499 trabajos; 10 consultas; 195 títulos revisados; 33 candidatos nuevos bajados (1 no estaba).
- 2 redes de palabras: la primera falló con dos papers de Latplan.
- 8 desacuerdos de 57, con su motivo en `datos/desacuerdos.csv`.
- No se logró: abrir DeepCubeAI y MIRAGE (sitios bloqueados) y Steckelmacher y Nowé (2024). Bajar el programa de DeepCubeAI desde PyPI fue rechazado por el control de permisos; no se insistió.

## Decisiones y su motivo
- Repaso exacto de una tabla hecha con pasos reales = `frontera`. Está en el plan; si se contara como sueño, VaST sería el caso más fuerte de igualdad sobre estados aprendidos.
- K = 2 queda dudoso, como dice la rúbrica de sueño. Se informan las dos lecturas porque la rúbrica general admite la otra.
- Cuatro dudosos de los 101 se sacaron de las cuentas de dudosos: la acción de hafner2020dreamerv1 y sekar2020plan2explore, y el estado de meo2025gitstorm y
  nijjer2026dreamrehearsal. Son variantes de Dreamer o acciones, con muestreo y sin igualdad. Lo decidió un solo lector; no toca los conteos firmes.

## Para otras ideas
- **`02_sueno_vigilia.md` (línea 41) necesita corrección.** Dice que ninguno iguala, dormido, estados aprendidos. DeepCubeAI lo hace según nuestra propia ficha
  (`experimentos_a/fichas_papers/s2_0367b1f4541e.md`). También cambian sus conteos: de 6 a 9 combinaciones (10 con DeepCubeAI). No lo edité.
- **91 y S9:** la novedad es la comparación, no el uso de la igualdad al dormir.
- **A20 y A6:** VaST (1802.04325) es casi la libreta: códigos binarios aprendidos y valores en tabla. Usa el promedio de vecinos solo en pares no vistos. DAC-MDP (2010.08891)
  hace lo contrario: une por vecinos cercanos. Entre los dos está nuestra comparación, sin que nadie la haga dentro de un mismo sistema.
- **A19:** RAMP (2502.13006) acorta caminos con el modelo aprendido y se los enseña al agente. GoBI (2308.13661) guarda huellas exactas de estados predichos. Latplan
  descarta de lo inventado lo ya conocido por igualdad exacta. MIRAGE, por su resumen, une zonas separadas del grafo con caminos imaginados: hay que abrirlo.
- **A3, A8:** 2502.01591 crea un código nuevo solo si el vecino más cercano está demasiado lejos: tolerancia fija, por parche de imagen, en un agente que sueña.
- **2306.17204, 2206.04384 y 2310.06513** unen estados por parecido sin sueño claro; sirven de antecedentes de la tolerancia.
