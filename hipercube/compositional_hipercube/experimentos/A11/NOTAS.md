# A11 · Notas

## Qué se buscó
- En lo ya leído (`experimentos_a/fichas_papers/`, `busqueda/direccion_a/`, `busqueda/lectura/fichas/`): nadie aplaza los dudosos. PPGS (2110.06149, ficha) los descarta por distancia; Olive (`s2_323a88d4def2`) descarta lo que no es nuevo.
- En la web, 29 de diciembre de 2026: **la idea ya existe con estados dados**.
  - *Soft duplicate detection*, Du, Kim, Salzman y Likhachev, IROS 2019, DOI 10.1109/IROS40897.2019.8967815: desalienta expandir estados que se parecen a los explorados, en vez de botarlos.
  - Su mejora, Maray, Vemula y Likhachev, ICRA 2022, arXiv 2109.12427: mide el parecido por los futuros que comparten.
  - Solo vimos resúmenes por el buscador: esta máquina no llega a arxiv.org. No se copian cifras.
  - Los dos trabajan en planificación de movimiento de robots. No encontramos la versión con estados aprendidos por una red; la búsqueda fue corta y no prueba que no exista.

## Decisiones
- La segunda fila se abre de a un estado y no entera: así la primera siempre tiene prioridad.
- Un código igual a uno que espera en la segunda fila se descarta: ya está anotado para revisarse.
- Un dudoso aplazado no sirve para declarar dudosos a otros hasta que se abre. Así la primera etapa es idéntica a tolerar.
- `comun.guardar` escribe en `experimentos_a/`, que está congelado; aquí hay una función propia.
