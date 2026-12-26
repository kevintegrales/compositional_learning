# Mapas de la búsqueda de papers

26 de diciembre de 2026. Verde: hecho. Amarillo: en curso. Violeta punteado: falta. Rojo: problema que motivó un cambio.
Las imágenes y su código están en `mapas/`.

## 1. Cómo ampliamos la búsqueda

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontSize":"16px","edgeLabelBackground":"#ffffff","clusterBkg":"#fafafa","clusterBorder":"#bbbbbb","lineColor":"#444444"},"flowchart":{"wrappingWidth":420,"nodeSpacing":35,"rankSpacing":38,"subGraphTitleMargin":{"top":0,"bottom":0}}}}%%
flowchart TD
  P(["¿Qué combinaciones de las 6 piezas<br/>se han usado o comparado?"])
  P -->|"se parte de"| S["<b>VÍA 1 · SEGUIR CITAS</b><br/>34 semillas:<br/>papers que ya conocíamos"]

  subgraph C[" "]
    direction TB
    S -->|"qué citan y quién las cita<br/>(también el resto de la base)"| T["61.847 papers"]
    T -->|"3 o más citas<br/>con las semillas"| N["2.849 candidatos"]
    N -->|"título y resumen"| O["2.252 pasan<br/>597 descartados"]
  end

  N -.->|"muestra un sesgo"| X{{"992 tocan el redondeo,<br/>31 la geometría y 27 la identidad"}}
  X -.->|"por eso se agrega"| Q

  subgraph D[" "]
    direction TB
    Q["<b>VÍA 2 · CONSULTAS DIRIGIDAS</b><br/>16 consultas fijas<br/>sobre las piezas 2 y 6"] -->|"hasta 30 nuevos<br/>por consulta"| R["352 papers nuevos"]
    R -->|"título y resumen"| U["301 pasan<br/>51 descartados"]
  end

  O -->|"anuncian una comparación<br/>o tratan de la pieza 2 o 6"| A["455 prioritarios<br/>(241 por citas, 214 por consultas)"]
  U -->|"misma idea,<br/>regla más amplia"| A
  O -.->|"el resto"| G["Guardados sin leer<br/>(no descartados)"]
  U -.-> G

  A -->|"con texto"| L["291 leídos:<br/>¿qué hace con las piezas?"]
  A -->|"116 sin texto,<br/>48 por recorte"| Z["Pendientes"]
  L -->|"con segunda revisión"| L1["28 comparaciones limpias,<br/>de 21 papers"]
  L --> L2["Confundida:<br/>cambian varias cosas"]
  L --> L3["Solo uso:<br/>la usa, no la compara"]
  L --> L4["Nada:<br/>excluido con motivo"]
  L1 --> E["Elegir una arista<br/>y buscar a fondo solo esa"]
  L2 --> E
  L3 --> E
  G -.->|"se revisan todos<br/>para esa arista"| E
  Z -.-> E

  classDef hecho fill:#d9f2e0,stroke:#2e7d4f,color:#111
  classDef curso fill:#fff3cd,stroke:#a67c00,color:#111
  classDef falta fill:#ececf6,stroke:#66668a,stroke-dasharray:4 3,color:#111
  classDef aviso fill:#fde2dd,stroke:#b5483a,color:#111
  classDef aparte fill:#ffffff,stroke:#888,color:#111
  class S,T,N,O,Q,R,U,A,L,L1,L2,L3,L4 hecho
  class E falta
  class X aviso
  class G,Z aparte
```

## 2. Toda la búsqueda, desde el comienzo

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontSize":"16px","edgeLabelBackground":"#ffffff","clusterBkg":"#fafafa","clusterBorder":"#bbbbbb","lineColor":"#444444"},"flowchart":{"wrappingWidth":420,"nodeSpacing":35,"rankSpacing":38,"subGraphTitleMargin":{"top":0,"bottom":0}}}}%%
flowchart TD
  M(["Meta: encontrar combinaciones poco estudiadas<br/>para proponer un modelo nuevo"])
  M --> CAP["Capítulo sobre discretización"]
  CAP -->|"define"| RUB["6 piezas = 6 bits<br/>64 vértices, 192 aristas"]
  CAP -->|"su bibliografía da"| B["<b>CORPUS GENERAL</b><br/>51 referencias<br/>(8 de noviembre)"]

  subgraph G[" "]
    direction TB
    B -->|"más búsquedas web<br/>y citas"| R1["106 papers revisados<br/>59 incluidos"]
    R1 -->|"segunda ronda,<br/>22 de noviembre"| R2["20 más<br/>79 incluidos"]
  end
  subgraph V[" "]
    direction TB
    W["<b>CORPUS SUEÑO-VIGILIA</b><br/>168 candidatos<br/>(22 de noviembre)"] -->|"8 temas"| W2["100 incluidos"]
  end
  M -->|"¿las piezas sirven<br/>también aquí?"| W

  R2 --> UN["Unión: 172 papers"]
  W2 --> UN
  RUB -->|"cada experimento<br/>recibe sus 6 bits"| MAPA
  UN --> MAPA["Mapa antes de ampliar:<br/>17 vértices firmes, 47 ambiguos<br/>5 aristas limpias"]

  MAPA -.->|"dos problemas"| P1{{"No se podía repetir<br/>cómo se encontraron"}}
  MAPA -.-> P2{{"Casi sin datos<br/>de las piezas 2 y 6"}}

  subgraph AMP[" "]
    direction TB
    H["<b>AMPLIACIÓN · 26 de diciembre</b><br/>Origen de cada paper:<br/>34 semillas, 124 conectados,<br/>18 huérfanos"] --> CI["Vía 1: citas<br/>2.849 candidatos"]
    DI["Vía 2: 16 consultas<br/>352 papers nuevos"]
    CI --> PR["455 prioritarios"]
    DI --> PR
    PR --> LE["291 leídos<br/>28 comparaciones limpias"]
  end
  P1 -.->|"se responde con"| H
  P2 -.->|"se responde con"| DI

  LE -->|"actualiza"| M2["Mapa ampliado:<br/>29 vértices usados, 6 provisionales<br/>13 aristas limpias"]
  M2 --> T["Tareas 2 a 5:<br/>validar bits → visualizar → tu revisión → elegir qué estudiar"]

  classDef hecho fill:#d9f2e0,stroke:#2e7d4f,color:#111
  classDef curso fill:#fff3cd,stroke:#a67c00,color:#111
  classDef falta fill:#ececf6,stroke:#66668a,stroke-dasharray:4 3,color:#111
  classDef aviso fill:#fde2dd,stroke:#b5483a,color:#111
  class CAP,RUB,B,R1,R2,W,W2,UN,MAPA,H,CI,DI,PR,LE,M2 hecho
  class T falta
  class P1,P2 aviso
```

## Palabras clave
- **Pieza (bit):** 1 capacidad, 2 geometría, 3 pérdida, 4 modos, 5 redondeo, 6 identidad exacta.
- **Vértice:** una combinación de las seis piezas. **Firme:** algún experimento la usa sin dudas. **Ambiguo:** los experimentos que la
  alcanzan tienen algún bit sin resolver.
- **Arista:** dos combinaciones que difieren en una sola pieza. **Limpia:** alguien las comparó sin cambiar nada más importante.
- **Semilla, conectado, huérfano:** conocido antes de buscar; se llega a él por citas; no se llega por citas.
