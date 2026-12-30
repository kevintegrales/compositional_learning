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
- **S9, A19 (corregido tras la revisión):** unir sin botar rindió más, pero gastando 3.000 predicciones contra unas 1.700. No es prueba de que botar elija mal.
- **S9, A19:** «se guarda solo si cae en un lugar conocido» deja al agente sin sueños antes de gastar el presupuesto. Informen las predicciones realmente usadas.
- **S9, A20:** todo filtro necesita su control al azar con la misma fracción. Sin él, `igual` y `cerca` parecían razonables.
- **S1, S9:** soñar solo desde lo vivido rindió 0,49 ± 0,21 menos aquí (unos 37 lugares vividos) y más en S1. Miren cuántos lugares vivió el agente: al jugar, 40 a 49 % de los pasos caen en un lugar sin notas, frente a 2 a 5 % si también se sueña desde lo soñado (sin filtro).
- **Aviso de C1:** la peor acción acierta en promedio 57, 85, 94 y 95 % con modelos de 200, 400, 800 y 1.600 paseos (`diagnostico_final.csv`). No revisamos si las copias del mapa que describe C1 explican por qué unir ayuda.
- **Ahorro:** botar lo que el propio modelo cree improbable no gasta predicciones extra. Con el modelo de 200.000 pasos igualó al voto (−0,05 ± 0,07); con pocos datos, no.

## Cómo repetir
`bash correr_final.sh` (unas 2 horas con 4 núcleos; si se corta, sigue donde iba), `python3 anclado.py 20 30` (unos 10 minutos), `python3 analizar.py final`, `python3 figuras.py`. Los modelos se entrenan solos y se guardan en `MODELOS_A`.

## Revisión escéptica (30 de diciembre, posterior al plan)
Informe: `revisiones/S5_esceptico.md` en los archivos del proyecto. Veredicto: se sostiene con reservas. Recalculamos todo lo que sigue desde sus CSV y los nuestros: coincide. Sus cifras usan las semillas 50–59, que quedan usadas.

| | 20–29 | 50–59, revisor | Azar con el mismo gasto, 50–59 |
|---|---|---|---|
| D1 | −3,52 ± 1,78 | −4,37 ± 2,48 | +1,60 ± 0,44, empate |
| D2 | +1,87 ± 1,29 | +1,69 ± 1,21 | +4,15 ± 1,16, no alcanza |
| D3 | −0,63 ± 0,20 | −0,72 ± 0,41 | no aplica |
| D4 | +1,00 ± 0,21 | +1,13 ± 0,17 | no aplica |

**Aceptado y corregido en la ficha**
1. El filtro pierde en el mapa porque se queda sin lugares desde donde soñar, no por elegir peor. Decíamos que era «parte» de la desventaja; con el mismo gasto, el signo de D1 se da vuelta.
2. «Eran descubrimientos» era falso en el mapa. De los lugares abiertos sin filtro, los nuevos de verdad fueron 140 de 2.052, 48 de 1.208, 6 de 1.073 y 0,5 de 1.158 (200, 400, 800 y 1.600 paseos). Se mide sobre lo que se abre sin filtro; no se contó directamente sobre lo botado. El plan también habla de «descubrimientos»: queda como se escribió, es la hipótesis de entonces.
3. D3 cae a −0,20 ± 0,11 (−0,31 ± 0,14 en las nuevas) si todos sueñan solo desde lo vivido.
4. El filtro perfecto rinde menos que el voto (0,37 ± 0,18; 0,59 ± 0,14 en las nuevas). Cortar la cadena de errores no basta como explicación. Limitar las filas recupera 27 % de la ventaja.

**Una precisión.** El 0,25 ± 0,21 del voto no sale de cobrarle solo las predicciones: con eso queda en 0,43 ± 0,10 aquí y 0,45 ± 0,13 en las nuevas, todavía sobre el margen de 0,2. Baja a 0,25 cuando, además, el rival es un modelo entrenado el triple.

**No se repite exacto en otra máquina.** Con la semilla 20 y el mismo comando, al revisor ninguna fila le coincidió por completo. En su máquina, cambiar las instrucciones del procesador cambia el modelo entrenado, así que probablemente es eso; no está confirmado. Las cuatro diferencias de esa semilla conservaron signo y tamaño parecido.

## Pendiente (no se corrió): por qué S1 y S5 difieren
En `libreta.py`, cambiar solo `dias`: 5, 25 y 100 (100, 500 y 2.000 pasos vividos). Comparar «solo desde lo vivido» (`anclado.py`) con «también desde lo soñado», sin filtro. No hay que entrenar modelos nuevos.
- Si con 25 o 100 gana lo vivido, la causa es cuánto vivió el agente.
- Si no, mirar lo demás: S1 usa ruido 0,2, vive pasos sueltos desde lugares al azar y hace primero una pasada de día.
