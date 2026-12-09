# (IPre) Compositional Learning and Wake-Sleep Training of Neural Networks

Repositorio de trabajo del IPre (Investigación en Pregrado) de **Kevin Cardemil**, estudiante del Instituto de
Ingeniería Matemática y Computacional de la Pontificia Universidad Católica de Chile, guiado por el profesor
**Mircea Petrache** (Facultad de Matemáticas). Semestre 2026-2.

El tema es el **aprendizaje composicional**, es decir, aprender piezas reutilizables y combinarlas, y los
algoritmos de **sueño-vigilia** (*wake-sleep*), que alternan una fase que aprende de datos externos con otra que
entrena con datos generados internamente. El semestre avanzó en tres etapas:

1. Lecturas semanales.
2. Un apunte propio.
3. Un informe final con una pregunta concreta: **¿ayuda realmente discretizar la representación latente?**

## Guía para quien revisa (persona o IA)

| Si buscas… | Mira |
|---|---|
| El entregable final | [`Informe Final/`](Informe%20Final/): `informe.pdf` y las fuentes LaTeX. Las dos versiones entregadas están en [`Informe Final/Entrega/`](Informe%20Final/Entrega/). |
| Los datos y el código que respaldan cada cifra del informe | El repositorio [compositional_hipercube](https://github.com/kevintegrales/compositional_hipercube). Su README tiene una tabla que liga cada cifra del informe con el archivo y el script que la producen. |
| El marco conceptual detrás del informe | El apunte [`Notes/main.pdf`](Notes/main.pdf), en especial el capítulo de discretización (`Notes/chapters/ch_discretizacion.typ`) y el de sueño-vigilia (`ch_sueno_vigilia.typ`). |
| El avance semana a semana | Los reportes semanales en `Week N/Report/` (PDF compilado y fuente Typst). |
| Los encargos de investigación de noviembre | `Week 12/tarea1_hipercubo.pdf` (origen del repositorio del hipercubo) y `Week 12/tarea2_arbol.pdf`. |

## El informe final

**«¿Ayuda realmente discretizar?»**, de Kevin Cardemil y Mircea Petrache, diciembre de 2026.

- **Tesis.** Discretizar no es una intervención única. Es un paquete de seis cambios simultáneos: capacidad,
  geometría, pérdida, modos, redondeo e identidad exacta. La literatura casi nunca aísla cuál produce la mejora.
- **Método.** Cada configuración es un vértice del hipercubo `{0,1}^6`. Cada comparación publicada es un par de
  vértices. Una ablación limpia ocupa una arista. Modelos de lenguaje guiados por una rúbrica codificaron 513
  comparaciones de 79 artículos, y programas deterministas las ubicaron en el hipercubo. Se verificaron 191 de
  ellas contra los textos originales.
- **Resultados.**
  - Solo 14 de los 64 vértices tienen evidencia sin ambigüedad.
  - Solo 5 de las 192 aristas tienen una ablación limpia, y ninguna aísla la identidad exacta.
  - Los 14 vértices sin evidencia combinan identidad exacta con capacidad no acotada, la región de los sistemas de
    síntesis de programas.
  - La evidencia limpia favorece la entropía cruzada y conservar varios modos, dos piezas que no exigen discretizar
    el estado.
  - Al incorporar 93 artículos de sueño-vigilia, los vértices firmes suben a 17, pero no aparece ninguna ablación
    limpia nueva.
- **Extensión a sueño-vigilia.** El informe incluye solo la Tarea A: aplicar el mismo paquete de seis piezas a
  los algoritmos de sueño-vigilia. La Tarea B, sobre cuándo conviene soñar, quedó como **propuesta de experimento**
  y no forma parte de los resultados. Está descrita en
  [`sueno_vigilia/PROPUESTA_TAREA_B.md`](https://github.com/kevintegrales/compositional_hipercube/blob/main/sueno_vigilia/PROPUESTA_TAREA_B.md)
  del repositorio del hipercubo.

Archivos de `Informe Final/`:

| Archivo | Contenido |
|---|---|
| `informe.tex`, `secciones/00–06` | Fuente LaTeX: resumen, introducción, metodología, resultados, conclusiones, glosario y declaración de uso de IA. |
| `referencias.bib` | Bibliografía en APA (biblatex + biber). |
| `figuras/`, `codigo/figura_hipercubo.py` | Las dos figuras y el script que las genera desde el repositorio del hipercubo. |
| `informe.pdf` | Informe compilado. |
| `Entrega/informe_ipre.zip`, `Entrega/informe_ipre.docx` | Lo entregado: el proyecto LaTeX con su PDF y la versión Word. |

Compilación: `latexmk -pdf informe.tex`, o bien `pdflatex informe && biber informe && pdflatex informe && pdflatex informe`.

## Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| `Week 1` – `Week 4` | Flat minima, DreamCoder, síntesis de programas por gradiente, espacios latentes de programas (LPN), VAEs, Gumbel-Softmax y colapso posterior. Notas propias y papers. |
| `Week 8` – `Week 9` | Aprendizaje de conceptos (Tenenbaum, reglas y similitud) y JEPA, con papers anotados. |
| `Week 10` – `Week 11` | Capítulo «¿Qué gana y qué pierde un modelo al discretizar?», en Typst, PDF y EPUB, y su plan. Es el capítulo donde nace el paquete de seis piezas. |
| `Week 12` | Encargos del hipercubo (Tarea 1) y del árbol de decisión (Tarea 2). |
| `Week 13` – `Week 14` | Papers de sueño-vigilia y FSQ, y los reportes semanales de noviembre. |
| `Notes/` | Apunte del curso en Typst (`main.typ`, `chapters/`) y su PDF. Las cifras del hipercubo en `ch_discretizacion.typ` coinciden con las del informe final. |
| `Notes (preorder)/` | Versión anterior del apunte, ordenada por semana. |
| `Presentación/` | Presentación del proyecto (Typst y PDF). |
| `Additional/`, `Books/` | Material de apoyo: apuntes, planes y libros de referencia. |
| `Informe Final/` | El informe final (ver arriba). |

Los reportes semanales y el apunte se compilan con [Typst](https://typst.app). Por ejemplo, el apunte se compila con
`typst compile --root Notes Notes/main.typ`.

## Repositorios relacionados

- [compositional_hipercube](https://github.com/kevintegrales/compositional_hipercube): el corpus, las
  extracciones, el cruce determinista y los grafos interactivos que respaldan el informe final, más la extensión a
  sueño-vigilia.
- [compositional_tree](https://github.com/kevintegrales/compositional_tree): trabajo sobre el encargo del árbol de
  decisión (`Week 12/tarea2_arbol.pdf`). No forma parte del informe final.
