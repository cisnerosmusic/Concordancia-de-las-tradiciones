# Lenguas del mundo a través del tiempo · Fase 0: inventario e integración

Informe de relevo de la fase 0 del plan «Atlas 0.8.xxx · Lenguas» (documento de Ernesto Cisneros Cino, 15 de diciembre de 2026).

- **Revisión de partida:** v0.7.11, commit `65c5902264`.
- **Revisión entregada:** v0.7.12.
- **Alcance cubierto:** inventario del repositorio, entidades reales de los dos pilotos, puntos de integración en el código, medición de carga, pruebas iniciales y decisiones pendientes. No se ha creado ningún dato de lenguas.

## 1. Inventario

| Elemento | Cantidad (v0.7.12) | Fuente de verdad | Generado por |
|---|---|---|---|
| Fichas temáticas | 59 | `datos/fichas/*.json` | (se editan a mano) |
| Fuentes | 245 | catálogo en `index.html` | `scripts/datos/exportar.py` → `datos/fuentes.*` |
| Escuelas de pensamiento | 104 | `datos/pensamiento.json` | (se edita a mano) |
| Obras de la Biblioteca | 106 | `biblioteca/*/` e índice `biblioteca/rv/indice.json` | (se editan a mano) |
| Libros del lector | 194 | `biblioteca/rv/indice.json` (`libros`) | (se edita a mano) |
| Caminos | 17 | `datos/caminos.json` | `scripts/web/generar.py` → `caminos/` |
| Temas transversales | 3 | `index.html` | `exportar.py` → `datos/temas.json` |
| Mapa: zonas, acontecimientos y rutas | 294, 332 y 88 | `scripts/mapa/datos.py` y `zonas.py` | → `datos/mapa.json` |
| Mapa: historias, temas y fases del clima | 8, 12 y 17 | `scripts/mapa/datos.py` | → `datos/mapa.json` |
| Mapa: capas de escritura y religiones | 39 | `scripts/mapa/datos.py` y `zonas.py` | → `datos/mapa-capas.json` |
| Lectura palabra por palabra | 72 versículos | `scripts/interlineal/` | → `datos/interlineal.json` |

El catálogo de fuentes, las fichas y la Biblioteca no tienen hoy ningún campo de lengua estructurado. La lengua aparece como texto libre: `lg` en las fuentes y en las escuelas, la edición en el índice de la Biblioteca.

## 2. Entidades reales de los pilotos

### Piloto A · De África occidental al Caribe

| Dónde | Entidad | Estado |
|---|---|---|
| Biblioteca | `yor`: Samuel Johnson, *The History of the Yorubas* (escrita hacia 1897, publicada en 1921), en selección y traducida por el proyecto. Está en el estante «África occidental». | Existe |
| Fuentes | `johnson` (Johnson), `ellis` (A. B. Ellis, *The Yoruba-speaking Peoples of the Slave Coast*), `ifa` (corpus de Ifá), `yor` (tradición oral de Ife) | Existen |
| Fichas | `orunmila`, `adivinacion` | Existen |
| Tema transversal | «Los orishas cruzan el Atlántico» (`#orishas`); en `datos/temas.json`: `orishas_hitos` (13), `orishas_tradiciones` (12), `orishas_patakies`, `orishas_santos` | Existe |
| Mapa | acontecimientos `ifh`, `oyo_`, `cab`, `male` y `abo`; ruta `tra1` (golfo de Benín a Cuba); zonas `oyo` y `beni`; tema `ori` | Existen |
| Changó | No tiene ficha propia; aparece en las tablas del tema transversal | **Hueco** |
| Lengua de la práctica (lucumí) | El atlas la nombra («lucumí en Cuba, nagô en Brasil») pero no tiene ninguna fuente lingüística especializada | **Hueco** |
| Audio | Ninguno | Fuera del alcance inicial (ver § 6) |

Cuando se busque una fuente lingüística sobre el lucumí, hay que comprobar autoría, edición y licencia antes de citarla. Una candidata es *Anagó. Vocabulario lucumí*, de Lydia Cabrera (1957), por verificar. Es una obra con derechos: se puede citar y resumir, no reproducir.

### Lenguas de lo sagrado (v0.8.6)

Ocho lenguas con su vida por tramos, cada tramo con su fuente consultable en línea: geʽez, copto (Peust, 1999), siríaco clásico (Draguet, New Catholic Encyclopedia), hebreo (Academia de la Lengua Hebrea), avéstico (Skjærvø, Encyclopaedia Iranica, 2006; Cantera, 2022), pali (Von Hinüber, Encyclopedia of Buddhism), latín (Glottolog; Sacrosanctum Concilium, 1963) y eslavo eclesiástico (Columbia Encyclopedia; Encyclopedia of Ukraine). Seis usos fechados en el mapa del capítulo. El sánscrito entra con su clasificación, sin tramos: no se encontró una fuente académica consultable que los fije. Las fuentes se leyeron en línea, en resumen; no se han cotejado página a página y nada se marca como verificado.

### África se escribe (v0.8.11)

Usos fechados para lenguas africanas: vai, suajili, bamum, |xam, yoruba, manding (N’Ko). En la v0.8.12 entran el ajami (fulfulde en Tombuctú, wolof en Touba), el líbico de Dougga, el meroítico y el amárico antiguo. En la v0.8.13 entran el hausa en ajami (Nana Asmaʼu), el tifinagh tuareg de hoy (Casajus), el criollo caboverdiano y el malgache. En la v0.8.14 entran el afrikáans en letras árabes, el sango, el lingala de la rumba y la sustitución del copto por el árabe. En la v0.8.15 entran el kikongo (1624), el lingala de Mobutu, el xhosa, el zulú y la osmanya somalí. En la v0.8.16 entran el setsuana, el sesoto del sur, el igbo y el oromo. En la v0.8.17 entran el tigriña, el efik y el kituba. Con esto se cierra la primera pasada por África; quedan para una segunda pasada el ge'ez como lengua viva antes de su uso litúrgico, el árabe magrebí y las lenguas del Sahel oriental.

### Lenguas habladas del mundo (v0.8.10)

Petición de la dirección del proyecto: dar importancia a las lenguas habladas, también en África, aunque no se sepa desde cuándo se hablan. Decisión: la capa muestra todas las lenguas de Glottolog 5.4 por regiones y ramas, sin fecha; cuenta cuántas tienen un año de primera documentación (muy pocas) y lo dice. Corrección del director: el lucumí es posterior a la llegada de los africanos esclavizados; se fecha con Lovejoy (2012). Regla nueva: un uso sin fecha no se dibuja en el mapa (va a una lista aparte) y un tramo de vida sin comienzo conocido no se alarga hacia atrás.

### Lenguas indígenas de América (v0.8.8)

Petición de la dirección del proyecto: dar atención a las lenguas amerindias del norte, el centro y el sur. Dos capas: (1) las 1248 lenguas indígenas de Glottolog 5.4 como puntos de referencia por familia y estado de peligro (entonces `datos/lenguas/america.json`; desde la v0.8.10, `datos/lenguas/habladas/`); (2) usos fechados con fuente primaria o institucional (náhuatl, kʼicheʼ, quechua, aimara, massachusett, cheroqui, guaraní). En la v0.8.9 entran el maya epigráfico, el mapudungun (Valdivia, 1606), el tupinambá (Anchieta, 1595), el taíno («canoa» en Nebrija), el navajo (código de los marines) y el cree (silabario de Norway House, de origen discutido). Pendiente: el náhuatl y el quechua de hoy, las lenguas de la Amazonia con fuentes etnográficas, el inuktitut y las lenguas que se recuperan hoy además del wampanoag.

### Piloto A · El lucumí (v0.8.7)

Registros: `atlantico-congo` (atla1278), `lucumi-yoruba` (lucu1239), `yoruba` (yoru1245) y `lucumi` (lucu1238), con Glottolog 5.4. Fuentes: Villepastour (2021), Wirtz (2007, libro y artículo). Estado: viva hasta los años cuarenta del siglo XX a más tardar; solo para el rito desde entonces. El vocabulario Anagó de Lydia Cabrera (1957) sigue sin consultar: no se cita. Pendiente: la llegada de hablantes de yoruba a Cuba con una fuente propia (Eltis, «The diaspora of Yoruba speakers, 1650–1865», citado por Villepastour), el habla conga (palo) y el arará.

### Piloto B · ¿En qué lengua leemos a Enoc?

**Primera entrega en la v0.8.5:** 10 registros de lengua (con la clasificación de Glottolog 5.4), 5 usos, 2 relaciones de traducción y 3 testimonios, con 7 fuentes. También la vida del geʽez por tramos (Tropper y Hasselbach-Andee, 2021). En la v0.8.6 se comprobó que la Septuaginta de `biblioteca/lxx/` no trae el texto griego de Enoc: son 38 libros del canon hebreo, sin los apéndices de Swete. Sigue pendiente fechar cada manuscrito etíope de la edición de Dillmann.

| Dónde | Entidad | Estado |
|---|---|---|
| Biblioteca | `en1`: 1 Enoc completo, traducción del proyecto desde R. H. Charles (1917) | Existe |
| Biblioteca | `gez`: texto geʽez según A. Dillmann (1851), transcripción de M. Jerabek. **Solo uso no comercial.** | Existe |
| Lectura palabra por palabra | 3 versículos en geʽez | Existe |
| Fichas y fuentes | ficha `enoc`, fuente `enoc` | Existen |
| Mapa | acontecimiento `qum` (Qumrán, donde aparecieron los fragmentos arameos), zonas `aks` (Aksum) y `eti` (Etiopía salomónica), capa `gez` (escritura etiópica) | Existen |
| Griego | El Códice de Panópolis (Akhmim) se publicó en el tomo III de la Septuaginta de Swete. La transcripción que usa `biblioteca/lxx/` no incluye ese apéndice (comprobado en la v0.8.6: 38 libros, ninguno de Enoc). | **Hueco** (solo cita) |
| Arameo | Los fragmentos de Qumrán (4Q201–212) se editaron en Milik (1976), con derechos: se citan y se resumen, no se reproducen. | **Hueco** (solo cita) |

## 3. Puntos de integración en el código

- **Motor del mapa** (`index.html`):
  - `act(y)` decide qué se ve en cada año; `setYear(y)` dibuja.
  - `panel(A)` escribe el panel; las capas añaden sus avisos al principio (`clima`, `silencio`, `capa`, `tema`).
  - `linkState()` y `applyLink()` leen y escriben los enlaces `#mundo?a=…`. Parámetros vigentes: `a`, `m`, `v`, `s`, `c`, `hc`, `ht`, `d`, `sil`, `k`, `cap`, `t`, `tr`, `int`. El mapa de lenguas **no** se integra aquí (decisión 6): el mapa general no cambia.
  - El motor vive hoy dentro de `index.html`, atado a los elementos del mapa general (`#geo`, `#geoR`…). Para que el mapa de lenguas lo reutilice sin mezclarse, hay que separar el motor en un módulo propio, con su base geográfica (`mapa-base.json`), su línea del tiempo y su sistema de enlaces; después se crean dos instancias con datos y prefijos distintos (`#mundo?…` y `#lenguas?…`).
  - `capaCarga()` es el modelo de datos que se descargan solo al pedirlos; las lenguas tendrán sus propios archivos.
- **Carga versionada:** `fetchV()` añade la versión del sitio a cada petición de datos.
- **Biblioteca:** el lector abre `#lib-CÓDIGO-capítulo`; las obras se describen en `biblioteca/rv/indice.json` (`obras`, con introducción `introL` de ocho campos).
- **Páginas generadas:** `scripts/web/generar.py`. La función `enlace()` define los tipos de enlace de los caminos (`ficha`, `fuente`, `lib`, `mapa`…); una página `/lenguas/` y un tipo de enlace `lengua` irían aquí.
- **Integridad:** `scripts/datos/integridad.py` comprueba las referencias entre fichas, fuentes, escuelas y libros. Los datos de lenguas necesitan un validador propio (fase 1).
- **Licencias:** `scripts/datos/licencias.py` registra cada carpeta y cada archivo de datos. Todo archivo nuevo de lenguas debe declararse allí, o el CI falla.

## 4. Carga inicial (medida en v0.7.12)

| Recurso | Tamaño | Cuándo se descarga |
|---|---|---|
| `index.html` | 444 KB (156 KB comprimido) | al abrir |
| `datos/interlineal-indice.json`, `datos/pensamiento.json`, una ficha | 7, 69 y unos 16 KB | al abrir |
| `datos/mapa-base.json` y `datos/mapa.json` | 544 y 679 KB | al acercarse al mapa |
| `datos/mapa-capas.json` | 178 KB | al activar una capa |
| `buscador.json` | 730 KB | solo en `/buscar/` |

`datos/mapa.json` creció en la serie 0.7, de unos 530 a 679 KB. Los datos de lenguas no deben sumarse a este archivo, sino ir en archivos propios que se descarguen al pedirlos.

## 5. Pruebas iniciales

- Las tres comprobaciones del proyecto: `integridad.py`, `exportar.py --comprobar` y `generar.py --comprobar`.
- `scripts/pruebas/mapa.py`, prueba de humo del mapa en un navegador (15 comprobaciones; necesita Playwright y el sitio servido en local).
- La regeneración del mapa es reproducible: con las mismas entradas, `zonas.py`, `datos.py`, `base.py`, `costas.py`, `silencios.py` y `clima.py` dan archivos idénticos byte a byte (comprobado en la 0.7.12). Los scripts ya no tienen rutas fijas: los datos externos se buscan en `ATLAS_EXT` y los intermedios van a `ATLAS_TMP`.

## 6. Decisiones propuestas para la 0.8 (pendientes de confirmación)

1. **Publicación controlada.** La 0.8 se construye en una sección `/lenguas/` sin enlazar desde la portada, con `noindex`, hasta que la dirección del proyecto la apruebe. Así se revisa en el sitio real sin publicarla.
2. **Solo texto al principio.** El audio, con sus permisos pieza por pieza, queda para una fase posterior. No se generan voces ni pronunciaciones reconstruidas.
3. **Numeración:** 0.8.0, 0.8.1… según la convención vigente, en lugar de 0.8.001.
4. **Fuente de verdad:** `datos/lenguas/`, editada a mano, con un validador `scripts/lenguas/validar.py` que entre en las comprobaciones.
5. **Licencias de bases externas:** Glottolog, WALS, Grambank y D-PLACE son CC BY 4.0. PHOIBLE es CC BY-SA, así que lo derivado de ella se registra por separado.
6. **Un mapa propio, separado del mapa general** (decisión de la dirección del proyecto, 15 de diciembre de 2026). Las cuatro lecturas del plan (comunidades y familias, expansión y contacto, lenguas y religiones, evidencia y silencios) viven en el mapa de lenguas; «El mundo en el tiempo» no recibe capas ni parámetros de lenguas. Los dos mapas se conectan solo con enlaces de ida y vuelta (de un pueblo del mapa general a sus lenguas, de una lengua al mapa general en su época).
7. **Un capítulo nuevo, tratado como tema transversal** (misma decisión). Las lenguas forman un capítulo propio, como «Historia del pensamiento»: su sección en la portada, junto a los demás temas transversales, con el mapa de lenguas, la genealogía, las tablas y el ensayo; sus páginas de consulta en `/lenguas/`; enlaces desde las fichas, las obras de la Biblioteca y los caminos. Hasta su aprobación, la sección de la portada no se publica y `/lenguas/` sigue sin enlazar.
8. **Lugar en la portada y alcance** (decisión de la dirección del proyecto, 15 de diciembre de 2026). El capítulo trata las lenguas habladas y escritas. Va justo después de «Palabras que se pierden al traducir» y antes de la Biblioteca: ahí la atención del lector suele decaer; el capítulo nuevo debe servir para recuperarla. Abre con una pregunta y una escena que enganchen, con su visualización en la parte alta de la sección. Las escrituras entran como registros propios del esquema (desde la versión 0.8.2).

9. **La escritura sale del mapa general** (decisión de la dirección del proyecto, 15 de diciembre de 2026). Todo lo que es escritura y lenguas, habladas o escritas, se concentra en el mapa del capítulo. Desde la versión 0.8.3, «El mundo en el tiempo» ya no tiene la capa «Escritura» ni el tema «Escritura» de «Temas y técnicas». Sus áreas se conservan en `datos/lenguas/escrituras-mapa.json` para el mapa de lenguas. Los acontecimientos fechados de la historia de la escritura (Uruk, los huesos oraculares, el hangul, el silabario cheroqui) siguen en el mapa general como hechos históricos; enlazarán con el capítulo.
10. **El capítulo conecta con lo que ya muestra el atlas.** Cada lengua, uso o escritura puede enlazar con fichas, obras de la Biblioteca, fuentes, pueblos y acontecimientos del mapa general, escuelas de pensamiento y caminos; el validador comprueba esos enlaces. Es un prisma nuevo sobre el mismo atlas, desde la perspectiva del habla humana.
11. **Una zona propia: «Lenguas de lo sagrado».** Dentro del capítulo, las lenguas que sirvieron a las religiones: las que después quedaron solo para el rito; las que desaparecieron o pasaron a ser lenguas muertas; también las que volvieron a hablarse. Se apoya en los estados de cada lengua (viva, solo ritual, culta, extinta, revitalizada), cada tramo con su fuente.

12. **Publicación en construcción** (decisión de la dirección del proyecto, 15 de diciembre de 2026). Desde la versión 0.8.4 el capítulo está en la portada, después de «Palabras que se pierden al traducir», con su mapa propio de las escrituras y su texto de presentación; `/lenguas/` se enlaza y se indexa. Sustituye a la decisión 1 (publicación controlada).

## 7. Próxima tarea

Fase 1 (0.8.0): esquema de datos, vocabularios controlados, procedencia y validador, con datos de prueba separados del catálogo. Condición de cierre: una lengua admite dos funciones simultáneas; la prueba detecta referencias rotas, ciclos genealógicos, intervalos invertidos y hechos sin fuente.

En la v0.8.19, las lenguas de la capa «Lenguas habladas» dejan de ser solo puntos: cada región tiene su lista con buscador. El capítulo suma además «El árbol de las lenguas» (gráfico circular de familias y árbol navegable), generado desde Glottolog 5.4 en `datos/lenguas/arbol.json`.

En la v0.8.20 entran las cifras de hablantes, desde Wikidata (CC0), en `datos/lenguas/hablantes.json`. Glottolog no da hablantes; Ethnologue sí, pero no es abierto, así que no se consulta directamente: muchas cifras de Wikidata lo citan; así se indica en cada una. Las cifras son estimaciones de años y fuentes distintas.

En la v0.8.21 el capítulo pasa a tener páginas de consulta propias (una por lengua del catálogo y siete por regiones para las lenguas habladas) y queda enlazado en los dos sentidos con fichas, fuentes, textos y escuelas. La lengua de cada fuente se toma del campo «Lengua» de su ficha con una tabla de equivalencias de `scripts/web/generar.py` (`LG_CLAVE`).

En la v0.8.22 el mapa del capítulo completa sus cuatro lecturas: a «Escrituras y usos», las lenguas habladas por región y las lenguas de lo sagrado se suman «Expansión y contacto» y «Evidencia y silencios», con una lupa temporal. Las escrituras entran en el catálogo (39 registros) con fuentes públicas, sobre todo el estándar Unicode 16.0, cuyos capítulos resumen la historia de cada escritura. Cada lengua se conecta con los pueblos y reinos del mapa general; las culturas que faltan quedan en `pendiente_atlas` y en la portada del capítulo. Una tabla comparativa reúne las 56 lenguas.

Pendiente, con lo que se sabe hoy:

- (Hecho en la v0.9.36.) Las seis escrituras que faltaban entran con fuente: los signos del Indo y los quipus (con ficha para sus áreas del mapa), la tibetana (cotejada: Tournadre y van Schaik la sitúan en el siglo VII, frente al «siglo VI» de Unicode), el kharoshthi, la ugarítica y el persa antiguo (estas dos con su intervalo declarado como desconocido, porque Unicode no lo da completo).
- Culturas que el mapa general debe incluir: las 21 de `pendiente_atlas`.
- Lenguas con fechas pendientes en el catálogo: el sánscrito y el latín no tienen tramos fechados de su vida (la tabla toma para el latín la fecha de Sacrosanctum Concilium); la devanagari y la hebrea cuadrada no tienen fecha de comienzo en las fuentes usadas (la árabe la tiene desde la v0.9.36: Hoyland y Nehmé).
- El proyecto está abierto a revisión y colaboración: cualquier corrección con su fuente se puede proponer en el repositorio.

En la v0.8.23, 19 de las 21 lenguas con su cultura pendiente quedan enlazadas con el mapa general, que gana 10 zonas, 17 acontecimientos y una ruta (de Borneo a Madagascar). Siguen pendientes el lingala y el kituba: su contexto, el Congo belga y el Zaire, es posterior a 1850, el año en que termina el mapa general.

En la v0.8.24 el mapa general llega a 2000, por ahora solo con el Congo (del Estado Libre de Leopoldo II a la República Democrática del Congo). El lingala y el kituba enlazan ya su contexto: ninguna lengua del capítulo queda con su cultura pendiente. Queda pendiente completar el resto del mundo después de 1850.

En la v0.9.0 el Congo pasa del mapa general, que vuelve a terminar en 1850, al capítulo nuevo «El mundo moderno». El lingala, el kituba, el sango y el kikongo lo enlazan con el prefijo `moderno:`, que el validador comprueba.
