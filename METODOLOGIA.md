# Metodología y diccionario de datos

Este documento explica cómo se construye el atlas y qué significa cada campo de los datos. Es la referencia para colaboradores, auditores y agentes de IA.

## Principios

1. **Texto, consenso, hipótesis e inferencia del proyecto** se distinguen siempre.
2. **Paralelo no es préstamo.** Para hablar de influencia se exigen cronología compatible, una vía de contacto plausible y coincidencias de detalle.
3. **Si no hay conexión documentada, no la hay.** No se completan tablas con relaciones inventadas.
4. **Trazabilidad.** Cada ficha lleva su bibliografía y su registro de correcciones; cada texto de la Biblioteca, su edición y su licencia.
5. **Fechas.** Siguen el consenso académico aproximado. Donde se discuten, la ficha lo dice. Los años antes de Cristo son negativos en los datos.

## Grados de relación (campo 4 de cada fila, `r[3]`)

| Código | Significado |
|---|---|
| `m` | Misma figura: la tradición reconoce al mismo personaje |
| `i` | Influencia probable: amplio acuerdo académico |
| `p` | Paralelo: motivo semejante sin dependencia demostrada |
| `h` | Hipótesis: conexión debatida o tradicional |

En las fichas que no son de figuras (motivos míticos, ideas, prácticas, poder y orden, saber y memoria), «misma figura» no tiene sentido y «paralelo» no basta. Desde la versión 5.0.16 se usan además:

| Código | Significado |
|---|---|
| `o` | Mismo motivo: el motivo aparece en las dos tradiciones; no afirma que sean la misma figura ni que haya contacto |
| `d` | Influencia documentada: el propio texto o su autor dejan constancia del contacto (lo leyó, lo cita, lo reforma) |
| `e` | Desarrollo interno: la idea se desarrolla dentro de una misma tradición a partir de un texto anterior |
| `r` | Respuesta polémica: el texto responde contra otra posición o tradición |

«Misma figura» (`m`) solo se usa en las fichas de figuras; la comprobación de integridad lo vigila.

Cada ficha termina con «Lo que esta ficha no afirma»: frases que el generador deduce de sus propios datos (cuántas filas son paralelos, hipótesis o filas sin cotejar) y, si la ficha las tiene, frases propias en el campo `na`.

## Estado de verificación (campo 5 de cada fila, `r[4]`)

| Código | Etiqueta | Qué significa | Qué no significa |
|---|---|---|---|
| `v` | Cotejado por el proyecto | El proyecto contrastó la referencia con fuentes secundarias fiables y, cuando se indica, con una edición del texto | No significa revisado por especialistas ni definitivo |
| `p` | En parte | La referencia es plausible y está localizada, pero falta el cotejo con la edición | No significa dudoso |
| `n` | Pendiente | Registrado, sin verificar | |

Que dos sistemas de IA coincidan **no** es una verificación. Ninguna ficha ha sido revisada todavía por especialistas.

El campo `ver` de `datos/figuras.json` indica que la ficha entera ha pasado una primera verificación de conjunto; el estado de cada fila es el que manda.

**En estudio (propuesta de una auditoría de diciembre de 2026):** ampliar la escala a niveles más finos (registrado, referencia localizada, cotejado con la edición, contrastado con bibliografía, revisado de forma independiente, revisado por especialista, en disputa, corregido, retirado), con fecha y responsable de cada cambio. Se adoptará cuando haya revisores externos que permitan distinguir esos niveles con honestidad.

## Estructura de una fila de ficha

`datos/fichas/<id>.json`, campo `r`: lista de filas `[fuente, referencia, qué cuenta, relación, verificación, edición, nota]`.

- `fuente`: identificador de `datos/fuentes.json`.
- `referencia`: capítulo, versículo, tablilla, línea o sección, en la numeración de la edición citada.
- `qué cuenta`: resumen del proyecto; las citas literales van entre comillas y con su traducción indicada.
- `edición`: edición o traducción con la que se cotejó.
- `nota`: cautelas, variantes y debate.

## Fuentes (`datos/fuentes.json`)

`id`, `n` (nombre), `l` (tradición; véase `LANES` en `atlas/index.html`), `a` y `b` (fechas de composición, en años), `lg` (lengua), `au` (autoría), `cx` (contexto), `tx` (texto y traducción de trabajo), `pre` (contiene material anterior).

## Historia del pensamiento (`datos/pensamiento.json`)

`escuelas`: `id`, `n`, `o` (nombre original, transliteración, lengua), `z` (zona), `a`, `b`, `c` (sigue viva), `s` (sección), `fd` (fechas en texto), `fg` (figuras), `fu` (fuentes), `cc` (concepto central), `nt` (cautela), `pre`, `f` (fichas relacionadas), `l` (textos de la Biblioteca). `preguntas` y `coincidencias` relacionan escuelas; son categorías comparativas del proyecto, no preguntas que esas escuelas se hicieran literalmente.

## Biblioteca

`biblioteca/<carpeta>/<CÓDIGO>.json` con `{n, c: {capítulo: [[versículo, texto]]}, pend, parc, pn}`. El índice general está en `biblioteca/rv/indice.json`; cada obra extrabíblica lleva su edición, su licencia y una introducción de ocho campos (qué es, hallazgo y transmisión, idioma, destinatarios, conexiones, importancia, diferencias, cautelas).

- Los corchetes `[ ]` marcan solo restituciones del editor de la edición base.
- Las notas del proyecto van como «(Nota del proyecto: …)».
- Las lagunas se marcan; no se rellenan.

## Caminos para curiosos (`datos/caminos.json`)

Recorridos guiados de 3 a 10 minutos, escritos a mano: `id`, `t` (título), `q` (pregunta de partida), `intro`, `etapas` (cada una con `t`, `p` (párrafos), `cautela` opcional y `ver`: enlaces `[tipo, referencia, etiqueta]`), `preguntas` (el destino), `sigue` (por dónde seguir) y `bib` (fuentes del camino). Los tipos de enlace son `ficha`, `fuente`, `escuela`, `pregunta`, `comparacion`, `texto`, `lib`, `sec`, `camino` y `ext`. Un camino introduce, no sustituye a las fichas: cada dato que no esté ya en el atlas lleva su fuente en `bib`; lo discutido va como cautela. La duración se calcula a 180 palabras por minuto.

## Comprobaciones automáticas

- `scripts/datos/integridad.py`: referencias rotas, códigos desconocidos, identificadores repetidos, fechas invertidas.
- `scripts/datos/exportar.py --comprobar`: `datos/` y `LICENCIAS.md` coinciden con `atlas/index.html`.
- `scripts/web/generar.py --comprobar`: las páginas de consulta y los archivos para buscadores están al día.

## Auditorías

El sitio y el repositorio se auditan cada cierto tiempo, también con distintos sistemas de IA. Sus hallazgos se contrastan antes de aplicarse; los aceptados y los rechazados, con su motivo, quedan en `CHANGELOG.md`.
