# Web de la investigación

Sitio estático en `sitio/`: nueve páginas que siguen un solo hilo. No necesita compilación ni dependencias; para verlo basta abrir `sitio/index.html`.

| Página | Qué muestra |
|---|---|
| `index.html` | Resumen y recorrido |
| `pregunta.html` | Las seis piezas |
| `busqueda.html` | Cómo se reunieron los 567 papers |
| `mapa.html` | El grafo interactivo y la animación de cómo creció |
| `huecos.html` | Combinaciones poco exploradas por dominio, con las prometedoras marcadas |
| `apuesta.html` | La dirección A |
| `ideas.html` | Las nueve ideas y sus resultados |
| `apunte.html` | Cada idea explicada desde cero, con figuras y paneles que se abren |
| `proximos.html` | Progreso del modelo, próximos pasos y decisiones |

## Ampliar el apunte

Cada idea es un archivo de texto en `apunte/`. Cómo escribirlas: [`apunte/LEEME.md`](apunte/LEEME.md). `python3 web/generar_apunte.py revisar` comprueba que estén bien.

La página reúne el documento `avance/21.12.26 - 27.12.26/ideas_a/ideas_a_es.pdf`, con todas sus figuras, y las ideas posteriores. Desde ahora se amplía aquí; el pdf queda como estaba.

## Palabras explicadas

Las expresiones técnicas se explican al tocarlas. La lista está en `GLO`, en `sitio/js/comun.js`; cada página marca sola la primera aparición. Las ideas centrales se explican además en el texto, sin que haya que tocar nada.

## Actualizar los datos

```
python3 web/generar.py
```

Lee los CSV de `busqueda/` y de `hipercube/`, y la bitácora de `avance/`, y reescribe `sitio/datos/`. Avisa si algo no coincide con las tablas ya publicadas en el repo. Los textos escritos a mano (ideas, huecos, próximos pasos) están en `contenido.py`.

## Subirla a Cloudflare

Al subirla, la web queda **pública** para quien tenga el enlace. Hay dos caminos:

1. **Con la terminal:** desde `web/`, `npx wrangler deploy`. Pide iniciar sesión y usa `wrangler.jsonc`.
2. **Desde el panel de Cloudflare:** subir la carpeta `web/sitio`, o conectar el repositorio con `web/sitio` como carpeta de salida y sin comando de compilación.

La configuración se comprobó con `npx wrangler deploy --dry-run`. Los nombres exactos de las opciones del panel no se pudieron comprobar contra la documentación de Cloudflare.
