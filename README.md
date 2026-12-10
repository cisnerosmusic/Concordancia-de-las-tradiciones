# Concordancia de las tradiciones

**Versión 0.2.15 · borrador en verificación · 10 de diciembre de 2026**

Consulta en línea: **https://concordancia.ernestocisneros.art**

Figuras, relatos y palabras que viajan de Mesopotamia, Egipto, Canaán e Irán a la Biblia hebrea, el Libro de Enoc, los evangelios y el Corán. Junto a ese núcleo, paralelos de otras culturas (Grecia, la India, China, el mundo nórdico, África y América) que se comparan sin suponer contacto.

Cada conexión indica dónde está, quién la escribió, en qué contexto y con qué grado de certeza. El proyecto describe la posición de la fe y la de la crítica histórica sin decidir entre ellas.

## Contenido

- `index.html`: la página completa. Ábrela en cualquier navegador.
- `pasajes.json`: el texto de cada referencia bíblica. Reina-Valera 1909 (dominio público; texto digital de BibleAquifer, CC0) y, para los deuterocanónicos, Torres Amat (2.ª ed., París, 1836; transcripción del proyecto desde el escaneo de Internet Archive). La página lo carga al pulsar «Leer el pasaje»; para eso debe abrirse desde un servidor (por ejemplo, GitHub Pages), no desde el disco.
- `biblioteca/rv/`: la Biblia Reina-Valera 1909 completa (66 libros, un archivo JSON por libro más `indice.json`), dominio público.
- `biblioteca/en1/`: 1 Enoc completo (108 capítulos), traducción del proyecto desde R. H. Charles (1917; dominio público, Project Gutenberg n.º 77935).
- `biblioteca/cor/`: el Corán, una sura por archivo: texto árabe uthmaní (lectura de Ḥafṣ) y traducción del proyecto desde el árabe, en curso. Los versículos aún no traducidos muestran el inglés de Pickthall (1930). Textos base de dominio público vía fawazahmed0/quran-api (Unlicense).
- `datos/`: los mismos datos en formatos abiertos.
  - `fuentes.json` y `fuentes.csv`: 106 fuentes con autoría, contexto, fechas y edición de trabajo.
  - `figuras.json` y `filas.csv`: 13 fichas (Adán y Eva, Caín y Abel, Enoc, Noé, Abraham, José, Moisés, María, Jesús, Ciro, Satán, Resurrección y juicio final, La creación) con cada referencia, su relación y su estado de verificación.
  - `temas.json`: los tres temas transversales («Los que vinieron a enseñar», «Las Marías de cada lugar», «Los orishas cruzan el Atlántico»).
  - `palabras.json`: palabras clave en su lengua original.

## Códigos

Relación de cada fila con la figura:

| Código | Significado |
|---|---|
| `m` | Misma figura: la tradición reconoce al mismo personaje |
| `i` | Influencia probable: amplio acuerdo académico |
| `p` | Paralelo: motivo semejante sin dependencia demostrada |
| `h` | Hipótesis: conexión debatida o tradicional |

Verificación:

| Código | Significado |
|---|---|
| `v` | Contrastado con fuentes secundarias fiables y, cuando se indica, con una edición |
| `p` | En parte: falta el cotejo con la edición |
| `n` | Sin verificar |

Ninguna ficha ha sido revisada todavía por especialistas. Las citas que no proceden de una edición española publicada (Reina-Valera 1909, Torres Amat) son traducciones del proyecto y así se marcan en la página.

## Criterios

1. **Texto, consenso, hipótesis e inferencia del proyecto** se distinguen siempre.
2. **Paralelo no es préstamo.** Para hablar de influencia se exigen cronología compatible, una vía de contacto plausible y coincidencias de detalle.
3. **Trazabilidad.** Cada ficha lleva su registro de correcciones y su bibliografía.

## Cómo contribuir

Las correcciones son bienvenidas, sobre todo de especialistas. Abre un *issue* indicando la ficha, la fila, el problema y la fuente que lo respalda.

## Licencia

© 2026 Ernesto Cisneros Cino. Texto, datos y código se publican con licencia [Creative Commons Atribución 4.0 Internacional (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/deed.es). Puedes copiar, adaptar y redistribuir el material, incluso con fines comerciales, citando la autoría. Los textos de terceros citados conservan su propia licencia.

Cita sugerida: Cisneros Cino, Ernesto. *Concordancia de las tradiciones*, versión 0.2.15 (borrador), 2026. https://concordancia.ernestocisneros.art
