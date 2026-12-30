# Propuesta: muchas ideas en paralelo

27 de diciembre de 2026. Cómo trabajar con varios agentes a la vez en un Project de Claude, qué ideas hay y en qué orden conviene tomarlas.

- **Las ideas** están explicadas una por una en la web, página «El apunte» (`web/sitio/apunte.html`). Cada una es un archivo en `web/apunte/`. Aquí solo está el orden y la forma de trabajar.
- Hoy hay **47**: 9 con resultados y 38 por probar.
- Todo «vale la pena» es una conjetura nuestra.

## 1. Las ideas y el orden sugerido

**Primero, una corrección de rumbo.** La dirección A casi no usaba sueño-vigilia: la mayoría de sus ideas comparan estados al *planificar*, y eso no es soñar. Al contar qué piezas se usan mientras el sistema duerme, el hueco pareció mayor que el que habíamos marcado. [Corregido por S8: son 9 de 24 combinaciones, no 6; `100010` aparece en un trabajo y `100011`, en ninguno con seguridad]. Por eso **el autor decidió poner sueño-vigilia en el centro del experimento definitivo**: la misma pregunta, ¿igual o parecido?, medida en lo que aprende dormido. Diseño en `web/apunte/91_experimento_central.md`; definición en `02_sueno_vigilia.md`.

### Ola 1: se puede partir ya, nada depende de nada
| Idea | Qué es | Por qué primero |
|---|---|---|
| **S8** | Completar el mapa del sueño | Dice si el hueco es real. Es lectura, casi sin cómputo |
| **S1** | ¿Soñar o solo practicar más? | Sin este control, ningún resultado de sueño se sostiene, tampoco el nuestro de la idea 3 |
| **S5** | Botar los sueños malos | Barata, con una pista previa a favor |
| **A10** | Predecir la regla ganadora antes de correr | La que más enseña si resulta |
| **A11** | Aplazar en vez de descartar | Barata y ataca el error más caro |
| **C1** | El banco de las seis perillas | Destraba B, C y parte de H |

### Ola 2: con lo que diga la primera
| Idea | Espera a |
|---|---|
| **S9** La misma pregunta, de día y de noche (el ensayo general del experimento central) | S1 y S8 |
| **S3** ¿Quién debe dormir? · **S2** ¿Qué tan buenos deben ser los sueños? | S1 |
| **S7** De noche, inventar acciones · **S4** Memoria del sueño | nada; tienen más código nuevo |
| **A13** Volver a mirar · **A14** Entrenar el código · **A17** De dónde sale el imán · **H2** Clasificar en vez de acercarse | nada; no caben en la primera ola |
| **B1**, **B3** El mismo código de dos formas, y barajado | mejor con C1, pero pueden partir solas |
| **C2** El cubo completo | C1 |

### Ola 3: si las anteriores dan motivo
A12, A15, A16, A18, A21 · B2, B4, B5, B6, B7 · C3, C4, C5, C6 · S6 · H1, H3, H4.

### Al final
**A19** y **A20**, las dos mitades del experimento central (el mapa y la libreta del sueño). Se corren una sola vez, con las semillas reservadas.

**Cuántos a la vez.** Recomiendo de 4 a 6 hilos. Todos gastan del mismo límite de uso de la cuenta, y cada resultado hay que leerlo.

## 2. Quién hace qué

| Papel | Cuántos | Qué hace | Qué no hace |
|---|---|---|---|
| **Coordinador** | 1, la conversación principal del Project | Reparte ideas, lleva mensajes entre hilos, junta ramas, mantiene la bitácora y te resume | No corre experimentos |
| **Hilo de idea** | Uno por idea | El ciclo completo de la sección 3 | No toca archivos de otras ideas |
| **Escéptico** | 1, distinto del que hizo la idea | Intenta derribar cada resultado antes de que se anuncie | No arregla: devuelve observaciones |
| **Buscador** | 1, al terminar cada ola | Revisa lo que ya leímos y propone ideas nuevas o mezclas | No agrega más de tres ideas por ola |
| **Editor del apunte** | 1, al terminar cada ola | Relee la web entera, incluido el contenido que venía del pdf: errores, partes difíciles, figuras que faltan | No cambia resultados ni cifras sin la fuente |

## 3. El ciclo de cada idea

1. **Entender.** Leer su ficha en `web/apunte/`, `01_lo_minimo.md` y `02_sueno_vigilia.md`. Escribir en tres líneas qué decidiría el resultado.
2. **Buscar en lo que ya conocemos.** Antes de programar, mirar las fuentes de la sección 4. Se anota en `NOTAS.md` qué se encontró y qué no.
3. **Mejorar la idea.** ¿Hay una versión más simple? ¿Algo de otra idea sirve aquí? ¿Qué control la podría arruinar? Hasta tres variantes; se elige una y se dice por qué.
4. **Escribir el plan** (`PLAN.md`) **antes de correr**: qué cambia, controles, medida principal, predicción y cuándo se abandona. Se sube a la rama, y esa fecha es la prueba.
5. **Piloto**, menos de una hora. Sirve para encontrar errores y estimar el tiempo. Se puede cambiar todo, y cada cambio se anota.
6. **Comparación** con semillas nuevas y sin tocar nada más.
7. **Revisión del escéptico.** Vuelve a correr una parte y busca una explicación aburrida: más cómputo, más parámetros, un error, suerte.
8. **Explicarla.** Actualizar su página del apunte: primero fácil y breve, después los paneles con papers, figura y resultados.
9. **Avisar.** Mensaje corto al coordinador: qué salió, cuánto creerle, a qué otras ideas afecta y qué haría ahora.

Una idea que falla se cierra igual que una que funciona: con su explicación, y con estado `no ayudó`.

## 4. Lo que ya conocemos

| Para saber… | Mirar en `hipercube/compositional_hipercube/` |
|---|---|
| Qué hacen los papers cercanos a A | `experimentos_a/fichas_papers/`, `busqueda/direccion_a/fichas_*.jsonl` |
| Qué dicen los demás papers leídos | `busqueda/lectura/fichas/`, `extraccion/` |
| Quién ha soñado, con qué y para qué | `sueno_vigilia/fichas/D0.md` a `D8.md`, `sueno_vigilia/extraccion/`, `sueno_vigilia/cruce/` |
| Qué comparaciones existen | `busqueda/lectura/mapa_aristas.csv`, `comparaciones.csv` |
| Qué combinaciones se usan y dónde | `busqueda/contextos/cruce.csv`, `rubrica/vertices.csv`, `fichas/<bits>.md` |
| Qué ya se intentó buscar | `logs/busquedas.md`, `busqueda/direccion_a/consultas.csv` |
| Cómo se define cada pieza (manda sobre la intuición) | `rubrica/rubrica.md` |
| Qué resultados propios hay | `experimentos_a/resultados/`, `experimentos_a/README.md` |

Si hace falta un paper nuevo: arXiv, Semantic Scholar u OpenReview. Se agrega con enlace y ubicación de cada cifra. **Lo pendiente más importante:** leer Stochastic MuZero antes de decir que la idea del árbol con azar es nueva.

## 5. Cómo conversan

- **Por el coordinador.** Los hilos le informan y él reenvía lo que le sirve a otro. La documentación de Projects no describe mensajes directos entre hilos, así que no conviene depender de ellos.
- **Por el repositorio.** En `NOTAS.md`, una sección **«Para otras ideas»**: hallazgos, errores en código común, una mezcla que valdría probar. El coordinador la lee al juntar cada rama.
- **Desacuerdos.** Si dos hilos llegan a conclusiones opuestas, el coordinador pide a cada uno la prueba que haría cambiar de idea al otro, y se corre la más barata.

## 6. Cuándo preguntarte

**Sí, y esperar la respuesta:**
- cambiar la pregunta de una idea o abandonar una de promesa 3;
- pasar algo al experimento definitivo o usar las semillas reservadas;
- correr más de 8 horas;
- una duda de criterio que la rúbrica no resuelve;
- dos caminos razonables que llevan a trabajos distintos.

**No:** detalles de programación, valores por defecto, orden interno del trabajo. Se decide, se anota y se sigue.

**Cómo:** una pregunta por vez, en palabras simples, con las opciones, qué recomienda el agente y qué hará mientras espera. Además se escribe en `consulta:` de la ficha, para que aparezca en la web.

**Cómo explicarte una idea:** igual que en el apunte. Una situación concreta, qué problema muestra, qué se probó, qué salió, cuánto creerle. Si aparece un término nuevo, se explica ahí mismo.

**En la web escribe para quien no sabe del tema:** cada expresión nueva se explica ahí mismo, y cada decisión lleva su motivo y lo que se pierde al tomarla. Un número sin su porqué está incompleto. Si no hubo un motivo fuerte, se dice que fue una elección práctica.

**Al terminar cada ola**, el coordinador te entrega una página: las tres ideas más fructíferas y por qué, qué las derribaría, las que se cierran, y las decisiones que te tocan.

## 7. Reglas para poder creer los resultados

Con casi 40 ideas, alguna ganará por suerte. Por eso:

1. **Semillas.** 0–4 y 10–17 ya se usaron. Para ajustar: 0–4. Para comparar: 20–29. **Reservadas para el final: 100–149. Nadie las usa sin permiso del autor.**
2. **Mismo trato.** Mismo modelo, mismas tareas y mismo presupuesto para todas las versiones. Si una hace más esfuerzo, hay un control que hace el mismo.
3. **Sueños.** Todo resultado de sueño se compara con el mismo esfuerzo hecho despierto: repasar recuerdos reales o, si repasar no agrega nada, gastar esas predicciones al decidir.
4. **Se informa la diferencia dentro de la misma semilla**, con su intervalo del 95 %. Un intervalo que apenas excluye el cero no declara ganadora a una regla.
5. **Se cuenta cuántas cosas se probaron**, también las que no funcionaron.
6. **Tres escalones:** piloto, comparación y confirmada. Solo lo confirmado se escribe como resultado.
7. **Nunca se inventa** una cifra ni una referencia. «No lo encontramos» no es «no existe».

## 8. Dónde va cada cosa

```
hipercube/compositional_hipercube/experimentos/<ID>/
    PLAN.md        antes de correr
    NOTAS.md       qué se buscó, qué se cambió, «Para otras ideas»
    *.py           código propio; importa de experimentos_a/ sin modificarlo
    resultados/    CSV con una fila por semilla y condición
web/apunte/<ID>.md                 la explicación
web/sitio/figuras/<ID>_*.svg       sus figuras
```

- Cada hilo trabaja en su rama, que parte de `main`, y edita **solo** sus carpetas y su ficha.
- `experimentos_a/` está congelado. Si tiene un error, se avisa al coordinador: lo arregla uno solo.
- Solo el coordinador sube `web/sitio/datos/` y `avance/bitacora/datos.js`, con `python3 web/generar.py`.
- Los modelos entrenados no se suben. Si pesan poco y otro los necesita, se sube el comando que los rehace.
- `diez_clave.csv` no se abre ni se cita: el autor aún no clasifica esos diez papers.

**Máquina.** Cada sesión en la nube tiene la suya, de unos 4 núcleos y 16 GB según la documentación. Se apaga si queda quieta, así que las corridas largas guardan resultados por partes y se retoman. Para instalar: `pip install -r hipercube/compositional_hipercube/experimentos_a/requisitos.txt`.

## 9. Para partir

**Al crear el Project:** agregar este repositorio y revisar que la aplicación de Claude para GitHub esté instalada en él. Los hilos parten de `main` y leen solos el `CLAUDE.md` de la raíz.

**Prompt para el coordinador.** Se pega como primer mensaje y sirve para que avance solo:

```text
Trabaja por tu cuenta en la ola 1 mientras no estoy. Eres el coordinador: repartes, revisas y resumes; los experimentos los corren los hilos.

QUÉ BUSCAMOS
Un agente aprende dormido, con lo que imagina. ¿Le conviene aceptar un sueño solo si cae en un estado igual a uno conocido, o basta uno parecido? Antes hay que saber si soñar sirve más que el mismo esfuerzo despierto.

ANTES DE EMPEZAR
Lee completos PROPUESTA.md y CLAUDE.md, y en web/apunte/ los archivos 02_sueno_vigilia.md y 91_experimento_central.md. Sigue su ciclo y sus reglas.

QUÉ HACER
1. Abre un hilo por idea, en este orden de prioridad: S1, S8, A10, A11, S5, C1. Ten como máximo 5 hilos activos. Si queda poco límite de uso, termina S1 y S8 antes que el resto.
2. Dale a cada hilo este encargo: «Toma la idea <ID>. Lee PROPUESTA.md y web/apunte/<ID>.md. Busca primero en lo que ya conocemos, piensa si hay una versión mejor o más simple y sube PLAN.md a tu rama antes de comparar. Haz el piloto, después la comparación con semillas 20–29, y explica el resultado en web/apunte/<ID>.md: primero fácil y breve, después el detalle. Anota en NOTAS.md lo que sirva a otras ideas. Guarda y sube avances seguido. Edita solo los archivos de tu idea».
3. Cuando una idea termine, abre un hilo escéptico distinto que intente demostrar que está mal. Debe comprobar que el plan es anterior a los resultados, que los controles hacen el mismo esfuerzo y que las cifras salen de los CSV, y repetir una parte. Si encuentra un problema, devuélvelo al hilo de la idea.
4. Pasa entre hilos los hallazgos que cambien el trabajo de otro. Si dos se contradicen, corre la prueba más barata que los separe.
5. Cuando S1 y S8 estén revisadas, abre S9, el ensayo general. Puede partir de las ramas de S1 y S8. Llega hasta el piloto y una propuesta de plan final.
6. Al terminar la ola, abre un hilo que reúna las ideas aprobadas en la rama ola-1, regenere la web con python3 web/generar.py, actualice la bitácora y relea todo como alguien que no sabe del tema.

QUÉ PUEDES DECIDIR SIN MÍ
Detalles de código, valores por defecto, orden del trabajo y arreglos de errores. Anota la decisión y su motivo, y sigue.

QUÉ NO HACER SIN MI PERMISO
- Usar las semillas 100–149 o correr A19 y A20.
- Cambiar la pregunta de una idea o abandonar una con fruto 3.
- Correr algo de más de 8 horas.
- Juntar ramas con main, abrir pull requests o desplegar la web.
- Abrir diez_clave.csv.
- Agregar reglas al experimento definitivo: ya están decididas tres, «igual», una tolerancia fija y la automática.
Si algo de esto frena una idea, deja la pregunta escrita con opciones y tu recomendación, y avanza con otra.

CUIDADO CON LOS RESULTADOS
No inventes cifras ni referencias. Un resultado negativo vale lo mismo que uno positivo. Si no alcanza para concluir, dilo así. Cuenta cuántas cosas se probaron, también las que fallaron.

CÓMO INFORMARME
En español, breve y sin jerga. Mándame un mensaje cuando termine cada idea: qué se probó, qué salió, cuánto creerle y qué cambia. Al final de la ola, una página con las tres ideas más fructíferas y por qué, qué podría derribarlas, las que se cierran y las decisiones que me tocan.

Empieza ahora: abre los hilos y dime en una línea por idea qué vamos a saber cuando termine.
```

Los mensajes que siguen sirven si prefieres abrir un hilo a mano.

**Mensaje para un hilo de idea:**

> Toma la idea <ID>. Lee `PROPUESTA.md` y `web/apunte/<ID>.md`, y sigue el ciclo de la sección 3. Primero entrégame `PLAN.md` y lo que encontraste en lo que ya conocemos. No corras la comparación hasta que el plan esté en tu rama.

**Mensaje para el escéptico:**

> Revisa la idea <ID> como si quisieras demostrar que está mal. Comprueba que el plan es anterior a los resultados, que los controles hacen el mismo esfuerzo y que las cifras del apunte salen de los CSV. Repite una parte. Termina con: se sostiene, se sostiene con reservas o no se sostiene, y por qué.

**Mensaje para el buscador y el editor:**

> Terminó la ola <N>. Buscador: revisa las secciones «Para otras ideas» y las fuentes de la sección 4, y propón hasta tres ideas o mezclas nuevas con `web/apunte/PLANTILLA.md`. Editor: relee toda la web como alguien que llega por primera vez, marca lo que no se entiende, comprueba las cifras contra su fuente y propone cambios.

## 10. Decisiones que esperan por ti

*Ya decidido el 27 de diciembre:* sueño-vigilia va al centro, y solo tres reglas llegan al final: «igual», una tolerancia fija y la tolerancia automática. «Nada» queda como referencia.

1. Clasificar los diez papers de `avance/21.12.26 - 27.12.26/revision_10_papers.md`.
