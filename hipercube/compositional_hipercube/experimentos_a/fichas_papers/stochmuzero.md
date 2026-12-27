# Stochastic MuZero (Antonoglou et al. 2022) — solo lo que dicen otras fuentes

El paper (OpenReview X6D9bAHhBQ1) **no se pudo descargar**; nada aquí está verificado contra él. No usar como fuente de cifras ni de su método sin leerlo.

## Datos (según la bibliografía de busqueda/textos/2502.21186.txt)
Ioannis Antonoglou, Julian Schrittwieser, Sherjil Ozair, Thomas K. Hubert, David Silver. «Planning in stochastic environments with a learned model». ICLR 2022 (el texto da «The Tenth International Conference on…»). https://openreview.net/forum?id=X6D9bAHhBQ1

## Lo que dicen
1. busqueda/textos/2502.21186.txt, introducción (otro paper del corpus, no es de la lista de este lote): lo cita para sostener que los modelos deterministas fallan ante la aleatoriedad.
Cita: "In such cases, deterministic models often fail to capture the necessary randomness and intricacies (Antonoglou et al., 2022)."
2. Mismo texto, trabajo relacionado: lo agrupa con MuZero y Vector Quantized Models for Planning como métodos que operan sobre todo con acciones discretas y en línea.
Cita: "which primarily operate in discrete action spaces and online settings, limiting their applicability to continuous control tasks in offline RL."
3. extraccion/meyer2024.json (dudas, bit 4; anotación del proyecto): Meyer et al., §3.1 y Apéndice B, aumentan sus modelos con un vector de resultado categórico (32 bins) muestreado, citando a Antonoglou et al. 2022. La anotación avisa de que aplicarlo a todos los modelos es un supuesto.
4. sueno_vigilia/extraccion/kaiser2020simple.json (nota): usa Stochastic MuZero solo como referencia de codificación de la «pieza 4»; no describe el método.

## Textos de este lote
2012.11045, 2210.01426, 2310.06513, 2106.04615, 1803.10122, 2010.02193, 2503.00653 y 2309.15505 no describen Stochastic MuZero. 2106.04615 (2021) es anterior; el parecido de ambos (nodos de azar con códigos discretos) **no** se puede afirmar desde estas fuentes.

## Cómo decide que dos estados son el mismo
Ninguna de estas fuentes lo dice.
