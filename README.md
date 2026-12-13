# Atlas Comparado de las Culturas

*Un estudio histórico de las semejanzas, diferencias y conexiones entre las tradiciones humanas*

**Versión 0.6.14 · borrador en verificación · 13 de diciembre de 2026**

Consulta en línea: **https://concordancia.ernestocisneros.art**

> **Licencias.** La obra del proyecto es CC BY 4.0, pero el repositorio incluye textos de terceros con otras licencias; algunos son **solo para uso no comercial** (`biblioteca/tal/`, `tlm/`, `gez/`, `cdd/`, `zhu/` y partes de `pasajes.json` y `datos/interlineal.json`). Consulta [LICENCIAS.md](LICENCIAS.md) antes de reutilizar nada.

**Proyecto en construcción y abierto.** Es una investigación en borrador, en verificación continua. Quien quiera colaborar de buena fe (ideas, fuentes, correcciones, información) es bienvenido: lee [CONTRIBUTING.md](CONTRIBUTING.md). Los agentes de IA que trabajen en el repositorio deben seguir [AGENTS.md](AGENTS.md). El método y el significado de cada campo están en [METODOLOGIA.md](METODOLOGIA.md); para citar, [CITATION.cff](CITATION.cff).

El proyecto se llamó antes «Concordancia de las tradiciones»; el dominio y el nombre del repositorio se conservan.

Figuras, relatos y palabras que viajan de Mesopotamia, Egipto, Canaán e Irán a la Biblia hebrea, el Libro de Enoc, los evangelios y el Corán. Junto a ese núcleo, paralelos de otras culturas (Grecia, la India, China, el mundo nórdico, África y América) que se comparan sin suponer contacto.

Cada conexión indica dónde está, quién la escribió, en qué contexto y con qué grado de certeza. El proyecto describe la posición de la fe y la de la crítica histórica sin decidir entre ellas.

## Contenido

La página se lee de arriba abajo en este orden: el mapa «El mundo en el tiempo»; «Las capas del tiempo», donde se elige el tema; el desarrollo del tema elegido, con sus referencias y notas de lengua; las fuentes y su contexto; los temas transversales en el tiempo, seguidos de «Los que vinieron a enseñar», su contrapunto «Los que encontraron otra respuesta», el registro «Hipótesis y contraejemplos», «Las Marías de cada lugar», «Los orishas cruzan el Atlántico» y «El cristianismo: concilios, divisiones y reformas»; qué libros cuenta cada iglesia; palabras que se pierden al traducir; la Biblioteca; cómo se construye el proyecto; la hoja de ruta.

- `index.html`: la página. Contiene el texto de las secciones, el catálogo de fuentes y el índice de las fichas; lo demás (cada ficha, los pasajes, la Biblioteca, la lectura palabra por palabra, el mapa y las tipografías de escrituras poco frecuentes) se carga solo cuando hace falta. Las tipografías están alojadas en `fonts/` (licencia OFL), sin servicios externos; las genera `scripts/web/tipografias.py`, que las recorta a los caracteres que el atlas usa. Por eso debe abrirse desde un servidor (por ejemplo, GitHub Pages), no desde el disco.
- `pasajes.json`: el texto de cada referencia bíblica. Reina-Valera 1909 (dominio público; texto digital de BibleAquifer, CC0) y, para los deuterocanónicos, Torres Amat (2.ª ed., París, 1836; transcripción del proyecto desde el escaneo de Internet Archive). Incluye también pasajes de otras obras de la Biblioteca, cada uno con su edición y su licencia (algunos son no comerciales: véase [LICENCIAS.md](LICENCIAS.md)). Es el archivo de trabajo: la página no lo carga entero, sino repartido en `pasajes/00.json` a `pasajes/15.json`, que genera `scripts/datos/exportar.py`, y solo la parte que contiene el pasaje pulsado; para eso debe abrirse desde un servidor (por ejemplo, GitHub Pages), no desde el disco.
- `biblioteca/rv/`: la Biblia Reina-Valera 1909 completa (66 libros, un archivo JSON por libro más `indice.json`), dominio público.
- `biblioteca/en1/`: 1 Enoc completo (108 capítulos), traducción del proyecto desde R. H. Charles (1917; dominio público, Project Gutenberg n.º 77935).
- `biblioteca/cor/`: el Corán, una sura por archivo: texto árabe uthmaní (lectura de Ḥafṣ) y traducción completa del proyecto desde el árabe (114 suras, 6.236 aleyas), cotejada con Rodwell, Palmer y Pickthall. Textos base de dominio público vía fawazahmed0/quran-api (Unlicense).
- `biblioteca/gat/`: los Gathas de Zaratustra (Yasna 28–34, 43–51 y 53; 238 estrofas con numeración de Geldner, más la fórmula inicial del Yasna 28) en la versión inglesa de L. H. Mills (Sacred Books of the East 31, 1887), de dominio público, tomada de sacred-texts.com; traducción completa del proyecto.
- `biblioteca/vnd/`: el Vendidad en selección (fargards 1, 2 y 19: las dieciséis tierras, Yima y su recinto, la tentación de Zaratustra y el puente Činvat) en la versión inglesa de J. Darmesteter (Sacred Books of the East 4, 2.ª ed., 1895), de dominio público, tomada de sacred-texts.com; traducción completa del proyecto de esos tres fargards. Los otros diecinueve no se incluyen: son casi todo ley de pureza ritual y no aportan cruces con las fichas.
- `biblioteca/zam/`: Zamyad Yasht (Yasht 19), completo, traducción del proyecto desde la versión inglesa de J. Darmesteter, «Sacred Books of the East», vol. 23 (1883).
- `biblioteca/enu/`: Enuma Elish, las siete tablillas, traducción del proyecto desde la versión inglesa de S. Langdon, «The Babylonian Epic of Creation» (Oxford, 1923), cotejada con L. W. King (1902); ambas de dominio público. Con introducción de contexto.
- `biblioteca/gil/`: Epopeya de Gilgamesh, las doce tablillas, traducción del proyecto desde la versión inglesa de R. Campbell Thompson, «The Epic of Gilgamish» (Londres, 1928), de dominio público; incluye los pasajes babilónicos antiguos e hititas con que Thompson suple las lagunas. Con introducción de contexto.
- `biblioteca/atr/`: Atrahasis, los fragmentos A, B y C que tradujo A. T. Clay, «A Hebrew Deluge Story in Cuneiform» (Yale, 1922), de dominio público; traducción del proyecto con introducción de contexto. No es el poema completo: la edición casi completa (Lambert y Millard, 1969) tiene derechos.
- `biblioteca/isht/`, `biblioteca/adapa/`, `biblioteca/sarg/`: Descenso de Ishtar, Mito de Adapa y Leyenda de Sargón, traducción del proyecto desde la antología de R. F. Harper, «Assyrian and Babylonian Literature» (Nueva York, 1901), de dominio público. Con introducción de contexto.
- `biblioteca/hamm/`: Código de Hammurabi completo (prólogo, leyes y epílogo), traducción del proyecto desde la versión inglesa de L. W. King (1910), de dominio público; la ley que King omite y las tres leyes conocidas de la laguna 66–99 se completan con C. H. W. Johns (1903). Con introducción de contexto y aclaraciones de edición.
- `biblioteca/ciro/`: Cilindro de Ciro, líneas 1–38, traducción del proyecto desde R. W. Rogers, «Cuneiform Parallels to the Old Testament» (1912), de dominio público. Con introducción de contexto.
- `biblioteca/ber/`: Beroso, fragmentos de la Babyloniaca sobre los orígenes (transmitidos por Alejandro Polihístor, Apolodoro y Abideno), traducción del proyecto desde I. P. Cory, «Ancient Fragments» (1832), de dominio público. Con introducción de contexto.
- `biblioteca/heb/`: texto hebreo del Códice de Leningrado (B 19A) para los 39 libros del Antiguo Testamento, según el Unicode/XML Leningrad Codex (UXLC 2.6, Tanach.us, octubre de 2026), de libre copia. Cada versículo hebreo va junto al de la Reina-Valera 1909 según la tabla estándar de versificación; se indica la numeración hebrea cuando difiere.
- `biblioteca/grc/`: texto griego del Nuevo Testamento de Eberhard Nestle (1904), de dominio público, según la transcripción digital de biblicalhumanities.org (CC0), versículo por versículo junto a la Reina-Valera 1909; se indican los versículos que faltan en el texto crítico y la numeración griega cuando difiere.
- `biblioteca/lxx/`: Septuaginta según la edición de Henry Barclay Swete (dominio público), en la transcripción digital de First1KGreek (CC BY-SA 4.0), versículo por versículo junto al hebreo y la Reina-Valera 1909 en el Antiguo Testamento, alineada por tablas de equivalencia; se indican la numeración griega cuando difiere, los versículos que faltan y los capítulos que no se alinean.
- `biblioteca/ave/`: texto avéstico de las Gathas, los fargards 1, 2 y 19 del Vendidad y el Zamyad Yasht, según la edición de Karl F. Geldner (1886–1896, dominio público), en la transcripción de Joseph H. Peterson (avesta.org, licencia CC BY 4.0); el proyecto lo convierte a escritura avéstica Unicode y a transliteración académica.
- `biblioteca/gez/`: texto ge’ez completo de 1 Enoc según August Dillmann (1851, dominio público), en la digitalización de Michal Jerabek (1995) pasada a Unicode por Ran HaCohen. **Este archivo solo puede usarse con fines no comerciales y no puede venderse**: el aviso de copyright de Jerabek va dentro del propio archivo y debe acompañar a cualquier copia.
- `biblioteca/tal/`: Talmud de Babilonia, selección de once lecturas ligadas a las fichas (Sanedrín 37a, 38a–38b, 43a y 90a–90b; Jaguigá 12a, 14b–15a; Yomá 67b; Bava Batra 14b–16a; Shabat 31a; Bava Metsía 59b), traducción del proyecto desde la versión inglesa de Adin Even-Israel Steinsaltz (William Davidson Edition, Koren, en Sefaria). **Licencia CC BY-NC 4.0: solo uso no comercial**. Con introducción de contexto y cautelas.
- `biblioteca/tlm/`: texto arameo y hebreo vocalizado de esos mismos segmentos (William Davidson Edition, Koren, en Sefaria; CC BY-NC 4.0), con su folio y número de segmento.
- `biblioteca/avo/`: Pirqé Avot (Ética de los Padres) completo, seis capítulos, traducción del proyecto desde el hebreo de la edición de Vilna (1913), con introducción de contexto y cautelas.
- `biblioteca/avh/`: texto hebreo de Pirqé Avot según la edición Romm (Vilna, 1913), de dominio público, vía Sefaria.
- `biblioteca/cdd/`: Documento de Damasco completo (veinte capítulos en la numeración de R. H. Charles), traducción del proyecto desde «Fragments of a Zadokite Work», en Charles, «The Apocrypha and Pseudepigrapha of the Old Testament», vol. 2 (Oxford, 1913), de dominio público; transcripción del Wesley Center for Applied Theology (uso no comercial). Con introducción de contexto y cautelas.
- `biblioteca/evtom/`: Evangelio de Tomás completo (prólogo y 114 dichos), traducción del proyecto desde el copto, cotejada con la versión inglesa de Mark M. Mattison (dominio público). Con introducción de contexto y cautelas.
- `biblioteca/cop/`: texto copto del Evangelio de Tomás (Códice II de Nag Hammadi), edición de Paul Dilley y otros en Coptic SCRIPTORIUM, licencia CC BY 4.0.
- `biblioteca/man/`: textos maniqueos en selección: los fragmentos de la Carta del Fundamento de Mani citados por Agustín (trad. inglesa de R. Stothert, 1887) y la carta a Marcelo y la exposición de Turbón de los Hechos de Arquelao (trad. inglesa de S. D. F. Salmond, 1886), ambas de dominio público; traducción del proyecto con introducción de contexto y cautelas.
- `datos/mapa.json` y `datos/mapa-base.json`: datos del mapa interactivo «El mundo en el tiempo» (pueblos y reinos con contornos históricos, acontecimientos y rutas desde los primeros Homo sapiens, hace unos 315.000 años, hasta 1850, con su grado de certeza) y su base geográfica, derivada de Natural Earth (dominio público). Los scripts que los generan están en `scripts/mapa/`.
- `datos/pensamiento.json`: «Historia del pensamiento»: las 103 escuelas, tradiciones y figuras (`escuelas`: nombre, nombre original, zona, fechas en números y en texto, figuras, fuentes, concepto central, cautela, fichas temáticas y textos de la Biblioteca relacionados), las 17 grandes preguntas con la respuesta de cada escuela (`preguntas`) y las 8 comparaciones (`coincidencias`). Obra del proyecto (CC BY 4.0).
- `datos/interlineal.json`: lectura palabra por palabra de 72 versículos (hebreo, arameo, griego, árabe, ge’ez y avéstico) con transliteración, glosa, análisis gramatical, traducción literal y notas en dos niveles. Los scripts que lo generan están en `scripts/interlineal/`.
- `biblioteca/rig/`: Rigveda, himnos 1.32, 7.86, 10.10, 10.14, 10.72, 10.90, 10.121 y 10.129, traducción del proyecto desde R. T. H. Griffith (1896), de dominio público.
- `biblioteca/sbr/`: Shatapatha Brahmana 1.8.1 (diluvio de Manu) y 11.1.6 (huevo de oro), traducción del proyecto desde J. Eggeling (Sacred Books of the East 12 y 44, 1882 y 1900), de dominio público.
- `biblioteca/mara/`: Padhana Sutta (Sutta Nipata 3.2), traducción del proyecto desde V. Fausbøll (Sacred Books of the East 10, 1881), de dominio público. Todos con introducción de contexto.
- `biblioteca/nuwa/`, `biblioteca/pangu/`: fragmentos chinos sobre Nüwa (Huainanzi 6, Fengsu tongyi, Tianwen con el comentario de Wang Yi) y Pangu (Sanwu liji, Wuyun linian ji), con los caracteres, el pinyin y la traducción directa del chino clásico por el proyecto. Texto chino desde Wikisource en chino. Con introducción de contexto.
- `biblioteca/popv/`: Popol Vuh, creación y hombres de maíz, en el castellano de fray Francisco Ximénez según la edición de Karl Scherzer (Viena, 1857), de dominio público.
- `biblioteca/hmp/`: Historia de los mexicanos por sus pinturas, capítulos II–V, según la edición de Joaquín García Icazbalceta (1891), de dominio público.
- `biblioteca/pane/`: Ramón Pané, Relación acerca de las antigüedades de los indios, proemio y capítulos I–XI, traducción del proyecto desde el italiano de Alfonso de Ulloa (1571). Todos con introducción de contexto.
- `biblioteca/jub/`: el Libro de los Jubileos en la versión inglesa de R. H. Charles (1913), de dominio público, en la transcripción de pseudepigrapha.com. Traducción completa del proyecto, en sus cincuenta capítulos.
- `biblioteca/vae/`: la Vida de Adán y Eva en sus dos versiones, latina (51 capítulos) y griega, llamada Apocalipsis de Moisés (43 capítulos), en la versión inglesa de L. S. A. Wells (R. H. Charles, 1913), de dominio público, en la transcripción de pseudepigrapha.com. Traducción completa del proyecto. Algunos números de versículo se perdieron en la transcripción y faltan en la numeración.
- `biblioteca/en2/`: 2 Enoc (Libro de los secretos de Enoc), 68 capítulos, en la versión inglesa de W. R. Morfill editada por R. H. Charles (1896), de dominio público, en la transcripción de pseudepigrapha.com. Traducción completa del proyecto.
- `biblioteca/test/`: los Testamentos de los Doce Patriarcas, un archivo por patriarca, en la versión inglesa de R. Sinker (Ante-Nicene Fathers 8, 1886), de dominio público, en la transcripción de New Advent. Traducción completa del proyecto, con introducción de contexto.
- `biblioteca/apab/`: el Apocalipsis de Abraham completo (32 capítulos), traducido por el proyecto desde la versión inglesa de G. H. Box y J. I. Landsman (1918), de dominio público, con introducción de contexto.
- `biblioteca/jas/`: José y Asenet completo (29 capítulos), traducido por el proyecto desde la versión inglesa de E. W. Brooks (1918), de dominio público, con introducción de contexto.
- `biblioteca/jos/`: pasajes de Flavio Josefo que citan las fichas, con su capítulo completo (Antigüedades judías 1.3, 1.7–8, 11.1, 18.1, 18.3, 18.5, 20.9; Contra Apión 1.19 y 1.26), traducidos por el proyecto desde la versión inglesa de W. Whiston (1737), de dominio público, con introducción de contexto.
- `biblioteca/prot/` y `biblioteca/tom/`: el Protoevangelio de Santiago (24 capítulos) y la Infancia de Jesús según Tomás (19 capítulos, primera forma griega), completos, traducidos por el proyecto desde la versión inglesa de A. Walker (Ante-Nicene Fathers, 1886), de dominio público, con introducción de contexto.
- `biblioteca/pmat/`: el Evangelio del Pseudo-Mateo completo (prólogo y 42 capítulos), traducido por el proyecto desde la versión inglesa de A. Walker (Ante-Nicene Fathers, 1886), de dominio público, con introducción de contexto.
- `biblioteca/arinf/`: Evangelio árabe de la infancia, 55 capítulos, traducción del proyecto desde la versión inglesa de A. Walker (1886), hecha sobre el latín de H. Sike (1697).
- Cada texto extrabíblico de la Biblioteca lleva una introducción de contexto (qué es, hallazgo y transmisión, idioma, destinatarios, conexiones, importancia, diferencias y cautelas), guardada en `biblioteca/rv/indice.json`.
- `biblioteca/bun/`: el Bundahishn completo (34 capítulos, 615 versículos), traducción del proyecto desde la versión inglesa de E. W. West (Sacred Books of the East 5, 1880), de dominio público, según la transcripción digital de Joseph H. Peterson en avesta.org.
- Páginas de consulta (una dirección por tema, para buscadores, asistentes de IA y lectores que llegan desde un enlace): `fichas/`, `fuentes/`, `pensamiento/` (con `preguntas/` y `comparaciones/`), `textos/`, `palabras/`, `acerca/`, los Caminos para curiosos (`caminos/`, desde `datos/caminos.json`) y el buscador global `buscar/` (con su índice `buscador.json`), más `404.html`, `sitemap.xml`, `robots.txt`, `llms.txt`, `llms-full.txt` y `humans.txt`. Las genera `scripts/web/generar.py` a partir de `datos/` y del índice de la Biblioteca; no se editan a mano. Después de cambiar datos: `python3 scripts/datos/exportar.py` y luego `python3 scripts/web/generar.py` (`--comprobar` avisa si algo ha quedado desfasado). Estilos en `web.css`; imagen para redes en `og.png`.
- `datos/`: los mismos datos en formatos abiertos. Se regeneran desde `index.html` con `python3 scripts/datos/exportar.py`; `--comprobar` avisa si alguno ha quedado desfasado.
  - `fuentes.json` y `fuentes.csv`: las fuentes (232 en la 0.6.4) con autoría, contexto, fechas y edición de trabajo.
  - `fichas/`: cada ficha completa en su propio archivo (`fichas/noe.json`, etc.). Cada ficha lleva su familia (`fam`): `fig` figuras, `mit` motivos míticos, `ide` ideas, `pra` prácticas, `pod` poder y orden, `sab` saber y memoria. Las fichas temáticas pueden omitir los nombres en su lengua (`nm`) y las notas de lengua (`lex`). **Es la fuente de verdad de las fichas**: para corregir una ficha se edita aquí; `index.html` solo guarda su identificador y su nombre, en el orden en que aparecen.
  - `figuras.json` y `filas.csv`: el índice de las fichas (59 en la 0.6.4, en seis familias) y todas sus referencias (805 en la 0.6.4), con su relación y su estado de verificación. Los recuentos exactos de cada versión los da `python3 scripts/datos/exportar.py --comprobar`.
  - `temas.json`: los tres temas transversales («Los que vinieron a enseñar», «Las Marías de cada lugar», «Los orishas cruzan el Atlántico»).
  - `cristianismo.json`: ramas, acontecimientos, pensadores y bibliografía de «El cristianismo: concilios, divisiones y reformas».
  - `palabras.json`: palabras clave en su lengua original.
  - `interlineal-indice.json`: índice ligero de `interlineal.json` (solo referencias), que la página carga al abrir para marcar los versículos; el análisis completo se carga al pulsar «Palabra por palabra».
  - `licencias.json`: la licencia de cada carpeta de la Biblioteca y de cada archivo de datos, en formato legible por máquina (la misma información que `LICENCIAS.md`).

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

Las correcciones son bienvenidas, sobre todo de especialistas. Abre un *issue* indicando la ficha, la fila, el problema y la fuente que lo respalda. Las normas completas están en [CONTRIBUTING.md](CONTRIBUTING.md) y las de convivencia en [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Licencia

© 2026 Ernesto Cisneros Cino. La obra del proyecto (textos, traducciones propias de textos de dominio público, fichas, datos y código) se publica con licencia [Creative Commons Atribución 4.0 Internacional (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/deed.es): puedes copiarla, adaptarla y redistribuirla, incluso con fines comerciales, citando la autoría.

El material de terceros conserva su licencia; no todo admite uso comercial:

- **Solo uso no comercial:** `biblioteca/tal/` y `biblioteca/tlm/` (Talmud, CC BY-NC 4.0, Koren/Sefaria), `biblioteca/gez/` (transcripción de Jerabek), `biblioteca/cdd/` (transcripción del Wesley Center), `biblioteca/zhu/` (Zhuangzi: el texto chino antiguo es de dominio público, pero la transcripción de Kanripo no declara licencia y el proyecto no la relicencia; la traducción española del proyecto es CC BY-NC-SA 4.0); también los pasajes que vienen de ellos en `pasajes.json` y los versículos en ge’ez de `datos/interlineal.json`.
- **CC BY-SA 4.0:** `biblioteca/lxx/` (Septuaginta, First1KGreek).
- **CC BY 4.0 de terceros, con atribución obligatoria:** `biblioteca/ave/` (Peterson), `biblioteca/cop/` y `biblioteca/evtom/` (Coptic SCRIPTORIUM), los lemas hebreos de `datos/interlineal.json` (Open Scriptures Hebrew Bible).

El detalle, carpeta por carpeta, está en [LICENCIAS.md](LICENCIAS.md) y en `datos/licencias.json`, que genera `scripts/datos/exportar.py`.

Cita sugerida: Cisneros Cino, Ernesto. *Atlas Comparado de las Culturas*, versión 0.6.14 (borrador), 2026. https://concordancia.ernestocisneros.art
