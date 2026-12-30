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

## Resultado (semillas 20–29)
Negativo. Espera 2 2: +0,5 ± 0,9 puntos contra igual y −1,4 ± 1,0 contra tolerar 1; en ninguna de las ocho situaciones supera a ambas. Tablas completas: `resultados/tablas_final.txt`.

- **Aplazar 2 cumple la letra del criterio en una situación** (Llaves, 3.000: supera a igual y a tolerar 1), pero ahí es idéntica a tolerar 2: la segunda fila no rescató ninguna meta. No se cuenta como éxito.
- **Reglas probadas: 14.** Doce en el piloto y trece en la comparación (se quitó una y se agregaron dos).
- **Explicación con datos:** 97 a 98 % de los fallos de igual y tolerar 1 agotan el presupuesto; con tolerar 2, el 85 %; con tolerar 4, el 41 %.
- **Explicación sin comprobar:** aplazar al final rinde menos que empezar de nuevo quizá porque, al abrir un dudoso, la búsqueda sigue hacia lo hondo antes de mirar los demás.
- **Corrida:** se cortó una vez por el límite de 2 horas y se retomó desde el CSV, con el mismo código. Las filas ya escritas no se volvieron a correr.
- **Comprobado:** sin aplazar, la búsqueda da lo mismo que la de la idea 8 en 120 búsquedas (`comprobar.py`); y cuando la segunda fila no se abre, aplazar 2 es idéntica a tolerar 2.
- **Espera, detalle:** el atraso se paga una vez por camino y no se suma por cada dudoso. La versión que suma no se probó.

## Exploración fuera del plan: el aviso de C1
C1 vio modelos con buen acierto que fallan siempre en una acción. En Llaves miramos los 640 estados sin ruido con cada acción (`resultados/diagnostico.csv`).
- Con 200.000 datos y ruido 0,1, las diez semillas aciertan todo: aquí no hay copias del mapa.
- Con 6.000 datos sí hay señales: la semilla 29 acierta 99,9 % y con igual alcanza 65 % de las metas; la 22 acierta todo y alcanza 100 %.
- El problema toca a todas las reglas por igual, porque comparten modelo. No cambia la conclusión.

## Para otras ideas
- **Todas las de búsqueda:** antes de culpar a los estados mal descartados, contar cuántas búsquedas agotan el presupuesto. Aquí era casi todo.
- **A17 (imán):** en semillas nuevas, el imán de alcance 1 supera a tolerar 1 por 3,3 ± 0,8 y a igual por 5,2 ± 1,4. Ojo: también corrige la meta, y con ruido 0,2 da más planes falsos (5,5 % contra 1,8 % de igual).
- **A10 (predecir la regla):** Llaves con ruido 0,2 se parte en dos grupos. Cinco semillas alcanzan 90 a 95 % con igual y cinco, 3 a 28 %. El acierto a un paso no los separa bien. El promedio de esa situación engaña.
- **S9 y el experimento central:** «espera» sirve de seguro si hay que usar una tolerancia que podría ser mala. No agrega una regla: solo se anota.
- **Hilos con corridas largas:** el límite por corrida en segundo plano es de 2 horas; conviene que el programa sepa retomar.
