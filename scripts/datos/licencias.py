"""Licencia de cada carpeta y archivo de datos del atlas (fuente única para LICENCIAS.md y datos/licencias.json)."""
# Clases:
#   proyecto     obra propia del proyecto: CC BY 4.0
#   dp           dominio público o CC0: sin restricciones
#   cc-by        material de terceros CC BY 4.0: uso libre, citando a sus autores
#   cc-by-sa     material de terceros CC BY-SA 4.0: uso libre, citando y compartiendo igual
#   nc           material de terceros o derivado con restricción NO COMERCIAL
#   mixto        archivo que reúne material de varias clases (se indica cuál)
CLASES={
 'proyecto':'CC BY 4.0 (obra del proyecto): uso libre, incluso comercial, citando la autoría.',
 'dp':'Dominio público o CC0: sin restricciones.',
 'cc-by':'CC BY 4.0 de terceros: uso libre, incluso comercial, citando a sus autores.',
 'cc-by-sa':'CC BY-SA 4.0 de terceros: uso libre citando a sus autores; lo derivado debe compartirse con la misma licencia.',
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
 'lxx':('cc-by-sa','Septuaginta de Swete (dominio público) en la transcripción de First1KGreek, CC BY-SA 4.0.'),
 'ave':('cc-by','Avéstico de Geldner (dominio público) en la transcripción de Joseph H. Peterson (avesta.org), CC BY 4.0.'),
 'gez':('nc','Ge’ez de Dillmann (dominio público) en la transcripción de Michal Jerabek (1995) y Ran HaCohen: solo uso no comercial; no puede venderse. El aviso va dentro del archivo.'),
 'tal':('nc','Traducción del proyecto desde la versión inglesa de Steinsaltz (William Davidson Edition, Koren), CC BY-NC 4.0: la traducción derivada es también no comercial.'),
 'tlm':('nc','Arameo vocalizado de la William Davidson Edition (Koren, vía Sefaria), CC BY-NC 4.0.'),
 'cdd':('nc','Traducción del proyecto desde R. H. Charles (1913, dominio público) en la transcripción del Wesley Center for Applied Theology, que solo permite uso personal o académico no comercial.'),
 'cop':('cc-by','Copto de Coptic SCRIPTORIUM (edición de Paul Dilley y otros), CC BY 4.0.'),
 'evtom':('cc-by','Traducción del proyecto (CC BY 4.0) desde el copto de Coptic SCRIPTORIUM (CC BY 4.0: citar a sus editores), cotejada con Mattison (dominio público).'),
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
 'koj':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Chamberlain (1882), de dominio público.'),
 'grey':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Grey (1855), de dominio público.'),
 'kalv':('proyecto','Traducción del proyecto (CC BY 4.0) desde el finés de 1849, con la versión inglesa de Kirby (1907), ambos de dominio público.'),
 'kalfi':('dp','Texto finés de la Kalevala de 1849 (Proyecto Gutenberg 7000), de dominio público.'),
 'ski':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'lok':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'gri':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'vaf':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'thr':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'bdr':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'hav':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'edp':('proyecto','Traducción del proyecto (CC BY 4.0) desde la versión inglesa de Bellows (1923), de dominio público.'),
 'non':('cc-by-sa','Textos nórdicos de Wikisource en islandés (CC BY-SA 4.0): la Völuspá de Bugge (1867) normalizada y el Hávamál en ortografía moderna; los poemas son de dominio público.'),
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
 'datos/mapa-base.json':('dp','Contornos de tierra derivados de Natural Earth (dominio público).'),
 'datos/interlineal.json':('mixto','Lecturas palabra por palabra. Los versículos en ge’ez usan la transcripción de Jerabek (NO COMERCIAL); los avésticos, la de Peterson (CC BY 4.0); los lemas hebreos, Open Scriptures Hebrew Bible (CC BY 4.0). Glosas y análisis del proyecto.'),
 'datos/licencias.json':('proyecto','Este mismo inventario.'),
 'scripts/':('proyecto','Código del proyecto.'),
}
