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
- 21:12 UTC: libreta completa. 22:23 UTC: la corrida se cortó por tiempo con 68 de 70 trabajos del mapa; los 2 que faltaban se corrieron con el mismo comando.
- **Error de análisis corregido después de correr:** `analizar.py` se caía con 9.000 predicciones, porque ahí no hay brazos despiertos (así lo dice el plan). Ahora salta los pares que no existen. No cambia ninguna cifra ni decisión. D1–D4 se recalcularon aparte, con otro código, desde los CSV: coinciden.
- Después del plan se corrió `anclado.py` (exploración). Como revisión, `igual`, `cerca + pegar` y `recuerdos` dan idéntico que en la corrida principal, como debe ser: no agregan filas.

## Resultado (semillas 20–29)
| | Diferencia, 95 % | 98,75 % | Regla del plan |
|---|---|---|---|
| D1 | −3,52 ± 1,78 | ± 2,45 | no alcanza para concluir (el intervalo cruza el margen de −5) |
| D2 | +1,87 ± 1,29 | ± 1,78 | empate |
| D3 | −0,63 ± 0,20 | ± 0,28 | pierde el filtro |
| D4 | +1,00 ± 0,21 | ± 0,29 | gana el voto |

Las predicciones de D2, D3 y D4 se cumplieron. En D1 el signo fue el esperado, pero no se llegó a pérdida ni a empate. En el piloto D3 era el doble (−1,30): tres semillas exageraban.

## Para otras ideas
- **S9, A19, A20:** la tolerancia de noche filtra y une a la vez. Son dos perillas. En el mapa ayudó unir y costó botar; en la libreta unir dañó. Falta que el autor aclare cuál de las dos es «la regla de la noche» (`consulta` en la ficha).
- **S9, A19:** «se guarda solo si cae en un lugar conocido» deja al agente sin sueños antes de gastar el presupuesto. Informen las predicciones realmente usadas.
- **S9, A20:** todo filtro necesita su control al azar con la misma fracción. Sin él, `igual` y `cerca` parecían razonables.
- **S1, S9:** soñar solo desde lo vivido rindió 0,49 ± 0,21 menos aquí (unos 37 lugares vividos) y más en S1. Miren cuántos lugares vivió el agente: al jugar, 40 a 49 % de los pasos caen en un lugar sin notas, frente a 2 a 5 % si también se sueña desde lo soñado (sin filtro).
- **Aviso de C1:** la peor acción acierta en promedio 57, 85, 94 y 95 % con modelos de 200, 400, 800 y 1.600 paseos (`diagnostico_final.csv`). No revisamos si las copias del mapa que describe C1 explican por qué unir ayuda.
- **Ahorro:** botar lo que el propio modelo cree improbable no gasta predicciones extra. Con el modelo de 200.000 pasos igualó al voto (−0,05 ± 0,07); con pocos datos, no.

## Cómo repetir
`bash correr_final.sh` (unas 2 horas con 4 núcleos; si se corta, sigue donde iba), `python3 anclado.py 20 30` (unos 10 minutos), `python3 analizar.py final`, `python3 figuras.py`. Los modelos se entrenan solos y se guardan en `MODELOS_A`.
