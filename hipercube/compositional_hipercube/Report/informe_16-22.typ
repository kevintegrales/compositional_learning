#import "template.typ": *
#import "@preview/hydra:0.4.0": hydra
#import "@preview/tablex:0.0.9": tablex, cellx, colspanx, rowspanx, vlinex

#import "template.typ": *
#import "math_functions.typ": *
#import "config.typ" as cf

// Portada
#show: project.with(
  title: "Reporte - Semana 16/11 - 22/11",
  subtitle: cf.your_subtitle,
  authors: (
    (name: cf.author_name, email: cf.author_email),
  ),
  course_code: cf.your_course_code,
  course_name: cf.your_course_name,
  course_semester: cf.your_course_semester,
  title_font: cf.your_title_font,
  body_font: cf.your_body_font,
  math_font: cf.your_math_font,
  principal_color: cf.your_principal_color,
  secondary_color: cf.your_secondary_color,
)

// Funciones (NO mover este bloque)
#import "/math_functions.typ": *
#import "/notalmar.typ": *
#include "/notalmar.typ"

// Cuerpo

= (a) Avance de la Semana
#v(10pt)

- Amplié la revisión bibliográfica con más estudios de sueño-vigilia. Comparé pares de modelos que difieren en un solo componente para estudiar el efecto de discretizarlo.
- Además, consideré una nueva revisión de los estudios de sueño-vigilia que incorpora una arquitectura que no había incluido en la comparación anterior. Sigo evaluando esta revisión porque la selección de algunas cifras podría estar sesgada y, hasta ahora, he podido extraer pocas conclusiones nuevas.
- Estoy terminando el borrador del informe final para mostrárselo en la reunión.

= (b) Dudas
#v(10pt)

Esta semana no tengo nuevas dudas.
