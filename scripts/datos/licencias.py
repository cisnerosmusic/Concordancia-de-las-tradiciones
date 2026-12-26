"""Licencia de cada carpeta y archivo de datos del atlas (fuente única para LICENCIAS.md y datos/licencias.json)."""
# Clases:
#   proyecto     obra propia del proyecto: CC BY 4.0
#   dp           dominio público o CC0: sin restricciones
#   cc-by        material de terceros CC BY 4.0: uso libre, citando a sus autores
#   cc-by-sa     material de terceros CC BY-SA 4.0: uso libre, citando y compartiendo igual
#   gpl          material de terceros GPL-3.0: uso libre; lo derivado debe distribuirse con la misma licencia
#   nc           material de terceros o derivado con restricción NO COMERCIAL
#   mixto        archivo que reúne material de varias clases (se indica cuál)
CLASES={
 'proyecto':'CC BY 4.0 (obra del proyecto): uso libre, incluso comercial, citando la autoría.',
 'dp':'Dominio público o CC0: sin restricciones.',
 'cc-by':'CC BY 4.0 de terceros: uso libre, incluso comercial, citando a sus autores.',
 'cc-by-sa':'CC BY-SA 4.0 de terceros: uso libre citando a sus autores; lo derivado debe compartirse con la misma licencia.',
 'gpl':'GPL-3.0 de terceros: uso libre, incluso comercial, citando a sus autores; lo derivado debe distribuirse con la misma licencia y con acceso a su fuente.',
 'nc':'SOLO USO NO COMERCIAL: material de terceros con licencia o permiso no comercial, o traducción derivada de él.',
 'mixto':'Reúne material de varias clases: véase la nota.',
}
_PD_TRAD='Traducción del proyecto (CC BY 4.0) desde un texto de dominio público.'
# carpeta de biblioteca -> (clase, nota)
BIBLIOTECA={
 'rv':('dp','Reina-Valera 1909, dominio público; texto digital BibleAquifer (CC0).'),
 'ta':('dp','Torres Amat, reimpresión de París de 1836, de dominio público; transcripción del proyecto desde el escaneo de Internet Archive.'),
 'heb':('dp','Hebreo del Códice de Leningrado según UXLC (Tanach.us), de libre copia.'),
 'grc':('dp','Nestle 1904, dominio público; datos digitales CC0.'),
 'syn':('dp','Griego de 1 Enoc en la Cronografía de Jorge Síncelo según R. H. Charles, The Book of Enoch or 1 Enoch (1912), apéndice I, de dominio público; transcripción del proyecto desde las imágenes de Internet Archive, que se ofrece también como dominio público (CC0).'),
 'pan':('dp','Griego de 1 Enoc (Códice de Panópolis) según R. H. Charles, The Book of Enoch or 1 Enoch (1912), apéndice I, de dominio público; transcripción del proyecto desde las imágenes de Internet Archive, que se ofrece también como dominio público (CC0).'),
 'lxx':('cc-by-sa','Septuaginta de Swete (dominio público) en la transcripción de First1KGreek, CC BY-SA 4.0.'),
 'ave':('cc-by','Avéstico de Geldner (dominio público) en la transcripción de Joseph H. Peterson (avesta.org), CC BY 4.0.'),
 'gez':('nc','Ge’ez de Dillmann (dominio público) en la transcripción de Michal Jerabek (1995) y Ran HaCohen: solo uso no comercial; no puede venderse. El aviso va dentro del archivo.'),
 'tal':('nc','Traducción del proyecto desde la versión inglesa de Steinsaltz (William Davidson Edition, Koren), CC BY-NC 4.0: la traducción derivada es también no comercial.'),
 'tlm':('nc','Arameo vocalizado de la William Davidson Edition (Koren, vía Sefaria), CC BY-NC 4.0.'),
 'cdd':('nc','Traducción del proyecto desde R. H. Charles (1913, dominio público) en la transcripción del Wesley Center for Applied Theology, que solo permite uso personal o académico no comercial.'),
 'cop':('cc-by','Copto de Coptic SCRIPTORIUM (edición de Paul Dilley y otros), CC BY 4.0.'),
 'evtom':('cc-by','Traducción del proyecto (CC BY 4.0) desde el copto de Coptic SCRIPTORIUM (CC BY 4.0: citar a sus editores), cotejada con Mattison (dominio público).'),
 'tkh':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Budge (1906), de dominio público.'),
 'cae':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Malan (1882), de dominio público.'),
 'taw':('proyecto','Traducción del proyecto (CC BY 4.0) desde el texto árabe del siglo X, de dominio público.'),
 'att':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión francesa de Garcin de Tassy (1863), de dominio público.'),
 'rum':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Whinfield (1887), de dominio público.'),
 'ghz':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Field (1909), de dominio público.'),
 'cor':('proyecto','Traducción del proyecto desde textos de dominio público (vía fawazahmed0/quran-api, Unlicense).'),
 'popv':('dp','Texto castellano de dominio público (edición de 1857).'),
 'hmp':('dp','Texto castellano del siglo XVI, de dominio público.'),
 'avh':('dp','Hebreo de la Misná (Avot) según la edición Romm, Vilna 1913, de dominio público, vía Sefaria.'),
 'kal':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bhikkhu Sujato (SuttaCentral, CC0), cotejada con el pali.'),
 'pli':('dp','Pali del Kālāma Sutta y del Dhammapada (edición Mahāsaṅgīti) en SuttaCentral, CC0.'),
 'dhp':('proyecto','Traducción del proyecto (CC BY 4.0) desde el pali (SuttaCentral, CC0), guiada por Sujato (CC0) y cotejada con Müller 1881 (dominio público).'),
 'ana':('proyecto','Traducción del proyecto (CC BY 4.0) desde el chino; texto chino de chinese-poetry (MIT) pasado a tradicionales con OpenCC y corregido contra Legge (dominio público).'),
 'git':('proyecto','Traducción del proyecto (CC BY 4.0) directa del sánscrito (dominio público).'),
 'san':('dp','Sánscrito de la Bhagavad Gita, dominio público; datos de gita/gita (Unlicense).'),
 'sah':('dp','Texto castellano del siglo XVI (edición de 1829), dominio público.'),
 'bet':('dp','Texto castellano de 1551 (edición de 1880), dominio público; transcripción del Proyecto Gutenberg.'),
 'cie':('dp','Texto castellano de hacia 1550 (edición de 1880), dominio público; transcripción del Proyecto Gutenberg.'),
 'aton':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Breasted (1912), de dominio público.'),
 'ldm':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Renouf y Naville (1904), de dominio público.'),
 'pth':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Gunn (1906), de dominio público.'),
 'luc':('proyecto','Traducción del proyecto (CC BY 4.0) desde el latín, con ayuda de la versión inglesa de Munro (1886), de dominio público.'),
 'lat':('cc-by-sa','Texto latino de Lucrecio en Wikisource en latín (CC BY-SA 4.0); el poema es de dominio público.'),
 'tim':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bury (1929), de dominio público; digitalización de Perseus Digital Library (CC BY-SA 4.0).'),
 'vaj':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Max Müller (1894), de dominio público.'),
 'kum':('cc-by-sa','Versión china de Kumarajiva (402), de dominio público; transcripción de Wikisource en chino (CC BY-SA 4.0).'),
 'upa':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de R. E. Hume (1921), de dominio público.'),
 'upn':('cc-by-sa','Sánscrito de Wikisource en sánscrito (CC BY-SA 4.0), numerado por vedicscriptures/upanishads; el texto antiguo es de dominio público.'),
 'plt':('dp','Texto griego de Burnet (1902), de dominio público; digitalización de Perseus Digital Library (CC BY-SA 4.0).'),
 'hho':('proyecto','Traducción del proyecto (CC BY 4.0) desde el griego (dominio público); codificación de Perseus (CC BY-SA).'),
 'epic':('proyecto','Traducción del proyecto (CC BY 4.0) desde el griego (dominio público); codificación de Perseus (CC BY-SA).'),
 'eur':('proyecto','Traducción del proyecto (CC BY 4.0) desde el griego (dominio público); codificación de Perseus (CC BY-SA).'),
 'apul':('proyecto','Traducción del proyecto (CC BY 4.0) desde el latín (dominio público); codificación de Perseus (CC BY-SA).'),
 'nsk':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Aston (1896), de dominio público, en la transcripción de Wikisource (CC BY-SA 4.0).'),
 'koj':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Chamberlain (1882), de dominio público.'),
 'tah':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Teuira Henry (1928), de dominio público.'),
 'kml':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Liliʻuokalani (1897), de dominio público.'),
 'grey':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Grey (1855), de dominio público.'),
 'kalv':('proyecto','Traducción del proyecto (CC BY 4.0) desde el finés de 1849, con la versión inglesa de Kirby (1907), ambos de dominio público.'),
 'kalfi':('dp','Texto finés de la Kalevala de 1849 (Proyecto Gutenberg 7000), de dominio público.'),
 'ski':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'hym':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'har':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'alv':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'rgs':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'hyn':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'lok':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'gri':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'vaf':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'thr':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'bdr':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'hav':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'edp':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'non':('cc-by-sa','Textos nórdicos de Wikisource en islandés (CC BY-SA 4.0): la Völuspá de Bugge (1867) normalizada y el Hávamál en ortografía moderna; los poemas son de dominio público.'),
 'yij':('nc','Texto chino antiguo, de dominio público por su antigüedad, en la transcripción digital del Kanseki Repository (Kanripo), que no declara licencia: el proyecto no la relicencia; la cita como fuente y quien quiera reutilizar esa transcripción debe consultar a Kanripo. La traducción española, del proyecto desde la versión inglesa de Legge (1882), se publica bajo CC BY 4.0.'),
 'yor':('proyecto','Traducción del proyecto (CC BY 4.0) desde el texto inglés de Samuel Johnson (1921), de dominio público.'),
 'cul':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Lady Charlotte Guest (1838–1849), de dominio público.'),
 'mab':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Lady Charlotte Guest (1838–1849), de dominio público.'),
 'keb':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Budge (1922), de dominio público.'),
 'edda':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Anderson (1880), de dominio público.'),
 'hes':('proyecto','Traducción del proyecto (CC BY 4.0) desde el griego (dominio público); codificación de Perseus (CC BY-SA).'),
 'zhu':('nc','Texto chino antiguo (siglos IV y III a. C.), de dominio público por su antigüedad, en la transcripción digital del Kanseki Repository (Kanripo), que no declara licencia: el proyecto no la relicencia; la cita como fuente y quien quiera reutilizar esa transcripción debe consultar a Kanripo. La traducción española, obra del proyecto, se publica bajo CC BY-NC-SA 4.0 por decisión del autor.'),
 'ttc':('proyecto','Traducción del proyecto (CC BY 4.0) desde el chino de la recensión de Wang Bi (dominio público, transcripción de Wikisource), cotejada con Legge 1891 (dominio público).'),
 'avo':('proyecto','Traducción del proyecto (CC BY 4.0) desde el hebreo de Vilna (dominio público); cotejo puntual con Kulp (CC BY).'),
}
OTRAS=['en1','en2','jub','vae','test','apab','jas','jos','prot','tom','pmat','arinf','gat','vnd','zam','bun','enu','gil','atr','isht','adapa','sarg','hamm','ciro','ber','rig','sbr','mara','nuwa','pangu','pane','man']
for k in OTRAS: BIBLIOTECA.setdefault(k,('proyecto',_PD_TRAD))
# archivos sueltos
ARCHIVOS={
 'index.html':('proyecto','Página, textos y código del proyecto. Las citas breves de terceros conservan su licencia.'),
 'atlas/index.html':('proyecto','La sala del atlas: página interactiva, textos y código del proyecto. Las citas breves de terceros conservan su licencia.'),
 'js/guia.js':('proyecto','Guía de navegación del atlas (índice fijo y memoria de navegación en el navegador del lector). Código del proyecto.'),
 'pasajes.json':('mixto','Pasajes de la Biblioteca citados en las fichas. Cada pasaje indica su edición: los que vienen de tal (Talmud), cdd (Documento de Damasco) y zhu (Zhuangzi) son NO COMERCIALES; los de lxx, CC BY-SA; los de evtom y ave, CC BY; el resto, del proyecto o de dominio público.'),
 'datos/figuras.json':('proyecto','Fichas del atlas (todas juntas).'),
 'datos/fichas/':('proyecto','Cada ficha completa, la que carga la página al elegirla.'),
 'pasajes/':('mixto','El mismo contenido de pasajes.json repartido en 16 archivos para cargarlo por partes; misma licencia que pasajes.json.'),
 'datos/interlineal-indice.json':('proyecto','Índice ligero de datos/interlineal.json (solo referencias), para marcar los versículos al abrir la página.'),
 'datos/filas.csv':('proyecto','Filas de las fichas en tabla.'),
 'datos/fuentes.json':('proyecto','Catálogo de fuentes.'),
 'datos/fuentes.csv':('proyecto','Catálogo de fuentes en tabla.'),
 'datos/temas.json':('proyecto','Secciones temáticas (maestros, Marías, orishas).'),
 'datos/cristianismo.json':('proyecto','Árbol del cristianismo.'),
 'datos/palabras.json':('proyecto','Palabras que se pierden al traducir.'),
 'datos/mapa.json':('proyecto','Eventos, zonas y rutas del mapa.'),
 'datos/lenguas/catalogo.json':('proyecto','Catálogo de lenguas del atlas (serie 0.8): lenguas, usos, relaciones, testimonios, lugares y fuentes.'),
 'datos/moderno/fronteras/':('gpl','Fronteras políticas aproximadas de 1783 a 2010, derivadas de historical-basemaps (André Ourednik, GPL-3.0, https://github.com/aourednik/historical-basemaps): proyectadas y simplificadas por scripts/moderno/fronteras.py, que es el código para regenerarlas. Siguen bajo GPL-3.0.'),
 'datos/moderno/independencias.json':('dp','Independencias y fechas nacionales de los países desde 1760, del campo «Independence» del World Factbook de la CIA (dominio público; copia abierta factbook.json, CC0). Las frases en español las genera scripts/moderno/independencias.py.'),
 'datos/moderno/paises.json':('mixto','Tabla de países (capital, idiomas, religiones, símbolos, colores, himno, población, bandera, síntesis histórica) del World Factbook de la CIA (dominio público; copia abierta factbook.json, CC0), enlazada con las independencias y traducida por scripts/moderno/paises.py. Los textos del Factbook son de dominio público; las traducciones del proyecto (de datos/moderno/paises-es.json), CC BY 4.0. Los sitios del Patrimonio Mundial de cada país vienen de la lista de la UNESCO (datos/moderno/patrimonio.json), CC BY-SA 4.0: quien reutilice ese campo debe citar a la UNESCO y compartir igual.'),
 'datos/moderno/paises-es.json':('proyecto','Traducción al español, hecha por el proyecto (CC BY 4.0), de campos del World Factbook de la CIA (dominio público): capital, idiomas, religiones, símbolos, colores, himno, síntesis histórica y descripción de la bandera, con las notas del proyecto y su tipo («avisos»).'),
 'datos/moderno/coldat.json':('dp','Díadas país-potencia del Colonial Dates Dataset (COLDAT) de Bastian Becker, versión 3 (Harvard Dataverse, doi:10.7910/DVN/T9SDEW), CC0 1.0. Generado por scripts/moderno/coldat.py.'),
 'datos/moderno/fronteras-es.json':('proyecto','Nombres en español, traducidos por el proyecto (CC BY 4.0), de las entidades del mapa político de historical-basemaps.'),
 'datos/moderno/patrimonio.json':('cc-by-sa','Lista del Patrimonio Mundial de la UNESCO (conjunto de datos abiertos «World Heritage List», whc001), CC BY-SA 4.0: número, nombres oficiales en español e inglés, países, categoría, año de inscripción y peligro; cuatro erratas tipográficas corregidas y marcadas. Generado por scripts/moderno/patrimonio.py.'),
 'datos/dinero.json':('proyecto','Tema transversal «El dinero»: zonas, hitos con fecha, certeza y fuentes, vínculos entre tradiciones y formas del dinero.'),
'datos/musica.json':('proyecto','Historia de la música (Fase II): zonas, hitos con fecha, certeza y fuentes, vínculos entre tradiciones, familias de instrumentos y protagonistas.'),
'datos/cruces.json':('proyecto','Cruces entre disciplinas: une hitos de matemáticas, dinero, música, arte, el mapa y otras secciones, con su tipo (transmisión, paralelo, debate o contexto) y sus fuentes.'),
'datos/salud.json':('proyecto','Entender la salud (Fase IV): fichas sobre cómo se sabe que algo funciona, riesgos y pruebas, salud pública y prevención, cultura de la salud y primeros auxilios, con sus fuentes. Explica, no prescribe.'),
'datos/cuerpo.json':('proyecto','El cuerpo humano (Fase IV): fichas de los grandes sistemas del cuerpo (funcionamiento, cifras, evolución, química y física, historia) y etapas de la vida, de la fecundación a la muerte, con sus fuentes. Explica, no prescribe.'),
'datos/medicina.json':('proyecto','Historia de la medicina (Fase IV): zonas, hitos con fecha, certeza y fuentes, vínculos entre tradiciones, campos de la medicina y protagonistas. Explica, no prescribe: sin cantidades, preparaciones ni modos de uso.'),
'datos/clima.json':('proyecto','El clima y la Tierra (Fase III): zonas, hitos con fecha, certeza y fuentes, vínculos entre tradiciones, campos, protagonistas y ocho fichas que explican la atmósfera, el agua, los huracanes, los océanos, los bosques, las mareas y el clima como sistema. Explica, no prescribe.'),
'datos/quimica.json':('proyecto','Historia de la química y de los elementos (Fase III): zonas, hitos con fecha, certeza y fuentes, vínculos entre tradiciones, campos, protagonistas y tres fichas que explican qué es un elemento, la tabla periódica y la combustión. Datos del proyecto con fuentes enlazadas.'),
'datos/estrellas.json':('proyecto','Las estrellas y el origen de los átomos (Fase III): zonas, hitos con fecha, certeza y fuentes, vínculos entre tradiciones, campos, protagonistas y tres fichas sobre la vida de las estrellas, el origen de los elementos y la luz. Datos del proyecto con fuentes enlazadas.'),
'datos/poblaciones.json':('proyecto','Los caminos de las poblaciones (tema transversal de La vida): zonas, hitos con fecha, certeza y fuentes, vínculos y debates, campos, protagonistas y tres fichas sobre ADN, fechado de mezclas y la relación entre genes, lenguas y creencias. Datos del proyecto con fuentes enlazadas; los estudios genéticos se citan y se resumen.'),
'datos/covid.json':('proyecto','La pandemia de covid-19 y el ARN mensajero (subcapítulo de La vida): líneas, hitos con fecha, certeza y fuentes, vínculos y debates, campos, protagonistas y tres fichas sobre las vacunas de ARN mensajero, el recuento de las muertes y el origen del virus. Datos del proyecto con fuentes enlazadas; los documentos de la OMS, del Comité Nobel y los artículos se citan y se resumen.'),
'datos/ia.json':('proyecto','Historia de la inteligencia artificial (Fase III): zonas, hitos con fecha, certeza y fuentes, vínculos y debates, campos (incluidos chips, energía y geopolítica) y protagonistas.'),
'datos/programacion.json':('proyecto','Historia de los lenguajes de programación (Fase III): zonas, hitos con fecha, certeza y fuentes, vínculos, campos y protagonistas.'),
'datos/computacion.json':('proyecto','Historia de la computación (Fase III): zonas, hitos con fecha, certeza y fuentes, vínculos, campos y protagonistas.'),
'datos/tecnologia.json':('proyecto','Historia de la tecnología (Fase III): zonas, hitos con fecha, certeza y fuentes, vínculos entre tradiciones, campos de la técnica y protagonistas.'),
'datos/ciencia.json':('proyecto','Historia de las ciencias (Fase III): zonas, hitos con fecha, certeza y fuentes, vínculos entre tradiciones, disciplinas y protagonistas.'),
'datos/literatura.json':('proyecto','Historia de la literatura (Fase II): zonas, hitos con fecha, certeza y fuentes, vínculos (transmisiones, paralelos y debates), campos y protagonistas; incluye la historia de la traducción. Las obras no se copian: se describen y se enlazan sus fuentes.'),
'datos/arquitectura.json':('proyecto','Historia de la arquitectura (Fase II): zonas, hitos con fecha, certeza y fuentes, vínculos entre tradiciones, tipos de arquitectura y protagonistas. Las imágenes de los edificios no se copian: se enlazan a sus fuentes.'),
'datos/arte.json':('proyecto','Historia del arte (Fase II): zonas, hitos con fecha, certeza y fuentes, vínculos entre tradiciones, técnicas y protagonistas. Las imágenes de las obras no se copian: se enlazan a sus fuentes.'),
 'datos/matematicas.json':('proyecto','Tema transversal «Historia de las matemáticas»: zonas, hitos con fecha, certeza y fuentes, con vínculos entre ellos (transmisiones, paralelos y debates).'),
 'datos/moderno/mundo.json':('proyecto','Capítulo «El mundo moderno» (serie 0.9): capas, hechos con fecha, lugar, certeza y fuentes, de la Revolución industrial a hoy.'),
 'datos/lenguas/vocabulario.json':('proyecto','Vocabularios controlados de los datos de lenguas.'),
 'datos/mapa-capas.json':('mixto','Capa de religiones del mapa: áreas aproximadas del proyecto (CC BY 4.0) recortadas con la costa de Natural Earth (dominio público).'),
 'datos/lenguas/escrituras-mapa.json':('mixto','Áreas aproximadas de los sistemas de escritura para el mapa de lenguas: obra del proyecto (CC BY 4.0) recortada con la costa de Natural Earth (dominio público). Generado por scripts/mapa/datos.py.'),
 'datos/mapa-base.json':('dp','Contornos de tierra derivados de Natural Earth (dominio público); tierras emergidas del tiempo profundo calculadas con el relieve ETOPO5 de la NOAA (dominio público), en la copia a 20 minutos de arco del proyecto matplotlib/basemap. Los contornos de los hielos glaciales y del Sahara verde son esquemas del proyecto (CC BY 4.0), según la bibliografía citada en scripts/mapa/clima.py.'),
 'datos/interlineal.json':('mixto','Lecturas palabra por palabra. Los versículos en ge’ez usan la transcripción de Jerabek (NO COMERCIAL); los avésticos, la de Peterson (CC BY 4.0); los lemas hebreos, Open Scriptures Hebrew Bible (CC BY 4.0). Glosas y análisis del proyecto.'),
 'datos/licencias.json':('proyecto','Este mismo inventario.'),
 'scripts/':('proyecto','Código del proyecto.'),
}
for _r in ('norteamerica','mesoamerica','sudamerica','africa','eurasia','papunesia','australia'):
    ARCHIVOS['datos/lenguas/habladas/%s.json'%_r]=('cc-by','Lenguas habladas (%s) según Glottolog 5.4 (Hammarström, Forkel, Haspelmath y Bank; CLDF v5.4, CC BY 4.0): nombre, rama, punto de referencia, estado de peligro y años de documentación. Selección, agrupación por ramas y traducción de nombres, del proyecto. Generado por scripts/lenguas/habladas.py.'%_r)
ARCHIVOS['datos/curiosidad/instituto.md']=('proyecto','Texto del autor sobre el Instituto Superior de Complicación de lo Evidente (Fase V): ficción intencional, salvo su última consideración.')
ARCHIVOS['datos/curiosidad/humor.json']=('proyecto','La curiosidad como puerta (Fase V): estaciones, fichas con su etiqueta (documentado, hipótesis o debate, sátira, ficción intencional), mecanismos del humor y chistes del taller. Las fuentes citadas conservan su licencia: se resumen, no se copian.')
ARCHIVOS['descargas/certificado-oficial-cambolo-digital.pdf']=('proyecto','Certificado oficial del Cambolo Digital (Fase V): documento satírico del autor; la institución y los firmantes son ficticios.')
ARCHIVOS['datos/lugares.json']=('proyecto','Lugares para situar en el mapa los hitos de los capítulos: nombres y coordenadas aproximadas preparados por el proyecto.')
ARCHIVOS['datos/externo/cliopatria/']=('cc-by','Fronteras históricas de Cliopatria alineado v1.2 (Bennett, Mutch et al. 2025; GIS Center, UC Merced Library 2026), CC BY 4.0, simplificadas para el mapa.')
ARCHIVOS['datos/externo/paises-natural-earth.json']=('dp','Países de Natural Earth (Admin 0, 1:110m), dominio público, proyectados.')
ARCHIVOS['datos/externo/glottography.json']=('cc-by','Áreas de familias lingüísticas de Glottography (Ranacher et al. 2025), CC BY 4.0, derivadas de Asher y Moseley (2007) y de los mapas históricos citados.')
ARCHIVOS['datos/externo/contacto.json']=('cc-by','Áreas de las lenguas al contacto europeo (Asher y Moseley 2007, vía Glottography), CC BY 4.0.')
ARCHIVOS['datos/externo/iecor.json']=('cc-by','Muestras históricas de lenguas indoeuropeas de IE-CoR 1.2 (Anderson et al. 2025), CC BY 4.0.')
ARCHIVOS['datos/externo/pleiades.json']=('cc-by','Lugares antiguos de Pleiades (Ancient World Mapping Center e ISAW), CC BY 3.0: citar a Pleiades.')
ARCHIVOS['datos/externo/radiocarbono.json']=('cc-by','Dataciones por radiocarbono de PEOPLE 3000, base p3k14c (Bird et al. 2022), agregadas en celdas de 2 grados; citar a sus autores.')
ARCHIVOS['datos/externo/centros.json']=('proyecto','Centros del conocimiento seleccionados en la propuesta de cartografía del autor, con su fuente en cada elemento.')
ARCHIVOS['datos/externo/rutas-comercio.json']=('proyecto','Redes de comercio esquemáticas de la propuesta de cartografía del autor, con su fuente en cada elemento.')
ARCHIVOS['datos/externo/dplace.json']=('cc-by','Sociedades de D-PLACE (Kirby et al. 2016), repositorio dplace-data 2.2, CC BY 4.0: Atlas Etnográfico, cazadores-recolectores de Binford, muestra intercultural estándar y pueblos del oeste de Norteamérica.')
ARCHIVOS['datos/externo/noaa-desastres.json']=('dp','Terremotos significativos, erupciones volcánicas significativas y tsunamis históricos de la NOAA (NCEI/WDS), datos del Gobierno de los Estados Unidos: dominio público.')
ARCHIVOS['datos/externo/cables-osm.json']=('mixto','Cables submarinos de telecomunicaciones de OpenStreetMap (© colaboradores de OpenStreetMap), Open Database License (ODbL 1.0): uso libre citando a OpenStreetMap; una base derivada debe compartirse con la misma licencia.')
ARCHIVOS['datos/externo/chronas.json']=('cc-by-sa','Provincias y gobernante, cultura y religión de cada medio siglo según Chronas (chronas.org), CC BY-SA 4.0, derivado de Wikipedia: lo derivado se comparte con la misma licencia.')
ARCHIVOS['datos/externo/acnur.json']=('cc-by','Refugiados y solicitantes de asilo por país de origen y de asilo, del Refugee Data Finder de ACNUR, CC BY 4.0.')
ARCHIVOS['datos/externo/banco-mundial.json']=('cc-by','Indicadores del Banco Mundial (World Development Indicators): población nacida en otro país y comercio en % del PIB, CC BY 4.0.')
ARCHIVOS['datos/externo/comercio.json']=('mixto','Exportaciones de bienes entre grandes economías según UN Comtrade (Naciones Unidas): datos oficiales de libre consulta que se reproducen resumidos y con cita, según las condiciones de uso de UN Comtrade.')
ARCHIVOS['datos/externo/rutas-maritimas.json']=('cc-by','Rutas marítimas mundiales de Benden (2022), Zenodo 10.5281/zenodo.6361763, CC BY 4.0 con exclusión de Statista.')
ARCHIVOS['mapa/']=('mixto','Mapa «El mundo en el tiempo»: página y código del proyecto (CC BY 4.0) con los datos del atlas y las capas externas de datos/externo/, cada una con su licencia; los archivos mapa/d/chronas*.json son CC BY-SA 4.0 (Chronas) y mapa/d/cables.json, ODbL (OpenStreetMap).')
ARCHIVOS['img/cuerpo/']=('dp','Ilustraciones de los sistemas del cuerpo humano: las creó el autor con ChatGPT; son de dominio público.')
ARCHIVOS['img/caminos/']=('dp','Ilustraciones de los caminos para curiosos: las creó el autor con ChatGPT; son de dominio público.')
ARCHIVOS['img/fichas/']=('dp','Diagramas de las fichas explicativas: los preparó el autor; son de dominio público. Los datos que citan llevan su fuente en la propia imagen.')
ARCHIVOS['img/secciones/']=('dp','Ilustraciones de cabecera de las secciones y capítulos: las creó el autor con ChatGPT; son de dominio público.')
ARCHIVOS['datos/lenguas/hablantes.json']=('dp','Cifras de hablantes (propiedad P1098) y nombres en español de las lenguas según Wikidata (CC0), con su año y su fuente cuando constan; una cifra por lengua elegida con la regla del proyecto. Generado por scripts/lenguas/hablantes.py.')
ARCHIVOS['datos/lenguas/arbol.json']=('cc-by','Árbol de clasificación de las lenguas habladas según Glottolog 5.4 (Hammarström, Forkel, Haspelmath y Bank; CLDF v5.4, CC BY 4.0): de cada familia a sus ramas y lenguas. Selección, grupos de lenguas aisladas, no clasificadas y no atestiguadas; traducción de nombres, del proyecto. Generado por scripts/lenguas/habladas.py.')
