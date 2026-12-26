# El texto griego de 1 Enoc (Códice de Panópolis): estado y plan

La Biblioteca del atlas tiene 1 Enoc completo en español, traducido por el proyecto desde la versión inglesa de R. H. Charles (1917), que traduce el texto etiópico. Le falta el **texto griego** del Códice de Panópolis (también llamado de Akhmim o de Guiza), que conserva casi entera la primera sección (capítulos 1 a 32) en griego, la lengua en que leyó el libro la Iglesia antigua. Es un códice de los siglos V o VI hallado en Akhmim en 1886 o 1887.

## Lo que se ha comprobado (versión 1.0.8)

- **Ediciones de dominio público localizadas.** La edición princeps de U. Bouriant (París, 1892); los facsímiles de A. Lods (1893); el texto griego que R. H. Charles publicó en su edición del etíope (Oxford, 1906) y reimprimió en el apéndice I de *The Book of Enoch or 1 Enoch* (Oxford: Clarendon Press, 1912), «The Gizeh Greek Fragment (i–xxxii) and the Greek Fragments preserved in Syncellus' Chronographia». Todas están digitalizadas como imágenes (Internet Archive).
- **No hay una transcripción digital con licencia clara.** Las que circulan en línea no dicen de qué edición proceden ni con qué licencia se publican; alguna sigue la edición de M. Black (*Apocalypsis Henochi Graece*, 1970), que tiene derechos. Por las reglas del proyecto (AGENTS.md, regla 6), no se copian.
- **Las copias digitalizadas no se pudieron descargar** desde el entorno de trabajo del proyecto en esta versión.

## Segundo intento (versión 1.0.18)

- **El texto reconocido por OCR no sirve.** La copia de Charles (1906) en Internet Archive trae un texto reconocido automáticamente en el que el griego sale ilegible y mezclado con caracteres etíopes. No se puede corregir: hay que transcribir a partir de las imágenes.
- **Las imágenes siguen sin poder descargarse** desde el entorno de trabajo del proyecto, que bloquea Internet Archive.
- **La vía que queda:** que una persona descargue el PDF de Charles (1912), de dominio público, para adjuntarlo en la conversación o lo deje en una carpeta conectada. Con las páginas en imagen, el proyecto puede transcribir el apéndice I capítulo a capítulo y cotejar cada página.

## Transcripción en curso (desde la versión 1.0.20)

La copia digital de Charles (1912) se consiguió el 18 de diciembre de 2026. La transcripción está en `biblioteca/pan/EN1.json` y se ve en la Biblioteca debajo del ge’ez, versículo por versículo.

| Lote | Capítulos | Páginas de Charles (1912) | Versión |
| --- | --- | --- | --- |
| 1 | 1 a 5 (el 4 no está en griego) | 273 a 277 | 1.0.20 |
| 2 | 6 a 10 (columna de Guiza; falta el 6:6) | 277 a 287 | 1.0.21 |
| 3 | 11 a 16 | 287 a 294 | 1.0.22 |
| 4 | 17 a 22 (de 19:3 a 21:9, la primera de las dos copias de Guiza) | 294 a 300 | 1.0.23 |
| 5 | 23 a 32 (hasta el 32:6, donde termina el códice) | 300 a 304 | 2.0.2 |

**Fragmentos de Síncelo** (`biblioteca/syn/EN1.json`, columna «Gs» de Charles; se ven en la Biblioteca debajo del griego de Panópolis):

| Lote | Capítulos | Páginas | Versión |
| --- | --- | --- | --- |
| S1 | 6:1 a 8:3 (copia única) | 277 a 281 | 2.0.3 |
| S2 | 8:4 a 9:4 en las dos copias (Gs1 en la clave `c`, Gs2 en `c2`); 9:5 a 10:14, en la columna única que continúa la segunda copia | 281 a 287 | 5.1.2 |
| S3 | 15:8 a 16:1 (el 15:10 no está en Síncelo) | 292 a 294 | 5.1.2 |
| S4 | Fragmento adicional, sin numeración (clave `adicional`; se muestra al final del capítulo 6) | 305 | 5.1.2 |

Con la versión 5.1.2 la capa de Síncelo queda completa. Las notas de Charles no se transcriben; la única excepción es la continuación de la primera copia tras el 9:4, que Charles imprime en una nota y que el proyecto copia en la nota de ese versículo porque es texto de Síncelo. En la página 283 Charles imprime «ἀνθπώπων», errata por «ἀνθρώπων»: se reproduce con una nota.

Criterios: se reproduce el texto de Charles con sus acentos y sus signos críticos (⌈ ⌉, †, *, [ ], ( )); no se transcriben sus notas a pie de página, pero cada versículo lleva su página; los subrayados de un lector anterior que se ven en la copia no se reproducen; donde el escaneo corta el margen, una nota del proyecto lo dice. Desde el capítulo 6, Charles imprime en dos columnas el texto de Guiza y el de Sincelo; el plan es transcribir primero el de Guiza.

## Plan inicial

1. Transcribir el texto griego desde la reimpresión de Charles (1912), que es de dominio público, página a página.
2. Cotejar la transcripción con las imágenes y con los facsímiles de Lods. Marcar entre corchetes solo las restituciones del editor, como en el resto de la Biblioteca.
3. Publicarla en la Biblioteca como capa en lengua original de 1 Enoc, con la introducción de ocho campos, alineada por capítulo y versículo con la traducción española.
4. Declararla «transcripción del proyecto, pendiente de cotejo especializado» hasta que la revise alguien que conozca la paleografía griega.

## Cómo colaborar

Es un buen trabajo para colaboradores. Quien tenga acceso a las imágenes y lea griego puede transcribir un capítulo y proponerlo por el camino B de [docs/agentes.md](agentes.md) o con la plantilla «Revisión especializada». Cada capítulo indicará la página de Charles (1912) de la que procede.
