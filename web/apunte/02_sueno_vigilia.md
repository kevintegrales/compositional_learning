---
titulo: ¿Dónde entra sueño-vigilia?
---

## Qué cuenta como sueño-vigilia

Un sistema es de sueño-vigilia si tiene dos fases:

1. **De día** aprende de datos que vienen de afuera.
2. **De noche**, separado del mundo, **entrena alguna de sus partes** con datos que no llegan en ese momento: los inventa con su modelo o repite recuerdos guardados^[Repetir recuerdos reales solo cuenta si el trabajo lo plantea como sueño o consolidación. Si no, casi cualquier agente con memoria sería de sueño-vigilia.].

La palabra clave es **entrenar**. Imaginar caminos antes de actuar no es soñar: el agente piensa, decide y no aprende nada de lo que imaginó. Si guarda o corrige algo gracias a lo imaginado, sí.

## Entonces, ¿la dirección A lo usa?

En parte. A simple y A complejo son **modelos**, y un modelo no es de día ni de noche: depende de para qué se use.

| Idea | ¿Sueña? | Por qué |
|---|---|---|
| [[A1]], [[A2]], [[A4]] | No | Imaginan para planificar, pero no aprenden de lo imaginado |
| [[A5]] | No | Predice adónde irá para medir la novedad; cuenta solo lo que visita |
| [[A7]] | No | Reutiliza experiencia real por pedazos |
| [[A3]] | **Sí** | De noche imagina pasos y los agrega al mapa |
| [[A6]] | **Sí** | La libreta se llena solo con sueños. Es el caso más claro |
| [[A8]] | En parte | La siesta entrena con predicciones propias; las demás reglas no |
| [[A9]] | En parte | Las familias se arman de noche; las demás reglas no |

## Lo que se nos pasó

La búsqueda sí incluyó trabajos de sueño-vigilia: 101 de los que están en el mapa. Pero al buscar los rincones menos explorados, el sueño fue solo un tema más, «memoria y sueño», al lado de imágenes o audio. No preguntamos qué piezas se usan **mientras** el sistema duerme.

Lo contamos en dos pasos. Primero, solo en esos 101 trabajos: 6 de las 24 combinaciones claras se usaban al dormir. Después [[S8]] revisó otros 499, y el hueco resultó más chico:

::: barras Combinaciones claras (24 en total) según se usan o no mientras el sistema duerme
se usan en la fase de sueño | 9 *
no las encontramos en la fase de sueño | 15
:::

- `100010`, A simple sin igualdad, aparece en **1** trabajo: SIESTA, que repasa recuerdos reales guardados como códigos.
- `100011`, A simple con igualdad, no aparece en ninguno con seguridad. Hay 9 dudosos.
- `111111`, la meta de A complejo, tampoco. Hay 5 dudosos.
- `111110`, la base de A complejo, aparece en 13.

**Un código de ceros y unos, ¿tiene capacidad limitada?** Decidimos que no, salvo que el trabajo use el número de unidades para limitar información. Si contara, `100010` tendría 15 trabajos, `100011` tendría 1 y las combinaciones usadas serían 10.

**Aquí nos equivocamos.** Decíamos que nadie, dormido, usaba la igualdad exacta sobre estados que aprendió una red. DeepCubeAI lo hace: aprende con pasos de su propio modelo y trata dos estados como el mismo si todos sus bits coinciden (secciones 4.2 y 5 del paper).

Lo que no encontramos es la **comparación**: el mismo agente dormido, una vez con {{igual}} y otra con {{parecido}}, sin cambiar nada más. Lo más cercano es PTSA, pero compara cuánto valen los estados, no sus códigos, y lo hace mientras busca, no en una fase de sueño clara.

::: nota
**Cuidado con los ceros.** «No encontrado» no es «no existe»: 46 trabajos no tenían texto disponible y varios casos quedaron con piezas dudosas. El detalle está en [[S8]].
:::

## Qué cambia en el plan

**Decidido el 27 de diciembre: sueño-vigilia va en el centro del experimento definitivo.** La pregunta sigue siendo {{igual}} o {{parecido}}, pero medida en lo que aprende dormido: el mapa ([[A19]]) y la libreta ([[A20]]). Otro agente hace el mismo esfuerzo despierto, para no confundir soñar con trabajar más. El diseño está al final, en «El experimento central».
