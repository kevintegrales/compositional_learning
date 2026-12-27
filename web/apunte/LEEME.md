# Cómo ampliar el apunte

Cada idea es **un archivo**: `web/apunte/<ID>.md` (por ejemplo `A10.md`). La página `sitio/apunte.html` los muestra todos. Quien trabaja en una idea edita solo su archivo.

```
python3 web/generar_apunte.py revisar    # revisa que todo esté bien escrito
python3 web/generar_apunte.py            # además actualiza la página
```

`sitio/datos/apunte.js` lo escribe el programa. **Los hilos no lo suben**: lo regenera el coordinador al juntar las ramas, y así dos ideas nunca chocan.

## Cómo se escribe una idea

1. **«En pocas palabras»** va primero y siempre a la vista. Máximo 110 palabras (el programa las cuenta). Debe entenderla alguien que nunca leyó un paper: una situación concreta, el problema, qué se propone. Sin siglas ni fórmulas.
2. **Después, los paneles.** Cada `## Título` se vuelve un panel que se abre y se cierra. Orden sugerido: el área y por qué importa, papers contados desde cero, qué tomamos, la prueba, lo que salió, qué falta por saber.
3. **Cada paper** responde tres cosas: qué hace, qué logra y qué deja abierto. Toda cifra lleva su lugar: tabla, figura o sección.
4. **Un término nuevo** se explica al usarlo o en una nota al pie.
5. **Los resultados** dicen cuántas semillas, contra qué se compara y cuánto puede variar. Si no alcanza para concluir, se dice así.
6. **Cada decisión lleva su porqué**: por qué ese mundo, ese número de semillas o ese control, y qué se pierde.
7. **Una figura por idea difícil.** Mejor un dibujo sencillo que un párrafo largo.

`A1.md` es el ejemplo de una idea completa; `PLANTILLA.md`, el esqueleto.

## Cabecera

| Campo | Qué lleva |
|---|---|
| `id`, `titulo`, `pregunta`, `linea` | `linea` es A, B, C, S o H, la primera letra del `id` |
| `version`, `codigo` | Opcionales: a qué modelo se refiere y qué combinaciones compara |
| `estado` | `propuesta`, `en curso`, `piloto`, `comparada`, `confirmada` o `no ayudó` |
| `fruto` | 1, 2 o 3. Antes de correr, cuánto esperamos; después, cuánto rindió |
| `sueno` | `sí`, `en parte` o `no`: si algo **aprende** con datos soñados o repasados (definición en `02_sueno_vigilia.md`) |
| `veredicto` | Una frase. En una propuesta, por qué probarla; después, qué aprendimos |
| `consulta` | Opcional: una pregunta para el autor del proyecto. Aparece arriba en la página. Se borra al responderla |

## Lo que se puede usar

| Se escribe | Sale |
|---|---|
| `**negrita**`, `*cursiva*`, `` `código` ``, `[texto](https://…)` | lo habitual |
| `{{igual}}`, `{{parecido}}`, `{{nada}}` | la regla, con su color |
| `[[A8]]` | enlace a otra idea |
| `^[una aclaración]` | nota al pie del panel |
| `$r=0$`, `$\beta/\sqrt{n}$` | fórmulas cortas |
| `![Qué muestra la figura.](figuras/A10_hueco.svg)` | figura con su pie; el archivo va en `web/sitio/figuras/` y empieza con el ID |
| `- punto`, `1. paso`, tablas, `### subtítulo` | listas, tablas y subtítulos |

Recuadros, siempre cerrados con `:::` en su propia línea:

```
::: paper Nombre | Autores, año | https://arxiv.org/abs/… | arXiv …
**Qué hace.** …
:::

::: nota
Un aviso importante.
:::

::: barras Qué se mide, cuántas semillas y si más es mejor
igual | 51,7 %
regla nueva | 62,0 % *
:::
```

El asterisco final pinta la barra de color. Las figuras se ven sobre fondo blanco, también en modo oscuro. Prefiere SVG.
