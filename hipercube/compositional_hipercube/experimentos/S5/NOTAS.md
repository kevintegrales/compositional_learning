# S5 · Notas

## Qué decidiría el resultado
1. Si exigir que un sueño caiga en un lugar conocido sirve para saber qué sueño creer, o si solo bota lo nuevo.
2. Si la ganancia viene de botar los sueños **malos** o simplemente de usar menos sueños (control: botar los mismos al azar).
3. Si el filtro debe ser distinto cuando el modelo es malo y cuando es bueno.

## Qué se buscó en lo que ya conocemos
- **La pista de la ficha («26 de 33 a favor de filtrar») es más débil de lo que parece.** En `sueno_vigilia/fichas/D7.md`, 10 de las 33 están solo en
  figuras y solo 2 son limpias. Las dos limpias son del mismo trabajo (zhao2024ssr, tabla 1) y casi empatan: 50,31 frente a 50,32 y 50,02 frente a 49,67.
  Comparan elegir por grupos contra elegir al azar textos soñados; no botan sueños *falsos*.
- **Contra botar la misma cantidad al azar** sí hay en spens2025offline (tablas 2 y 4), pero su filtro elige sueños *valiosos*, no verdaderos.
  No encontramos en el corpus un trabajo que bote sueños falsos y se compare con botar los mismos al azar. No es prueba de que no exista.
- **Lo más cercano: M2AC** (pan2020m2ac): conserva la fracción de sueños en que varios modelos más coinciden. Contra MBPO cambia además un castigo a la
  recompensa (`sueno_vigilia/cruce/cmo.csv`). Quise revisar si tiene un control al azar, pero esta máquina no puede abrir arxiv.org: **queda pendiente**.
- **En nuestros datos** (`idea3_mapa.csv`): la regla cambiaba a la vez cómo se cose el mapa de día y qué sueños se aceptan. Aquí se separan.

## Variantes pensadas
1. Cambiar la regla en todo el mapa, como en la idea 3: mezcla coser y filtrar. Descartada.
2. **Elegida:** coser siempre con «igual» y cambiar solo el filtro, con sueños que pueden seguir desde un lugar soñado. Solo así se ve el riesgo de la ficha: botar
   los descubrimientos.
3. Filtrar sueños para entrenar la dinámica (como la siesta de A8). Descartada: A8 ya mostró que la siesta empata con estudiar.

## Bitácora
- 19:58 UTC: plan subido (commit 90f9bf3) y comparación lanzada.
- 20:23 UTC: la máquina se había apagado a los pocos minutos y la corrida no dejó ningún resultado. Se relanzó igual. Desde ahí se guarda tras cada trabajo.
- Aviso de S1 con la corrida ya en marcha: soñar solo desde lo vivido rindió más que soñar también desde lo soñado. Aquí «igual» parte solo de lo vivido (no agrega
  filas) y los demás también parten de lo soñado. No se cambia el plan. Se revisará aparte, como exploración, con todos los filtros partiendo de lo vivido.
