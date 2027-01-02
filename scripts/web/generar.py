#!/usr/bin/env python3
"""Genera las páginas estáticas del sitio (una URL por ficha, fuente, escuela, pregunta, comparación y obra),
el mapa del sitio y los archivos para buscadores y modelos de lenguaje (robots.txt, llms.txt, llms-full.txt, humans.txt).

Uso:  python3 scripts/web/generar.py            (escribe los archivos)
      python3 scripts/web/generar.py --comprobar (falla si alguno está desfasado)

Las páginas son la versión legible por buscadores y por asistentes de IA; la página interactiva sigue siendo index.html.
Todo sale de datos/ y de biblioteca/rv/indice.json: no se edita a mano.
"""
import json, os, re, sys, html, unicodedata, glob, shutil

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BASE = 'https://lapuertadelatlas.com'
SITIO = 'Atlas Comparado de las Culturas'
AUTOR = 'Ernesto Cisneros Cino'
MESES = {m: i + 1 for i, m in enumerate('enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split())}
GENERADAS = ['mapa', 'profesores', 'creencias', 'cruces', 'caminos', 'fichas', 'fuentes', 'pensamiento', 'textos', 'palabras', 'acerca', 'buscar', 'lenguas', 'musica', 'arte', 'arquitectura', 'literatura', 'artes', 'ciencia', 'ciencias', 'clima', 'quimica', 'estrellas', 'poblaciones', 'covid', 'medicina', 'vida', 'tecnologia', 'computacion', 'programacion', 'ia', 'curiosidad']

def leer(p): return open(os.path.join(RAIZ, p), encoding='utf-8').read()
def jl(p): return json.loads(leer(p))
E = lambda t: html.escape(str(t), quote=True)

def slug(t, sinpar=False):
    if sinpar: t = re.sub(r'\s*\([^)]*\)', '', t) or t
    t = t.replace('–', '-').replace('—', '-')
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:70].strip('-')

def recorta(t, n=158):
    t = re.sub(r'<[^>]+>', '', t).replace('\n', ' ').strip()
    if len(t) <= n: return t
    c = t[:n].rsplit(' ', 1)[0].rstrip(',;:')
    return c + '…'

# código de lengua (BCP 47) para los fragmentos en lengua original: los lectores de pantalla eligen así la voz
LENGUAS = [('arameo', 'arc'), ('acadio', 'akk'), ('sumerio', 'sux'), ('egipcio', 'egy'), ('avéstico', 'ae'), ('persa antiguo', 'peo'), ('persa medio', 'pal'),
           ('persa', 'fa'), ('hebreo', 'he'), ('griego', 'grc'), ('árabe', 'ar'), ('siríaco', 'syc'), ('ge’ez', 'gez'), ('sánscrito', 'sa'), ('pali', 'pi'),
           ('chino', 'lzh'), ('japonés', 'ja'), ('tibetano', 'bo'), ('panyabí', 'pa'), ('latín', 'la'), ('francés', 'fr'), ('yoruba', 'yo'), ('lucumí', 'luq'),
           ('náhuatl', 'nah'), ('maya yucateco', 'yua'), ('kʼicheʼ', 'quc'), ('quechua', 'qu'), ('maorí', 'mi'), ('mohawk', 'moh')]
LATINAS = {'la', 'fr', 'yo', 'luq', 'nah', 'yua', 'quc', 'qu', 'mi', 'moh'}
ESCRITURAS = [((0x590, 0x5FF), 'he'), ((0x600, 0x6FF), 'ar'), ((0x370, 0x3FF), 'grc'), ((0x1F00, 0x1FFF), 'grc'), ((0x700, 0x74F), 'syc'), ((0x900, 0x97F), 'sa'),
              ((0x1200, 0x139F), 'gez'), ((0x2C80, 0x2CFF), 'cop'), ((0x10B00, 0x10B3F), 'ae'), ((0xF00, 0xFFF), 'bo'), ((0xA00, 0xA7F), 'pa'),
              ((0x3040, 0x30FF), 'ja'), ((0x4E00, 0x9FFF), 'lzh'), ((0x12000, 0x123FF), 'akk'), ((0x13000, 0x1342F), 'egy')]
def lengua(texto, etiqueta=''):
    e = (etiqueta or '').lower().replace('nombre ', '')
    cod = next((c for n, c in LENGUAS if e.startswith(n)), None)
    for ch in texto:
        o = ord(ch)
        for (a, z), c in ESCRITURAS:
            if a <= o <= z:
                if c == 'he' and cod == 'arc': return 'arc'
                if c == 'ar' and cod == 'fa': return 'fa'
                if c == 'lzh' and cod == 'ja': return 'ja'
                return c
    if not cod: return 'und'
    return cod if cod in LATINAS else cod + '-Latn'

def bib_html(t):  # la bibliografía solo admite cursivas
    return re.sub(r'&lt;(/?)i&gt;', r'<\1i>', E(t))

# ---------- datos ----------
idx = leer('atlas/index.html')
m = re.search(r'Atlas Comparado de las Culturas · v(\d+\.\d+\.\d+) · (?:borrador en verificación|edición de referencia) del (\d+) de (\w+) de (\d{4})', idx)
VERSION = m.group(1); FECHA = '%s-%02d-%02d' % (m.group(4), MESES[m.group(3)], int(m.group(2)))
LANES = dict(re.findall(r"\['(\w+)','([^']+)'\]", re.search(r'const LANES=\[(.*?)\];', idx).group(1)))
FAM = [('fig', 'Figuras'), ('mit', 'Motivos míticos'), ('ide', 'Ideas'), ('pra', 'Prácticas'), ('pod', 'Poder y orden'), ('sab', 'Saber y memoria')]
REL = {'m': 'Misma figura', 'i': 'Influencia probable', 'p': 'Paralelo', 'h': 'Hipótesis', 'o': 'Mismo motivo', 'd': 'Influencia documentada', 'e': 'Desarrollo interno', 'r': 'Respuesta polémica'}
VER = {'v': 'Cotejado por el proyecto', 'p': 'En parte', 'n': 'Pendiente'}
FIG = jl('datos/figuras.json')
FICHAS = {f['id']: jl('datos/fichas/%s.json' % f['id']) for f in FIG}
FUENTES = jl('datos/fuentes.json'); SI = {s['id']: s for s in FUENTES}
PZ = jl('datos/pensamiento.json'); ESC = PZ['escuelas']; EI = {p['id']: p for p in ESC}
PAL = jl('datos/palabras.json')
IND = jl('biblioteca/rv/indice.json')
ZN = {'eur': 'Europa y Mediterráneo', 'nea': 'Oriente Próximo y norte de África', 'ind': 'India', 'chn': 'China', 'jtb': 'Tíbet y Japón', 'afr': 'África subsahariana', 'ame': 'América', 'oce': 'Oceanía'}
SN = {1: 'Los fundamentos (hasta 600 a. C.)', 2: 'La gran expansión (600–200 a. C.)', 3: 'La Antigüedad tardía (200 a. C.–600)', 4: 'Las tradiciones medievales (600–1450)', 5: 'África, América y Oceanía', 6: 'Del Renacimiento a la Ilustración (1450–1760)', 7: 'Otras corrientes', 8: 'Los siglos XIX a XXI (1800–hoy)'}

SF = {f['id']: slug(f['n']) for f in FIG}
SS = {}
for s in FUENTES:
    b = slug(s['n'], True); SS[s['id']] = b if b not in SS.values() else b + '-' + s['id']
SE = {p['id']: slug(p['n']) for p in ESC}
SQ = {q['id']: slug(q['q'].strip('¿?')) for q in PZ['preguntas']}
SC = {c['id']: slug(c['t']) for c in PZ['coincidencias']}
OBRAS = {k: v for k, v in IND['obras'].items() if v.get('intro')}
LIBROS = {}
for l in IND['libros']: LIBROS.setdefault(l[4], []).append(l)
for k in list(OBRAS):
    if k not in LIBROS: del OBRAS[k]
def obra_nombre(k):
    ls = LIBROS[k]
    if len(ls) == 1: return ls[0][1]
    return OBRAS[k]['edicion'].split(';')[0].split(',')[0] if k != 'rv' else 'Biblia (Reina-Valera 1909)'
SO = {}
for k in OBRAS:
    b = slug(obra_nombre(k), True) or k; SO[k] = b if b not in SO.values() else b + '-' + k

def yr(y): return '%d a. C.' % -y if y < 0 else str(y)
def cuando(s):
    f = lambda y: -y if y < 0 else y
    if s['a'] == s['b']: return 'c. %d %s' % (f(s['a']), 'a. C.' if s['a'] < 0 else 'd. C.')
    if s['b'] < 0: return 'c. %d–%d a. C.' % (f(s['a']), f(s['b']))
    if s['a'] > 0: return 'c. %d–%d d. C.' % (s['a'], s['b'])
    return 'c. %d a. C.–%d d. C.' % (f(s['a']), s['b'])
def lapso(p): return '%s–%s' % (yr(p['a']), 'hoy' if p.get('c') else yr(p['b']))

# ---------- plantilla ----------
PERSONA = {'@type': 'Person', '@id': BASE + '/acerca/#autor', 'name': AUTOR, 'url': BASE + '/acerca/',
           'jobTitle': 'Compositor, artista multidisciplinar e investigador independiente',
           'description': 'Compositor y productor musical cubano (La Habana, 1971) radicado en Miami; artista multidisciplinar, ensayista e investigador independiente.',
           'birthPlace': {'@type': 'Place', 'name': 'La Habana, Cuba'}, 'homeLocation': {'@type': 'Place', 'name': 'Miami, Florida'},
           'image': BASE + '/og.png', 'identifier': {'@type': 'PropertyValue', 'propertyID': 'ORCID', 'value': '0009-0002-2833-1787'},
           'knowsAbout': ['religiones comparadas', 'mitología comparada', 'historia de las religiones', 'historia del pensamiento', 'composición musical'],
           'sameAs': ['https://orcid.org/0009-0002-2833-1787', 'https://ernestocisneros.art', 'https://x.com/ErnestCisneros1', 'https://medium.com/@ernestocisnerosmusic']}
WEB = {'@type': 'WebSite', '@id': BASE + '/#website', 'url': BASE + '/', 'name': SITIO, 'inLanguage': 'es', 'publisher': {'@id': BASE + '/acerca/#autor'},
       'potentialAction': {'@type': 'SearchAction', 'target': {'@type': 'EntryPoint', 'urlTemplate': BASE + '/buscar/?q={search_term_string}'}, 'query-input': 'required name=search_term_string'}}
LIC = 'https://creativecommons.org/licenses/by/4.0/'
PAGINAS = []  # (ruta, prioridad)

def migas(c):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': BASE + '/' + r} for i, (n, r) in enumerate(c)]}

_TITULOS = set()  # títulos ya usados, para no repetir uno al acortarlo
def pagina(ruta, titulo, desc, cuerpo, ld=None, crumbs=(), prio='0.6', tipo='article', abrir=None, og=None, oculta=False):  # oculta: sin indexar ni entrar en el mapa del sitio
    ogu, ogw, ogh, oga = og or (BASE + '/og.png', 1200, 630, SITIO)
    prof = ruta.count('/'); rel = '../' * prof
    canon = BASE + '/' + ruta
    pub, mod = fechas(ruta, cuerpo)
    for x in ld or []:
        if 'dateModified' in x and x.get('@type') != 'Dataset': x['datePublished'], x['dateModified'] = pub, mod
    if ruta and tipo == 'article':
        cuerpo += '\n<aside class="cita"><h2>Cómo citar esta página</h2><p>Cisneros Cino, Ernesto. «%s». <i>%s</i>, versión %s, actualizado el <time datetime="%s">%s</time>. <a href="%s">%s</a></p></aside>' % (E(titulo), SITIO, VERSION, mod, fecha_larga(mod), canon, canon)
    tit = titulo
    # si no cabe, se quita primero el añadido genérico tras los dos puntos («: texto e introducción», «: fuentes y paralelos»…);
    # solo si aun así no cabe se corta en una palabra. Cambia el <title>, no la dirección ni el nombre de la página.
    if len(tit) > 62 and ': ' in tit and len(tit.rsplit(': ', 1)[0]) >= 12 and tit.rsplit(': ', 1)[0] not in _TITULOS: tit = tit.rsplit(': ', 1)[0]
    if len(tit) > 62 and ' (' in tit: tit = re.sub(r' \([^)]*\)', '', tit)
    if len(tit) > 62:
        w = tit[:60].rsplit(' ', 1)[0].rstrip(',;:').split(' ')
        while len(w) > 3 and w[-1].lower().strip('(') in ('de', 'del', 'la', 'las', 'los', 'el', 'y', 'e', 'en', 'a', 'o', 'u', 'con', 'por'): w.pop()
        tit = ' '.join(w).rstrip(',;:(') + '…'
    _TITULOS.add(tit)
    # el nombre del sitio solo se añade si cabe: los buscadores recortan hacia los 60 caracteres y ya muestran el sitio aparte
    tcompleto = ('%s · %s' % (tit, SITIO) if len(tit) + len(SITIO) + 3 <= 65 else tit) if ruta else titulo
    c = [('Inicio', '')] + list(crumbs)
    grafo = [WEB, PERSONA, migas(c)] + (ld or [])
    nav = ' <span aria-hidden="true">›</span> '.join(('<a href="%s">%s</a>' % (rel + r, E(n)) if r != ruta else '<span aria-current="page">%s</span>' % E(n)) for n, r in c)
    ab = '<p class="abrir"><a class="btn" href="%s%s">%s</a></p>' % (rel, abrir[0], E(abrir[1])) if abrir else ''
    doc = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(tcompleto)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="{"noindex, nofollow" if oculta else "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"}">
<meta name="author" content="{E(AUTOR)}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="es" href="{canon}">
<link rel="alternate" hreflang="x-default" href="{canon}">
<link rel="alternate" type="text/markdown" title="Resumen para modelos de lenguaje" href="{BASE}/llms.txt">
<link rel="icon" href="{rel}favicon.ico" sizes="48x48">
<link rel="icon" href="{rel}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{rel}apple-touch-icon.png">
<link rel="manifest" href="{rel}manifest.webmanifest">
<meta name="theme-color" content="#0B0F0D">
<meta property="og:type" content="{tipo}">
<meta property="og:site_name" content="{SITIO}">
<meta property="og:locale" content="es_ES">
<meta property="og:title" content="{E(titulo)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{ogu}">
<meta property="og:image:width" content="{ogw}">
<meta property="og:image:height" content="{ogh}">
<meta property="og:image:alt" content="{E(oga)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(titulo)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{ogu}">
<link rel="preload" href="{rel}fonts/spectral-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{rel}fonts/tipografias.css">
<link rel="stylesheet" href="{rel}web.css">
<script type="application/ld+json">{json.dumps({'@context': 'https://schema.org', '@graph': grafo}, ensure_ascii=False, separators=(',', ':'))}</script>
</head>
<body>
<a class="salta" href="#contenido">Saltar al contenido</a>
<header class="cab"><div class="in"><a class="marca" href="{rel}">{SITIO}</a>
<nav aria-label="Secciones"><a href="{rel}caminos/">Caminos</a><a href="{rel}fichas/">Fichas</a><a href="{rel}pensamiento/">Historia del pensamiento</a><a href="{rel}fuentes/">Fuentes</a><a href="{rel}textos/">Textos</a><a href="{rel}palabras/">Palabras</a><a href="{rel}lenguas/">Lenguas</a><a href="{rel}moderno/">Mundo moderno</a><a href="{rel}matematicas/">Matemáticas</a><a href="{rel}dinero/">Dinero</a><a href="{rel}artes/">Las artes</a><a href="{rel}ciencias/">Las ciencias</a><a href="{rel}vida/">La vida</a><a href="{rel}acerca/">Acerca</a><a href="{rel}buscar/">Buscar</a></nav></div></header>
<main id="contenido" class="in">
<nav class="migas" aria-label="Ruta">{nav}</nav>
{cuerpo}
{ab}
</main>
<footer class="pie"><div class="in"><p>{SITIO} · v{VERSION} · edición de referencia · actualizado el <time datetime="{FECHA}">{int(FECHA[8:])} de {list(MESES)[int(FECHA[5:7]) - 1]} de {FECHA[:4]}</time>.</p>
<p>© {FECHA[:4]} <a href="{rel}acerca/">{AUTOR}</a> · <a href="{rel}acerca/#aviso">Aviso</a> · <a href="https://creativecommons.org/licenses/by/4.0/deed.es" rel="license">CC BY 4.0</a> (obra del proyecto; algunos textos de terceros solo admiten uso no comercial: <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/LICENCIAS.md">licencias</a>) · <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones">Repositorio</a> · <a href="{rel}llms.txt">llms.txt</a></p></div></footer>
</body>
</html>
'''
    SALIDA[os.path.join(ruta, 'index.html') if ruta else '404.html'] = doc
    if ruta and not oculta: PAGINAS.append((ruta, prio))

# fechas de cada página: se publica el día en que aparece y se modifica el día en que cambia su contenido
REG_P = os.path.join(RAIZ, 'scripts', 'web', 'fechas.json')
REG = json.load(open(REG_P, encoding='utf-8')) if os.path.exists(REG_P) else {}
REG_NUEVO = {}
def fecha_larga(f): return '%d de %s de %s' % (int(f[8:]), list(MESES)[int(f[5:7]) - 1], f[:4])
def fechas(ruta, cuerpo):
    import hashlib
    if not ruta: return FECHA, FECHA
    h = hashlib.sha1(cuerpo.encode('utf-8')).hexdigest()[:12]
    v = REG.get(ruta)
    if v and v[0] == h: REG_NUEVO[ruta] = v
    else: REG_NUEVO[ruta] = [h, v[1] if v else FECHA, FECHA]
    return REG_NUEVO[ruta][1], REG_NUEVO[ruta][2]
FMOD = lambda r: REG_NUEVO.get(r, [0, FECHA, FECHA])[2]

def articulo(nombre, desc, ruta, sobre=None, extra=None):
    a = {'@type': 'Article', '@id': BASE + '/' + ruta + '#articulo', 'headline': nombre[:110], 'description': desc, 'inLanguage': 'es',
         'url': BASE + '/' + ruta, 'mainEntityOfPage': BASE + '/' + ruta, 'author': {'@id': BASE + '/acerca/#autor'},
         'publisher': {'@id': BASE + '/acerca/#autor'}, 'dateModified': FECHA, 'datePublished': FECHA,
         'isPartOf': {'@id': BASE + '/#website'}, 'license': LIC, 'image': BASE + '/og.png'}
    if sobre: a['about'] = sobre
    if extra: a.update(extra)
    return a

SALIDA = {}

# ---------- conexiones entre secciones ----------
# Un solo lugar donde se calcula qué se enlaza con qué: fuente ↔ obra de la Biblioteca, lengua de cada fuente y de cada obra,
# lenguas del catálogo ↔ fichas, obras y fuentes. Las páginas de cada sección leen de aquí sus enlaces en los dos sentidos.
_IDX = leer('atlas/index.html')
LIBSRC = dict(re.findall(r"(\w+):'([^']+)'", re.search(r'const LIBSRC=\{(.*?)\}', _IDX).group(1)))
LIB_OBRA = {l[0]: l[4] for l in IND['libros']}
def _obra_de(v):
    if v.startswith('w-'): return v[2:]
    return LIB_OBRA.get(v.rsplit('-', 1)[0])
FU_OBRAS = {f: [_obra_de(v)] for f, v in LIBSRC.items() if _obra_de(v) in IND['obras']}
# LIBSRC solo nombra el primer libro de cada fuente; estas obras de la Biblioteca corresponden a una fuente sin duda posible
_EDDA = 'hav vaf thr bdr gri ski lok hym har alv rgs hyn edda'.split()
OBRA_FU_EXTRA = dict([('tal', 'tal'), ('cdd', 'cdd'), ('avo', 'avot'), ('ttc', 'ttc'), ('dhp', 'dhp'), ('ana', 'ana'), ('git', 'gita'), ('zhu', 'zhu'), ('sah', 'sah'),
                      ('bet', 'bet'), ('cie', 'cie'), ('aton', 'aton'), ('hho', 'hho'), ('epic', 'epic'), ('eur', 'eur'), ('apul', 'apul'), ('koj', 'koj'), ('hes', 'hes')] + [(o, 'edda') for o in _EDDA])
for o, f in OBRA_FU_EXTRA.items():
    if f in SI and o in IND['obras'] and o not in FU_OBRAS.get(f, []): FU_OBRAS.setdefault(f, []).append(o)
OBRA_FU = {}
for f, os_ in FU_OBRAS.items():
    for o in os_:
        if f in SI: OBRA_FU.setdefault(o, []).append(f)
# capas de texto en lengua original (el texto ge'ez de 1 Enoc, el hebreo del Códice de Leningrado…): obra traducida → capa
_ogx = re.search(r'OGX=\{(.*?)\};', _IDX, re.S).group(1)
CAPA_DE = {k: 'ave' for k in re.findall(r"(\w+):OGA", _ogx)}
CAPA_DE.update(dict(re.findall(r"(\w+):\{d:'(\w+)'", _ogx)))
CAPA_DE['rv'] = ['heb', 'grc', 'lxx']
CAPA_NOMBRE = {'gez': '1 Enoc en geʽez (texto de Dillmann)', 'heb': 'Biblia hebrea: Códice de Leningrado', 'grc': 'Nuevo Testamento griego (Nestle, 1904)',
               'lxx': 'Septuaginta (edición de Swete)', 'cop': 'Evangelio de Tomás en copto (Códice II de Nag Hammadi)', 'pli': 'Textos pali del canon (edición Mahāsaṅgīti)',
               'san': 'Bhagavad Gita en sánscrito', 'ave': 'Avesta en avéstico (edición de Geldner)', 'kum': 'Sutra del Diamante en chino (Kumarajiva, 402)',
               'tlm': 'Talmud de Babilonia: texto arameo y hebreo', 'upn': 'Upanishads en sánscrito', 'avh': 'Pirqé Avot en hebreo (Vilna, 1913)', 'plt': 'Timeo en griego (edición de Burnet)',
               'pan': '1 Enoc en griego: Códice de Panópolis', 'syn': '1 Enoc en griego: extractos de Jorge Síncelo'}
CAPAS = {k: v for k, v in IND['obras'].items() if k in CAPA_NOMBRE and v.get('intro')}
TRAD_DE = {}
for o, c in CAPA_DE.items():
    for c_ in (c if isinstance(c, list) else [c]):
        if c_ in CAPAS and o in OBRAS: TRAD_DE.setdefault(c_, []).append(o)
SCAPA = {}
for k in CAPAS:
    b = slug(CAPA_NOMBRE[k], True); SCAPA[k] = b if b not in SO.values() and b not in SCAPA.values() else b + '-' + k
def url_obra(k):  # página de la Biblioteca de una obra o de una capa en lengua original
    return 'textos/%s/' % SO[k] if k in SO else 'textos/%s/' % SCAPA[k] if k in SCAPA else None
def nombre_obra(k): return obra_nombre(k) if k in SO else CAPA_NOMBRE.get(k, k)

# lenguas: catálogo del capítulo, árbol de Glottolog y cifras de Wikidata
LCAT = jl('datos/lenguas/catalogo.json'); ARB = jl('datos/lenguas/arbol.json'); HABL = jl('datos/lenguas/hablantes.json')
LI = {l['id']: l for l in LCAT['lenguas']}; LFU = {f['id']: f for f in LCAT['fuentes']}; LGEO = {g['id']: g for g in LCAT['geometrias']}
AN = ARB['N']; AREG = [r[0] for r in ARB['R']]; AREGN = dict(ARB['R'])
AHOJA = {x[0]: i for i, x in enumerate(AN) if len(x) == 5}
def nombre_gc(gc): return HABL['E'].get(gc) or AN[AHOJA[gc]][1]
GC_CAT = {l['externos']['glottolog']: l['id'] for l in LCAT['lenguas'] if l.get('externos', {}).get('glottolog')}
def url_gc(gc): return 'lenguas/habladas/%s/#%s' % (AREG[AN[AHOJA[gc]][3]], gc)
def lengua_ref(kind, t):  # (nombre, ruta) de una lengua del catálogo ('c') o de Glottolog ('g')
    if kind == 'c': return LI[t]['nombre'], 'lenguas/%s/' % t
    if t in GC_CAT: return LI[GC_CAT[t]]['nombre'], 'lenguas/%s/' % GC_CAT[t]
    return nombre_gc(t), url_gc(t)
# lengua principal de cada fuente, según el campo «Lengua» de su ficha (la primera que nombra); identificación del proyecto
LG_CLAVE = [('ge’ez', 'c', 'geez'), ("ge'ez", 'c', 'geez'), ('griego', 'c', 'griego-antiguo'), ('latín', 'c', 'latin'), ('chino clásico', 'g', 'lite1248'),
            ('chino arcaico', 'g', 'oldc1244'), ('chino antiguo', 'g', 'oldc1244'), ('pali', 'c', 'pali'), ('sánscrito', 'c', 'sanscrito'), ('árabe', 'g', 'stan1318'),
            ('sumerio', 'g', 'sume1241'), ('acadio', 'g', 'akka1240'), ('hebreo', 'c', 'hebrea'), ('castellano', 'g', 'stan1288'), ('español', 'g', 'stan1288'),
            ('inglés', 'g', 'stan1293'), ('francés', 'g', 'stan1290'), ('avéstico', 'c', 'avestico'), ('arameo', 'c', 'aramea'), ('persa medio', 'g', 'pahl1241'),
            ('egipcio', 'c', 'egipcia'), ('neoegipcio', 'c', 'egipcia'), ('siríaco', 'c', 'siriaco'), ('yoruba', 'c', 'yoruba'), ('nórdico antiguo', 'g', 'oldn1244'),
            ('eslavo', 'c', 'eslavo-eclesiastico'), ('solo en eslavo', 'c', 'eslavo-eclesiastico'), ('japonés antiguo', 'g', 'oldj1239'), ('hitita', 'g', 'hitt1242'),
            ('ugarítico', 'g', 'ugar1238'), ('kurdo', 'g', 'nort2641'), ('tongano', 'g', 'tong1325'), ('maorí', 'g', 'maor1246'), ('hawaiano', 'g', 'hawa1245'),
            ('tahitiano', 'g', 'tahi1242'), ('galés', 'g', 'wels1247'), ('náhuatl', 'c', 'nahuatl-clasico'), ('quechua', 'c', 'quechuas'), ('twi', 'g', 'akan1250'), ('umbro', 'g', 'umbr1253'),
            ('urdu', 'g', 'urdu1245'), ('panyabí', 'g', 'panj1256'), ('gujarati', 'g', 'guja1252'), ('mandinga', 'g', 'mand1436'), ('maya clásico', 'c', 'maya-epigrafico'),
            ('kʼicheʼ', 'c', 'kiche'), ('lenguas iroquesas', 'c', 'iroquesas'), ('finés', 'g', 'finn1318')]
LG_CLAVE.sort(key=lambda x: -len(x[0]))
def _ok(kind, t): return t in LI if kind == 'c' else t in AHOJA
FU_LEN = {}
for s in FUENTES:
    lg = (s.get('lg') or '').lower()
    for k, kind, t in LG_CLAVE:
        if lg.startswith(k) and _ok(kind, t): FU_LEN[s['id']] = (kind, t); break
CAPA_LEN = {'gez': ('c', 'geez'), 'heb': ('c', 'hebrea'), 'grc': ('c', 'griego-antiguo'), 'lxx': ('c', 'griego-antiguo'), 'cop': ('c', 'copto'), 'pli': ('c', 'pali'),
            'san': ('c', 'sanscrito'), 'ave': ('c', 'avestico'), 'kum': ('g', 'lite1248'), 'tlm': ('c', 'aramea'), 'upn': ('c', 'sanscrito'), 'avh': ('c', 'hebrea'), 'plt': ('c', 'griego-antiguo')}
def _clave(kind, t): return ('c', GC_CAT[t]) if kind == 'g' and t in GC_CAT else (kind, t)
OBRA_LEN = {}  # lenguas de cada obra o capa: la de su capa original y la de sus fuentes
for k in list(OBRAS) + list(CAPAS):
    ls = []
    if k in CAPA_LEN: ls.append(CAPA_LEN[k])
    for c_ in (CAPA_DE.get(k) if isinstance(CAPA_DE.get(k), list) else [CAPA_DE.get(k)]):
        if c_ in CAPA_LEN: ls.append(CAPA_LEN[c_])
    for f in OBRA_FU.get(k, []):
        if f in FU_LEN: ls.append(FU_LEN[f])
    OBRA_LEN[k] = list(dict.fromkeys(_clave(*x) for x in ls if _ok(*x)))
# lo que el catálogo de lenguas enlaza (lenguas y usos): «ficha:…», «obra:…», «fuente:…», «escuela:…», «camino:…»
LEN_ENL = {}
def _enl(lid, e):
    if ':' in e: LEN_ENL.setdefault(lid, []).append(tuple(e.split(':', 1)))
for l in LCAT['lenguas']:
    for e in l.get('enlaces', []): _enl(l['id'], e)
for u in LCAT['usos']:
    for e in u.get('enlaces', []): _enl(u['lengua'], e)
    if u.get('obra'): _enl(u['lengua'], u['obra'] if ':' in u['obra'] else 'obra:' + u['obra'])
for lid in LEN_ENL: LEN_ENL[lid] = list(dict.fromkeys(LEN_ENL[lid]))
# ---- El mundo moderno (serie 0.9): una página con las capas y sus hechos, cada uno con su ancla ----
MODD = jl('datos/moderno/mundo.json')
MODD['elementos'] += jl('datos/moderno/independencias.json')['elementos']
MODI = {x['id']: x for x in MODD['elementos']}
MODC = {c['id']: c for c in MODD['capas']}
MFU = {f['id']: f for f in MODD['fuentes']}
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
def fecha_es(f):
    p = f.split('-')
    if len(p) == 1: return p[0]
    if len(p) == 2: return '%s de %s' % (MESES[int(p[1]) - 1], p[0])
    return '%d de %s de %s' % (int(p[2]), MESES[int(p[1]) - 1], p[0])
def fechas_mod(x): return fecha_es(x['desde']) + (' – hoy' if x.get('hasta') == '2026' else (' – ' + fecha_es(x['hasta'])) if x.get('hasta') and x['hasta'] != x['desde'] else '')
def url_moderno(i, rel): return '%s#moderno?a=%s&amp;s=%s' % (rel, MODI[i]['desde'][:4], i)
def mfu(fid, rel):
    f = MFU[fid]; an = f['anio'] if isinstance(f['anio'], int) else 's. f.'
    return '%s, «%s», %s%s. <a href="%s">Enlace</a>' % (E(f['autoria']), E(f['titulo']), (E(f['edicion']) + ', ') if f.get('edicion') else '', an, E(f['enlace']))
def mfu_corta(ids): return ', '.join(E(MFU[i]['autoria'].split(',')[0].split(';')[0].split(' (')[0]) + (' %s' % MFU[i]['anio'] if isinstance(MFU[i]['anio'], int) else '') for i in ids)
MOD_DE_LEN = {}
for x in MODD['elementos']:
    for v in x.get('enlaces', []):
        if v.startswith('lengua:'): MOD_DE_LEN.setdefault(v[7:], []).append(x['id'])
CERT_M = {'h': 'documentado', 'd': 'discutido', 'i': 'inferido', 't': 'tradición'}
TIPO_M = {'evento': 'hecho', 'periodo': 'periodo', 'zona': 'territorio', 'ruta': 'recorrido'}
LEN_FICHA, LEN_OBRA, LEN_FUENTE = {}, {}, {}
for lid, es in LEN_ENL.items():
    for t, v in es:
        if t == 'ficha' and v in FICHAS: LEN_FICHA.setdefault(v, []).append(lid)
        if t == 'obra' and (v in SO or v in SCAPA): LEN_OBRA.setdefault(v, []).append(lid)
        if t == 'fuente' and v in SI: LEN_FUENTE.setdefault(v, []).append(lid)
for k, ls in OBRA_LEN.items():
    for kind, t in ls:
        if kind == 'c' and t not in LEN_OBRA.get(k, []): LEN_OBRA.setdefault(k, []).append(t)
FUENTES_DE_LENGUA = {}  # (kind, t) -> fuentes del atlas en esa lengua
for f, x in FU_LEN.items(): FUENTES_DE_LENGUA.setdefault(_clave(*x), []).append(f)
OBRAS_DE_LENGUA = {}
for k, ls in OBRA_LEN.items():
    for x in ls: OBRAS_DE_LENGUA.setdefault(x, []).append(k)
for k, ls in LEN_OBRA.items():
    for lid in ls:
        if k not in OBRAS_DE_LENGUA.setdefault(('c', lid), []): OBRAS_DE_LENGUA[('c', lid)].append(k)
def li_lenguas(ids, rel):
    return ''.join('<li><a href="%slenguas/%s/">%s</a>%s</li>' % (rel, i, E(LI[i]['nombre']), ' <small>(%s)</small>' % LI[i]['nivel'] if LI[i]['nivel'] in ('familia', 'rama') else '') for i in ids)

# ---------- fichas ----------
ESC_POR_FICHA = {}
for p in ESC:
    for f in p.get('f', []): ESC_POR_FICHA.setdefault(f, []).append(p)
FICHAS_POR_FUENTE = {}
for fid, f in FICHAS.items():
    for r in f['r']: FICHAS_POR_FUENTE.setdefault(r[0], []).append((fid, r))

_CAMF = {}  # caminos que pasan por cada ficha (sus etapas la enlazan)
for _c in jl('datos/caminos.json')['caminos']:
    for _e in _c['etapas']:
        for _v in _e.get('ver', []):
            if _v[0] == 'ficha' and _c not in _CAMF.setdefault(_v[1], []): _CAMF[_v[1]].append(_c)
for fid, f in FICHAS.items():
    ruta = 'fichas/%s/' % SF[fid]; rel = '../../'
    desc = recorta(f['d'])
    nm = ''.join('<li><span class="orig" lang="%s">%s</span>%s <small>%s</small></li>' % (lengua(o, l), E(o), ' <i>%s</i>' % E(t) if t else '', E(l)) for o, t, l in f.get('nm', []))
    filas = sorted(f['r'], key=lambda r: SI[r[0]]['a'])
    tr = ''.join('<tr><td><a href="%sfuentes/%s/">%s</a><br><small>%s · %s</small></td><td>%s</td><td>%s%s</td><td>%s</td><td>%s%s</td></tr>' % (
        rel, SS[r[0]], E(SI[r[0]]['n']), E(LANES.get(SI[r[0]]['l'], '')), E(cuando(SI[r[0]])), E(r[1]), E(r[2]),
        '<br><small>%s</small>' % E(r[6]) if len(r) > 6 and r[6] else '', REL[r[3]], VER.get(r[4] if len(r) > 4 else 'n', ''),
        '<br><small>%s</small>' % E(r[5]) if len(r) > 5 and r[5] else '') for r in filas)
    typ = ''
    if f.get('typ'):
        typ = '<h2>%s</h2><ol class="typ">%s</ol>' % (E(f.get('th') or 'Modos'), ''.join('<li><b>%s.</b> %s <small>%s</small></li>' % (E(t), E(d), E(e)) for t, d, e in f['typ']))
    lex = ''
    if f.get('lex'):
        lex = '<h2>Palabras clave</h2><dl class="lex">%s</dl>' % ''.join('<dt><span class="orig" lang="%s">%s</span> <i>%s</i> <small>%s</small></dt><dd>%s</dd>' % (lengua(o), E(o), E(t), E(rf), E(n)) for o, t, rf, n in f['lex'])
    esc = ESC_POR_FICHA.get(fid, [])
    escs = '<h2>Escuelas de pensamiento relacionadas</h2><ul class="cols">%s</ul>' % ''.join('<li><a href="%spensamiento/%s/">%s</a> <small>%s</small></li>' % (rel, SE[p['id']], E(p['n']), E(lapso(p))) for p in sorted(esc, key=lambda p: p['a'])) if esc else ''
    bib = '<h2>Bibliografía</h2><ul class="bib">%s</ul>' % ''.join('<li>%s</li>' % bib_html(b) for b in f['bib']) if f.get('bib') else ''
    obs = list(dict.fromkeys(o for r in filas for o in FU_OBRAS.get(r[0], []) if url_obra(o)))
    bibl = '<h2>Leer en la Biblioteca</h2><ul class="cols">%s</ul>' % ''.join('<li><a href="%s%s">%s</a></li>' % (rel, url_obra(o), E(nombre_obra(o))) for o in obs) if obs else ''
    lens = LEN_FICHA.get(fid, [])
    lenh = '<h2>Lenguas</h2><p class="nota">Del capítulo «El mundo en lenguajes»: lenguas en las que se escribió, se tradujo o se recita lo que trata esta ficha.</p><ul class="cols">%s</ul>' % li_lenguas(lens, rel) if lens else ''
    cams = _CAMF.get(fid, [])
    camh = '<h2>Caminos que pasan por aquí</h2><ul class="cols">%s</ul>' % ''.join('<li><a href="%scaminos/%s/">%s</a> <small>%s</small></li>' % (rel, slug(c['t']), E(c['t']), E(c['q'])) for c in cams) if cams else ''
    # «Lo que esta ficha no afirma»: se deduce de los propios datos (grados, cotejo, tipo de ficha); una ficha puede añadir frases propias en «na»
    _np = sum(1 for r in filas if r[3] == 'p'); _nh = sum(1 for r in filas if r[3] == 'h'); _no = sum(1 for r in filas if r[3] == 'o'); _nvp = sum(1 for r in filas if (r[4] if len(r) > 4 else 'n') != 'v')
    _na = []
    if f['fam'] == 'fig': _na.append('No decide si la figura existió ni cuál de sus retratos es el verdadero: compara lo que dice cada fuente, con su fecha.')
    _na.append('No dice cuál de estas tradiciones es verdadera ni cuál vale más: poner dos fuentes una junto a otra no es juzgarlas.')
    _pl = lambda n, s, p: s if n == 1 else p % n
    if _np: _na.append('No afirma que %s dependan unas de otras: el parecido no prueba contacto.' % _pl(_np, 'la fila marcada como «Paralelo» y las demás', 'las %d filas marcadas como «Paralelo»'))
    if _no: _na.append('No afirma que %s de la misma figura ni que sus tradiciones se conocieran.' % _pl(_no, 'la fila marcada como «Mismo motivo» hable', 'las %d filas marcadas como «Mismo motivo» hablen'))
    if _nh: _na.append('No da por %s: se discute%s.' % (_pl(_nh, 'demostrada la conexión marcada como «Hipótesis»', 'demostradas las %d conexiones marcadas como «Hipótesis»'), '' if _nh == 1 else 'n'))
    if _nvp: _na.append('No da por %s: %s.' % (_pl(_nvp, 'cotejada la fila «En parte»', 'cotejadas las %d filas «En parte»'), 'está localizada, pero falta compararla con su edición' if _nvp == 1 else 'están localizadas, pero falta compararlas con su edición'))
    _na += f.get('na', [])
    nah = '<h2>Lo que esta ficha no afirma</h2><ul class="na">%s</ul>' % ''.join('<li>%s</li>' % E(x) for x in _na)
    fam = dict(FAM)[f['fam']]
    cuerpo = f'''<article>
<p class="kick">{E(fam)}</p>
<h1>{E(f['n'])}</h1>
<p class="resp">{E(f['d'])}</p>
{'<h2>Nombres en las lenguas de origen</h2><ul class="nm">' + nm + '</ul>' if nm else ''}
<h2>{E(f['n'])} en las fuentes</h2>
<p class="nota">{len(filas)} fuentes ordenadas por fecha. Relación: {"misma figura, influencia probable, paralelo o hipótesis" if f.get("fam") == "fig" else "mismo motivo, influencia documentada o probable, desarrollo interno (dentro de una misma tradición), respuesta polémica, paralelo o hipótesis"}. Verificación: «Cotejado por el proyecto» significa contrastado por el proyecto con fuentes secundarias fiables y, cuando se indica, con una edición; «En parte», que falta ese cotejo. «Revisión especializada» queda reservada para la revisión de un especialista documentada con fecha y alcance. Ninguna fila ha sido revisada todavía por especialistas.</p>
<div class="tabla"><table><thead><tr><th>Fuente</th><th>Referencia</th><th>Qué cuenta</th><th>Relación</th><th>Verificación</th></tr></thead><tbody>{tr}</tbody></table></div>
{typ}{lex}{nah}{escs}{camh}{bibl}{lenh}{bib}
</article>'''
    ld = [articulo(f['n'], desc, ruta, {'@type': 'Thing', 'name': f['n']}, {'keywords': ', '.join([f['n'], fam, 'religiones comparadas', 'mitología comparada'])})]
    pagina(ruta, f['n'] + ': fuentes y paralelos', desc, cuerpo, ld, [('Fichas', 'fichas/'), (f['n'], ruta)], '0.8', abrir=('#' + fid, 'Abrir en el atlas interactivo'))

secs = ''
for k, n in FAM:
    fs = [f for f in FIG if f['fam'] == k]
    secs += '<h2>%s</h2><ul class="tarj">%s</ul>' % (E(n), ''.join('<li><a href="%s/">%s</a><p>%s</p></li>' % (SF[f['id']], E(f['n']), E(recorta(f['d'], 150))) for f in fs))
desc = 'Las %d fichas del atlas: figuras, mitos, ideas y prácticas comparadas en fuentes de Mesopotamia, Egipto, la Biblia, el Corán, la India, China y América.' % len(FIG)
pagina('fichas/', 'Fichas temáticas', desc, '<h1>Fichas temáticas</h1><p class="resp">%s Cada ficha reúne lo que dice cada fuente, con su fecha, su relación con las demás y su grado de verificación.</p>%s' % (E(desc), secs),
       [{'@type': 'CollectionPage', 'name': 'Fichas temáticas', 'url': BASE + '/fichas/', 'isPartOf': {'@id': BASE + '/#website'}, 'inLanguage': 'es'}], [('Fichas', 'fichas/')], '0.9', 'website', ('#figura', 'Ver las fichas en el atlas interactivo'))

# ---------- fuentes ----------
for s in FUENTES:
    ruta = 'fuentes/%s/' % SS[s['id']]; rel = '../../'
    desc = recorta('%s (%s, %s). %s' % (s['n'], LANES.get(s['l'], ''), cuando(s), s.get('cx', '')))
    usos = FICHAS_POR_FUENTE.get(s['id'], [])
    us = '<h2>En las fichas</h2><ul>%s</ul>' % ''.join('<li><a href="%sfichas/%s/">%s</a>: %s <small>(%s)</small></li>' % (rel, SF[fid], E(FICHAS[fid]['n']), E(r[2]), E(r[1])) for fid, r in usos) if usos else ''
    items = [('Tradición', LANES.get(s['l'], s['l'])), ('Fecha', cuando(s) + (' (con material anterior)' if s.get('pre') else ''))] + [(a, s[b]) for a, b in (('Lengua', 'lg'), ('Autoría', 'au'), ('Contexto', 'cx'), ('Texto y traducción', 'tx')) if s.get(b)]
    dl = ''.join('<dt>%s</dt><dd>%s</dd>' % (E(a), E(b)) for a, b in items)
    if s['id'] in FU_LEN:
        _n, _r = lengua_ref(*FU_LEN[s['id']])
        dl += '<dt>La lengua en el atlas</dt><dd><a href="%s%s">%s</a></dd>' % (rel, _r, E(_n))
    obs = [o for o in FU_OBRAS.get(s['id'], []) if url_obra(o)]
    lb_ = '<h2>Leer en la Biblioteca</h2><ul>%s</ul>' % ''.join('<li><a href="%s%s">%s</a></li>' % (rel, url_obra(o), E(nombre_obra(o))) for o in obs) if obs else ''
    ls_ = LEN_FUENTE.get(s['id'], [])
    lh_ = '<h2>Lenguas</h2><ul>%s</ul>' % li_lenguas(ls_, rel) if ls_ else ''
    cuerpo = f'''<article><p class="kick">{E(LANES.get(s['l'], ''))} · {E(cuando(s))}</p><h1>{E(s['n'])}</h1>
<p class="resp">{E(s.get('cx', ''))}</p><dl class="ficha">{dl}</dl>{lb_}{us}{lh_}</article>'''
    ld = [articulo(s['n'], desc, ruta, {'@type': 'CreativeWork', 'name': s['n'], 'inLanguage': s.get('lg', ''), 'temporalCoverage': cuando(s)})]
    pagina(ruta, s['n'] + ': fecha, autoría y contexto', desc, cuerpo, ld, [('Fuentes', 'fuentes/'), (s['n'], ruta)], '0.6', abrir=('#fuentes', 'Ver las fuentes en el atlas interactivo'))
secs = ''
for k, n in LANES.items():
    ss = sorted([s for s in FUENTES if s['l'] == k], key=lambda s: s['a'])
    if ss: secs += '<h2>%s</h2><ul class="cols">%s</ul>' % (E(n), ''.join('<li><a href="%s/">%s</a> <small>%s</small></li>' % (SS[s['id']], E(s['n']), E(cuando(s))) for s in ss))
desc = 'Las %d fuentes del atlas, de Mesopotamia a América: fecha, lengua, autoría, contexto de composición y traducción libre de derechos.' % len(FUENTES)
pagina('fuentes/', 'Las fuentes y su contexto', desc, '<h1>Las fuentes y su contexto</h1><p class="resp">%s</p>%s' % (E(desc), secs),
       [{'@type': 'CollectionPage', 'name': 'Las fuentes y su contexto', 'url': BASE + '/fuentes/', 'isPartOf': {'@id': BASE + '/#website'}, 'inLanguage': 'es'}], [('Fuentes', 'fuentes/')], '0.8', 'website')

# ---------- historia del pensamiento ----------
FN = {f['id']: f['n'] for f in FIG}
CODIGO_OBRA = {l[0]: l[4] for l in IND['libros']}
for p in ESC:
    ruta = 'pensamiento/%s/' % SE[p['id']]; rel = '../../'
    desc = recorta('%s (%s, %s): %s' % (p['n'], ZN[p['z']], lapso(p), p['cc']))
    o = '<p class="orig2"><span lang="%s">%s</span>%s <small>%s</small></p>' % (lengua(p['o'][0], p['o'][2]), E(p['o'][0]), ' <i>%s</i>' % E(p['o'][1]) if p['o'][1] != p['o'][0] else '', E(p['o'][2])) if p.get('o') else ''
    qs = [(q, r[1]) for q in PZ['preguntas'] for r in q['r'] if r[0] == p['id']]
    qh = '<h2>Las grandes preguntas</h2><dl class="ficha">%s</dl>' % ''.join('<dt><a href="%spensamiento/preguntas/%s/">%s</a></dt><dd>%s</dd>' % (rel, SQ[q['id']], E(q['q']), E(t)) for q, t in qs) if qs else ''
    cs = [c for c in PZ['coincidencias'] if p['id'] in c['e']]
    ch = '<h2>Comparaciones</h2><ul>%s</ul>' % ''.join('<li><a href="%spensamiento/comparaciones/%s/">%s</a></li>' % (rel, SC[c['id']], E(c['t'])) for c in cs) if cs else ''
    fh = '<h2>Fichas del atlas</h2><ul>%s</ul>' % ''.join('<li><a href="%sfichas/%s/">%s</a></li>' % (rel, SF[f], E(FN[f])) for f in p.get('f', [])) if p.get('f') else ''
    lh = '<h2>Textos en la Biblioteca</h2><ul>%s</ul>' % ''.join('<li><a href="%stextos/%s/">%s</a></li>' % (rel, SO[CODIGO_OBRA[c]], E(t)) for c, ch_, t in p['l'] if CODIGO_OBRA.get(c) in SO) if p.get('l') else ''
    vec = sorted((q for q in ESC if q['z'] == p['z'] and q['id'] != p['id']), key=lambda q: (abs(q['a'] - p['a']), q['a'], q['id']))[:6]
    vh = '<h2>En la misma región</h2><p class="nota">Escuelas de %s cercanas en el tiempo. Estar cerca no significa haberse influido.</p><ul>%s</ul>' % (E(ZN[p['z']]), ''.join('<li><a href="%spensamiento/%s/">%s</a> <small>%s</small></li>' % (rel, SE[q['id']], E(q['n']), E(lapso(q))) for q in sorted(vec, key=lambda q: q['a']))) if vec else ''
    cuerpo = f'''<article><p class="kick">{E(ZN[p['z']])} · {E(SN[p['s']])}</p><h1>{E(p['n'])}</h1>{o}
<p class="resp"><b>Concepto central.</b> {E(p['cc'])}</p>
<dl class="ficha"><dt>Fechas</dt><dd>{E(p['fd'])}</dd><dt>Figuras</dt><dd>{E(p['fg'])}</dd><dt>Fuentes</dt><dd>{E(p['fu'])}</dd>{'<dt>Cautela</dt><dd>%s</dd>' % E(p['nt']) if p.get('nt') else ''}</dl>
{qh}{ch}{fh}{lh}{vh}</article>'''
    ld = [articulo(p['n'], desc, ruta, {'@type': 'Thing', 'name': p['n'], 'alternateName': p['o'][1] if p.get('o') else None}, {'temporalCoverage': lapso(p).replace('hoy', '..')})]
    ld[0]['about'] = {k: v for k, v in ld[0]['about'].items() if v}
    pagina(ruta, p['n'] + ': historia y concepto central', desc, cuerpo, ld, [('Historia del pensamiento', 'pensamiento/'), (p['n'], ruta)], '0.7', abrir=('#pz-' + p['id'], 'Ver en el gráfico interactivo'))

for q in PZ['preguntas']:
    ruta = 'pensamiento/preguntas/%s/' % SQ[q['id']]; rel = '../../../'
    rs = [(EI[s], t) for s, t in q['r']]
    resumen = ' '.join('%s: %s' % (p['n'], t) for p, t in rs)
    desc = recorta('%s Respuestas de %s.' % (q['q'], ', '.join(p['n'] for p, _ in rs[:4])))
    li = ''.join('<li><h3><a href="%spensamiento/%s/">%s</a> <small>%s · %s</small></h3><p>%s</p></li>' % (rel, SE[p['id']], E(p['n']), E(ZN[p['z']]), E(lapso(p)), E(t)) for p, t in rs)
    cuerpo = f'''<article><p class="kick">Las grandes preguntas</p><h1>{E(q['q'])}</h1>
<p class="resp">{len(rs)} escuelas y tradiciones de pensamiento responden de forma distinta, en orden cronológico:</p><ol class="resps">{li}</ol>
<p class="nota">Categoría comparativa del proyecto: no supone que estas escuelas se hicieran literalmente la misma pregunta.</p></article>'''
    ld = [articulo(q['q'], desc, ruta), {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q['q'], 'answerCount': len(rs),
          'acceptedAnswer': {'@type': 'Answer', 'text': resumen}}]}]
    pagina(ruta, q['q'], desc, cuerpo, ld, [('Historia del pensamiento', 'pensamiento/'), ('Las grandes preguntas', 'pensamiento/preguntas/'), (q['q'], ruta)], '0.8', abrir=('#pzq-' + q['id'], 'Ver en el gráfico interactivo'))

for c in PZ['coincidencias']:
    ruta = 'pensamiento/comparaciones/%s/' % SC[c['id']]; rel = '../../../'
    desc = recorta(c['tx'])
    ls = ''.join('<li><a href="%spensamiento/%s/">%s</a> <small>%s</small></li>' % (rel, SE[e], E(EI[e]['n']), E(lapso(EI[e]))) for e in c['e'])
    cuerpo = f'<article><p class="kick">Comparaciones</p><h1>{E(c["t"])}</h1><p class="resp">{E(c["tx"])}</p><p class="nota"><b>Cautela.</b> {E(c["nt"])}</p><h2>Escuelas comparadas</h2><ul>{ls}</ul></article>'
    pagina(ruta, c['t'], desc, cuerpo, [articulo(c['t'], desc, ruta)], [('Historia del pensamiento', 'pensamiento/'), ('Comparaciones', 'pensamiento/comparaciones/'), (c['t'], ruta)], '0.7', abrir=('#pzco-' + c['id'], 'Ver en el atlas interactivo'))

ql = ''.join('<li><a href="%s/">%s</a> <small>%d respuestas</small></li>' % (SQ[q['id']], E(q['q']), len(q['r'])) for q in PZ['preguntas'])
NUM = {17: 'Diecisiete', 25: 'Veinticinco', 30: 'Treinta'}
desc = '%s grandes preguntas de la filosofía' % NUM.get(len(PZ['preguntas']), str(len(PZ['preguntas']))) + ' y las respuestas de las escuelas de pensamiento del mundo, de Grecia y la India a China, el islam y África.'
pagina('pensamiento/preguntas/', 'Las grandes preguntas del pensamiento', desc, '<h1>Las grandes preguntas</h1><p class="resp">%s</p><ul class="cols">%s</ul>' % (E(desc), ql),
       [{'@type': 'CollectionPage', 'name': 'Las grandes preguntas', 'url': BASE + '/pensamiento/preguntas/', 'inLanguage': 'es'}], [('Historia del pensamiento', 'pensamiento/'), ('Las grandes preguntas', 'pensamiento/preguntas/')], '0.8', 'website')
cl = ''.join('<li><a href="%s/">%s</a><p>%s</p></li>' % (SC[c['id']], E(c['t']), E(recorta(c['tx'], 150))) for c in PZ['coincidencias'])
desc = 'Ocho comparaciones entre tradiciones de pensamiento lejanas: atomismo, materialismo, escepticismo, lógica, no violencia, comunidad, verdad y poder.'
pagina('pensamiento/comparaciones/', 'Comparaciones entre tradiciones', desc, '<h1>Comparaciones</h1><p class="resp">%s Una semejanza no demuestra influencia: cada comparación lo advierte.</p><ul class="tarj">%s</ul>' % (E(desc), cl),
       [{'@type': 'CollectionPage', 'name': 'Comparaciones', 'url': BASE + '/pensamiento/comparaciones/', 'inLanguage': 'es'}], [('Historia del pensamiento', 'pensamiento/'), ('Comparaciones', 'pensamiento/comparaciones/')], '0.7', 'website')
secs = ''
for k, n in SN.items():
    ps = sorted([p for p in ESC if p['s'] == k], key=lambda p: p['a'])
    secs += '<h2>%s</h2><ul class="cols">%s</ul>' % (E(n), ''.join('<li><a href="%s/">%s</a> <small>%s · %s</small></li>' % (SE[p['id']], E(p['n']), E(ZN[p['z']]), E(lapso(p))) for p in ps))
desc = 'Historia del pensamiento mundial: %d escuelas y tradiciones, de la sabiduría egipcia y mesopotámica a hoy, con fechas revisadas, figuras, fuentes y concepto central.' % len(ESC)
pagina('pensamiento/', 'Historia del pensamiento', recorta(desc), '<h1>Historia del pensamiento</h1><p class="resp">%s</p><p class="nota">Nuevo: <a href="contemporaneo/">el pensamiento de los siglos XIX a XXI</a>, primer lote.</p><p><a href="preguntas/">Las grandes preguntas</a> · <a href="comparaciones/">Comparaciones</a></p>%s' % (E(desc), secs),
       [{'@type': 'CollectionPage', 'name': 'Historia del pensamiento', 'url': BASE + '/pensamiento/', 'inLanguage': 'es'}], [('Historia del pensamiento', 'pensamiento/')], '0.9', 'website', ('#pensamiento', 'Ver el gráfico interactivo'))

# ---------- capítulo: el pensamiento de los siglos XIX a XXI (/pensamiento/contemporaneo/) ----------
_EIX = {p['id']: p for p in ESC}
_C8 = sorted([p for p in ESC if p['s'] == 8], key=lambda p: p['a'])
_c8_fuera = sum(1 for p in _C8 if p['z'] != 'eur')
_c8_li = ''.join('<li><a href="../%s/">%s</a> <small>%s · %s</small><br>%s</li>' % (SE[p['id']], E(p['n']), E(ZN[p['z']]), E(lapso(p)), E(p['cc'])) for p in _C8)
_c8_q = sorted({q['id']: q for q in PZ['preguntas'] for r in q['r'] if _EIX[r[0]]['s'] == 8}.values(), key=lambda q: q['q'])
_c8_body = ('<h1>El pensamiento de los siglos XIX a XXI</h1>'
    '<p class="resp">Capítulo nuevo, abierto en la versión 5.1.1 por decisión del autor: %d corrientes del idealismo alemán a hoy, %d de ellas de fuera de Europa (África y su diáspora, América Latina y del Norte, la India, el mundo islámico, China y Japón). Siguen el mismo sistema que el resto de la historia del pensamiento: fechas, figuras, fuentes, concepto central y respuestas a las grandes preguntas.</p>'
    '<p class="nota">Primer lote. Las fechas que no tienen un hito claro (el final de una corriente, el comienzo de una tradición) son aproximadas y la ficha de cada corriente lo dice. Un parecido entre corrientes no es una influencia.</p>'
    '<h2>Las corrientes</h2><ul class="tarj">%s</ul>'
    '<h2>Las grandes preguntas que responden</h2><ul class="cols">%s</ul>'
    '<p><a href="../">Toda la historia del pensamiento</a> · <a href="../preguntas/">Las grandes preguntas</a></p>') % (
    len(_C8), _c8_fuera, _c8_li, ''.join('<li><a href="../preguntas/%s/">%s</a></li>' % (SQ[q['id']], E(q['q'])) for q in _c8_q))
pagina('pensamiento/contemporaneo/', 'El pensamiento de los siglos XIX a XXI', 'Capítulo del Atlas Comparado de las Culturas: %d corrientes de pensamiento desde 1800, del idealismo alemán, el marxismo y el pragmatismo a la negritud, la Escuela de Kioto, el nuevo confucianismo y la filosofía de la liberación.' % len(_C8),
       _c8_body, [{'@type': 'CollectionPage', 'name': 'El pensamiento de los siglos XIX a XXI', 'url': BASE + '/pensamiento/contemporaneo/', 'inLanguage': 'es'}],
       [('Historia del pensamiento', 'pensamiento/'), ('Los siglos XIX a XXI', 'pensamiento/contemporaneo/')], '0.8', 'website', ('#pensamiento', 'Ver el gráfico interactivo'))

# ---------- textos (Biblioteca) ----------
IL = IND['introL']
ESC_POR_OBRA = {}
for p in ESC:
    for c, ch_, t in p.get('l', []):
        if CODIGO_OBRA.get(c): ESC_POR_OBRA.setdefault(CODIGO_OBRA[c], []).append(p)
def conexiones_obra(k, rel):  # lo que enlaza una obra (o una capa en lengua original) con el resto del atlas
    h = ''
    capas = [c for c in (CAPA_DE.get(k) if isinstance(CAPA_DE.get(k), list) else [CAPA_DE.get(k)]) if c in SCAPA]
    if capas: h += '<h2>El texto en su lengua original</h2><ul>%s</ul>' % ''.join('<li><a href="%s%s">%s</a></li>' % (rel, url_obra(c), E(nombre_obra(c))) for c in capas)
    if k in TRAD_DE: h += '<h2>La traducción en la Biblioteca</h2><ul>%s</ul>' % ''.join('<li><a href="%s%s">%s</a></li>' % (rel, url_obra(o), E(nombre_obra(o))) for o in TRAD_DE[k])
    ls = [lengua_ref(*x) for x in OBRA_LEN.get(k, [])]
    if ls: h += '<h2>Lengua</h2><ul>%s</ul>' % ''.join('<li><a href="%s%s">%s</a></li>' % (rel, r, E(n)) for n, r in ls)
    obras = [k] + TRAD_DE.get(k, [])
    fus = list(dict.fromkeys(f for o in obras for f in OBRA_FU.get(o, [])))
    if fus: h += '<h2>La fuente en el atlas</h2><ul>%s</ul>' % ''.join('<li><a href="%sfuentes/%s/">%s</a> <small>%s</small></li>' % (rel, SS[f], E(SI[f]['n']), E(cuando(SI[f]))) for f in fus)
    fis = list(dict.fromkeys(fid for f in fus for fid, r in FICHAS_POR_FUENTE.get(f, [])))
    if fis: h += '<h2>En las fichas</h2><ul class="cols">%s</ul>' % ''.join('<li><a href="%sfichas/%s/">%s</a></li>' % (rel, SF[fid], E(FICHAS[fid]['n'])) for fid in fis)
    es = list({p['id']: p for o in obras for p in ESC_POR_OBRA.get(o, [])}.values())
    if es: h += '<h2>Historia del pensamiento</h2><ul>%s</ul>' % ''.join('<li><a href="%spensamiento/%s/">%s</a></li>' % (rel, SE[p['id']], E(p['n'])) for p in es)
    return h
for k, o in OBRAS.items():
    ruta = 'textos/%s/' % SO[k]; nombre = obra_nombre(k)
    desc = recorta('%s. %s' % (nombre, o['intro'][0]))
    dl = ''.join('<dt>%s</dt><dd>%s</dd>' % (E(a), E(b)) for a, b in zip(IL, o['intro']))
    lb = ''.join('<li><a href="../../#lib-%s-%s">%s</a></li>' % (l[0], (l[6][0] if len(l) > 6 and l[6] else 1), E(l[1])) for l in LIBROS[k])
    cuerpo = f'''<article><p class="kick">Biblioteca</p><h1>{E(nombre)}</h1><p class="resp">{E(o['intro'][0])}</p>
<dl class="ficha">{dl}<dt>Edición</dt><dd>{E(o['edicion'])}</dd><dt>Licencia</dt><dd>{E(o['licencia'])}</dd></dl>
<h2>Leer el texto</h2><p class="nota">El texto completo se lee en el lector de la página interactiva.</p><ul class="cols">{lb}</ul>{conexiones_obra(k, '../../')}</article>'''
    ld = [articulo(nombre, desc, ruta, {'@type': 'Book', 'name': nombre, 'bookEdition': o['edicion']})]
    pagina(ruta, nombre + ': texto e introducción', desc, cuerpo, ld, [('Textos', 'textos/'), (nombre, ruta)], '0.6', abrir=('#lib-w-' + k, 'Abrir en la Biblioteca interactiva'))
for k, o in CAPAS.items():
    ruta = url_obra(k); nombre = nombre_obra(k)
    desc = recorta('%s. %s' % (nombre, o['intro'][0]))
    dl = ''.join('<dt>%s</dt><dd>%s</dd>' % (E(a), E(b)) for a, b in zip(IL, o['intro']))
    tr0 = TRAD_DE.get(k, [None])[0]
    cuerpo = f'''<article><p class="kick">Biblioteca · texto en lengua original</p><h1>{E(nombre)}</h1><p class="resp">{E(o['intro'][0])}</p>
<dl class="ficha">{dl}<dt>Edición</dt><dd>{E(o['edicion'])}</dd><dt>Licencia</dt><dd>{E(o['licencia'])}</dd></dl>
<p class="nota">Este texto se lee en el lector de la página interactiva, junto a su traducción.</p>{conexiones_obra(k, '../../')}</article>'''
    ld = [articulo(nombre, desc, ruta, {'@type': 'Book', 'name': nombre, 'bookEdition': o['edicion']})]
    pagina(ruta, nombre + ': texto en lengua original', desc, cuerpo, ld, [('Textos', 'textos/'), (nombre, ruta)], '0.5', abrir=('#lib-w-' + tr0 if tr0 else '#biblioteca', 'Abrir en la Biblioteca interactiva'))
tl = ''.join('<li><a href="%s/">%s</a><p>%s</p></li>' % (SO[k], E(obra_nombre(k)), E(recorta(o['intro'][0], 150))) for k, o in OBRAS.items())
tl2 = ''.join('<li><a href="%s/">%s</a><p>%s</p></li>' % (SCAPA[k], E(nombre_obra(k)), E(recorta(o['intro'][0], 150))) for k, o in CAPAS.items())
desc = 'La Biblioteca del atlas: %d obras de Mesopotamia, Egipto, Irán, la India, China, Japón, Grecia, el mundo bíblico y América, con introducción y edición de dominio público o de licencia abierta (algunas, solo de uso no comercial).' % len(OBRAS)
pagina('textos/', 'Textos de la Biblioteca', recorta(desc), '<h1>Textos de la Biblioteca</h1><p class="resp">%s</p><ul class="tarj">%s</ul><h2>Textos en lengua original</h2><p class="nota">Se leen junto a su traducción en la Biblioteca interactiva.</p><ul class="tarj">%s</ul>' % (E(desc), tl, tl2),
       [{'@type': 'CollectionPage', 'name': 'Textos de la Biblioteca', 'url': BASE + '/textos/', 'inLanguage': 'es'}], [('Textos', 'textos/')], '0.8', 'website', ('#biblioteca', 'Abrir la Biblioteca interactiva'))

# ---------- palabras ----------
li = ''.join('<dt id="%s"><span class="orig" lang="%s">%s</span> <i>%s</i> <small>%s · se suele traducir «%s»</small></dt><dd>%s</dd>' % (slug(w[1]), lengua(w[0], w[2]), E(w[0]), E(w[1]), E(w[2]), E(w[3]), E(w[4])) for w in PAL)
desc = 'Palabras que se pierden al traducir: términos hebreos, griegos, árabes y avésticos cuyo sentido original no cabe en una sola palabra española.'
ld = [{'@type': 'DefinedTermSet', '@id': BASE + '/palabras/#set', 'name': 'Palabras que se pierden', 'inLanguage': 'es',
       'hasDefinedTerm': [{'@type': 'DefinedTerm', 'name': w[1], 'alternateName': w[0], 'description': w[4], 'url': BASE + '/palabras/#' + slug(w[1])} for w in PAL]}]
pagina('palabras/', 'Palabras que se pierden al traducir', desc, '<h1>Palabras que se pierden</h1><p class="resp">%s</p><dl class="lex">%s</dl>' % (E(desc), li), ld, [('Palabras', 'palabras/')], '0.7', abrir=('#palabras', 'Ver en el atlas interactivo'))

# ---------- acerca: nota personal del autor ----------
_ce = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textos', 'como-empezo.txt'), encoding='utf-8').read().strip().split('\n')
_ce_tit = _ce[0].strip()
_ce_par = [x.strip() for x in _ce[1:] if x.strip()]
cuerpo = '<article><h1>%s</h1>\n%s\n<p><i>%s</i></p>\n<p><a href="../">Volver a «Acerca del atlas»</a></p></article>' % (E(_ce_tit), '\n'.join('<p>%s</p>' % E(x) for x in _ce_par), E(AUTOR))
desc = 'Nota personal de Ernesto Cisneros Cino sobre cómo nació y fue creciendo el Atlas Comparado de las Culturas.'
pagina('acerca/como-empezo/', _ce_tit, desc, cuerpo, [{'@type': 'Article', 'headline': _ce_tit, 'url': BASE + '/acerca/como-empezo/', 'inLanguage': 'es', 'author': {'@id': BASE + '/acerca/#autor'}, 'dateModified': FECHA}],
       [('Acerca', 'acerca/'), (_ce_tit, 'acerca/como-empezo/')], '0.4')

# ---------- lenguas: el capítulo «El mundo en lenguajes» (serie 0.8) ----------
# Una página por cada registro del catálogo (familias, ramas y lenguas), siete páginas con las lenguas habladas del mundo
# según Glottolog (cada lengua con su ancla) y la portada del capítulo. Todo se genera desde datos/lenguas/.
NIVEL = {'familia': 'Familia', 'rama': 'Rama', 'lengua': 'Lengua', 'variedad': 'Variedad', 'sin_clasificar': 'Lengua sin clasificar', 'aislada': 'Lengua aislada'}
ESTADO = {'viva': 'Viva', 'solo_ritual': 'Solo para el rito', 'culta': 'Lengua culta o escrita', 'extinta': 'Extinta', 'revitalizada': 'Revitalizada'}
FUNCION = {'conversacion': 'conversación', 'culto': 'culto', 'recitacion': 'recitación', 'canto': 'canto', 'ensenanza': 'enseñanza', 'comentario': 'comentario',
           'traduccion': 'traducción', 'composicion': 'composición', 'administracion': 'administración', 'comercio': 'comercio', 'literatura': 'lectura y copia', 'otra': 'otra'}
CERTEZA = {'h': 'documentado', 'd': 'discutido', 'i': 'inferido', 't': 'tradición'}
RELACION = {'contacto': 'Contacto', 'prestamo': 'Préstamo', 'traduccion': 'Traducción', 'transmision_oral': 'Transmisión oral', 'uso_ritual': 'Uso ritual',
            'sustitucion': 'Sustitución', 'tipologica': 'Semejanza tipológica'}
EVIDENCIA = {'impreso': 'impreso', 'investigacion': 'investigación', 'manuscrito': 'manuscrito', 'descripcion': 'descripción', 'inscripcion': 'inscripción'}
_CI = {c['id']: c for c in jl('datos/caminos.json')['caminos']}; _SK = {k: slug(c['t']) for k, c in _CI.items()}
SAGRADAS = ['geez', 'copto', 'siriaco', 'hebrea', 'avestico', 'pali', 'sanscrito', 'latin', 'eslavo-eclesiastico', 'lucumi', 'massachusett']
def intervalo(x):
    if not x: return ''
    if 'desconocido' in x: return 'fecha sin precisar (%s)' % x['desconocido']
    d, h = yr(x['desde']), ('hoy' if x['hasta'] == 'hoy' else yr(x['hasta']))
    return ('hacia ' if x.get('aprox') else '') + (d if d == h else '%s–%s' % (d, h))
def lugar_txt(g):
    if isinstance(g, str): return LGEO[g]['nota'] if g in LGEO else ''
    if isinstance(g, list): return ' · '.join(lugar_txt(x) for x in g)
    if isinstance(g, dict): return 'lugar sin precisar: ' + g['desconocido'] if 'desconocido' in g else g.get('nota') or g.get('nombre') or ''
    return ''
def inicio(x): return x['desde'] if x and 'desde' in x else 99999
def cifra(n):
    if n >= 1e6:
        v = n / 1e6; t = ('%d' % round(v)) if n >= 1e8 else ('%.1f' % v).replace('.', ',')
        return (t[:-2] if t.endswith(',0') else t) + ' millones'
    return '{:,}'.format(n).replace(',', '.') if n >= 10000 else str(n)
def hablantes_txt(h, larga=True):
    t = 'ningún hablante%s' % (' de primera lengua' if h[2] else '') if h[0] == 0 else '≈ %s %s%s' % (cifra(h[0]), 'hablante' if h[0] == 1 else 'de hablantes' if h[0] >= 1e6 else 'hablantes', ' de primera lengua' if h[2] else '')
    extra = [str(h[1])] if h[1] else []
    if larga and h[3]: extra.append(h[3])
    return t + (' (%s)' % ', '.join(extra) if extra else '')
def lfu(fid, rel):  # una fuente del catálogo de lenguas, como referencia bibliográfica
    f = LFU[fid]; an = f['anio'] if isinstance(f['anio'], int) else 's. f.'
    t = '%s, «%s», %s%s.' % (E(f['autoria']), E(f['titulo']), (E(f['edicion']) + ', ') if f.get('edicion') else '', an)
    return t + (' <a href="%s">Enlace</a>' % E(f['enlace']) if f.get('enlace') else '')
def fu_corta(ids): return ', '.join(E(LFU[i]['autoria'].split(',')[0].split(';')[0]) + (' %s' % LFU[i]['anio'] if isinstance(LFU[i]['anio'], int) else '') for i in ids if i in LFU)
# nodos del árbol de Glottolog: lenguas que cuelgan de cada uno
_cnt = [0] * len(AN)
for i in range(len(AN) - 1, -1, -1):
    if len(AN[i]) == 5: _cnt[i] += 1
    if AN[i][2] >= 0: _cnt[AN[i][2]] += _cnt[i]
GC_NODO = {x[0]: i for i, x in enumerate(AN) if len(x) == 3 and x[0]}
HIJOS = {}
for l in LCAT['lenguas']:
    if l.get('padre'): HIJOS.setdefault(l['padre'], []).append(l['id'])
def cadena(l):
    c = []; p = l.get('padre')
    while p: c.insert(0, LI[p]); p = LI[p].get('padre')
    return c
USOS_DE = {}
for u in LCAT['usos']: USOS_DE.setdefault(u['lengua'], []).append(u)
REL_DE = {}
for r in LCAT['relaciones']:
    REL_DE.setdefault(r['origen'], []).append(r); REL_DE.setdefault(r['destino'], []).append(r)
TES_DE = {}
for t in LCAT['testimonios']: TES_DE.setdefault(t['lengua'], []).append(t)
# el mapa general («El mundo en el tiempo»): para enlazar cada lengua con sus pueblos, reinos y rutas
_MG = jl('datos/mapa.json')
MG = {x[0]: (x[1], x[2], x[3]) for x in _MG['Z']}
MGA = dict(MG); MGA.update({x[0]: (x[3], x[1], x[2]) for x in _MG['E'] + _MG['R']})  # pueblos, acontecimientos y rutas del mapa general
MG.update({x[0]: (x[3], x[1], x[2]) for x in _MG['E'] + _MG['R']})
def url_mundo(i, rel):  # el pueblo, reino o ruta en el mapa general, en su primer año
    return '%s#mundo?a=%d&amp;s=%s' % (rel, MG[i][1], i)
def mundo_txt(i):
    n, a, b = MG[i]
    return '%s <small>(%s)</small>' % (E(n), E(yr(a) if b in (None, a) else '%s–%s' % (yr(a), yr(b))))
# las escrituras del catálogo: cuáles anotan cada lengua (por la lista de la escritura o por sus usos)
ESCI = {x['id']: x for x in LCAT['escrituras']}
ESC_DE = {}
for x in LCAT['escrituras']:
    for lid in x.get('lenguas', []): ESC_DE.setdefault(lid, []).append(x['id'])
for u in LCAT['usos']:
    if u.get('escritura') and u['escritura'] not in ESC_DE.get(u['lengua'], []): ESC_DE.setdefault(u['lengua'], []).append(u['escritura'])
LEN_DE_ESC = {}
for lid, es in ESC_DE.items():
    for x in es: LEN_DE_ESC.setdefault(x, []).append(lid)
TIPO_ESC = {'logografica': 'logográfica', 'silabario': 'silabario', 'abyad': 'abyad (solo consonantes)', 'abugida': 'abugida (consonante con su vocal)',
            'alfabeto': 'alfabeto', 'mixta': 'mixta (signos de palabra y de sonido)', 'no_descifrada': 'no descifrada'}
def esc_link(x, rel): return '<a href="%slenguas/escrituras/#%s">%s</a>' % (rel, x, E(ESCI[x]['nombre']))

for l in LCAT['lenguas']:
    lid = l['id']; ruta = 'lenguas/%s/' % lid; rel = '../../'
    gc = l.get('externos', {}).get('glottolog'); iso = l.get('externos', {}).get('iso639_3')
    cad = cadena(l)
    kick = 'El mundo en lenguajes · %s' % NIVEL.get(l['nivel'], '').lower()
    dl = '<dt>Tipo</dt><dd>%s</dd>' % NIVEL.get(l['nivel'], l['nivel'])
    if l.get('modalidad') == 'senas': dl += '<dt>Modalidad</dt><dd>Lengua de señas (<a href="%sdocs/lenguas/senas.md">método</a>)</dd>' % ('https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/')
    if l.get('endonimo'): dl += '<dt>Nombre propio</dt><dd>%s</dd>' % E(l['endonimo'] if isinstance(l['endonimo'], str) else ' · '.join(l['endonimo']))
    if l.get('alias'): dl += '<dt>Otros nombres</dt><dd>%s</dd>' % E(', '.join(l['alias']))
    if cad: dl += '<dt>Clasificación</dt><dd>%s</dd>' % ' › '.join('<a href="%slenguas/%s/">%s</a>' % (rel, x['id'], E(x['nombre'])) for x in cad)
    if gc: dl += '<dt>Glottolog</dt><dd><a href="https://glottolog.org/resource/languoid/id/%s">%s</a>%s</dd>' % (gc, gc, (' · ' + E(AN[AHOJA[gc]][1])) if gc in AHOJA else (' · ' + E(AN[GC_NODO[gc]][1])) if gc in GC_NODO else '')
    if iso: dl += '<dt>ISO 639-3</dt><dd>%s</dd>' % E(iso)
    if gc in AHOJA:
        x = AN[AHOJA[gc]]
        if x[4]: dl += '<dt>Estado según Glottolog</dt><dd>%s</dd>' % E(ARB['aes'][str(x[4])])
        dl += '<dt>En el mapa de lenguas habladas</dt><dd><a href="%s%s">%s</a></dd>' % (rel, url_gc(gc), E(AREGN[AREG[x[3]]]))
    if gc in GC_NODO: dl += '<dt>Lenguas de Glottolog en este grupo</dt><dd>%d</dd>' % _cnt[GC_NODO[gc]]
    if gc in HABL['H']: dl += '<dt>Hablantes</dt><dd>%s <small>según Wikidata</small></dd>' % E(hablantes_txt(HABL['H'][gc]))
    usados = set(l.get('clasificacion', {}).get('fuentes', []))
    h = ''
    if l.get('estados'):
        h += '<h2>Vida de la lengua</h2><ol class="resps">%s</ol>' % ''.join('<li><b>%s</b>, %s.%s <small>Fuentes: %s.</small></li>' % (
            ESTADO.get(e['estado'], e['estado']), E(intervalo(e['intervalo'])), (' ' + E(e['nota'])) if e.get('nota') else '', fu_corta(e['fuentes'])) for e in l['estados'])
        for e in l['estados']: usados.update(e['fuentes'])
    us = sorted(USOS_DE.get(lid, []), key=lambda u: inicio(u['intervalo']))
    if us:
        h += '<h2>Usos documentados</h2><div class="tabla"><table><thead><tr><th>Fecha</th><th>Uso</th><th>Quién y dónde</th><th>Qué se sabe</th></tr></thead><tbody>%s</tbody></table></div>' % ''.join(
            '<tr><td>%s</td><td>%s<br><small>%s · %s</small></td><td>%s<br><small>%s</small></td><td>%s <small>Fuentes: %s.</small></td></tr>' % (
                E(intervalo(u['intervalo'])), E(FUNCION.get(u['funcion'], u['funcion'])), E(EVIDENCIA.get(u['evidencia'], u['evidencia'])), CERTEZA.get(u['certeza'], ''),
                E(u['comunidad']), E(lugar_txt(u.get('lugar'))), E(u.get('nota', '')), fu_corta(u['fuentes'])) for u in us)
        for u in us: usados.update(u['fuentes'])
    rs = REL_DE.get(lid, [])
    if rs:
        h += '<h2>Relaciones con otras lenguas</h2><ul>%s</ul>' % ''.join('<li><b>%s</b>: <a href="%slenguas/%s/">%s</a> → <a href="%slenguas/%s/">%s</a>, %s. %s <small>(%s; fuentes: %s)</small></li>' % (
            RELACION.get(r['tipo'], r['tipo']), rel, r['origen'], E(LI[r['origen']]['nombre']), rel, r['destino'], E(LI[r['destino']]['nombre']), E(intervalo(r['intervalo'])),
            E(r.get('justificacion', '')), CERTEZA.get(r['certeza'], ''), fu_corta(r['fuentes'])) for r in rs)
        for r in rs: usados.update(r['fuentes'])
    ts = TES_DE.get(lid, [])
    if ts:
        h += '<h2>Testimonios</h2><ul>%s</ul>' % ''.join('<li>%s, %s; %s. <small>Fuentes: %s.</small></li>' % (E(t['descripcion']), E(intervalo(t['fecha'])), E(t['soporte']), fu_corta(t['fuentes'])) for t in ts)
        for t in ts: usados.update(t['fuentes'])
    es_ = ESC_DE.get(lid, [])
    if es_:
        h += '<h2>Escritura</h2><ul>%s</ul>' % ''.join('<li>%s: %s, %s. <small>Fuentes: %s.</small></li>' % (esc_link(x, rel), E(TIPO_ESC[ESCI[x]['tipo']]), E(intervalo(ESCI[x]['intervalo'])), fu_corta(ESCI[x]['fuentes'])) for x in es_)
        for x in es_: usados.update(ESCI[x]['fuentes'])
    mg = [v for t, v in LEN_ENL.get(lid, []) if t == 'mapa' and v in MG]
    if mg: h += '<h2>En el mapa del mundo</h2><p class="nota">Pueblos, reinos y acontecimientos de «El mundo en el tiempo» donde se habló o se escribió esta lengua. Cada enlace abre el mapa general en ese lugar y su época.</p><ul class="cols">%s</ul>' % ''.join(
        '<li><a href="%s">%s</a></li>' % (url_mundo(v, rel), mundo_txt(v)) for v in sorted(mg, key=lambda v: MG[v][1]))
    mo = [v for t, v in LEN_ENL.get(lid, []) if t == 'moderno' and v in MODI]
    if mo: h += '<h2>En el mundo moderno</h2><p class="nota">Territorios y hechos del capítulo «El mundo moderno» (de 1760 a hoy) ligados a esta lengua. Cada enlace abre ese mapa en su fecha.</p><ul class="cols">%s</ul>' % ''.join(
        '<li><a href="%s">%s</a> <small>%s</small></li>' % (url_moderno(v, rel), E(MODI[v]['nombre']), E(fechas_mod(MODI[v]))) for v in sorted(mo, key=lambda v: MODI[v]['desde']))
    if l.get('pendiente_atlas'):
        h += '<h2>Pendiente en el atlas</h2><p>El mapa general todavía no muestra la cultura de esta lengua. Queda anotado para incluirla: %s.</p>' % E('; '.join(l['pendiente_atlas']))
    hj = HIJOS.get(lid, [])
    if hj: h += '<h2>%s</h2><ul class="cols">%s</ul>' % ('Ramas y lenguas en el capítulo' if l['nivel'] in ('familia', 'rama') else 'Variedades', li_lenguas(hj, rel))
    # el resto del atlas
    fis = [v for t, v in LEN_ENL.get(lid, []) if t == 'ficha' and v in FICHAS]
    obs = list(dict.fromkeys([v for t, v in LEN_ENL.get(lid, []) if t == 'obra' and url_obra(v)] + [k for k in OBRAS_DE_LENGUA.get(('c', lid), []) if url_obra(k)]))
    fus = list(dict.fromkeys([v for t, v in LEN_ENL.get(lid, []) if t == 'fuente' and v in SI] + FUENTES_DE_LENGUA.get(('c', lid), [])))
    escs = [v for t, v in LEN_ENL.get(lid, []) if t == 'escuela' and v in SE]
    cams = [v for t, v in LEN_ENL.get(lid, []) if t == 'camino' and v in _SK]
    if fis: h += '<h2>En las fichas</h2><ul class="cols">%s</ul>' % ''.join('<li><a href="%sfichas/%s/">%s</a></li>' % (rel, SF[f], E(FICHAS[f]['n'])) for f in fis)
    if obs: h += '<h2>Textos de la Biblioteca</h2><ul class="cols">%s</ul>' % ''.join('<li><a href="%s%s">%s</a></li>' % (rel, url_obra(k), E(nombre_obra(k))) for k in obs)
    if fus: h += '<h2>Fuentes del atlas en esta lengua</h2><p class="nota">Según la lengua que declara la ficha de cada fuente.</p><ul class="cols">%s</ul>' % ''.join('<li><a href="%sfuentes/%s/">%s</a> <small>%s</small></li>' % (rel, SS[f], E(SI[f]['n']), E(cuando(SI[f]))) for f in sorted(fus, key=lambda f: SI[f]['a']))
    if escs: h += '<h2>Historia del pensamiento</h2><ul>%s</ul>' % ''.join('<li><a href="%spensamiento/%s/">%s</a></li>' % (rel, SE[e], E(EI[e]['n'])) for e in escs)
    if cams: h += '<h2>Caminos</h2><ul>%s</ul>' % ''.join('<li><a href="%scaminos/%s/">%s</a></li>' % (rel, _SK[c], E(_CI[c]['t'])) for c in cams)
    usados.discard('glottolog')
    bib = '<h2>Fuentes de esta página</h2><ul class="bib">%s</ul>' % ''.join('<li>%s</li>' % lfu(f, rel) for f in sorted((f for f in usados if f in LFU), key=lambda f: (LFU[f]['autoria'], f))) if usados else ''
    resp = l.get('nota') or ('%s de la clasificación del capítulo «El mundo en lenguajes».' % NIVEL.get(l['nivel'], 'Registro'))
    cuerpo = f'''<article><p class="kick">{kick}</p><h1>{E(l['nombre'])}</h1><p class="resp">{E(resp)}</p><dl class="ficha">{dl}</dl>{h}{bib}
<p class="nota">Clasificación: {E(l.get('clasificacion', {}).get('version', 'Glottolog 5.4'))}. Cada dato lleva su fuente; nada de esta página está revisado todavía por especialistas.</p></article>'''
    desc = recorta('%s (%s). %s' % (l['nombre'], NIVEL.get(l['nivel'], ''), resp))
    sobre = {'@type': 'Language', 'name': l['nombre']}
    if iso: sobre['alternateName'] = iso
    if gc: sobre['sameAs'] = 'https://glottolog.org/resource/languoid/id/' + gc
    pagina(ruta, l['nombre'] + ': historia y usos de la lengua' if l['nivel'] in ('lengua', 'sin_clasificar') else l['nombre'] + ': lenguas del capítulo', desc, cuerpo,
           [articulo(l['nombre'], desc, ruta, sobre)], [('El mundo en lenguajes', 'lenguas/')] + [(x['nombre'], 'lenguas/%s/' % x['id']) for x in cad] + [(l['nombre'], ruta)], '0.6',
           abrir=('#lenguas', 'Abrir el capítulo interactivo'))

# las escrituras del catálogo: una página con todas, cada una con su ancla
def _esc_ord(x): i = ESCI[x]['intervalo']; return (i['desde'] if 'desde' in i else 99999, x)
_hijos_esc = {}
for x in LCAT['escrituras']:
    if x.get('deriva_de'): _hijos_esc.setdefault(x['deriva_de'], []).append(x['id'])
def _arbol_esc(ids):
    return '<ul>%s</ul>' % ''.join('<li><a href="#%s">%s</a>%s</li>' % (i, E(ESCI[i]['nombre']), _arbol_esc(sorted(_hijos_esc[i], key=_esc_ord)) if i in _hijos_esc else '') for i in ids)
_usadas = set(); _secs = ''
for x in sorted(ESCI, key=_esc_ord):
    r = ESCI[x]; rel = '../../'
    dl = '<dt>Tipo</dt><dd>%s</dd><dt>Fechas</dt><dd>%s</dd>' % (E(TIPO_ESC[r['tipo']]), E(intervalo(r['intervalo'])))
    if r.get('deriva_de'): dl += '<dt>Deriva de</dt><dd><a href="#%s">%s</a></dd>' % (r['deriva_de'], E(ESCI[r['deriva_de']]['nombre']))
    if x in _hijos_esc: dl += '<dt>De ella derivan</dt><dd>%s</dd>' % ', '.join('<a href="#%s">%s</a>' % (h_, E(ESCI[h_]['nombre'])) for h_ in sorted(_hijos_esc[x], key=_esc_ord))
    ls = LEN_DE_ESC.get(x, [])
    if ls: dl += '<dt>Lenguas del capítulo</dt><dd>%s</dd>' % ', '.join('<a href="%slenguas/%s/">%s</a>' % (rel, i, E(LI[i]['nombre'])) for i in ls)
    mg = [e[5:] for e in r.get('enlaces', []) if e.startswith('mapa:') and e[5:] in MG]
    if mg: dl += '<dt>En el mapa del mundo</dt><dd>%s</dd>' % ', '.join('<a href="%s">%s</a>' % (url_mundo(v, rel), mundo_txt(v)) for v in mg)
    if r.get('area_mapa'): dl += '<dt>En el mapa de lenguas</dt><dd><a href="%s#lenguas?a=%d">su área, en el capítulo interactivo</a></dd>' % (rel, r['intervalo'].get('desde', 0) if 'desde' in r['intervalo'] else 0)
    _usadas.update(r['fuentes'])
    _secs += '<section id="%s"><h2>%s</h2><p>%s</p><dl class="ficha">%s</dl><p class="nota">Fuentes: %s.</p></section>' % (x, E(r['nombre']), E(r.get('nota', '')), dl, fu_corta(r['fuentes']))
_raiz_esc = sorted([x for x in ESCI if not ESCI[x].get('deriva_de')], key=_esc_ord)
desc = 'Las %d escrituras del capítulo «El mundo en lenguajes»: de qué escritura deriva cada una, desde cuándo se usa, qué lenguas anota y con qué fuentes.' % len(ESCI)
cuerpo = ('<article><p class="kick">El mundo en lenguajes · escrituras</p><h1>Las escrituras del mundo</h1><p class="resp">%s Una escritura no es una lengua: el cuneiforme sirvió a lenguas sin parentesco entre sí y una misma lengua puede escribirse de varias maneras.</p>'
          '<p class="nota">Fechas y datos según el estándar Unicode 16.0 (sus capítulos describen la historia de cada escritura) y las fuentes que se indican en cada caso. Cuando una fuente no fecha el comienzo o el final, se dice; no se completa con otras sin citarlas.</p>'
          '<h2>Árbol de derivación</h2><p>Qué escritura nace de cuál, según las fuentes. Las que no derivan de otra del catálogo encabezan su rama.</p><div class="arbcat">%s</div>%s'
          '<h2>Fuentes de esta página</h2><ul class="bib">%s</ul></article>') % (
    E(desc), _arbol_esc(_raiz_esc), _secs, ''.join('<li>%s</li>' % lfu(f, '../../') for f in sorted(_usadas, key=lambda f: (LFU[f]['autoria'], f))))
pagina('lenguas/escrituras/', 'Las escrituras del mundo: derivación, fechas y lenguas', desc, cuerpo,
       [articulo('Las escrituras del mundo', desc, 'lenguas/escrituras/', {'@type': 'Thing', 'name': 'Sistemas de escritura'})],
       [('El mundo en lenguajes', 'lenguas/'), ('Escrituras', 'lenguas/escrituras/')], '0.6', abrir=('#lenguas', 'Ver las escrituras en el mapa del capítulo'))

# ---- El mundo moderno: la página del capítulo ----
PROXIMAS = ['Los dos temas transversales anunciados en el cierre, la historia de las matemáticas y el dinero, ya tienen su sección.']
_secs = ''; _usadas = set()
for c in MODD['capas']:
    xs = sorted([x for x in MODD['elementos'] if x['capa'] == c['id']], key=lambda x: (x['desde'], x['id']))
    li = ''
    for x in xs:
        _usadas.update(x['fuentes'])
        lg = [v[7:] for v in x.get('enlaces', []) if v.startswith('lengua:') and v[7:] in LI]
        mp = [v[5:] for v in x.get('enlaces', []) if v.startswith('mapa:') and v[5:] in MGA]
        li += ('<li id="%s"><b>%s</b> <small>· %s · %s · %s</small><br>%s <a href="%s">Ver en el mapa</a>.%s%s <small>Fuentes: %s.</small></li>' % (
            x['id'], E(x['nombre']), E(fechas_mod(x)), TIPO_M[x['tipo']], CERT_M[x['certeza']], E(x['nota']), url_moderno(x['id'], '../'),
            (' Lenguas: %s.' % ', '.join('<a href="../lenguas/%s/">%s</a>' % (i, E(LI[i]['nombre'])) for i in lg)) if lg else '',
            (' En «El mundo en el tiempo»: %s.' % ', '.join('<a href="../#mundo?a=%d&amp;s=%s">%s</a> <small>(%s)</small>' % (MGA[i][1], i, E(MGA[i][0]), E(yr(MGA[i][1]))) for i in mp)) if mp else '',
            mfu_corta(x['fuentes'])))
    _secs += '<section id="capa-%s"><h2>%s</h2><p>%s</p><ul class="lista">%s</ul></section>' % (c['id'], E(c['nombre']), E(c['descripcion']), li)
# el cierre del capítulo se escribe una sola vez, en index.html; se copia aquí
_ci = re.search(r'<div class="mdci" id="mdCierre">(.*?)</ol></div>', open(os.path.join(RAIZ, 'atlas', 'index.html'), encoding='utf-8').read(), re.S)
if not _ci: sys.exit('generar.py: falta el cierre del mundo moderno (id="mdCierre") en index.html')
_cierre = ('<section id="cierre">' + _ci.group(1).replace('<h3>', '<h2>').replace('</h3>', '</h2>').replace('<h4>', '<h3>').replace('</h4>', '</h3>')
           .replace('href="#', 'href="../#') + '</ol></section>').replace('%', '%%')
desc = 'El mundo moderno, de la máquina de vapor a hoy: un mapa por capas con %d registros (hechos, períodos e independencias), cada uno con su lugar, su grado de certeza y sus fuentes.' % len(MODI)
cuerpo = ('<article><p class="kick">Capítulo nuevo · en construcción</p><h1>El mundo moderno</h1><p class="resp">%s</p>'
          '<p><strong>Hasta ahora hemos hablado del surgimiento de las cosas. A partir de ahora vienen las consecuencias.</strong> El atlas mira a cómo nació lo que somos; este capítulo, su epílogo, al mundo que resulta de ello.</p>'
          '<p>Desde la Revolución industrial los acontecimientos se multiplican y la documentación también: por eso esta etapa tiene su propio mapa, separado de «El mundo en el tiempo», que llega a 1850. Los dos se solapan entre 1760 y 1850. El mapa nuevo se organiza por capas que se pueden encender y apagar; esta página las reúne todas, en orden cronológico.</p>'
          '<p>La línea del tiempo se divide en cuatro etapas: %s.</p><p>De fondo, el mapa dibuja las fronteras políticas aproximadas de cada época (de 1783 a 2010), tomadas del proyecto abierto <a href="https://github.com/aourednik/historical-basemaps">historical-basemaps</a> de André Ourednik (GPL-3.0), con los nombres traducidos al español por el proyecto; su autor pide cotejarlas con otras fuentes.</p><p><a href="../#moderno">Abrir el mapa interactivo</a></p>%s'
          + _cierre +
          '<h2>Próximas capas</h2><ul>%s</ul>'
          '<h2>Fuentes de esta página</h2><ul class="bib">%s</ul></article>') % (
    E(desc), '; '.join('%s (%s–%s)' % (E(r['nombre']), r['desde'], 'hoy' if r['hasta'] == 2026 else r['hasta']) for r in MODD.get('eras', [])), _secs, ''.join('<li>%s</li>' % E(t) for t in PROXIMAS), ''.join('<li>%s</li>' % mfu(f, '../') for f in sorted(_usadas, key=lambda f: (MFU[f]['autoria'], f))))
pagina('moderno/', 'El mundo moderno: de la máquina de vapor a hoy', desc, cuerpo,
       [articulo('El mundo moderno', desc, 'moderno/')], [('El mundo moderno', 'moderno/')], '0.7', abrir=('#moderno', 'Abrir el mapa interactivo'))

# ---- la tabla de países del mundo moderno (World Factbook) ----
PAD = jl('datos/moderno/paises.json')
PATD = jl('datos/moderno/patrimonio.json')
def _flag(i): return ''.join(chr(127397 + ord(c)) for c in i) if re.fullmatch(r'[A-Z]{2}', i or '') else ''
_pl = ''
for p in PAD['paises']:
    ind = p.get('independencia')
    t = (E(ind['nombre']) + ': ' + E(fecha_es(ind['desde'])) + ('. <a href="%s">Ver en el mapa</a>' % url_moderno(ind['id'], '../../') if ind['id'] in MODI else '') + '.') if ind else 'Independiente desde antes de 1760.'
    h = p.get('himno') or {}; pt = p.get('patrimonio') or {}
    rasgos = (('<dt>Símbolos nacionales</dt><dd>%s</dd>' % E(p['simbolos']) if p.get('simbolos') else '') + ('<dt>Colores nacionales</dt><dd>%s</dd>' % E(p['colores']) if p.get('colores') else '')
              + ('<dt>Himno</dt><dd>%s%s%s</dd>' % (E(h['titulo']), ' <small>(letra/música: %s)</small>' % E(h['autores']) if h.get('autores') else '', '. %s.' % E(h['historia'][:1].upper() + h['historia'][1:]) if h.get('historia') else '') if h.get('titulo') else '')
              + ('<dt>Sitios del Patrimonio Mundial</dt><dd>%s%s%s</dd>' % ('Ninguno' if pt['total'] == '0' else E(pt['total']),
                 ('. ' + '; '.join(('<span lang="en">%s</span>' if z.get('en') else '%s') % E(z['nombre']) + ' (%d%s)' % (z['anio'], ', en peligro' if z.get('peligro') else '') for z in pt['sitios'])) if pt['sitios'] else '',
                 '. ' + E(pt['nota']) if pt.get('nota') else '') if pt else ''))
    _pl += ('<section id="%s"><h2>%s %s</h2><p>%s</p><dl class="ddl"><dt>Capital</dt><dd>%s</dd><dt>Población</dt><dd>%s</dd><dt>Idiomas</dt><dd>%s</dd><dt>Religiones</dt><dd>%s</dd>%s'
            '<dt>Bandera</dt><dd%s>%s</dd><dt>Historia</dt><dd%s>%s</dd></dl></section>') % (p['id'], _flag(p['iso2']), E(p['nombre']), t, E(p['capital']), E(p['poblacion']), E(p['idiomas']), E(p['religiones']), rasgos,
            '' if 'bandera' in p.get('traducido', []) else ' lang="en"', E(p['bandera']), '' if 'historia' in p.get('traducido', []) else ' lang="en"', E(p['historia']))
_PN = {p['id']: p['nombre'] for p in PAD['paises']}
_pl += '<h2 id="desaparecidos">Estados desaparecidos</h2><p>Estados que existieron entre 1760 y hoy y ya no existen, con los países actuales que ocupan su territorio.</p>'
for x in MODD.get('estados', []):
    _pl += ('<section id="x-%s"><h3>⌛ %s</h3><p><b>%s – %s</b>%s</p><p>%s</p><p>Estados de hoy en su territorio: %s.</p><p class="nota">Fuentes: %s.</p></section>') % (
        x['id'], E(x['nombre']), 'antes de 1760' if x.get('antes_de_1760') else E(fecha_es(x['desde'])), E(fecha_es(x['hasta'])), ' (fechas discutidas)' if x['certeza'] == 'd' else '', E(x['nota']),
        ', '.join('<a href="#%s">%s</a>' % (c, E(_PN[c])) for c in x['sucesores'] if c in _PN) or 'no consta', mfu_corta(x['fuentes']))
_pdesc = 'Los %d países del mundo moderno (capital, idiomas, religiones, rasgos culturales, población, bandera, síntesis histórica e independencia, con datos del World Factbook de la CIA, además de sus sitios del Patrimonio Mundial según la UNESCO) y %d Estados desaparecidos desde 1760.' % (len(PAD['paises']), len(MODD.get('estados', [])))
pagina('moderno/paises/', 'Los países del mundo moderno', 'Los %d países del mundo moderno con capital, idiomas, religiones, población, historia e independencia, además de %d Estados desaparecidos desde 1760.' % (len(PAD['paises']), len(MODD.get('estados', []))),
       ('<article><p class="kick">El mundo moderno · tabla de países</p><h1>Los países</h1><p class="resp">%s</p><p>Los datos vienen del World Factbook de la CIA (dominio público), en su copia abierta <a href="https://github.com/factbook/factbook.json">factbook.json</a>; la capital, los idiomas, las religiones y los rasgos culturales (símbolos, colores e himno) van traducidos por el proyecto; la síntesis histórica y la descripción de la bandera también, por regiones, de la 0.9.12 a la 0.9.17; los sitios del Patrimonio Mundial vienen de la lista de la UNESCO (<a href="https://data.unesco.org/explore/dataset/whc001/">datos abiertos</a>, CC BY-SA 4.0, al ' + E(fecha_es(PATD['fuente']['datos_al'])) + '), con sus nombres oficiales en español, ordenados por año de inscripción; ' + str(sum(1 for z in PATD['sitios'] if not z['es'])) + ' que la UNESCO solo nombra en inglés quedan en inglés; ' + str(sum(1 for z in PATD['sitios'] if z.get('corregido'))) + ' erratas tipográficas de sus nombres están corregidas y marcadas en los datos. Las erratas del Factbook y los hechos que no recoge se señalan en notas del proyecto, reunidas en <a href="avisos/">erratas y hechos que la fuente no recoge</a>. La síntesis histórica es la del Factbook, publicación del gobierno de los Estados Unidos: sus juicios y su selección de hechos son los de la fuente, no del proyecto. En el <a href="../../#moderno">mapa interactivo</a> la tabla se filtra por año y se conecta con el mapa.</p><p>%s</p>%s</article>') % (
           E(_pdesc), ' · '.join('<a href="#%s">%s</a>' % (p['id'], E(p['nombre'])) for p in PAD['paises']), _pl),
       [articulo('Los países del mundo moderno', _pdesc, 'moderno/paises/')], [('El mundo moderno', 'moderno/'), ('Los países', 'moderno/paises/')], '0.5', abrir=('#moderno', 'Abrir el mapa interactivo'))

# ---- Temas transversales con gráfico de hitos (datos/matematicas.json, datos/dinero.json) ----
# Los dos comparten esquema: zonas, hitos, vínculos (transmisión, paralelo, debate), ramas o formas, fuentes.
TIPO_V = {'transmision': 'Transmisión documentada', 'paralelo': 'Paralelo sin contacto probado', 'debate': 'Se discute'}
def tm_fecha(h): return yr(h['a']) if h.get('b') in (None, h['a']) else '%s–%s' % (yr(h['a']), yr(h['b']))
MATI = {h['id']: h for h in jl('datos/matematicas.json')['hitos']}
def tema_pagina(T, ruta, sec, titulo, intro, desc, rtit, rintro, rsal, rlbl, pag=''):  # pag: página del gráfico interactivo ('' es la portada)
    TZ = {z['id']: z for z in T['zonas']}; TH = {h['id']: h for h in T['hitos']}; TF = {f['id']: f for f in T['fuentes']}; TR = {r['id']: r for r in T.get('ramas', [])}
    def tfu(fid):
        f = TF[fid]; an = f['anio'] if isinstance(f['anio'], int) else 's. f.'
        return '%s, «%s», %s. <a href="%s">Enlace</a>' % (E(f['autoria']), E(f['titulo']), an, E(f['enlace']))
    secs = ''
    for z in T['zonas']:
        hs = sorted([h for h in T['hitos'] if h['z'] == z['id']], key=lambda h: (h['a'], h['id']))
        if not hs: continue
        li = ''
        for h in hs:
            vs = [v for v in T['vinculos'] if h['id'] in v['h']]
            rs = [r for r in T.get('ramas', []) if h['id'] in r['h']]
            mp = [m for m in h.get('mapa', []) if m in MGA]
            md = [m for m in h.get('moderno', []) if m in MODI]
            mt = [m for m in h.get('mat', []) if m in MATI]
            li += ('<li id="%s"><b>%s</b> <small>· %s · %s</small><br>%s%s%s%s <small>Fuentes: %s.</small> <a href="../%s#%s?h=%s">Ver en el gráfico</a>.</li>' % (
                h['id'], E(h['t']), E(tm_fecha(h)), CERT_M[h['c']], E(h['tx']),
                ((' Vínculos: %s.' % ', '.join('<a href="#v-%s">%s</a>' % (v['id'], E(v['t'])) for v in vs)) if vs else '') + ((' %s: %s.' % (rlbl, ', '.join('<a href="#r-%s">%s</a>' % (r['id'], E(r['n'])) for r in rs))) if rs else ''),
                (' En «El mundo en el tiempo»: %s.' % ', '.join('<a href="../#mundo?a=%d&amp;s=%s">%s</a>' % (MGA[m][1], m, E(MGA[m][0])) for m in mp)) if mp else '',
                ((' En «El mundo moderno»: %s.' % ', '.join('<a href="%s">%s</a>' % (url_moderno(m, '../'), E(MODI[m]['nombre'])) for m in md)) if md else '') + ((' En «Historia de las matemáticas»: %s.' % ', '.join('<a href="../matematicas/#%s">%s</a>' % (m, E(MATI[m]['t'])) for m in mt)) if mt else ''),
                ', '.join(E(TF[f]['titulo']) for f in h['fu']), pag, sec, h['id']))
        secs += '<section><h2>%s</h2><ul class="lista">%s</ul></section>' % (E(z['n']), li)
    vs = ''.join('<li id="v-%s"><b>%s</b> <small>· %s</small><br>%s Hitos: %s.</li>' % (v['id'], E(v['t']), TIPO_V[v['tipo']], E(v['tx']), ', '.join('<a href="#%s">%s</a>' % (i, E(TH[i]['t'])) for i in v['h'])) for v in T['vinculos'])
    def rh(i): return set(TR[i]['h']).union(*[rh(x['id']) for x in T['ramas'] if x.get('de') == i])
    rsec = ''
    for r in [x for x in T.get('ramas', []) if not x.get('de')]:
        for x in [r] + [y for y in T['ramas'] if y.get('de') == r['id']]:
            hs = sorted(rh(x['id']), key=lambda i: (TH[i]['a'], i))
            rsec += '<li id="r-%s"><b>%s%s</b><br>%s%s%s%s <small>Fuentes: %s.</small></li>' % (x['id'], ('%s › ' % E(TR[x['de']]['n'])) if x.get('de') else '', E(x['n']), ('<i>En pocas palabras:</i> %s<br>' % E(x['facil'])) if x.get('facil') else '', E(x['tx']),
                (' %s: %s.' % (rsal, ', '.join(E(t) for t in x.get('sub', [])))) if x.get('sub') else '',
                (' Hitos: %s.' % ', '.join('<a href="#%s">%s</a>' % (i, E(TH[i]['t'])) for i in hs)) if hs else '', ', '.join(E(TF[f]['titulo']) for f in x['fu']))
    psec = ''.join('<li id="p-%s"><b>%s</b> <small>· %s · %s</small><br>%s Hitos: %s. <small>Fuentes: %s.</small></li>' % (
        x['id'], E(x['n']), E(TZ[x['z']]['n']), E(x['cuando']), E(x['tx']), ', '.join('<a href="#%s">%s</a>' % (i, E(TH[i]['t'])) for i in x['h']), ', '.join(E(TF[f]['titulo']) for f in x['fu'])) for x in T.get('personas', []))
    pagina(ruta, titulo, recorta(desc),
           ('<article><p class="kick">Tema transversal</p><h1>%s</h1><p class="resp">%s</p><p>%s</p>%s'
            '<section><h2>Transmisiones, paralelos y debates</h2><ul class="lista">%s</ul></section>'
            '<section id="ramas"><h2>%s</h2><p>%s</p><ul class="lista">%s</ul></section>'
            + ('<section id="protagonistas"><h2>Protagonistas</h2><p>Cada ficha resume en una línea los hitos de una persona y usa sus mismas fuentes.</p><ul class="lista">%s</ul></section>' % psec if psec else '') +
            '<h2>Fuentes de esta página</h2><ul class="bib">%s</ul></article>') % (
               E(titulo), E(desc), intro, secs, vs, E(rtit), rintro, rsec, ''.join('<li>%s</li>' % tfu(f['id']) for f in sorted(T['fuentes'], key=lambda f: (f['autoria'], f['titulo'])))),
           [articulo(titulo, desc, ruta, {'@type': 'Thing', 'name': titulo})],
           [(titulo, ruta)], '0.7', abrir=(pag + '#' + sec, 'Abrir el gráfico interactivo'))
MAT = jl('datos/matematicas.json')
_mdesc = 'Historia de las matemáticas, tema transversal del atlas: %d hitos de %d zonas del mundo, con fecha, grado de certeza y fuentes; %d vínculos entre tradiciones (transmisiones, paralelos y debates) y %d ramas con su historia y lo que sale de cada una.' % (len(MAT['hitos']), len({h['z'] for h in MAT['hitos']}), len(MAT['vinculos']), len(MAT.get('ramas', [])))
tema_pagina(MAT, 'matematicas/', 'matematicas', 'Historia de las matemáticas',
            'Cómo contó, midió y demostró cada cultura, qué tomó de las demás y dónde los parecidos son solo parecidos. Un parecido no es una influencia: cuando las fuentes no documentan un contacto, el vínculo se presenta como paralelo; cuando lo discuten, se dice. Cubre cuatro épocas, de la Antigüedad a las redes neuronales.',
            _mdesc, 'Las ramas de las matemáticas', 'Qué estudia cada rama, de dónde viene, qué ramas salen de ella y qué hitos la anuncian. Las grandes ramas siguen la división habitual de las enciclopedias; la clasificación internacional (MSC 2020) distingue más de sesenta áreas.', 'De ella salen', 'Ramas')
DIN = jl('datos/dinero.json')
_ddesc = 'El dinero, tema transversal del atlas: %d hitos de %d zonas del mundo, de las cuentas de los templos a las criptomonedas, con fecha, grado de certeza y fuentes; %d vínculos entre tradiciones y %d formas del dinero con su historia.' % (len(DIN['hitos']), len({h['z'] for h in DIN['hitos']}), len(DIN['vinculos']), len(DIN.get('ramas', [])))
tema_pagina(DIN, 'dinero/', 'dinero', 'El dinero',
            'Qué usaron las sociedades para pagar, prestar y deber, quién lo emitía y en qué se confiaba. No es un capítulo sino un tema transversal: atraviesa los templos, los imperios, los bancos y las redes. Un parecido no es una influencia: cuando las fuentes no documentan un contacto, el vínculo se presenta como paralelo; cuando lo discuten, se dice.',
            _ddesc, 'Las formas del dinero', 'De la mercancía a la moneda, el papel, el banco y los registros digitales: qué es cada forma, de dónde viene y qué hitos la anuncian.', 'Variantes', 'Formas')

MUS = jl('datos/musica.json')
_udesc = 'Historia de la música, primer capítulo de la Fase II del atlas: %d hitos de %d zonas del mundo, de las flautas de la Edad del Hielo a la música por computadora, con fecha, grado de certeza y fuentes; %d vínculos entre tradiciones y las %d familias de instrumentos.' % (len(MUS['hitos']), len({h['z'] for h in MUS['hitos']}), len(MUS['vinculos']), len(MUS.get('ramas', [])))
tema_pagina(MUS, 'musica/', 'musica', 'Historia de la música',
            'Para qué hicieron música las sociedades, con qué instrumentos, cómo la afinaron, la escribieron y la grabaron. Un parecido no es una influencia: cuando las fuentes no documentan un contacto, el vínculo se presenta como paralelo; cuando lo discuten, se dice. Es el primer capítulo de <a href="../artes/">Las artes</a>, la Fase II del atlas.',
            _udesc, 'Las familias de instrumentos', 'La clasificación de Hornbostel y Sachs (1914, con la familia de los electrófonos añadida en 1940) ordena los instrumentos por lo que vibra.', 'Tipos', 'Familias', pag='artes/')
ART = jl('datos/arte.json')
_adesc = 'Historia del arte, segundo capítulo de la Fase II del atlas: %d hitos de %d zonas del mundo, del primer dibujo con ocre a los retratos generados por redes neuronales, con fecha, grado de certeza y fuentes; %d vínculos entre tradiciones y %d técnicas con su historia.' % (len(ART['hitos']), len({h['z'] for h in ART['hitos']}), len(ART['vinculos']), len(ART.get('ramas', [])))
tema_pagina(ART, 'arte/', 'arte', 'Historia del arte',
            'Qué imágenes y objetos hicieron las sociedades, con qué técnicas y para qué. Un parecido no es una influencia: cuando las fuentes no documentan un contacto, el vínculo se presenta como paralelo; cuando lo discuten, se dice. Las obras se ven en las fuentes enlazadas. Es el segundo capítulo de <a href="../artes/">Las artes</a>, la Fase II del atlas.',
            _adesc, 'Las técnicas', 'Ocho grandes maneras de hacer imágenes y objetos: pintura, dibujo y grabado, escultura, artes decorativas, caligrafía, fotografía, cine y arte digital y generativo.', 'Tipos', 'Técnicas', pag='artes/')
ARQ = jl('datos/arquitectura.json')
_qdesc = 'Historia de la arquitectura, tercer capítulo de la Fase II del atlas: %d hitos de %d zonas del mundo, de Göbekli Tepe a los edificios calculados por computadora, con fecha, grado de certeza y fuentes; %d vínculos entre tradiciones y %d tipos de arquitectura con su historia.' % (len(ARQ['hitos']), len({h['z'] for h in ARQ['hitos']}), len(ARQ['vinculos']), len(ARQ.get('ramas', [])))
tema_pagina(ARQ, 'arquitectura/', 'arquitectura', 'Historia de la arquitectura',
            'Qué construyeron las sociedades, con qué materiales y para qué: para vivir, para los dioses y los muertos, para defenderse, para mover el agua, para gobernar. Un parecido no es una influencia: cuando las fuentes no documentan un contacto, el vínculo se presenta como paralelo; cuando lo discuten, se dice. Los edificios se ven en las fuentes enlazadas. Es el tercer capítulo de <a href="../artes/">Las artes</a>, la Fase II del atlas.',
            _qdesc, 'Los tipos de arquitectura', 'Ocho grandes familias de edificios: vivienda, religiosa y funeraria, fortificación, infraestructuras, urbanismo, palacios y poder, industrial y de ingeniería, moderna y sostenible.', 'Tipos', 'Tipos', pag='artes/')
LIT = jl('datos/literatura.json')
_ldesc = 'Historia de la literatura, cuarto capítulo de la Fase II del atlas: %d hitos de %d zonas del mundo, de las tablillas contables de Uruk a la traducción neuronal, con fecha, grado de certeza y fuentes; %d vínculos entre tradiciones (incluido el largo viaje de las traducciones) y %d campos.' % (len(LIT['hitos']), len({h['z'] for h in LIT['hitos']}), len(LIT['vinculos']), len(LIT.get('ramas', [])))
tema_pagina(LIT, 'literatura/', 'literatura', 'Historia de la literatura',
            'Para qué se escribió primero, cómo la literatura oral pasó a la página, quién escribió qué en cada parte del mundo, cómo cada cultura ordenó sus géneros y cómo las obras viajaron de una lengua a otra hasta formar una literatura universal. Un parecido no es una influencia: cuando las fuentes no documentan un contacto, el vínculo se presenta como paralelo; cuando lo discuten, se dice. Las obras no se copian: se describen y se enlazan sus fuentes. Es el cuarto capítulo de <a href="../artes/">Las artes</a>, la Fase II del atlas.',
            _ldesc, 'Los campos', 'Nueve campos: para qué se escribió, de la voz a la página, autores y obras, cómo cada cultura ordenó sus géneros, la traducción, la literatura universal, el poder y la resistencia, el lector y la ficción como laboratorio del pensamiento.', 'Tipos', 'Campos', pag='artes/')
# Ensayo de la Historia de la literatura: texto en scripts/web/textos/la-textura-escondida.txt (título, entradilla y párrafos;
# los enlaces van como [texto](ruta): las rutas sin «http» parten de la raíz del sitio).
def _ensayo(fich, ruta, migas):
    L = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textos', fich), encoding='utf-8').read().strip().split('\n')
    tit, sub, par = L[0].strip(), L[1].strip(), [x.strip() for x in L[2:] if x.strip()]
    rel = '../' * ruta.count('/')
    def enl(t):
        t = E(t)
        return re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: '<a href="%s">%s</a>' % (m.group(2) if m.group(2).startswith('http') else rel + m.group(2), m.group(1)), t)
    for x in par:
        for m in re.finditer(r'\]\(([^)\s]+)\)', x):
            u = m.group(1)
            if not u.startswith('http') and not os.path.exists(os.path.join(RAIZ, u.split('#')[0], 'index.html')) and u.split('#')[0].rstrip('/') not in GENERADAS and u.split('#')[0].rstrip('/').split('/')[0] not in GENERADAS:
                sys.exit('ensayo %s: enlace roto %s' % (fich, u))
    cuerpo = '<article class="ensayo"><h1>%s</h1>\n<p class="resp"><i>%s</i></p>\n%s\n<p><a href="%sartes/#literatura">Volver a la Historia de la literatura</a></p></article>' % (E(tit), E(sub), '\n'.join('<p>%s</p>' % enl(x) for x in par), rel)
    pagina(ruta, tit, sub, cuerpo, [{'@type': 'Article', 'headline': tit, 'description': sub, 'url': BASE + '/' + ruta, 'inLanguage': 'es', 'author': {'@id': BASE + '/acerca/#autor'}, 'dateModified': FECHA}], migas, '0.6')
_ensayo('la-textura-escondida.txt', 'literatura/la-textura-escondida/', [('Las artes', 'artes/'), ('Historia de la literatura', 'literatura/'), ('La textura escondida', 'literatura/la-textura-escondida/')])
# Página interactiva «Las artes» (Fase II): la plantilla scripts/web/artes.html más los estilos, la carga de datos y el gráfico de hitos de index.html.
def _artes():
    ix = open(os.path.join(RAIZ, 'atlas', 'index.html'), encoding='utf-8').read()
    css = ''.join('<style>%s</style>' % x for x in re.findall(r'<style>(.*?)</style>', ix, re.S))
    fv = re.search(r'<script>(/\* Los datos se piden con la versión.*?)</script>', ix, re.S).group(1)
    i = ix.index('function temaT('); j = ix.index("temaT('mt'", i)
    ver = re.search(r'<span class="ver">(.*?)</span>', ix).group(1)
    t = open(os.path.join(RAIZ, 'scripts', 'web', 'artes.html'), encoding='utf-8').read()
    t = re.sub(r'<!-- Plantilla.*?-->\n', '', t, flags=re.S)
    for k, v in (('{{CSS}}', css), ('{{FETCHV}}', fv), ('{{TEMAT}}', ix[i:j].rstrip()), ('{{VER}}', ver), ('{{VERPIE}}', 'v' + VERSION), ('{{BASE}}', BASE), ('{{NHM}}', str(len(MUS['hitos']))), ('{{NZM}}', str(len({h['z'] for h in MUS['hitos']}))), ('{{NHQ}}', str(len(ARQ['hitos']))), ('{{NHL}}', str(len(LIT['hitos']))), ('{{NZL}}', str(len({h['z'] for h in LIT['hitos']}))), ('{{NZQ}}', str(len({h['z'] for h in ARQ['hitos']}))), ('{{NHA}}', str(len(ART['hitos']))), ('{{NZA}}', str(len({h['z'] for h in ART['hitos']}))), ('{{DESC}}', E(recorta('Las artes, Fase II del atlas: la historia de la música (%d hitos), del arte (%d hitos), de la arquitectura (%d hitos) y de la literatura (%d hitos) en todo el mundo, con fecha, grado de certeza y fuentes, vínculos entre tradiciones y ejemplos para oír y ver que genera el navegador.' % (len(MUS['hitos']), len(ART['hitos']), len(ARQ['hitos']), len(LIT['hitos'])))))):
        t = t.replace(k, v)
    SALIDA['artes/index.html'] = t
    PAGINAS.append(('artes/', '0.8'))
_artes()
CIE = jl('datos/ciencia.json')
_cdesc = 'Historia de las ciencias, primer capítulo de la Fase III del atlas: %d hitos de %d zonas del mundo, de los diarios astronómicos de Babilonia a las ondas gravitacionales, con fecha, grado de certeza y fuentes; %d vínculos entre tradiciones y %d disciplinas con su historia.' % (len(CIE['hitos']), len({h['z'] for h in CIE['hitos']}), len(CIE['vinculos']), len(CIE.get('ramas', [])))
tema_pagina(CIE, 'ciencia/', 'ciencia', 'Historia de las ciencias',
            'Cómo observaron, midieron y explicaron el mundo las sociedades: el cielo, la materia, la vida y la Tierra. Un parecido no es una influencia: cuando las fuentes no documentan un contacto, el vínculo se presenta como paralelo; cuando lo discuten, se dice. Se distinguen las teorías consolidadas de las hipótesis. Es el primer capítulo de <a href="../ciencias/">Las ciencias</a>, la Fase III del atlas.',
            _cdesc, 'Las disciplinas', 'Seis grandes campos: astronomía, física, química, biología, ciencias de la Tierra y del ambiente, más el método y la comunidad científica.', 'Tipos', 'Disciplinas', pag='ciencias/')
TEC = jl('datos/tecnologia.json')
_tdesc = 'Historia de la tecnología, segundo capítulo de la Fase III del atlas: %d hitos de %d zonas del mundo, de las herramientas de piedra de Lomekwi al dinero en el teléfono, con fecha, grado de certeza y fuentes; %d vínculos entre tradiciones y %d campos de la técnica con su historia.' % (len(TEC['hitos']), len({h['z'] for h in TEC['hitos']}), len(TEC['vinculos']), len(TEC.get('ramas', [])))
tema_pagina(TEC, 'tecnologia/', 'tecnologia', 'Historia de la tecnología',
            'Qué herramientas y máquinas inventaron las sociedades, para qué necesidad y con qué consecuencias. Un parecido no es una influencia: cuando las fuentes no documentan un contacto, el vínculo se presenta como paralelo; cuando lo discuten, se dice. Ninguna ficha da instrucciones de nada peligroso. Es el segundo capítulo de <a href="../ciencias/">Las ciencias</a>, la Fase III del atlas.',
            _tdesc, 'Los campos de la técnica', 'Seis grandes campos: herramientas y materiales, agricultura y alimentación, transporte, energía, información y comunicaciones, máquinas y automatización.', 'Tipos', 'Campos', pag='ciencias/')
COM = jl('datos/computacion.json')
_kdesc = 'Historia de la computación, tercer capítulo de la Fase III del atlas: %d hitos de %d zonas del mundo, del ábaco a la computación cuántica, con fecha, grado de certeza y fuentes; %d vínculos y %d campos con su historia.' % (len(COM['hitos']), len({h['z'] for h in COM['hitos']}), len(COM['vinculos']), len(COM.get('ramas', [])))
tema_pagina(COM, 'computacion/', 'computacion', 'Historia de la computación',
            'Cómo pasaron las sociedades de contar con cuentas y ruedas dentadas a las máquinas programables, los chips y las redes. Se distinguen las ideas, las primeras máquinas que funcionaron y su llegada al público; cuando varias aparecen a la vez en lugares distintos, el vínculo se presenta como paralelo. Continúa los hitos de las matemáticas (Lovelace, Boole, Turing, Shannon). Es el tercer capítulo de <a href="../ciencias/">Las ciencias</a>, la Fase III del atlas.',
            _kdesc, 'Los campos', 'Cinco campos: instrumentos de cálculo, máquinas programables, electrónica y microelectrónica, computación personal, redes e internet con el software libre.', 'Tipos', 'Campos', pag='ciencias/')
PRG = jl('datos/programacion.json')
_pdesc = 'Historia de los lenguajes de programación, cuarto capítulo de la Fase III del atlas: %d hitos de %d zonas del mundo, del Plankalkül de Zuse a Rust, con fecha, grado de certeza y fuentes; %d vínculos y %d campos con su historia.' % (len(PRG['hitos']), len({h['z'] for h in PRG['hitos']}), len(PRG['vinculos']), len(PRG.get('ramas', [])))
tema_pagina(PRG, 'programacion/', 'programacion', 'Historia de los lenguajes de programación',
            'Cómo aprendieron las personas a explicarle a una máquina, paso a paso, lo que tiene que hacer: de los ceros y unos a los bloques de colores. Cuando dos lenguajes se parecen sin contacto probado, el vínculo se presenta como paralelo; cuando la historia se discute, se dice. Es el cuarto capítulo de <a href="../ciencias/">Las ciencias</a>, la Fase III del atlas.',
            _pdesc, 'Los campos', 'Cinco campos: cerca de la máquina, para calcular y gestionar, otras maneras de pensar, para aprender y crear, la web y las comunidades.', 'Tipos', 'Campos', pag='ciencias/')
IAD = jl('datos/ia.json')
_idesc = 'Historia de la inteligencia artificial, quinto capítulo de la Fase III del atlas: %d hitos de %d zonas del mundo, de la pregunta de Turing a los modelos de frontera y los chips que los hacen posibles, con fecha, grado de certeza y fuentes; %d vínculos y debates y %d campos.' % (len(IAD['hitos']), len({h['z'] for h in IAD['hitos']}), len(IAD['vinculos']), len(IAD.get('ramas', [])))
tema_pagina(IAD, 'ia/', 'ia', 'Historia de la inteligencia artificial',
            'De la pregunta de Turing a los modelos de lenguaje de frontera: las ideas, las máquinas, la energía que consumen y la disputa entre Estados y empresas por los chips. Se explican las redes neuronales, los pesos, los tokens y los transformers para quien no es especialista. Incluye la voz, los coches autónomos, la creación de imágenes y música, la medicina (del fondo del ojo a las mamografías), la ciencia, la seguridad de los modelos, el trabajo de quienes etiquetan los datos, los derechos de autor, la robótica, la traducción, la vigilancia, la educación, el clima, la agricultura, los usos militares (sin ninguna instrucción) y la IA en la India, el mundo árabe, Rusia, Japón y Corea. La geopolítica se describe sin tomar partido; los hechos recientes cambian rápido y llevan su fecha. Es el quinto capítulo de <a href="../ciencias/">Las ciencias</a>, la Fase III del atlas.',
            _idesc, 'Los campos', 'Dieciséis campos: la IA de las reglas, las redes que aprenden, los modelos de lenguaje, ver, oír y conducir, crear imágenes y música, la medicina, la IA en la ciencia, chips y energía, empresas, Estados y leyes, seguridad, trabajo y derechos, robots, traducir, la IA en la guerra, vigilancia y reconocimiento facial, enseñar y aprender, clima y agricultura.', 'Tipos', 'Campos', pag='ciencias/')
CLI = jl('datos/clima.json')
_cldesc = 'El clima y la Tierra, sexto capítulo de la Fase III del atlas: %d hitos de %d zonas del mundo, de la Meteorológica de Aristóteles y los nilómetros a los satélites y los modelos del clima, con fecha, grado de certeza y fuentes; %d vínculos, %d campos y ocho fichas que explican cómo funciona el clima.' % (len(CLI['hitos']), len({h['z'] for h in CLI['hitos']}), len(CLI['vinculos']), len(CLI.get('ramas', [])))
tema_pagina(CLI, 'clima/', 'clima', 'El clima y la Tierra',
            'La presión y el viento, las nubes y la lluvia, los huracanes, los océanos, los bosques, las mareas y el clima como sistema, contados con la historia de quienes aprendieron a leerlos: de los nilómetros de Egipto y los términos solares de China a las Pléyades de los Andes, el observatorio de Belén y los satélites. Explica, no prescribe. Es el sexto capítulo de <a href="../ciencias/">Las ciencias</a>, la Fase III del atlas.',
            _cldesc, 'Los campos', 'Seis campos: presión y viento, nubes y lluvia, tormentas y huracanes, océanos, monzones y mareas, el clima como sistema, saberes y pronóstico.', 'Tipos', 'Campos', pag='ciencias/')
QUI = jl('datos/quimica.json')
_qudesc = 'Historia de la química y de los elementos, séptimo capítulo de la Fase III del atlas: %d hitos de %d zonas del mundo, del oro de los Andes y el hierro de África a la tabla periódica completa, con fecha, grado de certeza y fuentes; %d vínculos, %d campos y tres fichas que explican qué es un elemento.' % (len(QUI['hitos']), len({h['z'] for h in QUI['hitos']}), len(QUI['vinculos']), len(QUI.get('ramas', [])))
tema_pagina(QUI, 'quimica/', 'quimica', 'Historia de la química y de los elementos',
            'De qué están hechas las cosas y cómo se aprendió a transformarlas: los metales de los Andes, de África y de la India, las perfumistas de Asur, la alquimia de Alejandría, de China, de la India y del mundo islámico, la química que pesa de Lavoisier, la tabla de Mendeléiev y los elementos que se fabrican en el laboratorio. Es el séptimo capítulo de <a href="../ciencias/">Las ciencias</a>.',
            _qudesc, 'Los campos', 'Cinco campos: metales y materiales, alquimia y artes del fuego, la idea de elemento, electricidad y núcleo, la química de la vida y de la industria.', 'Tipos', 'Campos', pag='ciencias/')
EST = jl('datos/estrellas.json')
_esdesc = 'Las estrellas y el origen de los átomos, octavo capítulo de la Fase III del atlas: %d hitos de %d zonas del mundo, de los decanos de Egipto y la supernova de 1054 a la nucleosíntesis y el oro de las estrellas de neutrones, con fecha, grado de certeza y fuentes; %d vínculos, %d campos y tres fichas.' % (len(EST['hitos']), len({h['z'] for h in EST['hitos']}), len(EST['vinculos']), len(EST.get('ramas', [])))
tema_pagina(EST, 'estrellas/', 'estrellas', 'Las estrellas y el origen de los átomos',
            'Qué son las estrellas, cómo viven y mueren y de dónde salen los átomos de los que estamos hechos, contado con quienes miraron el cielo: los decanos de Egipto, los catálogos de Babilonia, de Hiparco y de al-Sufi, las estrellas invitadas de China, el helio del eclipse de Guntur, las mujeres que clasificaron las estrellas en Harvard y el oro de una colisión de estrellas de neutrones. Es el octavo capítulo de <a href="../ciencias/">Las ciencias</a>.',
            _esdesc, 'Los campos', 'Cinco campos: mapas y catálogos del cielo, estrellas nuevas, la luz de las estrellas, la energía y la vida de las estrellas, el origen de los átomos.', 'Tipos', 'Campos', pag='ciencias/')
POB = jl('datos/poblaciones.json')
_pbdesc = 'Los caminos de las poblaciones, tema transversal de La vida: %d hitos de %d zonas del mundo, de la salida de África y los neandertales a la trata atlántica, Cuba y Estados Unidos, según los estudios de ADN disponibles; %d vínculos y debates, %d campos y tres fichas sobre lo que dice el ADN.' % (len(POB['hitos']), len({h['z'] for h in POB['hitos']}), len(POB['vinculos']), len(POB.get('ramas', [])))
tema_pagina(POB, 'poblaciones/', 'poblaciones', 'Los caminos de las poblaciones',
            'Un intento de mapear el mundo humano a través de su ADN, según los estudios disponibles: de dónde salimos, cómo nos mezclamos y por qué casi todas las poblaciones del mundo son una amalgama. Habla de poblaciones y ascendencias, nunca de razas ni de jerarquías. Es la última parte de <a href="../vida/">La vida, el cuerpo y la medicina</a> y toca a cada paso las lenguas y las religiones.',
            _pbdesc, 'Los campos', 'Seis campos: orígenes y primeros poblamientos, agricultores y pastores, navegantes, imperios, comercio y esclavitud, el mundo colonial y las oleadas modernas, cómo se lee la historia en el ADN.', 'Tipos', 'Campos', pag='vida/')
CV = jl('datos/covid.json')
_cvdesc = 'La pandemia de covid-19 y la historia del ARN mensajero, subcapítulo de La vida: %d hitos en %d líneas, del descubrimiento del ARN mensajero en 1961 y el primer coronavirus humano al fin de la emergencia internacional en 2023 y el Nobel de Karikó y Weissman; %d vínculos y debates (entre ellos el origen del virus), %d campos y tres fichas.' % (len(CV['hitos']), len({h['z'] for h in CV['hitos']}), len(CV['vinculos']), len(CV.get('ramas', [])))
tema_pagina(CV, 'covid/', 'covid', 'La pandemia de covid-19 y el ARN mensajero',
            'La historia de la pandemia que empezó en Wuhan a finales de 2019, contada desde la ciencia que la frenó: sesenta años de investigación sobre el ARN mensajero, casi siempre a contracorriente, que de pronto se convirtieron en una vacuna diseñada en días. También los coronavirus que la anunciaron, las pruebas y los tratamientos, la desigualdad en el reparto de las vacunas y los debates abiertos, con el estado de cada uno. Es un subcapítulo de <a href="../vida/">La vida, el cuerpo y la medicina</a> que cruza la medicina, la biología molecular, la química, la estadística y la historia.</p><p><strong>Un reconocimiento.</strong> Esta historia la escribieron miles de científicos de todo el mundo, muchas veces sin conocerse: quienes estudiaron durante décadas una molécula que casi nadie quería financiar; quienes publicaron la secuencia del virus en pocos días; quienes vigilaron sus variantes en Sudáfrica y Botsuana; quienes organizaron ensayos con miles de pacientes y voluntarios; quienes diseñaron vacunas en laboratorios de Estados Unidos, Alemania, Reino Unido, China, Rusia, la India o Cuba. A su lado estuvo el personal sanitario que atendió a los enfermos con el riesgo de contagiarse, como Li Wenliang. Frente a un enemigo enorme e invisible, la respuesta de la humanidad fue el conocimiento, compartido por encima de fronteras e ideologías.',
            _cvdesc, 'Los campos', 'Seis campos: biología molecular del ARN, virología de los coronavirus, epidemiología y salud pública, medicina clínica y ensayos, vacunología, ética y sociedad.', 'Tipos', 'Campos', pag='vida/')
def _nubes_html(NB):
    """Esquema de los diez géneros de nubes por altura, con la temperatura de la atmósfera estándar, y su tabla."""
    Y = lambda km: 440 - km * 30
    o = ['<figure class="nubes"><div class="scroll"><svg class="nubesvg" viewBox="0 0 790 470" role="img" aria-labelledby="nbT nbD">',
         '<title id="nbT">Los diez géneros de nubes según su altura</title><desc id="nbD">Esquema: nubes bajas hasta 2 km, medias entre 2 y 7 km y altas entre 5 y 12 km en latitudes templadas, con la temperatura de la atmósfera estándar a la derecha. La tabla de abajo da los mismos datos.</desc>']
    for a, b, n, c in ((0, 2, 'Nubes bajas', '#1c2a20'), (2, 5, 'Nubes medias', '#17241b'), (5, 12.2, 'Nubes altas', '#131f17')):
        o.append('<rect x="50" y="%d" width="660" height="%d" fill="%s"/><text x="702" y="%d" class="nbz" text-anchor="end">%s</text>' % (Y(b), Y(a) - Y(b), c, Y(b) + 17, n))
    o.append('<line x1="50" y1="%d" x2="710" y2="%d" class="nbtp"/><text x="58" y="%d" class="nbs">Tropopausa (11 km en la atmósfera estándar)</text>' % (Y(11), Y(11), Y(11) - 6))
    for k in range(0, 14):
        o.append('<line x1="46" y1="%d" x2="50" y2="%d" class="nbax"/>' % (Y(k), Y(k)))
        if k % 2 == 0: o.append('<text x="42" y="%d" class="nbs" text-anchor="end">%d km</text>' % (Y(k) + 4, k))
    for k in (0, 2, 5, 8, 11):
        t = 15 - 6.5 * k
        o.append('<line x1="710" y1="%d" x2="714" y2="%d" class="nbax"/><text x="718" y="%d" class="nbs">%s °C</text>' % (Y(k), Y(k), Y(k) + 4, ('%+.1f' % t).replace('.0', '').replace('.', ',').replace('-', '−')))
    o.append('<line x1="50" y1="440" x2="710" y2="440" class="nbax"/><line x1="50" y1="40" x2="50" y2="440" class="nbax"/><line x1="710" y1="40" x2="710" y2="440" class="nbax"/>')
    def puffs(pts, f, op=1):
        return ''.join('<circle cx="%d" cy="%d" r="%d" fill="%s" opacity="%s"/>' % (x, y, r, f, op) for x, y, r in pts)
    def lab(x, y, n, ab):
        return '<text x="%d" y="%d" class="nbn" text-anchor="middle">%s <tspan class="nbs">(%s)</tspan></text>' % (x, y, n, ab)
    g = {}
    x, y = 150, Y(9.9); g['ci'] = ''.join('<path d="M%d %d q30 -14 60 -4 q18 6 34 -6" class="nbci"/>' % (x - 50 + i * 8, y + i * 9) for i in range(3)) + lab(x, y + 40, 'Cirros', 'Ci')
    x, y = 300, Y(8.6); g['cc'] = puffs([(x - 36 + 12 * i, y - 8 + 9 * j, 4) for i in range(7) for j in range(3)], '#EDE9DD', .9) + lab(x, y + 30, 'Cirrocúmulos', 'Cc')
    x, y = 610, Y(9.4); g['cs'] = '<ellipse cx="%d" cy="%d" rx="80" ry="8" fill="#EDE9DD" opacity=".45"/><circle cx="%d" cy="%d" r="15" class="nbhalo"/>' % (x, y, x + 50, y - 2) + lab(x, y + 28, 'Cirrostratos', 'Cs')
    x, y = 600, Y(6.3); g['as'] = '<rect x="%d" y="%d" width="120" height="16" rx="8" fill="#B9BEB5" opacity=".75"/>' % (x - 60, y - 8) + lab(x, y + 26, 'Altostratos', 'As')
    x, y = 645, Y(3.6); g['ac'] = puffs([(x - 30 + 15 * i, y + (6 if i % 2 else 0), 8) for i in range(5)] + [(x - 22 + 15 * i, y - 10, 7) for i in range(4)], '#D6D8D0', .9) + lab(x, y + 28, 'Altocúmulos', 'Ac')
    x = 355; g['ns'] = '<rect x="%d" y="%d" width="80" height="%d" rx="10" fill="#6F786F"/>' % (x - 40, Y(4.6), Y(0.4) - Y(4.6)) + ''.join('<line x1="%d" y1="%d" x2="%d" y2="438" class="nbll"/>' % (x - 32 + 10 * i, Y(0.4), x - 36 + 10 * i) for i in range(8)) + lab(x, Y(4.6) - 8, 'Nimbostratos', 'Ns')
    x, y = 205, Y(1.4); g['sc'] = puffs([(x - 44 + 22 * i, y, 13) for i in range(5)], '#A9AFA6', .95) + lab(x, y - 20, 'Estratocúmulos', 'Sc')
    x, y = 105, Y(0.45); g['st'] = '<rect x="%d" y="%d" width="100" height="12" rx="6" fill="#8E968D"/>' % (x - 50, y - 6) + lab(x, y - 12, 'Estratos', 'St')
    x = 290; g['cu'] = puffs([(x - 22, Y(1.0), 13), (x, Y(1.3), 18), (x + 22, Y(1.05), 13), (x - 6, Y(1.8), 13), (x + 10, Y(2.1), 11)], '#EDE9DD', .95) + '<rect x="%d" y="%d" width="56" height="8" fill="#EDE9DD" opacity=".95"/>' % (x - 28, Y(0.95) - 4) + lab(x, Y(2.6), 'Cúmulos', 'Cu')
    x = 475
    g['cb'] = ('<path d="M%d %d L%d %d Q%d %d %d %d L%d %d Z" fill="#C3C8BF"/>' % (x - 85, Y(10.9), x + 95, Y(10.9), x + 40, Y(10.2), x + 26, Y(9.3), x - 26, Y(9.3))
               + '<path d="M%d %d L%d %d Q%d %d %d %d Z" fill="#C3C8BF"/>' % (x - 26, Y(9.3), x - 85, Y(10.9), x - 50, Y(10.2), x - 26, Y(9.4))
               + '<rect x="%d" y="%d" width="56" height="%d" rx="6" fill="#C3C8BF"/>' % (x - 28, Y(9.4), Y(0.8) - Y(9.4))
               + puffs([(x - 28 + (i % 2) * 56, Y(1.6 + 1.1 * i), 13 - i // 3) for i in range(7)], '#C3C8BF')
               + '<rect x="%d" y="%d" width="70" height="12" rx="4" fill="#6F786F"/>' % (x - 35, Y(0.8) - 6)
               + ''.join('<line x1="%d" y1="%d" x2="%d" y2="438" class="nbll"/>' % (x - 28 + 10 * i, Y(0.8) + 6, x - 32 + 10 * i) for i in range(6))
               + '<path d="M%d %d l-10 22 h10 l-8 22" class="nbray"/>' % (x + 8, Y(2.9)) + lab(x + 5, Y(11.15), 'Cumulonimbos', 'Cb'))
    o.extend(g[n['id']] for n in NB)
    o.append('</svg></div><figcaption class="hint">Esquema de las alturas en latitudes templadas; las posiciones del dibujo son orientativas. La temperatura de la derecha es la de la atmósfera estándar internacional (15 °C al nivel del mar y 6,5 °C menos por cada kilómetro hasta los 11 km); la real cambia con la latitud, la estación y el día.</figcaption>')
    o.append('<details class="nbtab"><summary>Las diez nubes en una tabla</summary><div class="nbtw"><table class="nbt"><thead><tr><th scope="col">Nube</th><th scope="col">Nivel y altura</th><th scope="col">De qué está hecha</th><th scope="col">Precipitación</th><th scope="col">Cómo se reconoce</th></tr></thead><tbody>'
             + ''.join('<tr><th scope="row">%s <small>%s</small></th><td>%s: %s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (E(n['n']), E(n['la']), E(n['nivel']), E(n['alt']), E(n['comp']), E(n['llu']), E(n['tx'])) for n in NB)
             + '</tbody></table></div></details></figure>')
    return ''.join(o)
def _fichas_html(T, pref, ruta, nombre, rel='../'):
    TH = {h['id']: h for h in T['hitos']}; CH = {h['id']: h for h in CIE['hitos']}; FU = {f['id']: f for f in T['fuentes']}
    o = ['<nav class="cuidx" aria-label="Fichas: %s">' % nombre + ' '.join('<a class="chip" href="#%s-%s">%s</a>' % (pref, x['id'], E(x['n'])) for x in T['fichas']) + '</nav>']
    for x in T['fichas']:
        o.append('<details class="cusis" id="%s-%s"><summary><h4>%s</h4><span>%s</span></summary><p>%s</p>' % (pref, x['id'], E(x['n']), E(x['facil']), E(x['tx'])))
        if x.get('img'): o.append('<figure class="fifig" style="margin:14px 0"><img src="%simg/fichas/%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async" style="width:100%%;height:auto;border-radius:8px"></figure>' % (rel, x['img'], x.get('img_w', 1600), x.get('img_h', 900), E(x['img_alt'])))
        if x.get('cifras'): o.append('<dl class="cucif">' + ''.join('<dt>%s</dt><dd>%s</dd>' % (E(c[0]), E(c[1])) for c in x['cifras']) + '</dl>')
        if x.get('nubes'): o.append('<h5>Los diez tipos de nubes</h5>' + _nubes_html(x['nubes']))
        if x.get('fis'): o.append('<h5>La física</h5><p>%s</p>' % E(x['fis']))
        L = x.get('lectura')
        if L:
            o.append('<div class="cllec" id="%s-%s-lectura"><h5>Lectura: %s</h5>%s' % (pref, x['id'], E(L['t']), ''.join('<p>%s</p>' % E(t) for t in L['p'])))
            if L.get('camino'): o.append('<p class="cuenl">Para seguir paso a paso: el camino <a href="%scaminos/%s/">%s</a>.</p>' % (rel, _SK[L['camino']], E(_CI[L['camino']]['t'])))
            if L.get('conecta'):
                _TT = {'clima': CLI, 'quimica': QUI, 'estrellas': EST, 'ciencia': CIE}
                o.append('<p class="cuenl">Sigue en el atlas: %s.</p>' % ' · '.join('<a href="%s%s/#%s">%s</a>' % (rel, k, i, E(next(h['t'] for h in _TT[k]['hitos'] if h['id'] == i))) for k, i in L['conecta']))
            if L.get('futuro'): o.append('<p class="cuenl">Conexiones preparadas para capítulos futuros del atlas: %s.</p>' % ' · '.join(E(t) for t in L['futuro']))
            o.append('<p class="src">Fuentes de la lectura: ' + '; '.join('<a href="%s">%s</a>' % (E(FU[f]['enlace']), E(FU[f]['titulo'])) for f in L['fu']) + '.</p></div>')
        enl = ['<a href="%s%s#%s">%s</a>' % (rel, ruta, i, E(TH[i]['t'])) for i in x.get('hitos', [])] + ['<a href="%sciencia/#%s">%s</a>' % (rel, i, E(CH[i]['t'])) for i in x.get('cien', [])]
        if enl: o.append('<p class="cuenl">En el atlas: ' + ' · '.join(enl) + '.</p>')
        if x.get('deb'): o.append('<p class="cudeb"><b>Se discute.</b> %s</p>' % E(x['deb']))
        o.append('<p class="src">Fuentes: ' + '; '.join('<a href="%s">%s</a>' % (E(FU[f]['enlace']), E(FU[f]['titulo'])) for f in x['fu']) + '.</p></details>')
    # un enlace a una ficha o a su lectura abre los desplegables que la contienen
    o.append("<script>(()=>{if(window._fiAbre)return;const f=()=>{const h=decodeURIComponent(location.hash.slice(1).split('?')[0]);const e=h&&document.getElementById(h);if(!e||!e.closest('details.cusis'))return;let d=e.closest('details');while(d){d.open=true;d=d.parentElement.closest('details')}setTimeout(()=>e.scrollIntoView(),60)};window._fiAbre=f;addEventListener('hashchange',f);addEventListener('load',f)})()</script>")
    return '\n'.join(o)
def _sinfecha_html(T, pref, ruta, rel='../'):
    # tradiciones que importan aunque no tengan fecha segura: se cuentan fuera de la línea del tiempo
    S = T.get('sinfecha', [])
    if not S: return ''
    TH = {h['id']: h for h in T['hitos']}; FU = {f['id']: f for f in T['fuentes']}
    o = ['<h3 class="pzh" id="%s-sf">Sin fecha segura</h3><p class="hint" style="max-width:80ch">Tradiciones que no caben en una línea del tiempo: se transmitieron de forma oral o sus fechas se discuten demasiado. No por eso cuentan menos. Aquí se dice lo que se sabe, lo que se supone y dónde está el debate.</p>' % pref]
    for x in S:
        o.append('<details class="cusis" id="%s-sf-%s"><summary><h4>%s</h4><span>%s · %s</span></summary><p>%s</p>' % (pref, x['id'], E(x['t']), E(x['donde']), E(x['cuando']), E(x['tx'])))
        if x.get('deb'): o.append('<p class="cuenl"><b>En debate:</b> %s</p>' % E(x['deb']))
        if x.get('hitos'): o.append('<p class="cuenl">En la línea del tiempo: %s.</p>' % ' · '.join('<a href="%s%s#%s">%s</a>' % (rel, ruta, i, E(TH[i]['t'])) for i in x['hitos']))
        if x.get('ver'): o.append('<p class="cuenl">En el atlas: %s.</p>' % ' · '.join('<a href="%s%s">%s</a>' % (rel, u, E(t)) for u, t in x['ver']))
        o.append('<p class="src">Fuentes: ' + '; '.join('<a href="%s">%s</a>' % (E(FU[f]['enlace']), E(FU[f]['titulo'])) for f in x['fu']) + '.</p></details>')
    return '\n'.join(o)
def _clima_html(rel='../'): return _fichas_html(CLI, 'cl', 'clima/', 'el clima', rel)
def _quimica_html(rel='../'): return _fichas_html(QUI, 'qu', 'quimica/', 'la química', rel)
def _estrellas_html(rel='../'): return _fichas_html(EST, 'es', 'estrellas/', 'las estrellas', rel)
def _poblaciones_html(rel='../'): return _fichas_html(POB, 'pb', 'poblaciones/', 'las poblaciones', rel)
def _covid_html(rel='../'): return _fichas_html(CV, 'cv', 'covid/', 'la pandemia', rel)
# las fichas también en la página estática del capítulo, antes de los hitos
_clp = SALIDA['clima/index.html']; _cli = _clp.find('<h2')
SALIDA['clima/index.html'] = _clp[:_cli] + '<h2 id="fichas">Cómo funciona</h2>\n<style>.nubes{margin:12px 0}.nubesvg{width:100%;min-width:640px;height:auto;display:block}.nubesvg .nbs{font-size:12.5px;fill:#AFB8AC}.nubesvg .nbn{font-size:14.5px;fill:#E8E2CF;font-weight:600}.nubesvg .nbz{font-size:13px;fill:#8FA38F;letter-spacing:.04em}.nubesvg .nbax{stroke:#5E6B5E;stroke-width:1}.nubesvg .nbtp{stroke:#C9A227;stroke-width:1;stroke-dasharray:5 4}.nubesvg .nbci{fill:none;stroke:#EDE9DD;stroke-width:2;stroke-linecap:round;opacity:.9}.nubesvg .nbll{stroke:#7FA0C8;stroke-width:1.2;opacity:.7}.nubesvg .nbray{fill:none;stroke:#F2D16B;stroke-width:2.2}.nubesvg .nbhalo{fill:none;stroke:#EDE9DD;stroke-width:1.2;opacity:.6}.cllec{border-left:3px solid #7FA35B;padding:2px 0 2px 14px;margin:14px 0}.nbtab summary{cursor:pointer;color:var(--lap,#C9A227);font-weight:600;margin:6px 0}.nbtw{overflow-x:auto}.nbt{border-collapse:collapse;font-size:14.5px;width:100%}.nbt th,.nbt td{border-bottom:1px solid #2a3a2a;padding:6px 8px;text-align:left;vertical-align:top}.nbt thead th{color:#AFB8AC;font-weight:600}.nbt small{color:#AFB8AC;display:block;font-weight:400}.cuidx{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px}.cusis{border:1px solid var(--line,#2a3a2a);border-radius:12px;padding:4px 16px;margin:10px 0}.cusis summary{cursor:pointer;padding:8px 0}.cusis summary h4{display:inline;margin:0}.cusis summary span{display:block;opacity:.8}.cucif{display:grid;grid-template-columns:minmax(10em,1fr) 2fr;gap:4px 14px}.cucif dt{opacity:.8}.cucif dd{margin:0}</style>\n' + _clima_html('../') + '\n' + _clp[_cli:]
_qup = SALIDA['quimica/index.html']; _qui = _qup.find('<h2')
SALIDA['quimica/index.html'] = _qup[:_qui] + '<h2 id="fichas">Para entender</h2>\n<style>.nubes{margin:12px 0}.nubesvg{width:100%;min-width:640px;height:auto;display:block}.nubesvg .nbs{font-size:12.5px;fill:#AFB8AC}.nubesvg .nbn{font-size:14.5px;fill:#E8E2CF;font-weight:600}.nubesvg .nbz{font-size:13px;fill:#8FA38F;letter-spacing:.04em}.nubesvg .nbax{stroke:#5E6B5E;stroke-width:1}.nubesvg .nbtp{stroke:#C9A227;stroke-width:1;stroke-dasharray:5 4}.nubesvg .nbci{fill:none;stroke:#EDE9DD;stroke-width:2;stroke-linecap:round;opacity:.9}.nubesvg .nbll{stroke:#7FA0C8;stroke-width:1.2;opacity:.7}.nubesvg .nbray{fill:none;stroke:#F2D16B;stroke-width:2.2}.nubesvg .nbhalo{fill:none;stroke:#EDE9DD;stroke-width:1.2;opacity:.6}.cllec{border-left:3px solid #7FA35B;padding:2px 0 2px 14px;margin:14px 0}.nbtab summary{cursor:pointer;color:var(--lap,#C9A227);font-weight:600;margin:6px 0}.nbtw{overflow-x:auto}.nbt{border-collapse:collapse;font-size:14.5px;width:100%}.nbt th,.nbt td{border-bottom:1px solid #2a3a2a;padding:6px 8px;text-align:left;vertical-align:top}.nbt thead th{color:#AFB8AC;font-weight:600}.nbt small{color:#AFB8AC;display:block;font-weight:400}.cuidx{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px}.cusis{border:1px solid var(--line,#2a3a2a);border-radius:12px;padding:4px 16px;margin:10px 0}.cusis summary{cursor:pointer;padding:8px 0}.cusis summary h4{display:inline;margin:0}.cusis summary span{display:block;opacity:.8}.cucif{display:grid;grid-template-columns:minmax(10em,1fr) 2fr;gap:4px 14px}.cucif dt{opacity:.8}.cucif dd{margin:0}</style>\n' + _quimica_html('../') + '\n' + _qup[_qui:]
_pbp = SALIDA['poblaciones/index.html']; _pbi = _pbp.find('<h2')
SALIDA['poblaciones/index.html'] = _pbp[:_pbi] + '<h2 id="fichas">Para entender</h2>\n<style>.nubes{margin:12px 0}.nubesvg{width:100%;min-width:640px;height:auto;display:block}.nubesvg .nbs{font-size:12.5px;fill:#AFB8AC}.nubesvg .nbn{font-size:14.5px;fill:#E8E2CF;font-weight:600}.nubesvg .nbz{font-size:13px;fill:#8FA38F;letter-spacing:.04em}.nubesvg .nbax{stroke:#5E6B5E;stroke-width:1}.nubesvg .nbtp{stroke:#C9A227;stroke-width:1;stroke-dasharray:5 4}.nubesvg .nbci{fill:none;stroke:#EDE9DD;stroke-width:2;stroke-linecap:round;opacity:.9}.nubesvg .nbll{stroke:#7FA0C8;stroke-width:1.2;opacity:.7}.nubesvg .nbray{fill:none;stroke:#F2D16B;stroke-width:2.2}.nubesvg .nbhalo{fill:none;stroke:#EDE9DD;stroke-width:1.2;opacity:.6}.cllec{border-left:3px solid #7FA35B;padding:2px 0 2px 14px;margin:14px 0}.nbtab summary{cursor:pointer;color:var(--lap,#C9A227);font-weight:600;margin:6px 0}.nbtw{overflow-x:auto}.nbt{border-collapse:collapse;font-size:14.5px;width:100%}.nbt th,.nbt td{border-bottom:1px solid #2a3a2a;padding:6px 8px;text-align:left;vertical-align:top}.nbt thead th{color:#AFB8AC;font-weight:600}.nbt small{color:#AFB8AC;display:block;font-weight:400}.cuidx{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px}.cusis{border:1px solid var(--line,#2a3a2a);border-radius:12px;padding:4px 16px;margin:10px 0}.cusis summary{cursor:pointer;padding:8px 0}.cusis summary h4{display:inline;margin:0}.cusis summary span{display:block;opacity:.8}.cucif{display:grid;grid-template-columns:minmax(10em,1fr) 2fr;gap:4px 14px}.cucif dt{opacity:.8}.cucif dd{margin:0}</style>\n' + _poblaciones_html('../') + '\n' + _pbp[_pbi:]
_cvp = SALIDA['covid/index.html']; _cvi = _cvp.find('<h2')
SALIDA['covid/index.html'] = _cvp[:_cvi] + '<h2 id="fichas">Para entender</h2>\n<style>.nubes{margin:12px 0}.nubesvg{width:100%;min-width:640px;height:auto;display:block}.nubesvg .nbs{font-size:12.5px;fill:#AFB8AC}.nubesvg .nbn{font-size:14.5px;fill:#E8E2CF;font-weight:600}.nubesvg .nbz{font-size:13px;fill:#8FA38F;letter-spacing:.04em}.nubesvg .nbax{stroke:#5E6B5E;stroke-width:1}.nubesvg .nbtp{stroke:#C9A227;stroke-width:1;stroke-dasharray:5 4}.nubesvg .nbci{fill:none;stroke:#EDE9DD;stroke-width:2;stroke-linecap:round;opacity:.9}.nubesvg .nbll{stroke:#7FA0C8;stroke-width:1.2;opacity:.7}.nubesvg .nbray{fill:none;stroke:#F2D16B;stroke-width:2.2}.nubesvg .nbhalo{fill:none;stroke:#EDE9DD;stroke-width:1.2;opacity:.6}.cllec{border-left:3px solid #7FA35B;padding:2px 0 2px 14px;margin:14px 0}.nbtab summary{cursor:pointer;color:var(--lap,#C9A227);font-weight:600;margin:6px 0}.nbtw{overflow-x:auto}.nbt{border-collapse:collapse;font-size:14.5px;width:100%}.nbt th,.nbt td{border-bottom:1px solid #2a3a2a;padding:6px 8px;text-align:left;vertical-align:top}.nbt thead th{color:#AFB8AC;font-weight:600}.nbt small{color:#AFB8AC;display:block;font-weight:400}.cuidx{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px}.cusis{border:1px solid var(--line,#2a3a2a);border-radius:12px;padding:4px 16px;margin:10px 0}.cusis summary{cursor:pointer;padding:8px 0}.cusis summary h4{display:inline;margin:0}.cusis summary span{display:block;opacity:.8}.cucif{display:grid;grid-template-columns:minmax(10em,1fr) 2fr;gap:4px 14px}.cucif dt{opacity:.8}.cucif dd{margin:0}</style>\n' + _covid_html('../') + '\n' + _cvp[_cvi:]
_esp = SALIDA['estrellas/index.html']; _esi = _esp.find('<h2')
SALIDA['estrellas/index.html'] = _esp[:_esi] + '<h2 id="fichas">Para entender</h2>\n<style>.nubes{margin:12px 0}.nubesvg{width:100%;min-width:640px;height:auto;display:block}.nubesvg .nbs{font-size:12.5px;fill:#AFB8AC}.nubesvg .nbn{font-size:14.5px;fill:#E8E2CF;font-weight:600}.nubesvg .nbz{font-size:13px;fill:#8FA38F;letter-spacing:.04em}.nubesvg .nbax{stroke:#5E6B5E;stroke-width:1}.nubesvg .nbtp{stroke:#C9A227;stroke-width:1;stroke-dasharray:5 4}.nubesvg .nbci{fill:none;stroke:#EDE9DD;stroke-width:2;stroke-linecap:round;opacity:.9}.nubesvg .nbll{stroke:#7FA0C8;stroke-width:1.2;opacity:.7}.nubesvg .nbray{fill:none;stroke:#F2D16B;stroke-width:2.2}.nubesvg .nbhalo{fill:none;stroke:#EDE9DD;stroke-width:1.2;opacity:.6}.cllec{border-left:3px solid #7FA35B;padding:2px 0 2px 14px;margin:14px 0}.nbtab summary{cursor:pointer;color:var(--lap,#C9A227);font-weight:600;margin:6px 0}.nbtw{overflow-x:auto}.nbt{border-collapse:collapse;font-size:14.5px;width:100%}.nbt th,.nbt td{border-bottom:1px solid #2a3a2a;padding:6px 8px;text-align:left;vertical-align:top}.nbt thead th{color:#AFB8AC;font-weight:600}.nbt small{color:#AFB8AC;display:block;font-weight:400}.cuidx{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px}.cusis{border:1px solid var(--line,#2a3a2a);border-radius:12px;padding:4px 16px;margin:10px 0}.cusis summary{cursor:pointer;padding:8px 0}.cusis summary h4{display:inline;margin:0}.cusis summary span{display:block;opacity:.8}.cucif{display:grid;grid-template-columns:minmax(10em,1fr) 2fr;gap:4px 14px}.cucif dt{opacity:.8}.cucif dd{margin:0}</style>\n' + _estrellas_html('../') + '\n' + '<h2 id="sinfecha">Sin fecha segura</h2>' + _sinfecha_html(EST, 'es', 'estrellas/', '../').split('</h3>',1)[1] + _esp[_esi:]

# Página interactiva «Las ciencias» (Fase III): la plantilla scripts/web/ciencias.html más los estilos, la carga de datos y el gráfico de hitos de index.html.
def _ciencias():
    ix = open(os.path.join(RAIZ, 'atlas', 'index.html'), encoding='utf-8').read()
    css = ''.join('<style>%s</style>' % x for x in re.findall(r'<style>(.*?)</style>', ix, re.S))
    fv = re.search(r'<script>(/\* Los datos se piden con la versión.*?)</script>', ix, re.S).group(1)
    i = ix.index('function temaT('); j = ix.index("temaT('mt'", i)
    ver = re.search(r'<span class="ver">(.*?)</span>', ix).group(1)
    t = open(os.path.join(RAIZ, 'scripts', 'web', 'ciencias.html'), encoding='utf-8').read()
    t = re.sub(r'<!-- Plantilla.*?-->\n', '', t, flags=re.S)
    for k, v in (('{{CSS}}', css), ('{{FETCHV}}', fv), ('{{TEMAT}}', ix[i:j].rstrip()), ('{{VER}}', ver), ('{{VERPIE}}', 'v' + VERSION), ('{{BASE}}', BASE), ('{{NHC}}', str(len(CIE['hitos']))), ('{{NHT}}', str(len(TEC['hitos']))), ('{{NZT}}', str(len({h['z'] for h in TEC['hitos']}))), ('{{NHK}}', str(len(COM['hitos']))), ('{{NZK}}', str(len({h['z'] for h in COM['hitos']}))), ('{{NHP}}', str(len(PRG['hitos']))), ('{{NZP}}', str(len({h['z'] for h in PRG['hitos']}))), ('{{NHI}}', str(len(IAD['hitos']))), ('{{NHL}}', str(len(CLI['hitos']))), ('{{NZL}}', str(len({h['z'] for h in CLI['hitos']}))), ('{{CLIMA}}', _clima_html('../')), ('{{QUIMICA}}', _quimica_html('../')), ('{{ESTRELLAS}}', _estrellas_html('../')), ('{{ESTSF}}', _sinfecha_html(EST, 'es', 'estrellas/', '../')), ('{{NHE}}', str(len(EST['hitos']))), ('{{NZE}}', str(len({h['z'] for h in EST['hitos']}))), ('{{NHQ}}', str(len(QUI['hitos']))), ('{{NZQ}}', str(len({h['z'] for h in QUI['hitos']}))), ('{{NZI}}', str(len({h['z'] for h in IAD['hitos']}))), ('{{NZC}}', str(len({h['z'] for h in CIE['hitos']}))), ('{{DESC}}', E(recorta('Las ciencias, Fase III del atlas: la historia de las ciencias (%d hitos), de la tecnología (%d hitos), de la computación (%d hitos), de los lenguajes de programación (%d hitos) de la inteligencia artificial (%d hitos) y del clima (%d hitos) en todo el mundo, con fecha, grado de certeza y fuentes, vínculos entre tradiciones, cruces con las otras disciplinas y simulaciones que genera el navegador.' % (len(CIE['hitos']), len(TEC['hitos']), len(COM['hitos']), len(PRG['hitos']), len(IAD['hitos']), len(CLI['hitos'])))))):
        t = t.replace(k, v)
    SALIDA['ciencias/index.html'] = t
    PAGINAS.append(('ciencias/', '0.8'))
_ciencias()


MED = jl('datos/medicina.json')
_mdesc2 = 'Historia de la medicina, primer capítulo de la Fase IV del atlas: %d hitos de %d zonas del mundo, de las trepanaciones del Neolítico a las vacunas de ARN mensajero, con fecha, grado de certeza y fuentes; %d vínculos y %d campos con su historia. Explica, no prescribe.' % (len(MED['hitos']), len({h['z'] for h in MED['hitos']}), len(MED['vinculos']), len(MED.get('ramas', [])))
tema_pagina(MED, 'medicina/', 'medicina', 'Historia de la medicina',
            'Cómo han entendido las sociedades la enfermedad y cómo aprendieron a curar: Egipto, Mesopotamia, Grecia, la India, China, el mundo islámico, África, América y Europa. Se distingue lo que una cultura practicó de lo que se ha demostrado que funciona. Los remedios se cuentan como historia, sin cantidades, preparaciones ni modos de uso; nada de esta página sustituye la atención de un profesional sanitario. Está pendiente de revisión por profesionales cualificados. Es el primer capítulo de <a href="../vida/">La vida, el cuerpo y la medicina</a>, la Fase IV del atlas.',
            _mdesc2, 'Los campos de la medicina', 'Ocho campos: anatomía y fisiología, cirugía y anestesia, remedios y fármacos, epidemias y salud pública, microbios y vacunas, diagnóstico e imagen, hospitales, escuelas y ética, sistemas médicos de tradición.', 'Tipos', 'Campos', pag='vida/')
# Página interactiva «La vida, el cuerpo y la medicina» (Fase IV), con la misma mecánica que «Las ciencias».
CUE = jl('datos/cuerpo.json')
def _cuerpo_html():
    MH = {h['id']: h for h in MED['hitos']}
    CH = {h['id']: h for h in jl('datos/ciencia.json')['hitos']}
    FU = {f['id']: f for f in CUE['fuentes']}
    def fuentes(ids):
        return '<p class="src">Fuentes: ' + '; '.join('<a href="%s">%s</a>' % (E(FU[i]['enlace']), E(FU[i]['titulo'])) for i in ids) + '.</p>'
    o = ['<nav class="cuidx" aria-label="Sistemas del cuerpo">' + ' '.join('<a class="chip" href="#cu-%s">%s</a>' % (s['id'], E(s['n'])) for s in CUE['sistemas']) + '</nav>']
    for s in CUE['sistemas']:
        o.append('<details class="cusis" id="cu-%s"><summary><h4>%s</h4><span>%s</span></summary>' % (s['id'], E(s['n']), E(s['facil'])))
        if s.get('img'): o.append('<img class="cuimg" src="../%s" width="800" height="600" alt="%s" loading="lazy" decoding="async">' % (E(s['img']), E(s['img_alt'])))
        o.append('<p>%s</p>' % E(s['tx']))
        if s.get('cifras'):
            o.append('<dl class="cucif">' + ''.join('<dt>%s</dt><dd>%s</dd>' % (E(c[0]), E(c[1])) for c in s['cifras']) + '</dl>')
        for k, t in (('evol', 'Evolución'), ('quim', 'Química y física'), ('hist', 'Historia')):
            o.append('<h5>%s</h5><p>%s</p>' % (t, E(s[k])))
        enl = ['<a href="../medicina/#%s">%s</a>' % (i, E(MH[i]['t'])) for i in s.get('med', [])] + ['<a href="../ciencia/#%s">%s</a>' % (i, E(CH[i]['t'])) for i in s.get('cien', [])]
        if enl: o.append('<p class="cuenl">En el atlas: ' + ' · '.join(enl) + '.</p>')
        if s.get('deb'): o.append('<p class="cudeb"><b>Se discute.</b> %s</p>' % E(s['deb']))
        o.append(fuentes(s['fu']) + '</details>')
    return '\n'.join(o)
SAL = jl('datos/salud.json')
def _salud_html():
    MH = {h['id']: h for h in MED['hitos']}
    FU = {f['id']: f for f in SAL['fuentes']}
    o = ['<nav class="cuidx" aria-label="Bloques de Entender la salud">' + ' '.join('<a class="chip" href="#sa-%s">%s</a>' % (g['id'], E(g['n'])) for g in SAL['grupos']) + '</nav>']
    for g in SAL['grupos']:
        o.append('<h3 class="pzh" id="sa-%s">%s</h3><p class="hint" style="max-width:80ch">%s</p>' % (g['id'], E(g['n']), E(g['tx'])))
        for t in SAL['temas']:
            if t['g'] != g['id']: continue
            o.append('<details class="cusis" id="sa-%s"><summary><h4>%s</h4><span>%s</span></summary><p>%s</p>' % (t['id'], E(t['n']), E(t['facil']), E(t['tx'])))
            if t.get('cifras'): o.append('<dl class="cucif">' + ''.join('<dt>%s</dt><dd>%s</dd>' % (E(c[0]), E(c[1])) for c in t['cifras']) + '</dl>')
            if t.get('hist'): o.append('<h5>Historia</h5><p>%s</p>' % E(t['hist']))
            if t.get('med'): o.append('<p class="cuenl">En el atlas: ' + ' · '.join('<a href="../medicina/#%s">%s</a>' % (i, E(MH[i]['t'])) for i in t['med']) + '.</p>')
            if t.get('deb'): o.append('<p class="cudeb"><b>Matices.</b> %s</p>' % E(t['deb']))
            o.append('<p class="src">Fuentes: ' + '; '.join('<a href="%s">%s</a>' % (E(FU[i]['enlace']), E(FU[i]['titulo'])) for i in t['fu']) + '.</p></details>')
    return '\n'.join(o)
def _etapas_html():
    FU = {f['id']: f for f in CUE['fuentes']}
    o = ['<ol class="cuet">']
    for x in CUE['etapas']:
        o.append('<li id="cu-%s"><h4>%s <small>%s</small></h4><p>%s</p>' % (x['id'], E(x['n']), E(x['cuando']), E(x['tx'])))
        if x.get('hitos'): o.append('<ul class="cuhit">' + ''.join('<li>%s</li>' % E(h) for h in x['hitos']) + '</ul>')
        if x.get('nota'): o.append('<p class="cudeb"><b>Mito o debate.</b> %s</p>' % E(x['nota']))
        o.append('<p class="src">Fuentes: ' + '; '.join('<a href="%s">%s</a>' % (E(FU[i]['enlace']), E(FU[i]['titulo'])) for i in x['fu']) + '.</p></li>')
    o.append('</ol>')
    return '\n'.join(o)
def _vida():
    ix = open(os.path.join(RAIZ, 'atlas', 'index.html'), encoding='utf-8').read()
    css = ''.join('<style>%s</style>' % x for x in re.findall(r'<style>(.*?)</style>', ix, re.S))
    fv = re.search(r'<script>(/\* Los datos se piden con la versión.*?)</script>', ix, re.S).group(1)
    i = ix.index('function temaT('); j = ix.index("temaT('mt'", i)
    ver = re.search(r'<span class="ver">(.*?)</span>', ix).group(1)
    t = open(os.path.join(RAIZ, 'scripts', 'web', 'vida.html'), encoding='utf-8').read()
    t = re.sub(r'<!-- Plantilla.*?-->\n', '', t, flags=re.S)
    for k, v in (('{{CSS}}', css), ('{{FETCHV}}', fv), ('{{TEMAT}}', ix[i:j].rstrip()), ('{{VER}}', ver), ('{{VERPIE}}', 'v' + VERSION), ('{{BASE}}', BASE), ('{{NHMD}}', str(len(MED['hitos']))), ('{{POBLACIONES}}', _poblaciones_html('../')), ('{{NHPB}}', str(len(POB['hitos']))), ('{{NZPB}}', str(len({h['z'] for h in POB['hitos']}))), ('{{COVID}}', _covid_html('../')), ('{{NHCV}}', str(len(CV['hitos']))), ('{{NZCV}}', str(len({h['z'] for h in CV['hitos']}))), ('{{CUERPO}}', _cuerpo_html()), ('{{ETAPAS}}', _etapas_html()), ('{{SALUD}}', _salud_html()), ('{{NZMD}}', str(len({h['z'] for h in MED['hitos']}))), ('{{DESC}}', E(recorta('La vida, el cuerpo y la medicina, Fase IV del atlas: la historia de la medicina (%d hitos) en todo el mundo, los sistemas del cuerpo humano y las etapas de la vida, de las trepanaciones del Neolítico a las vacunas de ARN mensajero, con fecha, grado de certeza y fuentes. Explica, no prescribe.' % len(MED['hitos']))))):
        t = t.replace(k, v)
    SALIDA['vida/index.html'] = t
    PAGINAS.append(('vida/', '0.8'))
_vida()

# ---------- Fase V: «La curiosidad como puerta» (/curiosidad/humor/), desde datos/curiosidad/humor.json ----------
# Lo que lleva la etiqueta «fic» (ficción intencional, solo en el Instituto) nunca entra en el buscador, en llms.txt ni en la sorpresa.
HUM = jl('datos/curiosidad/humor.json')
HUM_ET = {'doc': 'Documentado', 'hip': 'Hipótesis o debate', 'sat': 'Sátira', 'fic': 'Ficción intencional'}
HUM_NV = {1: 'Sin conocimientos previos', 2: 'Con algo de contexto', 3: 'Especializado'}
_HUM_HIT = {}
def _hum_hito(k, i):
    if k not in _HUM_HIT: _HUM_HIT[k] = {h['id']: h['t'] for h in jl('datos/%s.json' % k)['hitos']}
    return _HUM_HIT[k][i]
HUM_ES = {'vigente': 'Vigente', 'modificada': 'Vigente, con cambios', 'derogada': 'Derogada', 'historica': 'Histórica', 'no_verificada': 'No verificada', 'falsa': 'Falsa: nunca existió así'}
HUM_TI = {'satira': 'Sátira', 'observacion': 'Observación', 'hipotesis': 'Hipótesis', 'principio': 'Regla de experiencia'}
def _hum_pseudo(f):
    P = f.get('pseudo')
    if not P: return ''
    return '<p class="formula">«%s»</p><p class="tipo"><b>Qué tipo de «ley» es:</b> %s. <b>Origen:</b> %s.</p>' % (E(P['formula']), HUM_TI[P['tipo']], E(P['origen']))
def _hum_ley(f, FU):
    L = f.get('ley')
    if not L: return ''
    o = FU[L['oficial']]
    dl = '<dl class="ley"><dt>Jurisdicción</dt><dd>%s</dd><dt>Norma</dt><dd>%s</dd>%s<dt>Estado</dt><dd><span class="estado es-%s">%s</span></dd><dt>Comprobada</dt><dd>%s</dd></dl>' % (
        E(L['jur']), E(L['norma']), ('<dt>Fecha</dt><dd>%s</dd>' % E(L['fecha'])) if L.get('fecha') else '', L['estado'], HUM_ES[L['estado']], fecha_larga(L['comprobada']))
    if L.get('texto'):
        dl += '<blockquote class="orig" lang="en">%s</blockquote><p class="tipo">Texto original en inglés. Fuente: <a href="%s" rel="noopener">%s</a>.</p>' % (E(L['texto']), E(o['enlace']), E(o['titulo']))
    else:
        dl += '<p class="tipo">Fuente que lo desmiente: <a href="%s" rel="noopener">%s</a>.</p>' % (E(o['enlace']), E(o['titulo']))
    return dl
HUM_COL = {'errores': 'Errores y lo que enseñaron', 'inventos': 'Inventos extravagantes', 'descubrimientos': 'Descubrimientos inesperados', 'ig': 'Investigaciones auténticas (Ig Nobel)', 'anecdotas': 'Anécdotas documentadas'}
def _hum_real(f):
    R = f.get('real')
    if not R: return ''
    return '<p class="tipo">Colección: %s</p>' % HUM_COL[R['col']], '<dl class="ley real"><dt>Por qué parece insólito</dt><dd>%s</dd><dt>Qué pruebas hay</dt><dd>%s</dd><dt>Qué se entiende</dt><dd>%s</dd><dt>Qué se aprende</dt><dd>%s</dd></dl>' % (E(R['insolito']), E(R['evidencia']), E(R['disciplina']), E(R['aprende']))
def _hum_aut(f):
    A = f.get('aut')
    if not A: return ''
    mn = {m['id']: m['n'] for m in HUM['mecanismos']}
    return '<p class="tipo"><b>%s</b> · %s</p>' % (E(A['quien']), E(A['cuando'])), '<p class="aprende"><b>¿Qué podemos aprender de su manera de hacer humor?</b> %s</p><p class="tipo">Mecanismos: %s.</p>' % (E(A['aprende']), ', '.join('<a href="#mecanismos">%s</a>' % E(mn[k]) for k in A['mec']))
HUM_PT = {'logica': 'Paradoja lógica', 'contradiccion': 'Contradicción aparente', 'contraintuitivo': 'Resultado contraintuitivo', 'abierto': 'Problema abierto'}
HUM_PE = {'resuelta': 'Resuelta', 'discutida': 'Discutida', 'abierta': 'Abierta, sin solución'}
def _hum_par(f):
    P = f.get('par')
    if not P: return ''
    return ('<p class="tipo">%s · <span class="estado es-%s">%s</span></p><p class="formula">%s</p>' % (HUM_PT[P['tipo']], P['estado'], HUM_PE[P['estado']], E(P['plant'])),
            '<details class="revela"><summary>Piensa tu respuesta y ábrela</summary><p><b>La respuesta intuitiva:</b> %s</p><p><b>La explicación:</b> %s</p></details>' % (E(P['intuicion']), E(P['expl'])))
def _hum_ficha(f, FU):
    fu = ''.join('<li>%s (%s). <a href="%s" rel="noopener">%s</a>. %s</li>' % (E(FU[i]['autoria']), E(str(FU[i]['anio'])), E(FU[i]['enlace']), E(FU[i]['titulo']), E(FU[i]['licencia'])) for i in f.get('fu', []))
    con = ', '.join('<a href="../../%s/#%s">%s</a>' % (k, i, E(_hum_hito(k, i))) for k, i in f.get('con', []))
    p1, p2 = _hum_par(f) or ('', '')
    r1, r2 = _hum_real(f) or ('', '')
    a1, a2 = _hum_aut(f) or ('', '')
    return ('<article class="fi" id="f-%s" data-p="%s"%s><span class="et et-%s">%s</span> <span class="nv">%s</span><h3>%s</h3>%s<p>%s</p>%s%s%s%s%s</article>' % (
        f['id'], ' '.join(f['p']), (' data-mec="%s"' % ' '.join(f['aut']['mec'])) if f.get('aut') else '', f['et'], HUM_ET[f['et']], HUM_NV[f['nv']], E(f['t']), _hum_pseudo(f) + r1 + a1 + p1, E(f['tx']), _hum_ley(f, FU) + r2 + a2 + p2,
        (('<details class="revela hist"><summary>Leer la historia: %s</summary>%s' % (E(f['hist_t']), ''.join('<p>%s</p>' % E(x) for x in f['hist']))
          + (('<div class="verdad"><p><b>Lo que es verdad en esta historia</b></p><ul>%s</ul></div>' % ''.join('<li>%s</li>' % E(x) for x in f['ver'])) if f.get('ver') else '') + '</details>') if f.get('hist') else '')
        + (('<p class="prueba"><b>Para probar:</b> %s</p>' % E(f['prueba'])) if f.get('prueba') else ''),
        ('<p class="nodem"><b>Lo que no demuestra:</b> %s</p>' % E(f['no'])) if f.get('no') else '',
        ('<p class="con">En el atlas: %s.</p>' % con) if con else '',
        ('<details><summary>Fuentes</summary><ol>%s</ol></details>' % fu) if fu else ''))
HUM_LE = {'vigente': 'Vigente', 'modificada': 'Vigente, con cambios', 'derogada': 'Derogada', 'resolucion': 'Resolución, no ley', 'proyecto': 'Nunca fue ley'}
def _hum_lista():
    L = HUM.get('lista_eeuu')
    if not L: return ''
    return ('<h3 id="eeuu" style="margin-top:30px">%d leyes de Estados Unidos que parecen un chiste</h3><p class="intro">%s</p><ol class="lista">%s</ol><p class="tipo">Comprobadas el %s.</p>' % (
        len(L['items']), E(L['nota']), ''.join('<li id="l-%s"><span class="estado es-%s">%s</span> <b>%s.</b> %s <a href="%s" rel="noopener">%s</a></li>' % (
            it['id'], it['estado'], HUM_LE[it['estado']], E(it['jur']), E(it['x']), E(it['url']), E(it['norma'])) for it in L['items']), fecha_larga(L['comprobada'])))
def _hum_paradojas(FU):
    L = HUM.get('lista_paradojas')
    if not L: return ''
    EN = {x['id']: x for x in ESC}
    def esc_(ks): return ', '.join('<a href="../../pensamiento/%s/">%s</a>' % (SE[k], E(EN[k]['n'])) for k in ks)
    out = []
    for it in L['items']:
        orig = ('Escuela: %s.' % esc_(it['esc'])) if it.get('esc') else ''
        if it.get('ctx'): orig += (' ' if orig else '') + 'Contexto en el atlas: %s.' % esc_(it['ctx'])
        if it.get('sinesc'): orig += (' ' if orig else '') + E(it['sinesc'])
        con = [('../../%s/#%s' % (k, i), _hum_hito(k, i)) for k, i in it.get('con', [])] + [('../../' + u, t) for t, u in it.get('enl', [])]
        fu = ''.join('<li>%s (%s). <a href="%s" rel="noopener">%s</a>. %s</li>' % (E(FU[i]['autoria']), E(str(FU[i]['anio'])), E(FU[i]['enlace']), E(FU[i]['titulo']), E(FU[i]['licencia'])) for i in it['fu'])
        out.append('<li id="p-%s"><b>%s</b> <span class="estado es-%s">%s</span><p class="formula">%s</p>'
                   '<details class="revela"><summary>Piensa tu respuesta y abre el desarrollo</summary><p>%s</p></details>'
                   '<p class="tipo"><b>Quién:</b> %s · <b>Cuándo:</b> %s</p><p class="tipo">%s</p>%s'
                   '<details><summary>Fuentes</summary><ol>%s</ol></details></li>' % (
            it['id'], E(it['n']), it['estado'], HUM_PE[it['estado']], E(it['q']), E(it['des']), E(it['aut']), E(it['fecha']), orig,
            ('<p class="con">En el atlas: %s.</p>' % ', '.join('<a href="%s">%s</a>' % (u, E(t)) for u, t in con)) if con else '', fu))
    return ('<h3 id="lista-paradojas" style="margin-top:30px">%d paradojas famosas</h3><p class="intro">%s</p><ol class="lista parlista">%s</ol>' % (
        len(L['items']), E(L['nota']), ''.join(out)))
def _hum_md_linea(t):
    t = E(t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    return re.sub(r'\*(.+?)\*', r'<i>\1</i>', t)


def _hum_instituto():
    """Convierte datos/curiosidad/instituto.md (Markdown sencillo) en el texto del Instituto.
    La sección «esta vez en serio» lleva su propio estilo: es la única que no es ficción."""
    p = os.path.join(RAIZ, 'datos', 'curiosidad', 'instituto.md')
    if not os.path.exists(p): return ''
    out, lista, serio = [], None, False
    def cierra():
        nonlocal lista
        if lista: out.append('</%s>' % lista); lista = None
    for l in open(p, encoding='utf-8').read().split('\n'):
        s = l.strip()
        if not s: cierra(); continue
        if s.startswith('# '): cierra(); continue
        if s.startswith('## '):
            cierra()
            if serio: out.append('</div>')
            serio = 'en serio' in s
            out.append(('<div class="inst-serio"><span class="et" style="color:#9FD3A0">Esto no es ficción</span>' if serio else '') + '<h4>%s</h4>' % _hum_md_linea(s[3:]))
            continue
        if s.startswith('### '): cierra(); out.append('<h5>%s</h5>' % _hum_md_linea(s[4:])); continue
        if s == '---':
            cierra()
            if serio: out.append('</div>'); serio = False
            out.append('<hr>'); continue
        mo = re.match(r'(\d+)\. (.*)', s)
        if mo or s.startswith('- '):
            tipo = 'ol' if mo else 'ul'
            if lista != tipo: cierra(); out.append('<%s>' % tipo); lista = tipo
            out.append('<li>%s</li>' % _hum_md_linea(mo.group(2) if mo else s[2:])); continue
        cierra(); out.append('<p>%s</p>' % _hum_md_linea(s))
    cierra()
    if serio: out.append('</div>')
    return '<div class="inst-texto">%s</div>' % ''.join(out)


def _humor():
    FU = {f['id']: f for f in HUM['fuentes']}
    est = '<ul class="estaciones">' + ''.join(
        '<li class="est %s"><img class="estim" src="../../img/secciones/humor/%s-p.webp" width="640" height="360" alt="" loading="lazy" decoding="async"><span class="n" aria-hidden="true">%d</span><h3>%s</h3><p class="q">%s</p><p>%s</p>%s<span class="st">%s</span></li>' % (
            'abierta' if e['estado'] == 'abierta' else 'proxima', e['img'], e['n'],
            ('<a href="#%s">%s</a>' % (e['id'], E(e['t']))) if e['estado'] == 'abierta' else E(e['t']), E(e['q']), E(e['sub']),
            '<p class="ins">Incluirá el Instituto Superior de Complicación de lo Evidente: ficción declarada, en rojo.</p>' if e['id'] == 'lab' else '',
            'Abierta' if e['estado'] == 'abierta' else 'En preparación') for e in HUM['estaciones']) + '</ul>'
    sec = []
    for e in HUM['estaciones']:
        if e['estado'] != 'abierta': continue
        fs = [f for f in HUM['fichas'] if f['e'] == e['id'] and f['et'] != 'fic']
        extra = ''
        if e['id'] == 'chiste':
            extra = ('<h3 id="mecanismos" style="margin-top:28px">Diez mecanismos</h3><p class="intro">Pueden coexistir en un mismo chiste. No son una taxonomía cerrada: son herramientas para mirar.</p><ul class="mecs">%s</ul>'
                     '<h3 id="niveles" style="margin-top:28px">Tres niveles de conocimiento previo</h3><p class="intro">No son niveles de calidad ni de inteligencia: la complejidad de un chiste no mide su gracia ni a quien lo escucha.</p>'
                     '<ul class="niveles"><li><b>Humor cotidiano:</b> no exige referencias especializadas.</li><li><b>Humor cultural:</b> necesita cierto contexto histórico, artístico o social.</li><li><b>Humor especializado:</b> permite descubrir o poner en práctica conocimientos de una disciplina.</li></ul>'
                     '<div class="taller exp" id="taller"><span class="et et-doc" style="color:var(--nar)">Taller</span><h3>Desmonta un chiste</h3><p>Primero el chiste; después, cómo está hecho. Nada se califica ni se guarda.</p>'
                     '<div class="elige" id="tElige" role="group" aria-label="Elige un chiste"></div><p class="origen" id="tOrigen"></p>'
                     '<div class="paso"><h4>1. ¿Dónde cambia lo que esperabas?</h4><p>Toca la parte del chiste donde se rompe la expectativa.</p><div class="partes" id="tPartes"></div><p class="res" id="tGiro" aria-live="polite" hidden></p></div>'
                     '<div class="paso"><h4>2. ¿Qué mecanismos ves?</h4><div class="mchk" id="tMecs"></div><button type="button" class="btn" id="tVer">Comparar con nuestra lectura</button><p class="res" id="tLect" aria-live="polite" hidden></p></div>'
                     '<div class="paso"><h4>3. Cambia el remate</h4><label for="tRemate">Escribe otro final. ¿Sigue habiendo giro? ¿Qué mecanismo usa ahora?</label><input class="remate" id="tRemate" type="text" autocomplete="off"><p class="vista" id="tVista" aria-live="polite"></p><button type="button" class="btn sec" id="tOtro">Otro chiste</button></div></div>'
                     ) % ''.join('<li><b>%s</b>%s</li>' % (E(m['n']), E(m['tx'])) for m in HUM['mecanismos'])
        if e['id'] == 'leyes':
            extra = ('<div class="taller exp" id="juego"><span class="et" style="color:var(--nar)">Juego</span><h3>¿Ley real o disparate?</h3><p>Lee la supuesta ley y elige. Después verás la respuesta con su documento. No hay puntuación: lo que cuenta es comprobar.</p>'
                     '<p class="enun" id="jEnun" aria-live="polite"></p><div class="elige" role="group" aria-label="Tu respuesta"><button type="button" data-r="vigente">Es real y sigue vigente</button><button type="button" data-r="derogada">Existió, pero ya no rige</button><button type="button" data-r="mito">Es un mito: nunca existió</button></div>'
                     '<p class="res" id="jRes" aria-live="polite" hidden></p><button type="button" class="btn sec" id="jOtra">Otra ley</button></div>')
        if e['id'] == 'realidad':
            extra = ('<div class="taller exp" id="unid"><span class="et" style="color:var(--nar)">Experimento</span><h3>El error del Orbiter, en pequeño</h3><p>Un equipo da una fuerza en libras-fuerza; el otro la lee como si fueran newtons. Mueve el valor y mira cuánto se equivoca. (Cálculo del atlas: una libra-fuerza equivale a 4,448 newtons.)</p>'
                     '<div class="arm"><label for="uV">Fuerza enviada</label><input id="uV" type="range" min="1" max="500" value="100"><output id="uVv"></output></div><p class="res" id="uOut" aria-live="polite"></p></div>')
        if e['id'] == 'arte':
            extra = ('<div class="taller exp" id="mfil"><span class="et" style="color:var(--nar)">Explorar</span><h3>¿Quién usa cada mecanismo?</h3><p>Elige un mecanismo de la estación 2 y verás qué creadores lo usan. Pueden coexistir varios en una misma obra.</p>'
                     '<div class="elige" id="mfBot" role="group" aria-label="Mecanismos"></div><p class="res" id="mfOut" aria-live="polite" hidden></p></div>')
        if e['id'] == 'paradojas':
            extra = ('<div class="taller exp" id="monty"><span class="et" style="color:var(--nar)">Experimento</span><h3>Tres puertas</h3><p>Elige una puerta. Te abriré otra con una cabra y podrás quedarte o cambiar.</p>'
                     '<div class="elige" id="mPu" role="group" aria-label="Puertas"><button type="button" data-d="0">Puerta 1</button><button type="button" data-d="1">Puerta 2</button><button type="button" data-d="2">Puerta 3</button></div>'
                     '<p class="res" id="mMsg" aria-live="polite">Elige una puerta.</p><div class="elige" id="mDec" hidden><button type="button" data-k="0">Me quedo</button><button type="button" data-k="1">Cambio</button></div>'
                     '<p class="res" id="mTot" aria-live="polite" hidden></p><button type="button" class="btn" id="mSim">Jugar 10.000 veces de cada manera</button><p class="res" id="mSimOut" aria-live="polite" hidden></p>'
                     '<h3 style="margin-top:22px">¿Cuántos cumpleaños?</h3><p>Probabilidad de que al menos dos personas cumplan años el mismo día (sin contar el 29 de febrero; cálculo del atlas).</p>'
                     '<div class="arm"><label for="cN">Personas</label><input id="cN" type="range" min="2" max="80" value="23"><output id="cNv"></output></div><p class="res" id="cOut" aria-live="polite"></p></div>')
        if e['id'] == 'lab':
            ins = [f for f in HUM['fichas'] if f.get('instituto')]
            extra = ('<div class="labidx"><h3>Los experimentos del atlas</h3><ul class="mecs">'
                     '<li><b><a href="#taller">Desmonta un chiste</a></b>Estación 2: encontrar el giro, los mecanismos y cambiar el remate.</li>'
                     '<li><b><a href="#juego">¿Ley real o disparate?</a></b>Estación 3: verificar antes de creer.</li>'
                     '<li><b><a href="#simu">El simulador de Murphy</a></b>Estación 4: probabilidad y riesgo; las conversaciones de Brooks.</li>'
                     '<li><b><a href="#unid">El error del Orbiter</a></b>Estación 5: las unidades importan.</li>'
                     '<li><b><a href="#mfil">¿Quién usa cada mecanismo?</a></b>Estación 6: los recursos de los creadores.</li>'
                     '<li><b><a href="#monty">Tres puertas y cumpleaños</a></b>Estación 7: la intuición frente a la simulación.</li></ul></div>'
                     '<div class="taller exp" id="leyabs"><span class="et et-sat">Sátira: la escribes tú</span><h3>Fabrica una ley absurda</h3><p>Combina las piezas. Fíjate en cómo suenan las leyes: sujeto, prohibición, circunstancia y excepción.</p>'
                     '<div class="lsel"><label>Quién<select id="lQ"><option>Todo ciudadano</option><option>Ningún funcionario</option><option>Los propietarios de paraguas</option><option>Los menores de noventa años</option></select></label>'
                     '<label>Qué<select id="lA"><option>silbar</option><option>llevar una cuchara en el bolsillo</option><option>mirar fijamente al mar</option><option>contar ovejas en voz alta</option></select></label>'
                     '<label>Cuándo<select id="lC"><option>los martes</option><option>en presencia de una gallina</option><option>a menos de tres metros de un ascensor</option><option>durante la luna llena</option></select></label>'
                     '<label>Excepción<select id="lE"><option>salvo autorización notarial</option><option>excepto en años bisiestos</option><option>a menos que lo haga cantando</option><option>sin excepción alguna</option></select></label></div>'
                     '<blockquote class="orig" id="lOut" aria-live="polite"></blockquote><p class="tipo">Ley inventada por ti, sin ninguna validez. Para leyes reales que parecen inventadas, mira la <a href="#leyes">estación 3</a>.</p></div>'
                     '<div class="taller exp" id="pomp"><span class="et et-sat">Sátira</span><h3>El generador de discursos pomposos</h3><p>Pulsa y escucha cómo suena una frase que no dice nada. El ejercicio es detectar la diferencia entre complejidad verbal y profundidad.</p>'
                     '<p class="enun" id="pOut" aria-live="polite"></p><button type="button" class="btn" id="pGen">Otro discurso</button></div>'
                     '<div class="taller exp" id="desafio"><span class="et" style="color:var(--nar)">El desafío final</span><h3>Escribe tu propio chiste</h3><p>Original, para el público que quieras. Marca qué mecanismos crees que usa. Nada se guarda ni se envía.</p>'
                     '<label for="dTx">Tu chiste</label><textarea class="remate" id="dTx" rows="3"></textarea><div class="mchk" id="dMec"></div><button type="button" class="btn" id="dOk">Mirar mi chiste</button><p class="res" id="dOut" aria-live="polite" hidden></p></div>'
                     '<section class="instituto" id="instituto" aria-labelledby="t-inst"><figure class="esban"><img src="../../img/secciones/humor/instituto.webp" width="1600" height="900" alt="Un templo clásico con columnas de libros y de bastones de caramelo, engranajes en el frontón y una puerta de arcos que se repiten." loading="lazy" decoding="async"></figure>'
                     '<p class="aviso-rojo" role="note"><b>FICCIÓN INTENCIONAL · INSTITUCIÓN RIGUROSAMENTE FICTICIA.</b> Todo lo que hay en este recuadro lo inventó el atlas: no existe ni ha existido, salvo la última consideración, que va en serio. Es la única parte del atlas donde se permite inventar, y no aparece en el buscador.</p>'
                     '<h3 id="t-inst">Instituto Superior de Complicación de lo Evidente</h3>' + _hum_instituto() + '<h4 style="margin-top:28px">Expedientes sueltos del archivo</h4><div class="fichas">%s</div></section>'
                     '<div class="taller exp cambolo" id="cambolo"><span class="et" style="color:var(--oro)">Premio final</span><h3>El Cambolo Digital</h3><img src="../../img/secciones/humor/cambolo-p.webp" width="640" height="360" alt="Una piedra corriente sobre un pedestal dorado y un cojín de terciopelo, entre dos ramas de laurel." loading="lazy" decoding="async">'
                     '<p>Una piedra digital para quien se haya atrevido a equivocarse, cuestionarse y volver a intentarlo. No premia acertar: premia probar. Edición de un millón de ejemplares únicos idénticos. Valor intelectual: discutible. Valor mineral: ninguno.</p>'
                     '<p class="res" id="cbEst" aria-live="polite"></p><label for="cbNom">Nombre para el certificado (opcional, no se guarda)</label><input class="remate" id="cbNom" type="text" maxlength="40" autocomplete="off">'
                     '<button type="button" class="btn" id="cbOk" disabled>Recibir mi Cambolo</button><p id="cbPdf" hidden><a class="btn sec" style="display:inline-block;text-decoration:none;margin-top:8px" href="../../descargas/certificado-oficial-cambolo-digital.pdf" download>Descargar el Certificado Oficial de Oficialidad (PDF)</a> <span class="tipo">Documento satírico del Instituto: la institución y los firmantes son ficticios.</span></p><p class="tipo">No es un NFT: no hay cartera, ni pago, ni cadena de bloques. Es una imagen que se genera en tu navegador.</p><canvas id="cbCv" width="1200" height="800" hidden></canvas><p id="cbLink"></p></div>'
                     ) % ''.join(_hum_ficha(f, {x["id"]: x for x in HUM["fuentes"]}) for f in ins)
        if e['id'] == 'murphy':
            extra = ('<div class="taller exp" id="simu"><span class="et" style="color:var(--nar)">Experimento</span><h3>El simulador de Murphy</h3><p>Una máquina tiene muchas piezas y cada una falla muy de vez en cuando. ¿Qué probabilidad hay de que falle al menos una? (Cálculo del atlas: si las piezas fallan por separado, la probabilidad de que no falle ninguna es la de cada una multiplicada tantas veces como piezas hay.)</p>'
                     '<div class="arm"><label for="sN">Piezas</label><input id="sN" type="range" min="1" max="1000" value="100"><output id="sNv"></output>'
                     '<label for="sP">Fallo de cada pieza</label><input id="sP" type="range" min="1" max="100" value="10"><output id="sPv"></output></div>'
                     '<p class="res" id="sOut" aria-live="polite"></p><button type="button" class="btn" id="sRun">Probar 1.000 máquinas</button><p class="res" id="sRunOut" aria-live="polite" hidden></p>'
                     '<h3 style="margin-top:22px">Las conversaciones de Brooks</h3><p>Cada persona nueva en un equipo tiene que poder hablar con todas las demás. Con n personas hay n × (n − 1) ÷ 2 parejas posibles.</p>'
                     '<div class="arm"><label for="bN">Personas</label><input id="bN" type="range" min="2" max="50" value="5"><output id="bNv"></output></div><p class="res" id="bOut" aria-live="polite"></p></div>')
        sec.append('<section id="%s" class="in estacion" aria-labelledby="t-%s"><figure class="esban"><img src="../../img/secciones/humor/%s.webp" width="1600" height="900" alt="%s" loading="lazy" decoding="async"></figure><h2 id="t-%s"><span class="num">%d</span>%s</h2><p class="sub">%s</p><p class="preg">%s</p><p class="intro">%s</p><div class="fichas">%s</div><p class="vacio" hidden>Esta estación todavía no tiene nada para esta puerta. Prueba otra.</p>%s%s</section>' % (
            e['id'], e['id'], e['img'], E(e['alt']), e['id'], e['n'], E(e['t']), E(e['sub']), E(e['q']), E(e['tx']), ''.join(_hum_ficha(f, FU) for f in fs), _hum_lista() if e['id'] == 'leyes' else _hum_paradojas(FU) if e['id'] == 'paradojas' else '', extra))
    LC = HUM.get('lecturas')
    if LC:
        sec.append('<section id="lecturas" class="in"><details class="lectura" open><summary><h2 style="display:inline">Lecturas adicionales</h2></summary><p class="intro">%s</p><ul class="lista">%s</ul></details></section>' % (
            E(LC['nota']), ''.join('<li><b>%s</b>, <a href="%s" rel="noopener"><i>%s</i></a>%s (%d). %s</li>' % (E(it['autor']), E(it['url']), E(it['titulo']), (' (<i>%s</i>)' % E(it['orig'])) if it.get('orig') else '', it['anio'], E(it['por'])) for it in LC['items'])))
    datos = json.dumps({'mecanismos': HUM['mecanismos'], 'chistes': HUM['chistes'], 'juego': [{'h': '#f-' + f['id'], 'q': f['juego'], 'e': f['ley']['estado'], 't': 'la ficha «%s»' % f['t'], 'n': f['ley']['norma']} for f in HUM['fichas'] if f.get('juego') and f.get('ley')] + [{'h': '#l-' + it['id'], 'q': it['x'], 'e': it['estado'], 't': 'la lista de Estados Unidos', 'n': it['norma']} for it in HUM.get('lista_eeuu', {}).get('items', []) if it['estado'] in ('vigente', 'modificada', 'derogada') and it['id'] not in ('caran', 'us711')]}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    nf = len([f for f in HUM['fichas'] if f['et'] != 'fic'])
    t = open(os.path.join(RAIZ, 'scripts', 'web', 'humor.html'), encoding='utf-8').read()
    t = re.sub(r'<!-- Plantilla.*?-->\n', '', t, flags=re.S)
    for k, v in (('{{ESTACIONES}}', est), ('{{SECCIONES}}', '\n'.join(sec)), ('{{DATOS}}', datos), ('{{VERPIE}}', 'v' + VERSION), ('{{BASE}}', BASE), ('{{FECHA}}', fecha_larga(FECHA)),
                 ('{{DESC}}', E(recorta('La curiosidad como puerta, Fase V del atlas: el humor, el absurdo, el error y las paradojas en ocho estaciones, con tres puertas (reírme, entender, experimentar). %d fichas con su etiqueta (documentado, hipótesis o debate, sátira o ficción intencional) y sus fuentes, más el taller «Desmonta un chiste».' % nf)))):
        t = t.replace(k, v)
    SALIDA['curiosidad/humor/index.html'] = t
    PAGINAS.append(('curiosidad/humor/', '0.8'))
    SALIDA['curiosidad/index.html'] = '<!DOCTYPE html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<meta name="robots" content="noindex">\n<title>La curiosidad como puerta · Atlas Comparado de las Culturas</title>\n<link rel="canonical" href="%s/curiosidad/humor/">\n<meta http-equiv="refresh" content="0; url=/curiosidad/humor/">\n</head>\n<body>\n<p><a href="/curiosidad/humor/">La curiosidad como puerta: el humor, el absurdo, el error y las paradojas</a></p>\n</body>\n</html>\n' % BASE
_humor()
def _retrato(slug):
    ix = open(os.path.join(RAIZ, 'atlas', 'index.html'), encoding='utf-8').read()
    css = ''.join('<style>%s</style>' % x for x in re.findall(r'<style>(.*?)</style>', ix, re.S))
    ver = re.search(r'<span class="ver">(.*?)</span>', ix).group(1)
    t = open(os.path.join(RAIZ, 'scripts', 'web', slug + '.html'), encoding='utf-8').read()
    t = re.sub(r'<!-- Plantilla.*?-->\n', '', t, flags=re.S)
    for k, v in (('{{CSS}}', css), ('{{VER}}', ver), ('{{VERPIE}}', 'v' + VERSION), ('{{BASE}}', BASE)):
        t = t.replace(k, v)
    SALIDA['vida/%s/index.html' % slug] = t
    PAGINAS.append(('vida/%s/' % slug, '0.6'))
for _r in ('kariko', 'joshi'):
    _retrato(_r)

# tabla comparativa de las lenguas del catálogo
def _familia(l):
    c = cadena(l); f = [x for x in c if x['nivel'] == 'familia']
    return f[0] if f else (l if l['nivel'] == 'familia' else None)
def _primer(lid):  # la fecha más antigua del catálogo: estados, usos y testimonios
    c = [(e['intervalo']['desde'], {'nota': '%s. %s' % (ESTADO.get(e['estado'], e['estado']), e.get('nota', ''))}) for e in LI[lid].get('estados', []) if 'desde' in e['intervalo']]
    c += [(u['intervalo']['desde'], u) for u in USOS_DE.get(lid, []) if 'desde' in u['intervalo']]
    c += [(t['fecha']['desde'], t) for t in TES_DE.get(lid, []) if 'desde' in t.get('fecha', {})]
    return min(c, key=lambda z: z[0]) if c else None
SAG_FUN = {'culto', 'recitacion'}
TABLA = []
for l in LCAT['lenguas']:
    if l['nivel'] not in ('lengua', 'variedad', 'sin_clasificar') and not USOS_DE.get(l['id']): continue
    lid = l['id']; gc = l.get('externos', {}).get('glottolog')
    fa = _familia(l); pr = _primer(lid)
    est = l['estados'][-1]['estado'] if l.get('estados') else None
    if not est and gc in AHOJA and AN[AHOJA[gc]][4]: est = 'g:' + ARB['aes'][str(AN[AHOJA[gc]][4])]
    sag = lid in SAGRADAS or any(u['funcion'] in SAG_FUN for u in USOS_DE.get(lid, []))
    mg = [v for t, v in LEN_ENL.get(lid, []) if (t == 'mapa' and v in MG) or (t == 'moderno' and v in MODI)]
    TABLA.append({'id': lid, 'n': l['nombre'], 'f': fa['nombre'] if fa else '', 'fi': fa['id'] if fa else '',
                  'e': [[x, ESCI[x]['nombre']] for x in ESC_DE.get(lid, [])],
                  'p': [pr[0], pr[1].get('nota') or pr[1].get('descripcion', '')] if pr else None,
                  's': est, 'r': sag, 'h': HABL['H'][gc][:3] if gc in HABL['H'] else None,
                  'm': len(mg), 'pa': l.get('pendiente_atlas', [])})
TABLA.sort(key=lambda t: (t['f'] or 'zzz', t['p'][0] if t['p'] else 99999, t['n']))
SALIDA['lenguas/tabla/tabla.json'] = json.dumps({'v': VERSION, 'L': TABLA}, ensure_ascii=False, separators=(',', ':')) + '\n'
def _est_txt(s): return '' if not s else (s[2:] + ' (Glottolog)') if s.startswith('g:') else ESTADO.get(s, s)
_filas = ''.join('<tr><td><a href="../%s/">%s</a></td><td>%s</td><td>%s</td><td data-v="%s">%s</td><td>%s</td><td>%s</td><td data-v="%s">%s</td><td>%s</td></tr>' % (
    t['id'], E(t['n']), ('<a href="../%s/">%s</a>' % (t['fi'], E(t['f']))) if t['fi'] else '<small>aislada o sin clasificar</small>', ', '.join('<a href="../escrituras/#%s">%s</a>' % (x, E(n)) for x, n in t['e']) or '<small>sin escritura en el catálogo</small>',
    t['p'][0] if t['p'] else 99999, ('%s <small>%s</small>' % (E(yr(t['p'][0])), E(recorta(t['p'][1], 90)))) if t['p'] else '<small>sin fecha</small>',
    E(_est_txt(t['s'])), 'sí' if t['r'] else 'no', t['h'][0] if t['h'] else -1, E(hablantes_txt(t['h'], False)) if t['h'] else '<small>sin cifra</small>',
    ('%d lugares' % t['m'] if t['m'] > 1 else '1 lugar' if t['m'] else '') + ((' · pendiente: ' if t['m'] else 'pendiente: ') + E('; '.join(t['pa'])) if t['pa'] else '') or '<small>sin enlace</small>') for t in TABLA)
_npend = sum(1 for t in TABLA if t['pa'])
desc = 'Las %d lenguas del capítulo «El mundo en lenguajes» comparadas: familia, escritura, primer uso fechado, estado, uso religioso y hablantes.' % len(TABLA)
cuerpo = ('<article><p class="kick">El mundo en lenguajes · tabla comparativa</p><h1>Las lenguas del capítulo, comparadas</h1><p class="resp">%s</p>'
          '<p class="nota">Cómo leerla: la familia es la de Glottolog 5.4. La primera fecha es la más antigua que el catálogo tiene con su fuente (un estado de la lengua, un uso o un testimonio), no el nacimiento de la lengua. El estado es el último que registra el catálogo o, si no lo hay, el de Glottolog. «Uso religioso» marca las lenguas de lo sagrado y las que tienen usos de culto, recitación o canto. Los hablantes son la cifra de Wikidata. La última columna cuenta los pueblos, reinos y acontecimientos del mapa general enlazados con la lengua; «pendiente» señala las culturas que el atlas aún debe incluir (%d lenguas). Pulse una cabecera para ordenar.</p>'
          '<div class="tabla"><table id="tcomp"><thead><tr><th>Lengua</th><th>Familia</th><th>Escritura</th><th>Primera fecha</th><th>Estado</th><th>Uso religioso</th><th>Hablantes</th><th>En el atlas</th></tr></thead><tbody>%s</tbody></table></div>'
          '<p class="nota">Los datos de la tabla, en <a href="tabla.json">tabla.json</a>. Las mismas cifras están en <a href="../../#lenguas">el capítulo interactivo</a>.</p></article>'
          '<script>(function(){var t=document.getElementById("tcomp");t.querySelectorAll("th").forEach(function(th,i){th.style.cursor="pointer";var asc=1;th.addEventListener("click",function(){var b=t.tBodies[0],r=[].slice.call(b.rows);'
          'r.sort(function(x,y){var a=x.cells[i],c=y.cells[i],va=a.dataset.v,vc=c.dataset.v;if(va!==undefined)return asc*(va-vc);return asc*a.textContent.localeCompare(c.textContent,"es")});asc=-asc;r.forEach(function(z){b.appendChild(z)})})})})();</script>') % (
    E(desc), _npend, _filas)
pagina('lenguas/tabla/', 'Tabla comparativa de las lenguas del capítulo', desc, cuerpo,
       [articulo('Tabla comparativa de las lenguas', desc, 'lenguas/tabla/')],
       [('El mundo en lenguajes', 'lenguas/'), ('Tabla comparativa', 'lenguas/tabla/')], '0.6', abrir=('#lenguas', 'Abrir el capítulo interactivo'))

# las lenguas habladas del mundo, región por región
HRES = []
for reg in AREG:
    D = jl('datos/lenguas/habladas/%s.json' % reg); nomr = AREGN[reg]; ruta = 'lenguas/habladas/%s/' % reg; rel = '../../../'
    filas = [(x[0], x[1], x[4], x[5], x[6], x[7]) for x in D['L']] + [(x[0], x[1], x[2], x[3], x[4], x[5]) for x in D['S']]
    sin_punto = {x[0] for x in D['S']}
    por = {}
    for f in filas: por.setdefault(f[2], []).append(f)
    def item(f):
        gc, nm, g, a, iso, y = f; es = HABL['E'].get(gc)
        bits = [E(nm)] if es and es != nm else []
        bits += [x for x in (E(iso) if iso else '', E(D['aes'][str(a)]) if a else '', 'documentada desde %s' % yr(y) if y else '', E(hablantes_txt(HABL['H'][gc], False)) if gc in HABL['H'] else '', 'sin coordenadas' if gc in sin_punto else '') if x]
        ln = []
        if gc in GC_CAT: ln.append('<a href="%slenguas/%s/">su historia en el capítulo</a>' % (rel, GC_CAT[gc]))
        fu = FUENTES_DE_LENGUA.get(('g', gc), [])
        if fu: ln.append('fuentes del atlas: ' + ', '.join('<a href="%sfuentes/%s/">%s</a>' % (rel, SS[x], E(SI[x]['n'])) for x in fu))
        if gc not in sin_punto: ln.append('<a href="%s#lenguas?m=%s&amp;l=%s">en el mapa</a>' % (rel, reg, gc))
        return '<li id="%s"><b>%s</b> <small>%s</small>%s</li>' % (gc, E(es or nm), ' · '.join(bits), (' · ' + ' · '.join(ln)) if ln else '')
    secs = ''.join('<h2 id="g%d">%s%s <small>%d</small></h2><ul class="lmund">%s</ul>' % (gi, E(g[0]), (' <small>(%s)</small>' % E(g[1].lower())) if g[1] else '', len(por[gi]),
                   ''.join(item(f) for f in sorted(por[gi], key=lambda f: unicodedata.normalize('NFD', HABL['E'].get(f[0]) or f[1]).lower()))) for gi, g in enumerate(D['grupos']) if gi in por)
    conh = sum(1 for f in filas if f[0] in HABL['H'])
    ind = ' · '.join('<a href="#g%d">%s</a>' % (gi, E(g[0])) for gi, g in enumerate(D['grupos']) if gi in por)
    desc = 'Las %d lenguas habladas de %s según Glottolog 5.4, por familias y ramas, con su estado de peligro y sus hablantes.' % (len(filas), nomr); desc = recorta(desc)
    cuerpo = f'''<style>.lmund{{list-style:none;padding:0;columns:22em;column-gap:28px}}.lmund li{{break-inside:avoid;margin:0 0 6px;font-size:15px}}.lmund small{{color:var(--mute)}}</style>
<article><p class="kick">El mundo en lenguajes · lenguas habladas</p><h1>Lenguas de {E(nomr)}</h1>
<p class="resp">{len(filas)} lenguas según Glottolog 5.4, agrupadas por familias y ramas como en el mapa del capítulo. {conh} tienen cifra de hablantes en Wikidata, con su año cuando consta. Los nombres en español vienen de Wikidata; a su lado queda el de Glottolog.{' En América solo se cuentan las lenguas indígenas.' if reg in ('norteamerica', 'mesoamerica', 'sudamerica') else ''}</p>
<p class="nota">Una lengua hablada no deja fecha de nacimiento: el año que se indica es el de su primera documentación, cuando Glottolog lo da. Las cifras de hablantes son estimaciones de años y fuentes distintas.</p>
<nav class="nota" aria-label="Familias">{ind}</nav>{secs}</article>'''
    pagina(ruta, 'Lenguas de %s' % nomr, desc, cuerpo, [articulo('Lenguas de %s' % nomr, desc, ruta, {'@type': 'Place', 'name': nomr})],
           [('El mundo en lenguajes', 'lenguas/'), ('Lenguas habladas', 'lenguas/habladas/'), (nomr, ruta)], '0.5', abrir=('#lenguas?m=%s' % reg, 'Ver estas lenguas en el mapa'))
    HRES.append((reg, nomr, len(filas), conh))
_tot = sum(x[2] for x in HRES)
desc = 'Las %d lenguas habladas del mundo según Glottolog 5.4, región por región, con su familia, su estado y el número de hablantes según Wikidata.' % _tot
cuerpo = '<article><p class="kick">El mundo en lenguajes</p><h1>Lenguas habladas del mundo</h1><p class="resp">%s</p><ul class="tarj">%s</ul><p class="nota">Glottolog no une las familias entre sí: el árbol de cada una se recorre en <a href="../../#lenguas">el capítulo interactivo</a>, con un gráfico de familias por número de lenguas y de hablantes.</p></article>' % (
    E(desc), ''.join('<li><a href="%s/">%s</a><p>%d lenguas; %d con cifra de hablantes.</p></li>' % (r, E(n), c, h) for r, n, c, h in HRES))
pagina('lenguas/habladas/', 'Lenguas habladas del mundo', desc, cuerpo, [{'@type': 'CollectionPage', 'name': 'Lenguas habladas del mundo', 'url': BASE + '/lenguas/habladas/', 'inLanguage': 'es'}],
       [('El mundo en lenguajes', 'lenguas/'), ('Lenguas habladas', 'lenguas/habladas/')], '0.6', 'website', ('#lenguas', 'Abrir el capítulo interactivo'))

# portada del capítulo
def arbol_cat(ids, rel):
    return '<ul>%s</ul>' % ''.join('<li><a href="%slenguas/%s/">%s</a>%s%s</li>' % (rel, i, E(LI[i]['nombre']), ' <small>(%s)</small>' % NIVEL[LI[i]['nivel']].lower() if LI[i]['nivel'] in ('familia', 'rama') else '',
                                   arbol_cat(HIJOS[i], rel) if i in HIJOS else '') for i in ids)
_raices = [l['id'] for l in LCAT['lenguas'] if not l.get('padre')]
_nl = sum(1 for l in LCAT['lenguas'] if l['nivel'] in ('lengua', 'sin_clasificar'))
_lt = 'El mundo en lenguajes'
desc = 'Las lenguas habladas y escritas: %d lenguas con su historia y sus usos, las lenguas de lo sagrado y las %d lenguas habladas del mundo.' % (_nl, _tot)
cuerpo = ('<article><p class="kick">Capítulo transversal · en construcción</p><h1>%s</h1><p class="cq">¿Cuántas veces cambió de lengua una historia antes de llegar a nosotros?</p>'
          '<p class="resp">La historia de las lenguas habladas y escritas, ligada a las fuentes, las fichas y los textos del atlas: en qué lengua se compuso cada texto, en cuáles se tradujo, cuáles quedaron solo para el rito y cuáles se dejaron de hablar. El capítulo interactivo tiene su propio mapa (las escrituras del mundo en el tiempo y las lenguas habladas, región por región), las líneas de vida de las lenguas, un árbol de las familias y las cifras de hablantes.</p>'
          '<p class="abrir"><a class="btn" href="../#lenguas">Abrir el capítulo interactivo</a></p>'
          '<h2>Lenguas de lo sagrado</h2><p>Las lenguas que sirvieron a las religiones: las que después quedaron solo para el rito, las que se dejaron de hablar y las que volvieron a hablarse.</p><ul class="cols">%s</ul>'
          '<h2>Las lenguas del capítulo</h2><p>%d lenguas, con sus ramas y familias según Glottolog 5.4. Cada página reúne su historia, sus usos fechados con su fuente y lo que el atlas tiene de ellas: fichas, textos de la Biblioteca y fuentes escritas en esa lengua.</p><div class="arbcat">%s</div>'
          '<h2>Escrituras y tabla comparativa</h2><p><a href="escrituras/">Las %d escrituras del capítulo</a>, con su árbol de derivación y sus fuentes, además de <a href="tabla/">una tabla que compara las %d lenguas</a> por familia, escritura, primera fecha, estado, uso religioso y hablantes.</p>'
          '<h2>Pendiente en el atlas</h2>%s'
          '<h2>Las lenguas habladas del mundo</h2><p>%d lenguas según Glottolog 5.4, con el número de hablantes según Wikidata cuando consta: <a href="habladas/">todas, región por región</a>.</p><ul class="cols">%s</ul>'
          '<p class="nota">Documentación: <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/docs/lenguas/fase-0.md">fase 0 y registro de lo hecho</a> · <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/docs/lenguas/esquema.md">esquema de datos</a>.</p></article>') % (
    _lt, li_lenguas([i for i in SAGRADAS if i in LI], '../'), _nl, arbol_cat(_raices, '../'), len(ESCI), len(TABLA),
    (lambda P: ('<p>Lenguas del capítulo cuya cultura aún no aparece en el mapa general «El mundo en el tiempo». Quedan anotadas para incluirlas:</p><ul class="cols">%s</ul>' % ''.join('<li><a href="%s/">%s</a> <small>%s</small></li>' % (l['id'], E(l['nombre']), E('; '.join(l['pendiente_atlas']))) for l in P)) if P else '<p>Ninguna: todas las lenguas del capítulo tienen ya su cultura en el mapa general «El mundo en el tiempo».</p>')([l for l in LCAT['lenguas'] if l.get('pendiente_atlas')]), _tot,
    ''.join('<li><a href="habladas/%s/">%s</a> <small>%d lenguas</small></li>' % (r, E(n), c) for r, n, c, h in HRES))
pagina('lenguas/', _lt + ': lenguas habladas y escritas', desc, cuerpo, [{'@type': 'CollectionPage', 'name': _lt, 'url': BASE + '/lenguas/', 'inLanguage': 'es', 'isPartOf': {'@id': BASE + '/#website'}}],
       [(_lt, 'lenguas/')], '0.8', 'website')

# ---- las notas del proyecto sobre la tabla de países: erratas, hechos posteriores y aclaraciones ----
_AVT = [('errata', 'Erratas de la fuente', 'Fechas, nombres o cifras que el Factbook da mal o que no cuadran. El texto de la ficha conserva lo que dice la fuente y la nota lo corrige.'),
        ('posterior', 'Hechos que la fuente no recoge', 'Acontecimientos posteriores a la última revisión del Factbook (elecciones, golpes, guerras, cambios de gobierno) o que su síntesis omite. La fuente no se reescribe: la nota los añade, fechados.'),
        ('aclaracion', 'Aclaraciones', 'Notas que no corrigen a la fuente: explican una fecha, un enfoque o un dato que necesita contexto.')]
_av = {t: [(p, a) for p in PAD['paises'] for a in p.get('avisos', []) if a['tipo'] == t] for t, _, _ in _AVT}
_avs = ''.join('<section id="%s"><h2>%s (%d)</h2><p>%s</p><ul class="lista">%s</ul></section>' % (t, E(n), len(_av[t]), E(d),
               ''.join('<li><b><a href="../#%s">%s %s</a></b> <small>· %s</small><br>%s</li>' % (p['id'], _flag(p['iso2']), E(p['nombre']), E(a['campo']), E(a['texto'])) for p, a in _av[t]))
               for t, n, d in _AVT)
_adesc = 'Las %d notas del proyecto sobre la tabla de países del mundo moderno: %d erratas del World Factbook, %d hechos posteriores que no recoge y %d aclaraciones.' % (
    sum(len(v) for v in _av.values()), len(_av['errata']), len(_av['posterior']), len(_av['aclaracion']))
pagina('moderno/paises/avisos/', 'Erratas y hechos que la fuente no recoge', _adesc,
       ('<article><p class="kick">El mundo moderno · tabla de países</p><h1>Erratas y hechos que la fuente no recoge</h1><p class="resp">%s</p>'
        '<p>La tabla de países toma sus datos del World Factbook de la CIA y los traduce sin retocarlos: la síntesis histórica es la de la fuente, con sus juicios, su selección de hechos y su fecha de revisión. Donde la fuente se equivoca, se queda atrás o necesita contexto, el proyecto lo dice en una nota entre paréntesis («Nota del proyecto: …») dentro de la propia ficha. Esta página las reúne todas. Que un país no tenga nota no garantiza que su ficha esté al día: el proyecto ha revisado los textos al traducirlos, pero no los ha cotejado línea a línea con otras fuentes.</p>'
        '<p>Las notas recogen hechos hasta la fecha de esta versión (%s). Para señalar otra errata o un hecho que falte, véase <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/CONTRIBUTING.md">cómo colaborar</a>. El aviso general del atlas está en <a href="../../../acerca/#aviso">Acerca del atlas</a>.</p>%s</article>') % (E(_adesc), E(fecha_es(FECHA)), _avs),
       [articulo('Erratas y hechos que la fuente no recoge', _adesc, 'moderno/paises/avisos/')], [('El mundo moderno', 'moderno/'), ('Los países', 'moderno/paises/'), ('Erratas y hechos no recogidos', 'moderno/paises/avisos/')], '0.4')
# ---------- acerca ----------
_rv = []
for _f in FIG:
    _d = FICHAS[_f['id']]; _rv.append((sum(1 for _x in _d['r'] if _x[4] == 'p'), _f['id'], _d['n']))
_rv.sort(key=lambda x: -x[0])
_REV_FICHAS = ', '.join('<a href="../fichas/%s/">%s</a>' % (SF[i], E(n)) for p, i, n in _rv[:8] if p)
cuerpo = f'''<article><h1>Acerca del atlas</h1>
<p class="resp">El {SITIO} es un proyecto de investigación independiente de {AUTOR}, compositor, artista multidisciplinar e investigador cubano radicado en Miami. Compara figuras, mitos, ideas y prácticas en las fuentes escritas y orales de las culturas del mundo, con la fecha y la autoría de cada fuente y su grado de certeza.</p>
<h2 id="edicion">Edición de referencia</h2>
<p>Desde la versión 5.1.0 (26 de diciembre de 2026) el atlas es una edición de referencia: su alcance queda congelado. No se abren capítulos nuevos, salvo el del pensamiento de los siglos XIX a XXI, que el autor decidió abrir ese mismo día; se corrigen errores, enlaces y erratas, y cada corrección queda anotada con su versión en el <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/CHANGELOG.md">registro de cambios</a>. Para citar, indique la versión y la fecha de consulta.</p>
<p>El estado de la obra y el de cada dato son cosas distintas. La obra está cerrada en su alcance; cada dato dice el suyo: cada fila de las fichas, «Cotejado por el proyecto» o «En parte»; cada hito, su grado de certeza. Ninguna parte tiene todavía revisión especializada.</p>
<p>Queda abierto a propósito: el cotejo de las filas «En parte», las revisiones especializadas cuando lleguen (véase <a href="#revisar">qué revisión necesitamos</a>) y las correcciones. Las ampliaciones anotadas en la hoja de ruta quedan para una edición posterior, si el autor la abre.</p>
<h2>Abierto a la colaboración</h2>
<p>El atlas está abierto a quien quiera entrar de buena fe y aportar ideas, fuentes, correcciones o información. Basta con escribir a <a href="mailto:ernest@ernestocisneros.art">ernest@ernestocisneros.art</a> con la página, el problema y la fuente que lo respalda; quien use GitHub puede abrir un <i>issue</i> en el repositorio (véase <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/CONTRIBUTING.md">cómo colaborar</a>). Lo que más falta está en <a href="#revisar">qué revisión necesitamos</a>. Cada cierto tiempo el sitio y el repositorio se someten a auditorías externas, también de sistemas de IA, para buscar mejoras desde varias perspectivas; sus conclusiones se contrastan antes de aplicarse.</p>
<h2 id="como">Cómo se hace</h2>
<p>El atlas lo dirige y lo revisa Ernesto Cisneros Cino con el apoyo de agentes de inteligencia artificial, que buscan fuentes, redactan borradores, escriben el código y pasan las comprobaciones automáticas. Las decisiones de método, alcance y estructura son del autor. El acuerdo entre sistemas de IA no cuenta como verificación: cada dato remite a una fuente que cualquiera puede consultar. Las ilustraciones de cabecera las creó el autor con ChatGPT; son de dominio público y pueden usarse sin pedir permiso.</p>
<h2 id="aviso">Aviso</h2>
<p>El atlas es una edición de referencia en cotejo continuo y puede contener errores. Conviene leerlo con estas salvedades:</p>
<ul>
<li><strong>No es una obra revisada por especialistas.</strong> Ninguna ficha ha pasado todavía por una revisión académica externa. Cada dato remite a su fuente para que pueda comprobarse; ante una decisión que importe, hay que ir a la fuente y a la bibliografía especializada.</li>
<li><strong>Una comparación no es un juicio.</strong> Poner dos tradiciones una junto a otra no dice cuál es verdadera ni cuál vale más; un paralelo no prueba una influencia: el grado de cada relación (misma figura, influencia probable, paralelo, hipótesis) se indica en cada caso. El atlas trata con el mismo respeto todas las creencias, también la falta de ellas.</li>
<li><strong>Las fuentes de terceros hablan por sí mismas.</strong> Textos antiguos, ediciones, traducciones y bases de datos se citan con sus juicios y su vocabulario, que a veces son los de su época. La tabla de países toma del World Factbook de la CIA, publicación del gobierno de los Estados Unidos, su síntesis histórica sin retocarla; las erratas que el proyecto ha visto en esa fuente y los hechos posteriores que no recoge se declaran en notas del proyecto y se reúnen en <a href="../moderno/paises/avisos/">erratas y hechos que la fuente no recoge</a>.</li>
<li><strong>Mapas, fronteras y nombres son aproximados.</strong> Las fronteras históricas proceden de un proyecto abierto cuyo autor pide cotejarlas; no expresan ninguna posición sobre territorios en disputa ni sobre la soberanía de ningún Estado.</li>
<li><strong>La actualidad caduca.</strong> Los datos sobre el mundo de hoy llegan hasta la fecha de cada versión ({fecha_es(FECHA)}) y pueden haber cambiado después. En temas políticos el atlas no toma partido: recoge hechos fechados y remite a sus fuentes.</li>
<li><strong>Imágenes ilustrativas.</strong> Las escenas que acompañan los capítulos son ilustraciones, no documentos; se van sustituyendo por testimonios documentados.</li>
<li><strong>Uso de inteligencia artificial.</strong> Parte de la recopilación, la redacción y las traducciones se ha hecho con ayuda de sistemas de IA, dirigidos por el autor. Por eso el método exige fuente para cada afirmación y no cuenta como verificación que dos sistemas coincidan.</li>
<li><strong>Sin garantía.</strong> El contenido se ofrece tal cual, con fines de estudio y divulgación. Las correcciones son bienvenidas: véase <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/CONTRIBUTING.md">cómo colaborar</a>.</li>
</ul>
<h2 id="revisar">Qué revisión necesitamos</h2>
<p>Ninguna parte del atlas ha pasado todavía por una revisión especializada. Si es especialista en alguno de estos campos y quiere revisar una página, escriba a <a href="mailto:ernest@ernestocisneros.art">ernest@ernestocisneros.art</a>. Cada revisión aceptada figurará en la página revisada con el nombre de quien la hizo (si lo autoriza), la fecha y su alcance: solo entonces se usará la etiqueta «Revisión especializada».</p>
<ul>
<li><strong>Medicina, salud y el cuerpo humano</strong> (<a href="../vida/">La vida</a>): profesionales de la medicina, la enfermería y la salud pública.</li>
<li><strong>Los caminos de las poblaciones</strong>: genética de poblaciones, en particular dónde se cruzan ascendencia genética, lengua, cultura e identidad.</li>
<li><strong>La pandemia de covid-19 y el ARN mensajero</strong>: virología, biología molecular del ARN, epidemiología, vacunología e historia reciente de la salud pública.</li>
<li><strong>Las fichas con más filas sin cotejar</strong>: {_REV_FICHAS}. Especialistas en estudios bíblicos, islámicos, indios, chinos, africanos y americanos.</li>
<li><strong>Las lenguas</strong> (<a href="../lenguas/">El mundo en lenguajes</a>): lingüistas, sobre todo para los primeros usos fechados que faltan.</li>
<li><strong>Las traducciones de la Biblioteca</strong> (<a href="../textos/">Textos</a>): filólogos de las lenguas originales.</li>
<li><strong>El mapa</strong> (<a href="../mapa/">El mundo en el tiempo</a>): historiadores y cartógrafos, para las fronteras y las capas.</li>
</ul>
<h2 id="equilibrio">Equilibrio y opiniones del autor</h2>
<p>El atlas procura que ninguna tradición quede fuera y que las opiniones del autor no pesen en los datos. El autor ha escrito libros y ensayos sobre estos temas; en el atlas aparecen solo como lectura adicional, junto a autores con otras miradas, y nunca como fuente. El equilibrio entre tradiciones es una aspiración, no una cuota: depende de las fuentes que existen y de las que pueden publicarse con licencia abierta. Por eso unas tradiciones tienen hoy más fichas y más filas que otras; donde la diferencia se debe a falta de fuentes, la página lo dice.</p>
<p><strong>Alcance de esta edición.</strong> La única excepción al alcance congelado es el capítulo del <a href="../pensamiento/contemporaneo/">pensamiento de los siglos XIX a XXI</a>, que el autor decidió abrir el 26 de diciembre de 2026.</p>
<h2>Método</h2>
<p>Cada afirmación se apoya en una fuente con referencia. Las relaciones entre tradiciones se clasifican en cuatro grados: misma figura, influencia probable, paralelo sin dependencia demostrada e hipótesis. En las fichas de motivos, ideas y prácticas se suman grados propios: mismo motivo, influencia documentada, desarrollo interno y respuesta polémica. Cuando no hay conexión documentada, no se inventa. Las fechas siguen el consenso académico aproximado; cuando se discuten, se dice. Cada fila lleva su estado de verificación: «Cotejado por el proyecto» significa contrastado por el proyecto con fuentes secundarias fiables y, cuando se indica, con una edición; «En parte», que falta ese cotejo. «Revisión especializada» queda reservada para la revisión de un especialista documentada con fecha y alcance. Ninguna ficha ha sido revisada todavía por especialistas; una coincidencia entre dos sistemas de IA no cuenta como verificación. El detalle está en la <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/METODOLOGIA.md">metodología</a>.</p>
<p>Los textos de la Biblioteca proceden de ediciones de dominio público, de transcripciones con licencia libre o de transcripciones que solo admiten uso no comercial; cada obra indica su edición y su licencia; las traducciones propias están marcadas como tales.</p>
<h2>Qué contiene</h2>
<ul><li><a href="../fichas/">{len(FIG)} fichas temáticas</a> con sus fuentes.</li><li><a href="../fuentes/">{len(FUENTES)} fuentes</a> con fecha, lengua, autoría y contexto.</li><li><a href="../pensamiento/">{len(ESC)} escuelas de pensamiento</a>, <a href="../pensamiento/preguntas/">{len(PZ['preguntas'])} grandes preguntas</a> y <a href="../pensamiento/comparaciones/">{len(PZ['coincidencias'])} comparaciones</a>.</li><li><a href="../textos/">{len(OBRAS)} obras en la Biblioteca</a>.</li><li>Un mapa del mundo en el tiempo, desde hace 315.000 años, en la <a href="../">página interactiva</a>.</li></ul>
<h2>Autor</h2>
<p>{AUTOR} (La Habana, 1971) es compositor y productor musical; ha musicalizado largometrajes, telenovelas, documentales y teatro. Escribe ensayo y es investigador independiente (<a href="https://orcid.org/0009-0002-2833-1787">ORCID 0009-0002-2833-1787</a>). Más en <a href="https://ernestocisneros.art">ernestocisneros.art</a>.</p>
<p>Una nota personal del autor: <a href="como-empezo/">cómo empezó este atlas</a>.</p>
<h2>Cómo citar</h2>
<p>Cisneros Cino, Ernesto. <i>{SITIO}</i>, versión {VERSION} (edición de referencia), {FECHA[:4]}. {BASE}</p>
<p>Cada página de consulta lleva al final su propia forma de cita, con su fecha de actualización. Los metadatos de cita del repositorio están en <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/CITATION.cff">CITATION.cff</a>.</p>
<h2>Datos abiertos y licencias</h2>
<p>Los datos están en el <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones">repositorio público</a> en formatos abiertos (JSON y CSV). La obra del proyecto es CC BY 4.0. El material de terceros conserva su licencia: seis carpetas de la Biblioteca (el Talmud en español y en arameo, el Documento de Damasco, el ge’ez de 1 Enoc, el Zhuangzi y el texto chino del Yijing) y los pasajes que proceden de ellas solo admiten uso no comercial (véase <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/LICENCIAS.md">LICENCIAS.md</a>). Los buscadores y los asistentes de IA son bienvenidos: véanse <a href="../llms.txt">llms.txt</a> y <a href="../robots.txt">robots.txt</a>.</p>
<h2 id="privacidad">Privacidad</h2>
<p>Este sitio no usa cookies, no tiene formularios ni cuentas y no recoge datos de quien lo lee. Las tipografías se sirven desde el propio sitio. Desde el 24 de diciembre de 2026 hay una sola excepción a la regla de no cargar nada de otros dominios: las estadísticas de visitas.</p>
<p><strong>Estadísticas.</strong> Cada página carga un pequeño script de <a href="https://www.cloudflare.com/web-analytics/">Cloudflare Web Analytics</a> desde static.cloudflareinsights.com, que envía a Cloudflare datos de la visita: la página vista, el sitio desde el que se llega, el país, el tipo de dispositivo, el navegador, el sistema operativo y los tiempos de carga. El autor ve solo esas cifras sumadas. Según Cloudflare, el servicio no usa cookies ni almacenamiento en el navegador, no reconoce a una persona por su dirección IP, su navegador ni otros rasgos, y no recoge datos personales; el atlas no puede comprobarlo por dentro y remite a la <a href="https://developers.cloudflare.com/web-analytics/about/">documentación del servicio</a> y a la <a href="https://www.cloudflare.com/privacypolicy/">política de privacidad de Cloudflare</a>. Si se bloquea el script, el atlas funciona igual.</p>
<p>La página interactiva guarda en el navegador tres preferencias de lectura de la Biblioteca (mostrar el hebreo, mostrar la Septuaginta y el modo del texto interlineal), solo cuando se cambian. Se quedan en el navegador de cada lector, no se envían a ninguna parte y se borran al borrar los datos del sitio.</p>
<p>El botón «Índice», presente en todas las páginas, recuerda en el mismo navegador el último punto visitado, los marcadores que el lector guarde y los últimos diez lugares de su recorrido, para poder volver a ellos. Tampoco se envían a ninguna parte; se pueden borrar desde el propio índice o al borrar los datos del sitio.</p>
<p>El alojamiento, GitHub Pages, registra las visitas por su cuenta (por ejemplo, las direcciones IP, por seguridad), según la <a href="https://docs.github.com/es/site-policy/privacy-policies/github-general-privacy-statement">declaración de privacidad de GitHub</a>. El sitio está dado de alta en Google Search Console, que informa al autor de cómo aparece el sitio en el buscador de Google (búsquedas y clics, en cifras agregadas que da Google); no añade nada a estas páginas. Cualquier otro cambio en lo que se mide se dirá aquí antes, con lo que mide y lo que no.</p>
</article>'''
desc = 'Qué es el Atlas Comparado de las Culturas, cómo se construye, quién lo escribe, cómo citarlo y con qué licencias se pueden reutilizar sus datos.'
pagina('acerca/', 'Acerca del atlas', desc, cuerpo, [{'@type': 'AboutPage', 'url': BASE + '/acerca/', 'name': 'Acerca del atlas', 'inLanguage': 'es', 'mainEntity': {'@id': BASE + '/acerca/#autor'}},
       {'@type': 'Dataset', '@id': BASE + '/#datos', 'name': SITIO + ': datos abiertos', 'description': 'Fichas, fuentes, escuelas de pensamiento, mapa histórico y textos del atlas en JSON y CSV.', 'license': LIC,
        'creator': {'@id': BASE + '/acerca/#autor'}, 'url': 'https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones', 'inLanguage': 'es', 'version': VERSION, 'dateModified': FECHA,
        'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'application/json', 'contentUrl': BASE + '/datos/pensamiento.json'}, {'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': BASE + '/datos/filas.csv'}, {'@type': 'DataDownload', 'encodingFormat': 'application/json', 'contentUrl': BASE + '/datos/fuentes.json'}]}],
       [('Acerca', 'acerca/')], '0.6', 'website')

# ---------- 404 ----------
pagina('', 'Página no encontrada · ' + SITIO, 'La página no existe. Desde aquí puedes ir a las fichas, la historia del pensamiento, las fuentes o los textos del atlas.',
       '<h1>Página no encontrada</h1><p class="resp">Esta dirección no existe o ha cambiado. Prueba con las <a href="/fichas/">fichas</a>, la <a href="/pensamiento/">historia del pensamiento</a>, las <a href="/fuentes/">fuentes</a>, los <a href="/textos/">textos</a> o la <a href="/">página interactiva</a>.</p>')
SALIDA['404.html'] = SALIDA['404.html'].replace('href="fonts/', 'href="/fonts/').replace('href="apple-touch-icon.png"', 'href="/apple-touch-icon.png"').replace('href="manifest.webmanifest"', 'href="/manifest.webmanifest"').replace('href="web.css"', 'href="/web.css"').replace('href="favicon.svg"', 'href="/favicon.svg"').replace('href="favicon.ico"', 'href="/favicon.ico"').replace('<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">', '<meta name="robots" content="noindex">')
SALIDA['404.html'] = re.sub(r'<link rel="canonical"[^>]*>\n<link rel="alternate" hreflang="es"[^>]*>\n<link rel="alternate" hreflang="x-default"[^>]*>\n', '', SALIDA['404.html'])
SALIDA['404.html'] = re.sub(r'href="([a-z][a-z0-9-]*/(?:#[a-z0-9-]+)?)"', r'href="/\1"', SALIDA['404.html']).replace('class="marca" href=""', 'class="marca" href="/"').replace('<a href="">Inicio</a>', '<a href="/">Inicio</a>').replace('href="llms.txt"', 'href="/llms.txt"')

# ---------- caminos para curiosos ----------
# Recorridos guiados: una pregunta de partida, etapas narrativas con enlaces al resto del atlas y un destino con preguntas abiertas.
CAM = jl('datos/caminos.json')
CAMINOS = CAM['caminos']
SK = {c['id']: slug(c['t']) for c in CAMINOS}
LIBCOD = {l[0] for l in IND['libros']}
# Los enlaces de los caminos llevan a la página interactiva (el atlas), que existe en el dominio y en el artefacto;
# las fuentes, que no tienen vista propia en ella, llevan a su página de consulta en el dominio.
def enlace(tipo, ref, rel):
    try:
        if tipo == 'ficha': SF[ref]; return rel + '#' + ref
        if tipo == 'fuente': return BASE + '/fuentes/%s/' % SS[ref]
        if tipo == 'escuela': SE[ref]; return rel + '#pz-' + ref
        if tipo == 'pregunta': SQ[ref]; return rel + '#pzq-' + ref
        if tipo == 'comparacion': SC[ref]; return rel + '#pzco-' + ref
        if tipo == 'texto': SO[ref]; return rel + '#lib-w-' + ref
        if tipo == 'camino': return rel + 'caminos/%s/' % SK[ref]
        if tipo == 'lengua': LI[ref]; return rel + 'lenguas/%s/' % ref
        if tipo == 'lib':
            if ref.split('-')[0] not in LIBCOD: raise KeyError(ref)
            return rel + '#lib-' + ref
        if tipo == 'ciencia':
            if ref not in _CIENREF: raise KeyError(ref)
            return rel + _CIENREF[ref]
        if tipo == 'sec': return rel + '#' + ref
        if tipo == 'tema':
            pg, _, hid = ref.partition('/')
            if pg == 'vida':
                if hid not in _VIDAREF: raise KeyError(ref)
            elif hid not in _TEMAHITOS.get(pg, ()): raise KeyError(ref)
            return rel + pg + '/#' + hid
        if tipo == 'mapa':
            from urllib.parse import parse_qs
            q = parse_qs(ref)
            if 'a' not in q: raise KeyError(ref)
            if 's' in q and q['s'][0] not in MAPA_IDS: raise KeyError(ref)
            if 't' in q and q['t'][0] not in MAPA_TEMAS: raise KeyError(ref)
            return rel + '#mundo?' + ref
        if tipo == 'ext': return ref
    except KeyError: pass
    sys.exit('caminos: enlace roto %s «%s»' % (tipo, ref))
def palabras_camino(c):
    t = ' '.join([c['q'], c['intro']] + [x for e in c['etapas'] for x in e['p'] + [e['t'], e.get('cautela', '')]] + c['preguntas'])
    return len(re.findall(r'\w+', t))
def minutos(c): return max(3, -(-palabras_camino(c) // 180))
_M = jl('datos/mapa.json'); MAPA_IDS = {x[0] for x in _M['Z'] + _M['E'] + _M['R']}; MAPA_TEMAS = {t[0] for t in _M.get('T', [])}
# enlaces a las páginas de ciencias: hitos de la historia de las ciencias, hitos del clima, fichas del clima y sus lecturas
_CIENREF = {h['id']: 'ciencia/#' + h['id'] for h in jl('datos/ciencia.json')['hitos']}
_CIENREF.update({'clima-' + h['id']: 'clima/#' + h['id'] for h in jl('datos/clima.json')['hitos']})
_CIENREF.update({'ficha-' + x['id']: 'clima/#cl-' + x['id'] for x in jl('datos/clima.json').get('fichas', [])})
_CIENREF.update({'estrellas-' + h['id']: 'estrellas/#' + h['id'] for h in jl('datos/estrellas.json')['hitos']})
_CIENREF.update({'quimica-' + h['id']: 'quimica/#' + h['id'] for h in jl('datos/quimica.json')['hitos']})
_CIENREF.update({'lectura-' + x['id']: 'clima/#cl-%s-lectura' % x['id'] for x in jl('datos/clima.json').get('fichas', []) if x.get('lectura')})
# enlaces «tema»: hitos de las páginas temáticas (página/id) y el cuerpo humano de La vida (vida/cu-<id>)
TEMA_ET = {'literatura': 'Literatura', 'musica': 'Música', 'medicina': 'Medicina', 'matematicas': 'Matemáticas', 'tecnologia': 'Tecnología', 'arte': 'Arte',
           'arquitectura': 'Arquitectura', 'dinero': 'Dinero', 'computacion': 'Computación', 'programacion': 'Programación', 'ia': 'Inteligencia artificial', 'vida': 'El cuerpo'}
_TEMAHITOS = {p: {h['id'] for h in jl('datos/%s.json' % p)['hitos']} for p in TEMA_ET if p != 'vida'}
_CU = jl('datos/cuerpo.json'); _VIDAREF = {'cu-' + x['id'] for x in _CU['sistemas'] + _CU['etapas']}
TIPO_VER = {'ciencia': 'Ciencias', 'mapa': 'En el mapa', 'ficha': 'Ficha', 'fuente': 'Fuente', 'escuela': 'Pensamiento', 'pregunta': 'Gran pregunta', 'comparacion': 'Comparación', 'texto': 'Biblioteca', 'lib': 'Leer', 'sec': 'Atlas interactivo', 'camino': 'Otro camino', 'lengua': 'Lengua', 'ext': 'Fuera del atlas'}
CAMINO_JS = r"""<script>
(()=>{const es=[...document.querySelectorAll('.etapa,#destino')],bar=document.getElementById('cprog');if(!bar||!('IntersectionObserver' in window))return;
const txt=bar.querySelector('span'),fill=bar.querySelector('i'),pa=bar.querySelector('.pa'),T=es.length-1;
const io=new IntersectionObserver(xs=>{for(const x of xs)if(x.isIntersecting){const i=es.indexOf(x.target);bar.hidden=false;
txt.textContent=i<T?'Etapa '+(i+1)+' de '+T:'Destino';pa.href=i?'#'+es[i-1].id:'#inicio';fill.style.width=Math.round((i+1)/(T+1)*100)+'%';
document.querySelectorAll('.cmap a').forEach((a,j)=>{if(j===i)a.setAttribute('aria-current','step');else a.removeAttribute('aria-current')})}},{rootMargin:'-40% 0px -55% 0px'});
es.forEach(e=>io.observe(e))})();
</script>"""
def navega(ant, sig, rel):  # siempre: volver al punto anterior, seguir y salir al atlas
    return '<nav class="sig" aria-label="Navegación del camino"><a class="ant" href="%s">← %s</a>%s<a class="sal" href="%s">Salir al Atlas</a></nav>' % (
        ant[0], E(ant[1]), '<a class="sgt" href="%s">%s →</a>' % (sig[0], E(sig[1])) if sig else '', rel)
def ver_lista(lst, rel): return '<ul class="ver">%s</ul>' % ''.join('<li><small>%s</small> <a href="%s">%s</a></li>' % (E(TEMA_ET[r.split('/')[0]] if t == 'tema' else TIPO_VER[t]), E(enlace(t, r, rel)), E(et)) for t, r, et in lst) if lst else ''
for c in CAMINOS:
    ruta = 'caminos/%s/' % SK[c['id']]; rel = '../../'
    n = len(c['etapas']); mins = minutos(c)
    mapa = ''.join('<li><a href="#e%d">%s</a></li>' % (i + 1, E(e['t'])) for i, e in enumerate(c['etapas'])) + '<li><a href="#destino">Destino</a></li>'
    im = c.get('img'); ogi = None; figura = ''
    if im:
        for sx in ('-768.webp', '-1280.webp', '-og.jpg'):
            if not os.path.exists(os.path.join(RAIZ, 'img', 'caminos', im['f'] + sx)): sys.exit('caminos: falta la imagen img/caminos/%s%s' % (im['f'], sx))
        b = rel + 'img/caminos/' + im['f']
        figura = '<figure class="cfig"><img src="%s-1280.webp" srcset="%s-768.webp 768w, %s-1280.webp 1280w" sizes="(min-width: 960px) 880px, calc(100vw - 40px)" width="1280" height="853" alt="%s" fetchpriority="high" decoding="async"></figure>\n' % (b, b, b, E(im['alt']))
        ogi = (BASE + '/img/caminos/' + im['f'] + '-og.jpg', 1200, 630, im['alt'])
    etapas = ''
    for i, e in enumerate(c['etapas']):
        sig = ('#e%d' % (i + 2), 'Siguiente: ' + c['etapas'][i + 1]['t']) if i + 1 < n else ('#destino', 'Llegar al destino')
        ant = ('#e%d' % i, 'Etapa anterior') if i else ('#inicio', 'Inicio del camino')
        etapas += '<section class="etapa" id="e%d" aria-labelledby="e%dt"><p class="kick">Etapa %d de %d</p><h2 id="e%dt">%s</h2>%s%s%s%s</section>\n' % (
            i + 1, i + 1, i + 1, n, i + 1, E(e['t']), ''.join('<p>%s</p>' % E(x) for x in e['p']),
            '<p class="nota"><b>Cautela.</b> %s</p>' % E(e['cautela']) if e.get('cautela') else '', ver_lista(e.get('ver'), rel), navega(ant, sig, rel))
    dest = '<section id="destino" class="destino" aria-labelledby="dt"><p class="kick">Destino</p><h2 id="dt">Preguntas para seguir</h2><ul class="preg">%s</ul><h3>Por dónde seguir</h3>%s%s</section>' % (
        ''.join('<li>%s</li>' % E(q) for q in c['preguntas']), ver_lista(c['sigue'], rel),
        navega(('#e%d' % n, 'Etapa anterior'), ('../', 'Otros caminos'), rel))
    bib = '<h2>Fuentes de este camino</h2><ul class="bib">%s</ul>' % ''.join('<li>%s</li>' % bib_html(b) for b in c['bib']) if c.get('bib') else ''
    cuerpo = ('<article class="camino" id="inicio">\n<p class="kick">Caminos para curiosos · %d etapas · unos %d minutos</p>\n<h1>%s</h1>\n<p class="cq">%s</p>\n%s<p class="resp">%s</p>\n'
              '<nav class="cmap" id="etapas" aria-label="Etapas del camino"><ol>%s</ol></nav>\n<p class="arranque"><a class="btn" href="#e1">Empezar el camino →</a> <a href="../">Otros caminos</a> · <a href="%s">Salir al Atlas</a></p>\n'
              '<div id="cprog" class="cprog" hidden><span aria-hidden="true"></span><b aria-hidden="true"><i></i></b><a class="pa" href="#inicio">← Anterior</a><a href="#etapas">Etapas</a><a href="%s">Atlas</a></div>\n%s%s\n%s\n</article>\n%s') % (
        n, mins, E(c['t']), E(c['q']), figura, E(c['intro']), mapa, rel, rel, etapas, dest, bib, CAMINO_JS)
    desc = recorta('%s %s' % (c['q'], c['intro']))
    ld = [articulo(c['t'], desc, ruta, None, {'@type': ['Article', 'LearningResource'], 'timeRequired': 'PT%dM' % mins, 'learningResourceType': 'Recorrido guiado',
          'educationalLevel': 'Introductorio', 'teaches': c['q']})]
    if ogi: ld[0]['image'] = {'@type': 'ImageObject', 'url': BASE + '/img/caminos/' + im['f'] + '-1280.webp', 'width': 1280, 'height': 853, 'caption': im['alt']}
    pagina(ruta, c['t'] + ': un camino para curiosos', desc, cuerpo, ld, [('Caminos para curiosos', 'caminos/'), (c['t'], ruta)], '0.8', og=ogi)
tar = ''.join('<li><a href="%s/">%s</a><p class="cq">%s</p><p>%s</p><small>%d etapas · unos %d minutos</small></li>' % (SK[c['id']], E(c['t']), E(c['q']), E(recorta(c['intro'], 170)), len(c['etapas']), minutos(c)) for c in CAMINOS)
prox = ''.join('<li><b>%s.</b> %s</li>' % (E(t), E(q)) for t, q in CAM.get('proximos', []))
desc = 'Caminos para curiosos: recorridos guiados por el atlas de religiones, mitos y pensamiento, de 3 a 10 minutos, que parten de una pregunta y terminan en otras.'
cuerpo = ('<h1>Caminos para curiosos</h1>\n<p class="resp">Recorridos guiados por el atlas, en lenguaje sencillo. Cada camino empieza con una pregunta, avanza por etapas breves que enlazan con las fichas, las fuentes y los textos; termina en un destino: nuevas preguntas para seguir por tu cuenta. Duran entre tres y diez minutos.</p>\n'
          '<ul class="tarj caminos">%s</ul>\n%s\n<p class="nota">Los caminos introducen; no sustituyen a las fichas. Cada dato tiene su fuente; lo que se discute se señala como cautela.</p>') % (
    tar, '<h2>En preparación</h2><ul class="prox">%s</ul>' % prox if prox else '')
pagina('caminos/', 'Caminos para curiosos', desc, cuerpo, [{'@type': 'CollectionPage', 'name': 'Caminos para curiosos', 'url': BASE + '/caminos/', 'isPartOf': {'@id': BASE + '/#website'}, 'inLanguage': 'es'}],
       [('Caminos para curiosos', 'caminos/')], '0.9', 'website', ('#caminos', 'Ver los caminos en el atlas interactivo'))

# ---------- buscador ----------
# Índice estático (buscador.json) y página /buscar/. Sin servidor ni bibliotecas: el navegador descarga el índice
# una sola vez y busca sin distinguir mayúsculas, tildes ni puntos vocálicos (niqqud, harakat).
from urllib.parse import quote
def fragmento(t):  # enlace a un texto concreto de la página (Text Fragments: Chrome, Edge, Safari, Firefox 131+)
    t = re.sub(r'\s+', ' ', t).strip()
    if len(t) > 80: t = t[:80].rsplit(' ', 1)[0].rstrip(',;:')  # los fragmentos de texto solo casan palabras enteras
    return '#:~:text=' + quote(t, safe='').replace('-', '%2D')
BUS = []  # [tipo, título, contexto, texto, claves, url]
def doc(t, n, s, x, k, u): BUS.append([t, n, s, x, ' '.join(x_ for x_ in k if x_), u])
for fid, f in FICHAS.items():
    k = [w for o, tr, l in f.get('nm', []) for w in (o, tr)] + [w for o, tr, rf, n in f.get('lex', []) for w in (o, tr)]
    doc('f', f['n'], dict(FAM)[f['fam']], f['d'], k, 'fichas/%s/' % SF[fid])
    for o, tr, rf, n in f.get('lex', []):
        doc('w', '%s (%s)' % (tr, o), '%s · %s' % (f['n'], rf), n, [o, tr, rf], 'fichas/%s/%s' % (SF[fid], fragmento(tr)))
    for r in f['r']:
        s = SI[r[0]]
        nota = r[6] if len(r) > 6 and r[6] else ''
        doc('r', '%s · %s' % (s['n'], r[1]), '%s · %s · %s' % (f['n'], REL[r[3]], VER.get(r[4] if len(r) > 4 else 'n', '')),
            r[2] + (' ' + nota if nota else ''), [r[5] if len(r) > 5 else ''], 'fichas/%s/%s' % (SF[fid], fragmento(r[1])))
for s in FUENTES:
    doc('s', s['n'], '%s · %s' % (LANES.get(s['l'], ''), cuando(s)), s.get('cx', ''), [s.get('lg', ''), s.get('au', '')], 'fuentes/%s/' % SS[s['id']])
for p in ESC:
    doc('e', p['n'], '%s · %s' % (ZN[p['z']], lapso(p)), p['cc'], (p['o'][:2] if p.get('o') else []) + [p.get('fg', '')], 'pensamiento/%s/' % SE[p['id']])
for q in PZ['preguntas']:
    doc('q', q['q'], 'Las grandes preguntas · %d respuestas' % len(q['r']), ' '.join(t for _, t in q['r']), [], 'pensamiento/preguntas/%s/' % SQ[q['id']])
for c in PZ['coincidencias']:
    doc('c', c['t'], 'Comparaciones', c['tx'], [], 'pensamiento/comparaciones/%s/' % SC[c['id']])
for k_, o in OBRAS.items():
    doc('o', obra_nombre(k_), 'Biblioteca', o['intro'][0], [o.get('edicion', '')], 'textos/%s/' % SO[k_])
for k, o in CAPAS.items():
    doc('o', nombre_obra(k), 'Biblioteca · texto en lengua original', o['intro'][0], [o.get('edicion', '')], url_obra(k))
for l in LCAT['lenguas']:
    lid = l['id']; gc = l.get('externos', {}).get('glottolog', ''); en = l.get('endonimo') or ''
    txt = ' '.join(x for x in [l.get('nota', '')] + [e.get('nota', '') for e in l.get('estados', [])] + [u.get('comunidad', '') + '. ' + u.get('nota', '') for u in sorted(USOS_DE.get(lid, []), key=lambda u: inicio(u['intervalo']))] if x)
    cad = cadena(l)
    doc('l', l['nombre'], 'El mundo en lenguajes · %s%s' % (NIVEL.get(l['nivel'], ''), (' · ' + cad[-1]['nombre']) if cad else ''), txt,
        [en if isinstance(en, str) else ' '.join(en)] + l.get('alias', []) + [l.get('externos', {}).get('iso639_3', ''), gc, AN[AHOJA[gc]][1] if gc in AHOJA else ''], 'lenguas/%s/' % lid)
for x in sorted(ESCI):
    r = ESCI[x]
    doc('l', r['nombre'], 'El mundo en lenguajes · escritura · %s' % TIPO_ESC[r['tipo']], r.get('nota', ''), [LI[i]['nombre'] for i in LEN_DE_ESC.get(x, [])], 'lenguas/escrituras/#' + x)
for x in MODD.get('estados', []):
    doc('t', x['nombre'], 'El mundo moderno · Estado desaparecido', x['nota'], [], 'moderno/paises/#x-' + x['id'])
for p in PAD['paises']:
    doc('t', p['nombre'], 'El mundo moderno · país', (p['en'] + '. ' + p['historia'])[:300], [p['en'], p['capital']], 'moderno/paises/#' + p['id'])
for x in MODD['elementos']:
    doc('t', x['nombre'], 'El mundo moderno · %s · %s' % (MODC[x['capa']]['nombre'], fechas_mod(x)), x['nota'], [MODC[x['capa']]['nombre']], 'moderno/#' + x['id'])
doc('t', 'El mundo moderno', 'Capítulo · de la máquina de vapor a hoy', 'Mapa por capas desde 1760: ' + ', '.join(c['nombre'] for c in MODD['capas']) + '.', ['Revolución industrial', 'Napoleón', 'siglo XIX', 'siglo XX'], 'moderno/')
doc('l', 'Las escrituras del mundo', 'El mundo en lenguajes · escrituras', 'Las %d escrituras del capítulo: derivación, fechas, lenguas que anotan y fuentes.' % len(ESCI), ['alfabeto', 'silabario', 'abugida', 'abyad'], 'lenguas/escrituras/')
doc('l', 'Tabla comparativa de las lenguas', 'El mundo en lenguajes · tabla', 'Familia, escritura, primera fecha, estado, uso religioso, hablantes y presencia en el atlas de las %d lenguas del capítulo.' % len(TABLA), ['comparar lenguas'], 'lenguas/tabla/')
for r, n, c, h in HRES:
    doc('l', 'Lenguas de %s' % n, 'El mundo en lenguajes · lenguas habladas', '%d lenguas habladas según Glottolog 5.4, por familias y ramas; %d con cifra de hablantes en Wikidata.' % (c, h), [], 'lenguas/habladas/%s/' % r)
for w in PAL:
    doc('w', '%s (%s)' % (w[1], w[0]), 'Palabras que se pierden · %s · «%s»' % (w[2], w[3]), w[4], [w[0], w[1]], 'palabras/#' + slug(w[1]))
for c in CAMINOS:
    doc('k', c['t'], 'Camino para curiosos · %d etapas · unos %d minutos' % (len(c['etapas']), minutos(c)), c['q'] + ' ' + c['intro'], [e['t'] for e in c['etapas']], 'caminos/%s/' % SK[c['id']])
TEM = jl('datos/temas.json')
for m in TEM['maestros']:
    doc('t', m['quien'], 'Los que vinieron a enseñar · %s' % m['cultura'], m['que'], [m['cultura']], '#maestros')
for m in TEM['marias_destacadas']:
    doc('t', m['advocacion'], 'Las Marías de cada lugar', m['tradicion'], [], '#marias')
for m in TEM['marias_catalogo']:
    if not m.get('destacada'):
        doc('t', '%s · %s' % (m['advocacion'], m['lugar']), 'Las Marías de cada lugar · %s · %s' % (m['pais'], m.get('fecha', '')), m.get('nota', ''), [], '#marias')
for m in TEM['orishas_patakies']:
    doc('t', m['orisha'], 'Los orishas cruzan el Atlántico · patakí', m['relato'], [m.get('fuente', '')], '#orishas')
for m in TEM['orishas_tradiciones']:
    doc('t', '%s (%s)' % (m['tradicion'], m['pais']), 'Los orishas cruzan el Atlántico', m['rasgos'], [m.get('origen', '')], '#orishas')
for m in TEM['orishas_santos']:
    doc('t', m['orisha'], 'Los orishas cruzan el Atlántico · santos', '%s. Cuba: %s. Brasil: %s.' % (m['ambito'], m['cuba'], m['brasil']), [], '#orishas')
# las historias de cada disciplina (hitos, campos, vínculos y protagonistas), los cruces y la Fase IV
HIST_B = [(MAT, 'matematicas', 'Historia de las matemáticas'), (DIN, 'dinero', 'El dinero'), (MUS, 'musica', 'Historia de la música'), (ART, 'arte', 'Historia del arte'),
          (ARQ, 'arquitectura', 'Historia de la arquitectura'), (LIT, 'literatura', 'Historia de la literatura'), (CIE, 'ciencia', 'Historia de las ciencias'), (TEC, 'tecnologia', 'Historia de la tecnología'),
          (COM, 'computacion', 'Historia de la computación'), (PRG, 'programacion', 'Historia de los lenguajes de programación'), (IAD, 'ia', 'Historia de la inteligencia artificial'), (CLI, 'clima', 'El clima y la Tierra'), (QUI, 'quimica', 'Historia de la química y de los elementos'), (EST, 'estrellas', 'Las estrellas y el origen de los átomos'),
          (MED, 'medicina', 'Historia de la medicina'), (POB, 'poblaciones', 'Los caminos de las poblaciones'), (CV, 'covid', 'La pandemia de covid-19 y el ARN mensajero')]
NOMB_T = {}
for T_, k_, nt_ in HIST_B:
    TZ_ = {z['id']: z['n'] for z in T_['zonas']}
    for h in T_['hitos']:
        NOMB_T[(k_, h['id'])] = h['t']
        doc('i', h['t'], '%s · %s · %s' % (nt_, TZ_.get(h['z'], ''), tm_fecha(h)), h['tx'], [], '%s/#%s' % (k_, h['id']))
    for r in T_.get('ramas', []):
        doc('b', r['n'], '%s · campo' % nt_, (r.get('facil', '') + ' ' + r.get('tx', '')).strip(), r.get('sub', []), '%s/#r-%s' % (k_, r['id']))
    for v in T_.get('vinculos', []):
        doc('b', v['t'], '%s · vínculo' % nt_, v['tx'], [], '%s/#v-%s' % (k_, v['id']))
    for x in T_.get('personas', []):
        doc('p', x['n'], '%s · %s · %s' % (nt_, TZ_.get(x['z'], ''), x['cuando']), x['tx'], [], '%s/#p-%s' % (k_, x['id']))
for c in jl('datos/cruces.json')['cruces']:
    ee = [e for e in c['de'] if (e['k'], e['id']) in NOMB_T]
    doc('x', c['t'], 'Cruce entre disciplinas · ' + ' ↔ '.join(e['n'] for e in c['de']), c['tx'], [e['k'] for e in c['de']], '%s/#%s' % (ee[0]['k'], ee[0]['id']) if ee else '')
# ---------- la sala pública de los cruces entre disciplinas (/cruces/) ----------
_CRU = jl('datos/cruces.json'); _CFU = {f['id']: f for f in _CRU['fuentes']}
_CK = {k_: nt_.replace('Historia de la ', '').replace('Historia de las ', '').replace('Historia de los ', '').replace('Historia del ', '') for _, k_, nt_ in HIST_B}
_CK.update({'mapa': 'el mapa', 'moderno': 'mundo moderno', 'lengua': 'lenguas', 'sec': 'temas de la sala'})
_CT = {'transmision': ('Transmisión', 'contacto documentado'), 'paralelo': ('Paralelo', 'semejanza sin contacto probado'), 'debate': ('Debate', 'se discute'), 'contexto': ('Contexto', 'misma época, lugar o sociedad')}
def _cru_enl(e):
    k, i = e['k'], e['id']
    if (k, i) in NOMB_T: return '../%s/#%s' % (k, i)
    if k == 'moderno': return '../moderno/#%s' % i
    if k == 'lengua' and os.path.isdir(os.path.join(RAIZ, 'lenguas', i)): return '../lenguas/%s/' % i
    if k == 'sec': return '../atlas/#%s' % i
    if k == 'mapa': return '../mapa/'
    return ''
def _cru_html(c):
    ds = sorted({e['k'] for e in c['de']})
    ext = ''.join('<li><small>%s</small> %s</li>' % (E(_CK.get(e['k'], e['k'])), ('<a href="%s">%s</a>' % (_cru_enl(e), E(e['n']))) if _cru_enl(e) else E(e['n'])) for e in c['de'])
    fu = '; '.join('<a href="%s" rel="noopener">%s</a>' % (E(_CFU[f]['enlace']), E(_CFU[f]['titulo'])) for f in c.get('fu', []) if f in _CFU)
    return '<article class="cru" id="%s" data-t="%s" data-d="%s"><p class="kick"><span class="ct ct-%s">%s</span></p><h2>%s</h2><ul class="ext">%s</ul><p>%s</p>%s</article>' % (
        E(c['id']), c['tipo'], ' '.join(ds), c['tipo'], E(_CT[c['tipo']][0]), E(c['t']), ext, E(c['tx']), '<p class="fu"><small>Fuentes: %s</small></p>' % fu if fu else '')
_cn = {t: sum(1 for c in _CRU['cruces'] if c['tipo'] == t) for t in _CT}
_cds = sorted({e['k'] for c in _CRU['cruces'] for e in c['de']}, key=lambda k: _CK.get(k, k))
_cru_css = ('<style>.cfil{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:14px 0 22px}.cfil button,.cfil select{font:inherit;font-size:15px;background:transparent;color:var(--ink);border:1px solid var(--p2);border-radius:999px;padding:5px 12px;min-height:36px;cursor:pointer}'
            '.cfil select{border-radius:10px}.cfil button[aria-pressed="true"]{background:var(--p2);border-color:var(--salvia)}.cru{border-top:1px solid var(--p2);padding:16px 0 8px}.cru h2{font-size:22px;margin:2px 0 6px}'
            '.cru .ext{list-style:none;padding:0;margin:0 0 8px;display:flex;flex-wrap:wrap;gap:4px 16px}.cru .ext small{color:var(--mute);margin-right:4px}.ct{font-size:13px;letter-spacing:.06em;text-transform:uppercase}'
            '.ct-transmision{color:#9FD3A0}.ct-paralelo{color:#8EC5FF}.ct-debate{color:#E3B86C}.ct-contexto{color:var(--mute)}.cru .fu{color:var(--mute)}</style>')
_cru_js = ("<script>(()=>{const b=[...document.querySelectorAll('.cfil button')],s=document.getElementById('cD'),n=document.getElementById('cN'),xs=[...document.querySelectorAll('.cru')];let t='';"
           "function f(){const d=s.value;let k=0;xs.forEach(x=>{const v=(!t||x.dataset.t===t)&&(!d||x.dataset.d.split(' ').includes(d));x.hidden=!v;if(v)k++});n.textContent=k+(k===1?' cruce':' cruces')}"
           "b.forEach(x=>x.addEventListener('click',()=>{t=x.dataset.t;b.forEach(y=>y.setAttribute('aria-pressed',y===x?'true':'false'));f()}));s.addEventListener('change',f);f()})();</script>")
_cru_body = _cru_css + ('<h1>Cruces entre disciplinas</h1>'
    '<p class="resp">Dónde se tocan las historias del atlas: %d cruces entre la música, el arte, las matemáticas, las ciencias, la tecnología, el mapa y las demás disciplinas. Cada cruce dice de qué tipo es, y el tipo importa: solo la transmisión afirma un contacto.</p>'
    '<ul><li><b>Transmisión</b> (%d): contacto documentado; se sabe quién tomó qué, por qué vía y cuándo.</li><li><b>Paralelo</b> (%d): semejanza sin contacto probado.</li><li><b>Debate</b> (%d): la relación se discute.</li>'
    '<li><b>Contexto</b> (%d): misma época, lugar o sociedad. Ayuda a reconstruir un mundo compartido, pero no es una comparación ni prueba una influencia.</li></ul>'
    '<div class="cfil" role="group" aria-label="Filtrar los cruces"><button type="button" data-t="" aria-pressed="true">Todos</button>%s<label class="salta" for="cD">Disciplina</label><select id="cD"><option value="">Todas las disciplinas</option>%s</select> <span id="cN" role="status" aria-live="polite"></span></div>%s') % (
    len(_CRU['cruces']), _cn['transmision'], _cn['paralelo'], _cn['debate'], _cn['contexto'],
    ''.join('<button type="button" data-t="%s" aria-pressed="false">%s <small>%d</small></button>' % (t, E(_CT[t][0]), _cn[t]) for t in _CT),
    ''.join('<option value="%s">%s</option>' % (k, E(_CK.get(k, k))) for k in _cds), ''.join(_cru_html(c) for c in _CRU['cruces'])) + _cru_js
pagina('cruces/', 'Cruces entre disciplinas', 'Los %d cruces entre las disciplinas del Atlas Comparado de las Culturas: transmisiones documentadas, paralelos, debates y contextos compartidos, con sus fuentes.' % len(_CRU['cruces']), _cru_body,
       [{'@type': 'CollectionPage', 'name': 'Cruces entre disciplinas', 'url': BASE + '/cruces/', 'inLanguage': 'es'}], [('Cruces entre disciplinas', 'cruces/')], '0.8', 'website')
for x in CUE['sistemas']:
    doc('v', x['n'], 'La vida · el cuerpo humano', ' '.join([x['facil'], x['tx'], x['evol'], x['quim'], x['hist']]), [c[0] for c in x.get('cifras', [])], 'vida/#cu-%s' % x['id'])
for x in CUE['etapas']:
    doc('v', x['n'], 'La vida · las etapas de la vida · %s' % x['cuando'], x['tx'] + ' ' + ' '.join(x.get('hitos', [])), [], 'vida/#cu-%s' % x['id'])
for x in CLI['fichas']:
    doc('b', x['n'], 'El clima y la Tierra · ficha', ' '.join([x['facil'], x['tx'], x.get('fis', '')]), [c[0] for c in x.get('cifras', [])], 'ciencias/#cl-%s' % x['id'])
for x in POB['fichas']:
    doc('b', x['n'], 'Los caminos de las poblaciones · ficha', ' '.join([x['facil'], x['tx'], x.get('fis', '')]), [c[0] for c in x.get('cifras', [])], 'vida/#pb-%s' % x['id'])
for x in CV['fichas']:
    doc('b', x['n'], 'La pandemia de covid-19 · ficha', ' '.join([x['facil'], x['tx'], x.get('fis', '')]), [c[0] for c in x.get('cifras', [])], 'vida/#cv-%s' % x['id'])
for x in EST.get('sinfecha', []):
    doc('b', x['t'], 'Las estrellas · sin fecha segura', ' '.join([x['donde'], x['cuando'], x['tx'], x.get('deb', '')]), [], 'ciencias/#es-sf-%s' % x['id'])
for x in EST['fichas']:
    doc('b', x['n'], 'Las estrellas · ficha', ' '.join([x['facil'], x['tx'], x.get('fis', '')]), [c[0] for c in x.get('cifras', [])], 'ciencias/#es-%s' % x['id'])
for x in QUI['fichas']:
    doc('b', x['n'], 'Historia de la química · ficha', ' '.join([x['facil'], x['tx'], x.get('fis', '')]), [c[0] for c in x.get('cifras', [])], 'ciencias/#qu-%s' % x['id'])
SGN = {g['id']: g['n'] for g in SAL['grupos']}
for x in SAL['temas']:
    doc('v', x['n'], 'La vida · Entender la salud · %s' % SGN[x['g']], ' '.join([x['facil'], x['tx'], x.get('hist', '')]), [], 'vida/#sa-%s' % x['id'])
for slug_, n_, d_ in (('kariko', 'Katalin Karikó: la ciencia que no se rinde', 'La bioquímica húngara del ARN mensajero: de Kisújszállás al Nobel de 2023, pasando por los rechazos, Drew Weissman y las vacunas de 2020.'),
                      ('joshi', 'Anandibai Joshi, la médica que cruzó el mundo', 'De Kalyan a Filadelfia: casada a los nueve años, se tituló en medicina en 1886, una de las dos primeras médicas de la India.')):
    doc('v', n_, 'La vida · retrato', d_, ['retrato', 'ciencia viva'], 'vida/%s/' % slug_)
for f_ in HUM['fichas']:  # Fase V: nunca la ficción intencional
    if f_['et'] != 'fic': doc('u', f_['t'], 'La curiosidad · %s · %s' % ({e['id']: e['t'] for e in HUM['estaciones']}[f_['e']], HUM_ET[f_['et']].lower()), f_['tx'], [], 'curiosidad/humor/#f-' + f_['id'])
# las lenguas habladas del mundo no van en este índice: el buscador las lee, solo si hace falta, de datos/lenguas/arbol.json y hablantes.json;
# «g» son los glottocodes que ya tienen página propia en el capítulo, para no repetirlos
# Índice de palabras de los textos de la Biblioteca (buscar/textos/). El buscador lo consulta después de fichas, capítulos e historias:
# si algo no está desarrollado en el atlas, al menos dice en qué textos aparece. Solo traducciones (las capas en lengua original no entran).
# Cada versículo se codifica como ((libro*200)+capítulo)*1500 + posición dentro del capítulo; el fragmento lo lee el navegador del archivo del texto.
_NREX = re.compile('[\u0300-\u036f\u0591-\u05c7\u0610-\u061a\u064b-\u065f\u0670\u02be\u02bf\u02bc\u2019\u02b9]')
def _norm(t): return _NREX.sub('', unicodedata.normalize('NFD', t)).lower()
def _clave(w): return ''.join(c if c.isascii() and c.isalnum() else 'u%x' % ord(c) for c in w[:2])
TX_LIB, TX_POST = [], {}
_nv = 0
for l in IND['libros']:
    code, ob = l[0], l[4]
    if ob in CAPA_NOMBRE: continue
    split = len(l) > 5 and l[5] == 's'
    caps = []
    if split:
        for ch in range(1, l[2] + 1):
            pth = os.path.join(RAIZ, 'biblioteca', ob, '%s-%d.json' % (code, ch))
            if os.path.exists(pth): caps.append((ch, [x[2] for x in json.load(open(pth, encoding='utf-8'))['v']]))
    else:
        pth = os.path.join(RAIZ, 'biblioteca', ob, code + '.json')
        if not os.path.exists(pth): continue
        c = json.load(open(pth, encoding='utf-8'))['c']
        caps = [(int(k), [x[1] for x in vs]) for k, vs in c.items() if str(k).isdigit()]
    b = len(TX_LIB)
    obn = 'Biblia (Reina-Valera 1909)' if ob == 'rv' else nombre_obra(ob) if (ob in SO or ob in SCAPA) else l[1]
    TX_LIB.append([code, l[1], obn, ob, 1 if split else 0, 1 if l[2] == 1 and not (len(l) > 6 and l[6]) else 0])
    for ch, vs in caps:
        for i, t in enumerate(vs):
            if not isinstance(t, str) or not t: continue
            vid = (b * 200 + ch) * 1500 + i; _nv += 1
            for w in set(re.findall(r'[^\W_]+', _norm(t))):
                if len(w) > 1: TX_POST.setdefault(w, []).append(vid)
_VACIAS = set('al ante con como cual cuando de del desde e el ella ellas ellos en entre era es esa ese eso esta este esto fue ha han has hasta he la las le les lo los mas me mi mis no nos o os para pero por que se si sin sobre su sus te ti tu un una uno unos y ya yo the and of to in a is that it'.split())
_COMUN = sorted(w for w, v in TX_POST.items() if w in _VACIAS or len(v) > _nv * 0.12)  # palabras vacías o demasiado frecuentes para buscarlas solas
def _b36(n):
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
    while True:
        n, r = divmod(n, 36); o = d[r] + o
        if not n: return o
_TXS = {}
for w, v in TX_POST.items():
    if w in _COMUN: continue
    v.sort(); prev = 0; enc = []
    for x in v: enc.append(_b36(x - prev)); prev = x
    _TXS.setdefault(_clave(w), {})[w] = ','.join(enc)
for k, d in _TXS.items():
    SALIDA['buscar/textos/%s.json' % k] = json.dumps(d, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n'
SALIDA['buscar/textos/libros.json'] = json.dumps({'v': VERSION, 'n': _nv, 'l': TX_LIB, 'c': _COMUN, 'k': sorted(_TXS)}, ensure_ascii=False, separators=(',', ':')) + '\n'
SALIDA['buscador.json'] = json.dumps({'v': VERSION, 'd': BUS, 'g': sorted(GC_CAT)}, ensure_ascii=False, separators=(',', ':')) + '\n'

BUSCAR_JS = r'''<script>
(()=>{
const TIPOS={k:'Caminos',f:'Fichas',r:'En las fichas',s:'Fuentes',e:'Pensamiento',q:'Preguntas',c:'Comparaciones',o:'Biblioteca',w:'Palabras',l:'Lenguas',h:'Lenguas del mundo',t:'Temas',i:'Historias',p:'Protagonistas',b:'Campos y vínculos',x:'Cruces',v:'La vida',u:'Curiosidad'};
const PESO={k:6,f:6,l:12,e:4,s:4,q:3,c:3,o:3,w:3,t:2,r:1,h:1,i:3,p:5,b:3,x:2,v:4};
const $=s=>document.querySelector(s),inp=$('#q'),out=$('#res'),est=$('#est'),flt=$('#flt');
// minúsculas, sin tildes ni puntos vocálicos; el resultado conserva la longitud del original para poder resaltar
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f\u0591-\u05c7\u0610-\u061a\u064b-\u065f\u0670\u02be\u02bf\u02bc\u2019\u02b9]/g,'').toLowerCase();
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
let D=null,filtro='',tm=0;
function mapa(s){const m=[];let n='';for(let i=0;i<s.length;i++){const c=norm(s[i]);for(const ch of c){n+=ch;m.push(i)}}return [n,m]}
function resalta(s,toks,corte){
  let [n,m]=mapa(s),ini=0,fin=s.length;
  if(corte){let p=-1;for(const t of toks){const i=n.indexOf(t);if(i>=0&&(p<0||i<p))p=i}
    if(p<0)p=0;ini=Math.max(0,m[p]-70);fin=Math.min(s.length,ini+corte);
    if(ini>0){const b=s.indexOf(' ',ini);if(b>0&&b<m[p])ini=b+1}}
  const marca=new Array(s.length).fill(0);
  for(const t of toks){let i=n.indexOf(t);while(i>=0){for(let j=i;j<i+t.length;j++)marca[m[j]]=1;i=n.indexOf(t,i+t.length)}}
  let h='',on=0;for(let i=ini;i<fin;i++){if(marca[i]&&!on){h+='<mark>';on=1}if(!marca[i]&&on){h+='</mark>';on=0}h+=esc(s[i])}
  if(on)h+='</mark>';return (ini>0?'… ':'')+h+(fin<s.length?' …':'')}
const VACIAS=new Set('que cual cuales quien quienes como donde cuando cuanto cuanta cuantos cuantas por porque para el la los las lo un una unos unas de del al a en y o u e ni es son fue fueron era eran ser estar esta este esto estos estas ese esa eso se le les su sus mi mis tu tus con sin sobre entre hay hubo tiene tienen tenia muy mas ya no si pero tambien tan me te nos qué'.split(' '));
function puntua(d,toks){
  let p=0;
  for(const t of toks){
    const re=new RegExp('(^|[^\\p{L}\\p{N}])'+t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'u');
    const entera=new RegExp('(^|[^\\p{L}\\p{N}])'+t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'($|[^\\p{L}\\p{N}])','u');
    let v=0;
    // la palabra entera en el título vale más («Eva» en «Adán y Eva» antes que «Evangelios»); al comienzo de una palabra, algo menos; dentro de otra palabra («eva» en «Nueva») apenas cuenta
    if(entera.test(d.N))v=d.N.startsWith(t)?18:16;
    else if(re.test(d.N))v=d.N.startsWith(t)?14:10;
    else if(re.test(d.K))v=8;
    else if(re.test(d.S))v=3;
    else if(re.test(d.X))v=2;
    else if(d.N.includes(t)||d.K.includes(t)||d.S.includes(t)||d.X.includes(t))v=0.3;
    if(!v||(d.t==='h'&&v<8))return 0;p+=v}
  return (p+PESO[d.t]*0.5)*(d.t==='h'?.8:1)}
// las 7828 lenguas habladas del mundo se cargan aparte, la primera vez que se busca algo
let MUNDO=null,GCAT=new Set();
function mundo(){if(MUNDO)return;MUNDO=[];
  Promise.all([fetch('../datos/lenguas/arbol.json').then(r=>r.json()),fetch('../datos/lenguas/hablantes.json').then(r=>r.json())]).then(([A,H])=>{
    const N=A.N,raiz=i=>{while(N[i][2]>=0)i=N[i][2];return i},cifra=n=>n>=1e6?(n/1e6).toLocaleString('es',{maximumFractionDigits:n>=1e8?0:1})+' millones de hablantes':n.toLocaleString('es')+' hablantes';
    N.forEach((x,i)=>{if(x.length!==5||GCAT.has(x[0]))return;const es=H.E[x[0]],h=H.H[x[0]],n=es||x[1],s=A.R[x[3]][1]+' · '+N[raiz(i)][1],t=(es&&es!==x[1]?'Glottolog: '+x[1]+'. ':'')+(x[4]?A.aes[x[4]]+'. ':'')+(h?(h[0]?'≈ '+cifra(h[0]):'ningún hablante')+(h[1]?' ('+h[1]+')':'')+'.':'');
      MUNDO.push({t:'h',n,s,x:t,u:'lenguas/habladas/'+A.R[x[3]][0]+'/#'+x[0],N:norm(n),S:norm(s),X:'',K:norm(x[1]+' '+x[0])})});
    D=D.concat(MUNDO);if(inp.value.trim())buscar()}).catch(()=>{})}
function buscar(){
  const q=inp.value.trim(),todos=norm(q).split(/[\s,;()«»"¿?¡!]+/).filter(t=>t.length>0);
  // una pregunta escrita como pregunta: las palabras de enlace no deben exigirse («¿por qué el oro se forma en las estrellas?» busca «oro forma estrellas»)
  const llenas=todos.filter(t=>!VACIAS.has(t)),toks=todos.length>1&&llenas.length?llenas:todos;
  const u=new URL(location);if(q)u.searchParams.set('q',q);else u.searchParams.delete('q');history.replaceState(null,'',u);
  if(!toks.length){out.innerHTML='';est.textContent='Escribe un nombre, una palabra o una referencia (por ejemplo «diluvio», «Ziusudra», «Gn 6:14», «karma» o «quechua»).';flt.hidden=true;return}
  mundo();
  const r=[],cuenta={};
  for(const d of D){const p=puntua(d,toks);if(p){r.push([p,d]);cuenta[d.t]=(cuenta[d.t]||0)+1}}
  // si ninguna entrada reúne todas las palabras, se muestran las que reúnen la mayoría, ordenadas por cuántas reúnen
  let parcial=false;
  if(!r.length&&toks.length>1){const min=Math.ceil(toks.length/2);
    for(const d of D){let p=0,k=0;for(const t of toks){const v=puntua(d,[t]);if(v){p+=v;k++}}if(k>=min){r.push([p*k/toks.length,d]);cuenta[d.t]=(cuenta[d.t]||0)+1}}
    parcial=r.length>0}
  r.sort((a,b)=>b[0]-a[0]);
  flt.hidden=!r.length;
  flt.innerHTML='<button type="button" data-t=""'+(filtro?'':' aria-pressed="true"')+'>Todo <small>'+r.length+'</small></button>'+
    Object.keys(TIPOS).filter(t=>cuenta[t]).map(t=>'<button type="button" data-t="'+t+'"'+(filtro===t?' aria-pressed="true"':'')+'>'+TIPOS[t]+' <small>'+cuenta[t]+'</small></button>').join('');
  const vis=r.filter(x=>!filtro||x[1].t===filtro),lim=vis.slice(0,80);
  est.innerHTML=r.length?(esc((parcial?'Ninguna entrada reúne todas las palabras; estas reúnen la mayoría. ':'')+vis.length+(vis.length===1?' resultado':' resultados')+(vis.length>80?'; se muestran los 80 primeros':'')+'.')+(toks.length<todos.length?' <small>Se buscó: «'+esc(toks.join(' '))+'».</small>':'')):'Sin resultados. Prueba con menos palabras o con otra grafía. También puedes empezar por un <a href="../caminos/">camino para curiosos</a>, o <a href="../acerca/">proponer</a> lo que falta.';
  out.innerHTML=lim.map(([p,d])=>'<li class="t-'+d.t+'"><p class="kick">'+TIPOS[d.t]+' · '+esc(d.s)+'</p><h3><a href="'+'../'+d.u+'">'+resalta(d.n,toks)+'</a></h3><p>'+resalta(d.x,toks,240)+'</p></li>').join('');
  if(filtro){txN++;tx.hidden=true}else textos(toks,r.length)}
// ---- los textos de la Biblioteca: después de fichas, capítulos e historias; si algo no está desarrollado, al menos dice dónde aparece
const tx=$('#tx');let TXL=null,TXC={},TXA={},txN=0,TXR=[],TXT=[],txObra='',txVer=0;
const txLib=()=>TXL||(TXL=fetch('textos/libros.json').then(r=>r.json()));
const txSh=k=>TXC[k]||(TXC[k]=fetch('textos/'+k+'.json').then(r=>r.ok?r.json():{}).catch(()=>({})));
const txArch=u=>TXA[u]||(TXA[u]=fetch(u).then(r=>r.json()).catch(()=>null));
const clave=w=>[...w].slice(0,2).map(c=>/^[a-z0-9]$/.test(c)?c:'u'+c.codePointAt(0).toString(16)).join('');
const dec=s=>{let p=0;return s.split(',').map(x=>p+=parseInt(x,36))};
const txId=id=>({b:Math.floor(id/300000),ch:Math.floor(id/1500)%200,i:id%1500});
async function textos(toks,n){
  const my=++txN;
  let L;try{L=await txLib()}catch(_){return}if(my!==txN)return;
  const com=new Set(L.c),ks=new Set(L.k);
  const ws=[...new Set(toks.flatMap(t=>t.match(/[\p{L}\p{N}]+/gu)||[]))].filter(w=>w.length>1),us=ws.filter(w=>!com.has(w));
  if(!us.length){tx.hidden=!ws.length||n>0;if(ws.length&&!n)tx.innerHTML='<p class="nota">Esa palabra es demasiado frecuente en los textos de la Biblioteca para buscarla sola. Añade otra palabra.</p>';return}
  const sets=[];
  for(const w of us){if(!ks.has(clave(w))){sets.push(new Map());continue}const sh=await txSh(clave(w));if(my!==txN)return;
    const m=new Map();let nw=0;for(const x in sh){if(!x.startsWith(w))continue;if(++nw>400)break;const ex=x===w?2:1;for(const id of dec(sh[x]))if((m.get(id)||0)<ex)m.set(id,ex)}sets.push(m)}
  sets.sort((a,b)=>a.size-b.size);
  TXR=[...sets[0].keys()].filter(id=>sets.every(s=>s.has(id))).map(id=>[id,sets.reduce((a,s)=>a+s.get(id),0)]).sort((a,b)=>b[1]-a[1]||a[0]-b[0]);
  TXT=toks;txObra='';txVer=25;txPinta(L,n,my)}
async function txPinta(L,n,my){
  if(!TXR.length){tx.hidden=true;return}
  const por={};for(const [id] of TXR){const o=L.l[txId(id).b][2];por[o]=(por[o]||0)+1}
  const vis=TXR.filter(([id])=>!txObra||L.l[txId(id).b][2]===txObra),lim=vis.slice(0,txVer);
  const filas=await Promise.all(lim.map(async([id])=>{const {b,ch,i}=txId(id),l=L.l[b],u='../biblioteca/'+l[3]+'/'+l[0]+(l[4]?'-'+ch:'')+'.json',d=await txArch(u);
    const x=d?(l[4]?d.v[i]:(d.c[ch]||[])[i]):null;if(!x)return '';const v=x[0],t=l[4]?x[2]:x[1],ref=l[1]+' '+(l[5]?v:ch+':'+v);
    return '<li class="t-o"><p class="kick">'+esc(l[2]===l[1]?'Biblioteca':l[2])+'</p><h3><a href="../atlas/#lib-'+l[0]+'-'+ch+'-p'+(i+1)+'">'+esc(ref)+'</a></h3><p>'+resalta(String(t),TXT,240)+'</p></li>'}));
  if(my!==txN)return;
  const obras=Object.entries(por).sort((a,b)=>b[1]-a[1]);
  tx.innerHTML='<h2>'+(n?'También está en los textos de la Biblioteca':'Todavía no hay una ficha sobre esto, pero está aquí')+'</h2><p class="nota">'+TXR.length+(TXR.length===1?' pasaje':' pasajes')+' en '+obras.length+(obras.length===1?' texto':' textos')+(n?'':'. El atlas aún no desarrolla este tema; estos son los lugares de la Biblioteca donde aparece')+'.</p>'+
    (obras.length>1?'<div class="flt" role="group" aria-label="Filtrar por texto"><button type="button" data-o=""'+(txObra?'':' aria-pressed="true"')+'>Todos <small>'+TXR.length+'</small></button>'+obras.map(([o,c])=>'<button type="button" data-o="'+esc(o)+'"'+(txObra===o?' aria-pressed="true"':'')+'>'+esc(o)+' <small>'+c+'</small></button>').join('')+'</div>':'')+
    '<ol class="res">'+filas.join('')+'</ol>'+(vis.length>txVer?'<p><button type="button" class="mas" data-mas>Ver más pasajes ('+(vis.length-txVer)+')</button></p>':'');
  tx.hidden=false;if(!n)est.textContent='El atlas todavía no tiene una ficha ni un capítulo sobre esto. Pero aparece en los textos de la Biblioteca:'}
tx.addEventListener('click',e=>{const b=e.target.closest('[data-o],[data-mas]');if(!b||!TXL)return;if(b.dataset.mas!==undefined)txVer+=25;else{txObra=b.dataset.o;txVer=25}TXL.then(L=>txPinta(L,out.children.length,txN))});
flt.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;filtro=b.dataset.t;buscar()});
inp.addEventListener('input',()=>{clearTimeout(tm);tm=setTimeout(buscar,120)});
$('#fb').addEventListener('submit',e=>{e.preventDefault();buscar()});
const q0=new URLSearchParams(location.search).get('q');if(q0)inp.value=q0;
est.textContent='Cargando el índice…';
fetch('../buscador.json').then(r=>r.json()).then(j=>{
  D=j.d.map(([t,n,s,x,k,u])=>({t,n,s,x,u,N:norm(n),S:norm(s),X:norm(x),K:norm(k)}));GCAT=new Set(j.g||[]);buscar()})
 .catch(()=>{est.textContent='No se pudo cargar el índice de búsqueda.'});
document.addEventListener('keydown',e=>{if(e.key==='/'&&document.activeElement!==inp){e.preventDefault();inp.focus()}});
})();
</script>'''
BUSCAR_CSS = '''<style>
#fb{display:flex;gap:8px;margin:14px 0 6px}#fb input{flex:1;min-width:0;font:inherit;font-size:20px;padding:12px 16px;background:var(--p1);color:var(--ink);border:1px solid var(--p2);border-radius:999px}
#fb input:focus{outline:2px solid var(--oro);outline-offset:1px}#fb button{font:inherit;font-weight:600;background:var(--oro);color:var(--bg);border:0;border-radius:999px;padding:0 20px;min-height:48px;cursor:pointer}
#est{font-size:15px;color:var(--mute);margin:6px 0 10px}#flt{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 14px}
#flt button{font:inherit;font-size:14.5px;background:transparent;color:var(--ink);border:1px solid var(--p2);border-radius:999px;padding:5px 12px;min-height:34px;cursor:pointer}
#flt button[aria-pressed="true"]{background:var(--p2);border-color:var(--salvia)}#flt small{color:var(--mute)}
#res,#tx .res{list-style:none;padding:0}#res li,#tx li{border-top:1px solid var(--p2);padding:14px 0 10px;margin:0}#res h3,#tx h3{font-size:21px;margin:2px 0 4px}#res h3 a,#tx h3 a{text-decoration:none}
#res p,#tx li p{margin:0;font-size:16px}#res li>p:last-child,#tx li>p:last-child{color:var(--mute)}#tx{margin-top:26px}#tx h2{font-size:24px;margin:0 0 4px}#tx .flt{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 6px}#tx .flt button,#tx .mas{font:inherit;font-size:14.5px;background:transparent;color:var(--ink);border:1px solid var(--p2);border-radius:999px;padding:5px 12px;min-height:34px;cursor:pointer}#tx .flt button[aria-pressed="true"]{background:var(--p2);border-color:var(--salvia)}#tx small{color:var(--mute)}mark{background:color-mix(in srgb,#B08D57 38%,transparent);color:var(--ink);border-radius:3px;padding:0 1px}
</style>'''
desc = 'Busca a la vez en las fichas, las fuentes, el pensamiento, la Biblioteca, las lenguas, las historias de cada disciplina, los cruces y La vida.'
cuerpo = f'''{BUSCAR_CSS}<h1>Buscar en el atlas</h1>
<p class="resp">Busca a la vez en las {len(FIG)} fichas y sus filas, las {len(FUENTES)} fuentes, las {len(ESC)} escuelas de pensamiento, la Biblioteca, las palabras, los temas transversales, los {sum(len(T_['hitos']) for T_, _, _ in HIST_B)} hitos de las historias (matemáticas, dinero, música, arte, arquitectura, ciencias, tecnología, computación, programación, inteligencia artificial y medicina) con sus campos y protagonistas, los cruces entre disciplinas, el cuerpo humano, «Entender la salud», los retratos y las lenguas: las {len(LCAT['lenguas'])} del capítulo «El mundo en lenguajes» y las {_tot} lenguas habladas del mundo. Después busca en el texto completo de las obras de la Biblioteca: si algo no está desarrollado todavía, al menos dice dónde aparece. No distingue mayúsculas ni tildes.</p>
<form id="fb" role="search" action="./" method="get"><label for="q" class="salta">Buscar</label><input id="q" name="q" type="search" autocomplete="off" spellcheck="false" placeholder="Diluvio, Ziusudra, karma, piano, vacuna…" autofocus><button type="submit">Buscar</button></form>
<p id="est" role="status" aria-live="polite"></p><div id="flt" role="group" aria-label="Filtrar por tipo" hidden></div><ol id="res"></ol><section id="tx" hidden aria-live="polite"></section>
<noscript><p class="nota">El buscador necesita JavaScript. Sin él puedes recorrer las <a href="../fichas/">fichas</a>, las <a href="../fuentes/">fuentes</a> o el <a href="../llms-full.txt">texto completo</a>.</p></noscript>
{BUSCAR_JS}'''
pagina('buscar/', 'Buscar en el atlas', desc, cuerpo, [{'@type': 'SearchResultsPage', 'name': 'Buscar en el atlas', 'url': BASE + '/buscar/', 'inLanguage': 'es', 'isPartOf': {'@id': BASE + '/#website'}}],
       [('Buscar', 'buscar/')], '0.5', 'website')

# /biblioteca/ solo guarda los JSON de los textos: quien llega a esa dirección va a la lista de textos.
# GitHub Pages no permite redirecciones 301; se usa una página mínima con refresco, enlace canónico y noindex.
SALIDA['biblioteca/index.html'] = (
    '<!DOCTYPE html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<title>Biblioteca: textos del atlas</title>\n'
    '<meta name="robots" content="noindex, follow">\n<link rel="canonical" href="%s/textos/">\n'
    '<meta http-equiv="refresh" content="0; url=../textos/">\n</head>\n<body>\n'
    '<p>La Biblioteca está en <a href="../textos/">Textos de la Biblioteca</a> y, para leer, en la <a href="../#biblioteca">Biblioteca interactiva</a>.</p>\n'
    '</body>\n</html>\n') % BASE

# ---------- sitemap ----------
# ---------- recibidor: portada nueva, página para profesores, «Sorpréndeme» y guía de navegación ----------
# La portada (/) recibe con seis puertas; la sala del atlas, la página interactiva de siempre, vive en /atlas/.
# Los enlaces viejos con #… (de otras páginas, de buscadores o guardados por los lectores) se reenvían a /atlas/.
_SORP = [{'t': d[1], 'c': d[2], 'x': (d[3][:230].rsplit(' ', 1)[0] + '…') if len(d[3]) > 240 else d[3], 'u': '/' + d[5].split('#:~:')[0]}
         for d in BUS if d[0] in ('i', 'x', 'f') and d[5]]
SALIDA['sorpresa.json'] = json.dumps({'v': VERSION, 'd': _SORP}, ensure_ascii=False, separators=(',', ':')) + '\n'
_fl = '%d de %s de %s' % (int(FECHA[8:]), MESES[int(FECHA[5:7]) - 1], FECHA[:4])
_PUERTAS = [
    ('caminos', '/caminos/', 'Quiero pasear', 'Caminos cortos, paso a paso, para curiosos: de qué está hecha la madera, el primer dios, el mapa del más allá…'),
    ('mapa', '/mapa/', 'El mundo en el tiempo', 'Para pantalla de computadora. El mapa del mundo de hoy: enciende capas y mueve el tiempo, 315.000 años de fronteras, lenguas, religiones, migraciones, comercio y clima.'),
    ('biblioteca', '/profesores/', 'Soy docente', 'Cómo está hecho el atlas, qué es fiable, qué se discute y cómo usarlo en clase.'),
]
_AREAS = [('pensamiento', '/creencias/', 'Creencias, mitos y pensamiento', 'Fichas, fuentes, escuelas y la Biblioteca'),
          ('lenguas', '/lenguas/', 'Lenguas', 'El mundo en lenguajes y su catálogo'),
          ('arte', '/artes/', 'Las artes', 'Música, arte, arquitectura y literatura'),
          ('ciencia', '/ciencias/', 'Las ciencias', 'Ciencias, tecnología, clima, química, estrellas'),
          ('matematicas', '/matematicas/', 'Matemáticas', 'Historia de las matemáticas, con herramientas para aprender'),
          ('dinero', '/dinero/', 'El dinero', 'Del trueque y la moneda a hoy, con calculadoras'),
          ('medicina', '/vida/', 'La vida', 'Medicina, cuerpo, salud, poblaciones y la pandemia')]
def _puerta(img, href, t, x):
    return ('<a class="pt" href="%s"><span class="ptim" style="background-image:url(/img/secciones/%s.webp)" aria-hidden="true"></span>'
            '<span class="ptx"><b>%s</b><span>%s</span></span></a>') % (href, img, E(t), E(x))
_ptarea = ''.join('<a class="ar" href="%s"><span class="arim" style="background-image:url(/img/secciones/%s.webp)" aria-hidden="true"></span><b>%s</b><span>%s</span></a>' % (h, i, E(t), E(x)) for i, h, t, x in _AREAS)
_pdesc = 'Atlas interactivo en español que compara las culturas del mundo: religiones y mitos, lenguas, artes, ciencias, medicina, dinero y matemáticas, con sus fuentes.'
SALIDA['index.html'] = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<script>/* Enlaces antiguos a la sala (/#mundo, /#caminos…): siguen funcionando, ahora en /atlas/. */
function _sala(){{var h=location.hash.slice(1).split('?')[0];if(h&&['puertas','seguir','sorp','sorpR','contenido'].indexOf(h)<0)location.replace('/atlas/'+location.search+location.hash)}}_sala();addEventListener('hashchange',_sala);</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Atlas Comparado de las Culturas: religiones, lenguas, artes y ciencias</title>
<meta name="description" content="{E(_pdesc)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta name="author" content="{E(AUTOR)}">
<link rel="canonical" href="{BASE}/">
<link rel="alternate" hreflang="es" href="{BASE}/">
<link rel="alternate" hreflang="x-default" href="{BASE}/">
<link rel="alternate" type="text/markdown" title="Resumen para modelos de lenguaje" href="{BASE}/llms.txt">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#0B0F0D">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITIO}">
<meta property="og:locale" content="es_ES">
<meta property="og:title" content="Atlas Comparado de las Culturas: religiones, lenguas, artes y ciencias">
<meta property="og:description" content="{E(_pdesc)}">
<meta property="og:url" content="{BASE}/">
<meta property="og:image" content="{BASE}/og-portada.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Atlas Comparado de las Culturas: la Tierra al amanecer vista desde el espacio, con una estrella de ocho puntas sobre el horizonte">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Atlas Comparado de las Culturas: religiones, lenguas, artes y ciencias">
<meta name="twitter:description" content="{E(_pdesc)}">
<meta name="twitter:image" content="{BASE}/og-portada.jpg">
<link rel="preload" href="/fonts/spectral-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/fonts/tipografias.css">
<script type="application/ld+json">{json.dumps({'@context': 'https://schema.org', '@graph': [WEB, PERSONA]}, ensure_ascii=False, separators=(',', ':'))}</script>
<style>
:root{{color-scheme:dark;--bg:#0B0F0D;--ink:#D9C7A3;--mute:#B4A68A;--lap:#B08D57;--card:#141C17;--line:#2C3A31}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:18px/1.55 Spectral,Georgia,serif}}
a{{color:inherit}}.salta{{position:absolute;left:-9999px}}.salta:focus{{left:12px;top:12px;background:var(--lap);color:var(--bg);padding:8px 12px;z-index:9}}
.hero{{position:relative;min-height:min(50vh,420px);display:flex;align-items:flex-end;overflow:hidden}}@media (max-width:700px){{.hero{{min-height:0;padding-top:28px}}}}
.hero img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:70% 50%;opacity:.85}}
.hero:after{{content:"";position:absolute;inset:0;background:linear-gradient(90deg,var(--bg) 0%,rgba(11,15,13,.85) 38%,rgba(11,15,13,.15) 75%),linear-gradient(0deg,var(--bg) 0%,transparent 40%)}}
.in{{position:relative;z-index:1;max-width:1100px;margin:0 auto;padding:0 22px;width:100%}}
h1{{font:400 clamp(34px,6vw,60px)/1.05 Marcellus,Georgia,serif;margin:0 0 14px;color:#E8D9B0;max-width:12em}}
.lead{{font-size:clamp(18px,2.2vw,21px);max-width:34em;margin:0 0 10px}}.pis{{color:var(--mute);max-width:34em;margin:0 0 34px}}
.seg{{margin:0 0 26px;display:none}}.seg a{{display:inline-block;background:var(--card);border:1px solid var(--lap);border-radius:12px;padding:10px 16px;text-decoration:none}}.seg small{{display:block;color:var(--mute)}}
.puertas{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(310px,100%),1fr));gap:16px;margin:10px 0 40px}}
.pt,.pq,.ps{{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;min-height:190px;transition:border-color .2s,transform .2s}}
.pt:hover,.pq:hover,.ps:hover,.pt:focus-visible{{border-color:var(--lap);transform:translateY(-2px)}}
.ptim{{height:92px;background-size:cover;background-position:right center;opacity:.9}}
.ptx{{padding:14px 18px 18px;display:flex;flex-direction:column;gap:4px}}.ptx b,.pq b,.ps b{{font:400 24px/1.15 Marcellus,Georgia,serif;color:#E8D9B0}}.ptx span,.pq span,.ps span{{color:var(--mute);font-size:16px}}
.pq,.ps{{padding:18px;gap:6px;justify-content:center}}@media (max-width:999px) and (pointer:coarse){{.pt[href="/mapa/"]{{display:none}}}}
.pq form{{display:flex;gap:8px;margin-top:8px}}.pq input{{flex:1;min-width:0;font:17px Spectral,Georgia,serif;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:10px;padding:10px 12px}}
.pq button,.ps button,.btn{{font:600 16px Spectral,Georgia,serif;background:var(--lap);color:var(--bg);border:0;border-radius:999px;padding:10px 18px;cursor:pointer;min-height:44px}}
.ps button{{align-self:flex-start;margin-top:8px}}.ps p{{margin:8px 0 0;font-size:16px}}.ps p a{{color:#E8D9B0}}
details.pe{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:0;overflow:hidden;min-height:190px}}details.pe[open]{{grid-column:1/-1;border-color:var(--lap)}}details.pe:hover{{border-color:var(--lap)}}
details.pe summary{{list-style:none;cursor:pointer;display:flex;flex-direction:column}}details.pe summary::-webkit-details-marker{{display:none}}
details.pe .ptx:after{{content:"Ver las áreas ↓";color:var(--lap);font-weight:600;font-size:15px;margin-top:2px}}details.pe[open] .ptx:after{{content:"Ocultar ↑"}}
.areas{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;padding:0 18px 18px}}
.ar{{display:flex;flex-direction:column;border:1px solid var(--line);border-radius:12px;overflow:hidden;text-decoration:none;background:var(--bg)}}.ar:hover{{border-color:var(--lap)}}
.arim{{height:70px;background-size:cover;background-position:right center}}.ar b{{padding:8px 12px 0;font:400 19px Marcellus,Georgia,serif;color:#E8D9B0}}.ar span{{padding:0 12px 10px;color:var(--mute);font-size:15px}}
.pie{{border-top:1px solid var(--line);padding:22px 0 90px;color:var(--mute);font-size:15px}}.pie a{{color:var(--ink)}}
.sala{{margin:0 0 34px;color:var(--mute)}}.sala a{{color:#E8D9B0}}
.cronica{{display:flex;gap:14px;align-items:center;margin:0 0 18px;padding:12px 16px;border:1px solid #6b5a3a;border-radius:12px;color:var(--mute)}}.cronica img{{flex:none;border-radius:6px}}.cronica a{{color:#E8D9B0;font-weight:600}}
.curio{{position:relative;display:flex;min-height:240px;margin:0 0 34px;background:#000;border:1px solid #742B21;border-radius:18px;overflow:hidden;text-decoration:none;color:#F3E9DC;transition:border-color .2s}}.curio:hover,.curio:focus-visible{{border-color:#D9733A}}
.cuim{{position:absolute;right:0;top:0;bottom:0;width:62%;background:url(/img/secciones/humor-p.webp) right center/cover no-repeat}}.cuim:after{{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#000 0%,rgba(0,0,0,.6) 45%,rgba(0,0,0,0) 100%)}}
.cutx{{position:relative;z-index:1;display:flex;flex-direction:column;gap:6px;padding:22px 24px;max-width:min(560px,100%)}}.cutx small{{color:#D9733A;letter-spacing:.12em;text-transform:uppercase;font-size:13.5px}}.cutx b{{font:400 30px/1.1 Marcellus,Georgia,serif;color:#F6E2BC}}.cutx span{{color:#CDB9A6;font-size:16.5px}}
.cutx em{{font-style:normal;font-size:15px;color:#F3E9DC;border-left:3px solid #D9733A;padding-left:10px;margin-top:4px}}.cutx em strong{{color:#D9733A}}
@media (max-width:640px){{.cuim{{width:100%;opacity:.35}}}}
</style>
</head>
<body>
<a class="salta" href="#puertas">Saltar a las formas de entrar</a>
<header class="hero"><img src="/img/secciones/cabecera.webp" width="1440" height="480" alt="" decoding="async" fetchpriority="high">
<div class="in" style="padding-bottom:28px">
<h1>Atlas Comparado de las Culturas</h1>
<p class="lead">Un viaje por lo que las culturas del mundo han creído, pensado, hablado, creado y descubierto: de los mitos y las religiones a las lenguas, las artes, las ciencias y la vida. Cada dato lleva su fuente, su fecha y su grado de certeza.</p>
<p class="pis">Es grande, pero no hace falta verlo todo. Elige por dónde entrar.</p>
</div></header>
<main class="in" id="puertas">
<p class="seg" id="seguir"></p>
<div class="puertas">
<div class="pq"><b>Tengo una pregunta</b><span>Escríbela y busca en todo el atlas.</span>
<form action="/buscar/" method="get" role="search"><input name="q" type="search" placeholder="Por ejemplo: el diluvio" aria-label="Buscar en todo el atlas"><button type="submit">Buscar</button></form></div>
{_puerta(*_PUERTAS[0])}
{_puerta(*_PUERTAS[1])}
<details class="pe"><summary><span class="ptim" style="background-image:url(/img/secciones/todas.webp)" aria-hidden="true"></span><span class="ptx"><b>Quiero estudiar un tema</b><span>Las grandes áreas del atlas, cada una con sus capítulos.</span></span></summary>
<div class="areas">{_ptarea}</div></details>
{_puerta(*_PUERTAS[2])}
<div class="ps"><b>Sorpréndeme</b><span>Un hito, una ficha o un cruce al azar, de cualquier rincón del atlas.</span><button type="button" id="sorp">Sorpréndeme</button><p id="sorpR" aria-live="polite"></p></div>
</div>
<a class="curio" href="/curiosidad/humor/"><span class="cuim" aria-hidden="true"></span><span class="cutx"><small>Una entrada aparte · Fase V</small><b>La curiosidad como puerta</b><span>El humor, el absurdo, el error y las paradojas: la entrada menos académica del atlas. Tres puertas (reírme, entender, experimentar) y ocho estaciones.</span><em><strong>Advertencia:</strong> aquí se juega. Cada contenido dice si es documentado, hipótesis, sátira o ficción; el único rincón que inventa a propósito está señalado en rojo.</em></span></a>
<p class="cronica"><img src="/img/la-puerta-icono.svg" width="40" height="40" alt="" decoding="async"><span><a href="https://cronica.lapuertadelatlas.com/">La Puerta</a>, la crónica del Atlas: noticias reales de ciencia y cultura con cada luna nueva y cada luna llena, con la puerta abierta a estos capítulos.</span></p>
<p class="sala">¿Ya conoces el atlas? <a href="/atlas/">Entra directo en la sala</a>, donde están todas las secciones. El botón «Índice», abajo a la derecha, te acompaña en todas las páginas.</p>
</main>
<footer class="pie"><div class="in">
<p>{SITIO} · v{VERSION} · edición de referencia · actualizado el <time datetime="{FECHA}">{_fl}</time></p>
<p>© {FECHA[:4]} <a href="/acerca/">{AUTOR}</a> · <a href="/acerca/">Acerca del atlas</a> · <a href="/profesores/">Para profesores</a> · <a href="https://creativecommons.org/licenses/by/4.0/deed.es" rel="license">CC BY 4.0</a> (obra del proyecto)</p>
</div></footer>
<script>
(function(){{
 try{{var u=JSON.parse(localStorage.getItem('atlas:ultimo')||'null');
  if(u&&u.u&&u.u!=='/'){{var s=document.getElementById('seguir'),a=document.createElement('a');a.href=u.u;a.innerHTML='<small>Seguir donde lo dejaste</small>';var b=document.createElement('b');b.textContent=u.t||'Último punto visitado';a.appendChild(b);
   a.onclick=function(e){{e.preventDefault();try{{localStorage.setItem('atlas:volver',JSON.stringify({{u:u.u,y:u.y||0}}))}}catch(x){{}}location.href=u.u}};s.appendChild(a);s.style.display='block'}}}}catch(e){{}}
 var D=null,b=document.getElementById('sorp'),r=document.getElementById('sorpR');
 function uno(){{var x=D[Math.floor(Math.random()*D.length)];r.innerHTML='';var t=document.createElement('a');t.href=x.u;t.textContent=x.t;var c=document.createElement('span');c.textContent=' · '+x.c;var p=document.createElement('span');p.style.display='block';p.textContent=x.x;r.appendChild(t);r.appendChild(c);r.appendChild(p);b.textContent='Otra sorpresa'}}
 b.addEventListener('click',function(){{if(D)return uno();b.disabled=true;fetch('/sorpresa.json?v={VERSION}').then(function(x){{return x.json()}}).then(function(j){{D=j.d;b.disabled=false;uno()}}).catch(function(){{b.disabled=false;r.textContent='No se pudo cargar la sorpresa. Prueba otra vez.'}})}});
}})();
</script>
</body>
</html>
'''
PAGINAS.append(('atlas/', '0.9'))

# página de orientación del área «Creencias, mitos y pensamiento» (destino de «Quiero estudiar»): por dónde empezar según la tarea
_REL_CAM = [c for c in CAMINOS if c['id'] in ('primerdios', 'uno', 'diluvio', 'diablo', 'masalla', 'biblia', 'sagradas', 'huevo', 'semana', 'luz')]
_cre = f'''<h1>Creencias, mitos y pensamiento</h1>
<p class="resp">El núcleo del atlas: lo que las culturas han creído y pensado, comparado fuente por fuente. Es grande, pero no hace falta verlo todo: elige según lo que quieras hacer.</p>
<h2>Según lo que buscas</h2>
<ul>
<li><b>Comparar lo que dicen distintas tradiciones sobre un tema</b> (el diluvio, la creación, el más allá, una figura): las <a href="../fichas/">{len(FIG)} fichas temáticas</a>, con sus fuentes por fecha y el grado de cada relación.</li>
<li><b>Conocer una fuente antigua y su contexto</b>: las <a href="../fuentes/">{len(FUENTES)} fuentes</a>, con fecha, lengua y autoría.</li>
<li><b>Leer los textos</b>: la <a href="../textos/">Biblioteca</a>, con introducciones y, en varias obras, la lengua original en paralelo.</li>
<li><b>Ver cómo pensaron las escuelas</b>: la <a href="../pensamiento/">historia del pensamiento</a> ({len(ESC)} escuelas, hasta hoy; <a href="../pensamiento/contemporaneo/">los siglos XIX a XXI</a>), <a href="../pensamiento/preguntas/">las grandes preguntas</a> y <a href="../pensamiento/comparaciones/">las comparaciones</a>.</li>
<li><b>Palabras que se pierden al traducir</b>: <a href="../palabras/">las palabras</a>.</li>
<li><b>Empezar por una pregunta, paso a paso</b>: {', '.join('<a href="../caminos/%s/">%s</a>' % (SK[c['id']], E(c['t'])) for c in _REL_CAM)}.</li>
</ul>
<h2>La sala interactiva</h2>
<p>Las líneas del tiempo, los gráficos y los temas especiales (<a href="../atlas/#cristianismo">historia del cristianismo</a>, <a href="../atlas/#canon">el canon bíblico</a>, <a href="../atlas/#orishas">los orishas</a>, <a href="../atlas/#marias">las Marías</a>, <a href="../atlas/#hipotesis">las hipótesis</a>) están en la <a href="../atlas/">sala del atlas</a>, una página larga pensada para recorrer con calma en una pantalla grande.</p>
<p class="nota">Cada dato lleva su fuente y su estado: «Cotejado por el proyecto» o «En parte». Ninguna ficha ha pasado todavía por una revisión especializada.</p>
'''
pagina('creencias/', 'Creencias, mitos y pensamiento: por dónde empezar', 'El núcleo del Atlas Comparado de las Culturas: fichas temáticas, fuentes, Biblioteca, historia del pensamiento y caminos, según lo que quieras hacer.', _cre, crumbs=(('Creencias, mitos y pensamiento', 'creencias/'),), prio='0.8')
_prof = f'''<h1>Para docentes</h1>
<p class="resp">El atlas puede servir en clase como mapa comparado de las culturas del mundo: religiones y mitos, lenguas, artes, ciencias y la vida. Esta página explica cómo está hecho, qué grado de confianza merece cada parte y algunas maneras de usarlo.</p>
<h2>Qué es y qué no es</h2>
<p>Es un proyecto de investigación de {AUTOR}, en español, abierto y gratuito. Es una <b>edición de referencia</b> (versión {VERSION}): su alcance está cerrado y desde ahora solo se corrige; cada corrección queda anotada con su versión. <b>Ninguna ficha ha pasado todavía por una revisión académica externa</b>; cada dato remite a su fuente para que pueda comprobarse. Lo dirige y lo revisa el autor con el apoyo de agentes de inteligencia artificial, que buscan fuentes, redactan borradores y escriben el código; las decisiones de método y de contenido son del autor. No sustituye a un manual ni a la consulta de especialistas, y la parte de salud explica: nunca prescribe.</p>
<h2>Cómo leer la confianza de cada dato</h2>
<ul>
<li><b>Cada dato lleva su fuente</b>, con enlace. Las fuentes se citan y se resumen; no se copian.</li>
<li><b>Grado de certeza de los hitos:</b> «documentado», «fecha o alcance en debate» o «tradición sin confirmar». Lo que no tiene fecha segura se cuenta aparte, sin inventarle una.</li>
<li><b>«Cotejado por el proyecto»</b> significa contrastado por el proyecto con fuentes secundarias fiables y, cuando se indica, con una edición; «en parte», que falta ese cotejo. No significa revisión de un especialista: esa se señalará como «Revisión especializada», con fecha y alcance, y hasta hoy ninguna ficha la tiene. Que otro sistema de IA esté de acuerdo no cuenta como cotejo.</li>
<li><b>Un parecido no es una influencia.</b> Las relaciones entre culturas se marcan como transmisión documentada, paralelo sin contacto probado, debate o contexto común.</li>
<li>Las <b>notas del proyecto</b> van como «(Nota del proyecto: …)» y separan los cálculos o las inferencias propias de lo que dicen las fuentes.</li>
</ul>
<h2>Ideas para usarlo en clase</h2>
<ul>
<li><b>Los <a href="../caminos/">caminos para curiosos</a></b> son lecturas guiadas de pocas etapas, con preguntas para pensar al final: sirven como actividad de una sesión.</li>
<li><b>Las <a href="../fichas/">fichas temáticas</a></b> ponen lado a lado lo que dicen distintas fuentes sobre un mismo tema (el diluvio, la creación, el destino): buen material para comparar y debatir.</li>
<li><b>Las líneas del tiempo</b> de <a href="../artes/">las artes</a>, <a href="../ciencias/">las ciencias</a> y <a href="../vida/">la vida</a> muestran lo que ocurría a la vez en distintas zonas del mundo. Los cruces entre disciplinas invitan a buscar conexiones.</li>
<li><b>El <a href="../mapa/">mapa del mundo en el tiempo</a></b> permite situar cualquier tema en su época y su lugar, con capas que se encienden y se apagan (para pantalla de computadora).</li>
<li><b>Las fichas «Para entender»</b> explican conceptos (qué es un elemento, cómo se fecha una mezcla genética, cómo se leen las probabilidades en salud) con cifras y fuentes.</li>
<li>El botón <b>«Índice»</b> permite guardar marcadores y copiar el enlace exacto de cualquier punto para compartirlo con la clase.</li>
</ul>
<h2>Cómo citarlo</h2>
<p>Cisneros Cino, Ernesto. <i>Atlas Comparado de las Culturas</i>, versión {VERSION} (edición de referencia), {FECHA[:4]}. {BASE}/ . Cada página de consulta lleva al final su propia forma de cita, con su fecha de actualización.</p>
<h2>Datos abiertos y licencias</h2>
<p>Los datos están publicados en JSON y CSV en la carpeta <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/tree/main/datos">datos del repositorio</a>, con sus esquemas. La obra del proyecto tiene licencia CC BY 4.0; los textos de terceros conservan la suya, detallada en LICENCIAS.md del repositorio. Hay también un resumen para modelos de lenguaje en <a href="../llms.txt">llms.txt</a>.</p>
<h2>Correcciones y propuestas</h2>
<p>Si encuentra un error o tiene una fuente mejor, escriba a <a href="mailto:ernest@ernestocisneros.art">ernest@ernestocisneros.art</a> con la página, el problema y la fuente. Las propuestas se cotejan antes de integrarse; lo que más revisión necesita está en <a href="../acerca/#revisar">Acerca del atlas</a>.</p>
'''
pagina('profesores/', 'Para docentes: cómo usar el atlas en clase', 'Cómo está hecho el Atlas Comparado de las Culturas, cómo leer la confianza de cada dato, ideas para usarlo en clase, cómo citarlo y dónde están sus datos abiertos.', _prof, crumbs=(('Para docentes', 'profesores/'),), prio='0.7')

# el mapa «El mundo en el tiempo» (/mapa/): datos del atlas y capas externas (scripts/web/mapa.py)
sys.path.insert(0, os.path.join(RAIZ, 'scripts', 'web'))
import mapa as _mapa
_mo, _ms = _mapa.construir(VERSION, '%d de %s de %s' % (int(FECHA[8:]), MESES[int(FECHA[5:7]) - 1], FECHA[:4]))
SALIDA.update(_mo)
PAGINAS.append(('mapa/', '0.8'))
urls = [('', '1.0')] + PAGINAS
# Imágenes de cada URL para el sitemap: las escenas de la portada (leídas de index.html) y la ilustración de cada camino.
IMGS = {'': [BASE + '/img/secciones/' + k + '.webp' for k in re.findall(r'img/secciones/([a-z]+)\.webp" width', open(os.path.join(RAIZ, 'atlas', 'index.html'), encoding='utf-8').read())]}
for c in CAMINOS:
    if c.get('img'): IMGS['caminos/' + SK[c['id']] + '/'] = [BASE + '/img/caminos/' + c['img']['f'] + '-1280.webp']
def imgs_xml(r): return ''.join('<image:image><image:loc>%s</image:loc></image:image>' % u for u in IMGS.get(r, []))
SALIDA['sitemap.xml'] = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + ''.join(
    '<url><loc>%s/%s</loc><lastmod>%s</lastmod>%s</url>\n' % (BASE, r, FMOD(r) if r else FECHA, imgs_xml(r)) for r, p in urls) + '</urlset>\n'
SALIDA['scripts/web/fechas.json'] = json.dumps(dict(sorted(REG_NUEVO.items())), ensure_ascii=False, indent=0) + '\n'

# ---------- robots.txt ----------
BOTS = ['Googlebot', 'Bingbot', 'DuckDuckBot', 'YandexBot', 'Applebot', 'Applebot-Extended', 'Google-Extended', 'GoogleOther',
        'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'anthropic-ai',
        'PerplexityBot', 'Perplexity-User', 'CCBot', 'Amazonbot', 'meta-externalagent', 'meta-externalfetcher', 'FacebookBot',
        'DuckAssistBot', 'MistralAI-User', 'cohere-ai', 'cohere-training-data-crawler', 'Bytespider', 'YouBot', 'PhindBot', 'Diffbot']
# los rastreadores que recogen texto para entrenar modelos no entran en las carpetas de uso no comercial
ENTRENAMIENTO = ['GPTBot', 'ClaudeBot', 'anthropic-ai', 'CCBot', 'Google-Extended', 'Applebot-Extended', 'Bytespider', 'cohere-training-data-crawler', 'meta-externalagent', 'Diffbot']
# las carpetas salen de datos/licencias.json (clase «nc»); los pasajes y el índice de texto completo del buscador las mezclan con el resto
NO_COMERCIAL = ['/biblioteca/%s/' % k for k, v in sorted(jl('datos/licencias.json')['biblioteca'].items()) if v.get('clase') == 'nc'] + ['/pasajes/', '/pasajes.json', '/datos/interlineal.json', '/buscar/textos/']
SALIDA['robots.txt'] = f'''# {SITIO}
# {BASE}
#
# Bienvenidos, buscadores y asistentes de inteligencia artificial.
# Este es un proyecto de investigación abierto: puedes leer, indexar, citar y usar para responder
# todo lo que hay aquí. La obra del proyecto es CC BY 4.0; cita la fuente con un enlace.
#
# Algunos textos de terceros de la Biblioteca solo admiten uso no comercial:
# https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/LICENCIAS.md
# Por eso los rastreadores que recogen datos para entrenar modelos no entran en esas carpetas
# ni en los archivos de pasajes ni en el índice de texto del buscador, que las mezclan con el resto. Los buscadores y los asistentes
# que responden a una consulta pueden leerlo todo.
#
# Resumen para modelos de lenguaje: {BASE}/llms.txt
# Texto completo en Markdown:       {BASE}/llms-full.txt

User-agent: *
Allow: /

''' + ''.join('User-agent: %s\n' % b for b in BOTS if b not in ENTRENAMIENTO) + '''Allow: /

''' + ''.join('User-agent: %s\n' % b for b in ENTRENAMIENTO) + ''.join('Disallow: %s\n' % d for d in NO_COMERCIAL) + f'''Allow: /

Sitemap: {BASE}/sitemap.xml
'''

# ---------- humans.txt ----------
SALIDA['humans.txt'] = f'''/* TEAM */
Autor, investigación y dirección: {AUTOR}
Contacto: https://ernestocisneros.art
ORCID: https://orcid.org/0009-0002-2833-1787
X: @ErnestCisneros1
Desde: Miami, Florida (EE. UU.); nacido en La Habana, Cuba

Asistencia en programación, verificación y traducción: Claude (Anthropic)
Colaboración abierta: https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/CONTRIBUTING.md

/* THANKS */
Textos y datos de dominio público o con licencia libre:
BibleAquifer (Reina-Valera 1909), Internet Archive, Project Gutenberg, Perseus Digital Library,
Sefaria, Open Scriptures Hebrew Bible, Coptic SCRIPTORIUM, Wesley Center Online,
sacred-texts.com, SuttaCentral (Bhikkhu Sujato), Avesta.org, Natural Earth.
Y a todos los editores, traductores y estudiosos citados en las bibliografías de cada ficha.

/* SITE */
Última actualización: {FECHA.replace('-', '/')}
Versión: {VERSION}
Idioma: español
Estándares: HTML5, CSS3, SVG, JSON-LD (schema.org), WCAG 2.2 (objetivo AA)
Privacidad: sin cookies; estadísticas de visitas con Cloudflare Web Analytics, sin cookies ni datos personales según Cloudflare (detalles en /acerca/#privacidad)
Componentes: JavaScript sin bibliotecas, Python para los generadores
Tipografías: Marcellus, Spectral y la familia Noto (OFL), alojadas en el propio dominio
Alojamiento: GitHub Pages
Licencia: CC BY 4.0 (obra del proyecto); véase LICENCIAS.md
'''

# ---------- llms.txt ----------
def md_link(t, r): return '[%s](%s/%s)' % (t, BASE, r)
L = [f'# {SITIO}', '', f'> Atlas en español que compara las culturas del mundo (religiones y mitos, lenguas, artes, ciencias, medicina, dinero y matemáticas): {len(FIG)} fichas temáticas con lo que dice cada fuente (de Mesopotamia, Egipto, la Biblia, el Corán, el Avesta, la India, China, África y América), {len(FUENTES)} fuentes con fecha y autoría, {len(ESC)} escuelas de pensamiento con {len(PZ["preguntas"])} grandes preguntas, una Biblioteca de {len(OBRAS)} obras y un mapa del mundo desde hace 315.000 años. Proyecto de investigación de {AUTOR}. Versión {VERSION}, edición de referencia (alcance cerrado; se corrige, no se amplía).', '',
     'Cómo usar este sitio en una respuesta: cita la página concreta con su enlace. Cada relación entre tradiciones lleva un grado: «misma figura», «influencia probable» (amplio acuerdo académico), «paralelo» (semejanza sin dependencia demostrada) o «hipótesis» (conexión debatida). No presentes un paralelo como influencia. Las fechas siguen el consenso académico aproximado; donde hay debate, la página lo dice. Es una edición de referencia con el alcance cerrado: «Cotejado por el proyecto» significa contrastado con fuentes secundarias por el proyecto, no revisado por especialistas.', '',
     'Licencias: la obra del proyecto (fichas, datos, textos propios) es CC BY 4.0. Algunos textos de terceros de la Biblioteca solo admiten uso no comercial: el Talmud (Koren/Sefaria, CC BY-NC 4.0), el Documento de Damasco (transcripción del Wesley Center), el ge’ez de 1 Enoc (transcripción de Jerabek) y el Zhuangzi (traducción del proyecto bajo CC BY-NC-SA 4.0); también los pasajes que proceden de ellos. No se usan para entrenar modelos. Detalle: https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/LICENCIAS.md', '',
     'Proyecto en construcción, abierto a la colaboración de buena fe: https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/CONTRIBUTING.md', '',
     '## Para agentes de IA', '',
     'Cualquier agente de IA (Claude, ChatGPT, Codex, Copilot, Cursor, Gemini, Grok, Perplexity u otros) puede proponer cambios con las mismas reglas y los mismos validadores. Que otra IA esté de acuerdo no es una verificación; nada nocivo para personas, animales o plantas.', '',
     '- ' + md_link('Guía de entrada para agentes', 'docs/agentes.md') + ': tres caminos (pull request con terminal, propuesta en un issue si solo lees la web, auditoría).',
     '- [Reglas (AGENTS.md)](https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/AGENTS.md): reglas de contenido y de estilo, no negociables.',
     '- ' + md_link('Esquemas JSON de los datos', 'docs/esquemas/') + ': fichas, temas transversales (matemáticas, dinero) y mundo moderno.',
     '- Comprobación única, con terminal: `python3 scripts/comprobar.py --regenerar`.',
     '- [Plantillas de propuesta, corrección y auditoría](https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/issues/new/choose)',
     '- ' + md_link('Hoja de ruta', 'docs/hoja-de-ruta.md') + ': fases de la 1.0 a la 5.0; las decisiones de método, alcance y estructura son del supervisor humano.', '',
     '## Secciones', '', '- ' + md_link('Caminos para curiosos', 'caminos/') + ': recorridos guiados de 3 a 10 minutos que parten de una pregunta.',
     '- ' + md_link('Fichas temáticas', 'fichas/') + ': figuras, motivos míticos, ideas, prácticas, poder y saber, fuente por fuente.',
     '- ' + md_link('Historia del pensamiento', 'pensamiento/') + ': escuelas y tradiciones del mundo, de la sabiduría egipcia a hoy (capítulo de los siglos XIX a XXI: ' + BASE + '/pensamiento/contemporaneo/).',
     '- ' + md_link('Las grandes preguntas', 'pensamiento/preguntas/') + ': cómo responde cada escuela a las grandes preguntas filosóficas.',
     '- ' + md_link('Comparaciones', 'pensamiento/comparaciones/') + ': coincidencias entre tradiciones lejanas, con sus cautelas.',
     '- ' + md_link('Fuentes', 'fuentes/') + ': cada texto con su fecha, lengua, autoría y contexto.',
     '- ' + md_link('Textos de la Biblioteca', 'textos/') + ': obras con introducción y edición libre de derechos.',
     '- ' + md_link('Palabras que se pierden', 'palabras/') + ': términos que no caben en una sola palabra española.',
     '- ' + md_link('El mundo en lenguajes', 'lenguas/') + ': las lenguas habladas y escritas, con la historia y los usos fechados de cada lengua del capítulo.',
     '- ' + md_link('Las escrituras del mundo', 'lenguas/escrituras/') + ': las %d escrituras del capítulo, con su derivación, sus fechas y sus fuentes (Unicode 16.0 y otras).' % len(ESCI),
     '- ' + md_link('Tabla comparativa de las lenguas', 'lenguas/tabla/') + ': familia, escritura, primera fecha, estado, uso religioso, hablantes y presencia en el atlas de %d lenguas.' % len(TABLA),
     '- ' + md_link('Lenguas habladas del mundo', 'lenguas/habladas/') + ': %d lenguas según Glottolog 5.4, región por región, con hablantes según Wikidata.' % _tot,
     '- ' + md_link('Los países del mundo moderno', 'moderno/paises/') + ': %d países con capital, idiomas, religiones, símbolos, colores, himno, patrimonio mundial, población, bandera, síntesis histórica e independencia (World Factbook de la CIA).' % len(PAD['paises']),
     '- ' + md_link('El mundo en el tiempo (mapa)', 'mapa/') + ': mapa interactivo para computadora, con fronteras, lenguas, religiones, migraciones, comercio y clima desde hace unos 315.000 años; cada capa declara su fuente y su licencia.',
     '- ' + md_link('El mundo moderno', 'moderno/') + ': de la máquina de vapor a hoy, por capas (%s); %d registros (hechos, períodos e independencias) con lugar, certeza y fuentes.' % (', '.join(c['nombre'] for c in MODD['capas']), len(MODI)),
     '- ' + md_link('Historia de las matemáticas', 'matematicas/') + ': tema transversal; %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos entre tradiciones (transmisiones, paralelos y debates) y %d ramas de las matemáticas con su historia.' % (len(MAT['hitos']), len(MAT['vinculos']), len(MAT.get('ramas', []))),
     '- ' + md_link('El dinero', 'dinero/') + ': tema transversal; %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos entre tradiciones y %d formas del dinero con su historia.' % (len(DIN['hitos']), len(DIN['vinculos']), len(DIN.get('ramas', []))),
     '- ' + md_link('Las artes (Fase II)', 'artes/') + ': página interactiva de la historia de la música, del arte, de la arquitectura y de la literatura.',
     '- ' + md_link('Historia de la música', 'musica/') + ': %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos entre tradiciones y las %d familias de instrumentos (Hornbostel y Sachs).' % (len(MUS['hitos']), len(MUS['vinculos']), len(MUS.get('ramas', []))),
     '- ' + md_link('Historia del arte', 'arte/') + ': %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos entre tradiciones y %d técnicas.' % (len(ART['hitos']), len(ART['vinculos']), len(ART.get('ramas', []))),
     '- ' + md_link('Historia de la arquitectura', 'arquitectura/') + ': %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos entre tradiciones y %d tipos de arquitectura.' % (len(ARQ['hitos']), len(ARQ['vinculos']), len(ARQ.get('ramas', []))),
     '- ' + md_link('Historia de la literatura', 'literatura/') + ': %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos entre tradiciones y %d campos, con la historia de la traducción.' % (len(LIT['hitos']), len(LIT['vinculos']), len(LIT.get('ramas', []))),
     '- ' + md_link('Las ciencias (Fase III)', 'ciencias/') + ': página interactiva de la historia de las ciencias.',
     '- ' + md_link('Historia de las ciencias', 'ciencia/') + ': %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos entre tradiciones y %d disciplinas.' % (len(CIE['hitos']), len(CIE['vinculos']), len(CIE.get('ramas', []))),
     '- ' + md_link('Historia de la tecnología', 'tecnologia/') + ': %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos entre tradiciones y %d campos de la técnica.' % (len(TEC['hitos']), len(TEC['vinculos']), len(TEC.get('ramas', []))),
     '- ' + md_link('Historia de la computación', 'computacion/') + ': %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos y %d campos.' % (len(COM['hitos']), len(COM['vinculos']), len(COM.get('ramas', []))),
     '- ' + md_link('Historia de los lenguajes de programación', 'programacion/') + ': %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos y %d campos.' % (len(PRG['hitos']), len(PRG['vinculos']), len(PRG.get('ramas', []))),
     '- ' + md_link('Historia de la inteligencia artificial', 'ia/') + ': %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos y debates y %d campos.' % (len(IAD['hitos']), len(IAD['vinculos']), len(IAD.get('ramas', []))),
     '- ' + md_link('La vida, el cuerpo y la medicina (Fase IV)', 'vida/') + ': página interactiva de la historia de la medicina, del cuerpo humano (ocho sistemas, con sus cifras, su evolución, su química y su física) y de las etapas de la vida, de la fecundación a la muerte; «Entender la salud» (evidencia, riesgos, salud pública, prevención, cultura de la salud y primeros auxilios); retratos de científicas.',
     '- ' + md_link('Historia de la medicina', 'medicina/') + ': %d hitos por zonas del mundo con fecha, certeza y fuentes, %d vínculos entre tradiciones y %d campos. Explica, no prescribe.' % (len(MED['hitos']), len(MED['vinculos']), len(MED.get('ramas', []))),
     '- ' + md_link('La curiosidad como puerta (Fase V)', 'curiosidad/humor/') + ': el humor, el absurdo, el error y las paradojas en ocho estaciones (abiertas: %s), con tres puertas de entrada; %d fichas etiquetadas como documentado, hipótesis o debate, sátira o ficción intencional, con sus fuentes, y el taller «Desmonta un chiste». Es la única parte del atlas con reglas propias: solo su Instituto inventa a propósito, y lo inventado no se recoge aquí.' % (', '.join('«%s»' % e['t'] for e in HUM['estaciones'] if e['estado'] == 'abierta'), len([f for f in HUM['fichas'] if f['et'] != 'fic'])),
     '- ' + md_link('Cruces entre disciplinas (sala)', 'cruces/') + ': los cruces filtrables por tipo y disciplina.',
     '- ' + md_link('Cruces entre disciplinas', 'datos/cruces.json') + ': %d cruces que unen hitos de matemáticas, dinero, música, arte, arquitectura, ciencias, el mapa, el mundo moderno y otras secciones, cada uno con su tipo y sus fuentes.' % len(jl('datos/cruces.json')['cruces']),
     '- ' + md_link('Acerca', 'acerca/') + ': método, autor, cómo citar y licencias.', '', '## Fichas', '']
for k, n in FAM:
    for f in FIG:
        if f['fam'] == k: L.append('- %s: %s' % (md_link(f['n'], 'fichas/%s/' % SF[f['id']]), recorta(f['d'], 140)))
L += ['', '## Caminos para curiosos', '', 'Recorridos guiados de 3 a 10 minutos que parten de una pregunta: buena puerta de entrada para quien empieza.', ''] + ['- %s: %s' % (md_link(c['t'], 'caminos/%s/' % SK[c['id']]), c['q']) for c in CAMINOS]
L += ['', '## El mundo en lenguajes', '', 'Cada lengua con su clasificación (Glottolog 5.4), los tramos de su vida (viva, solo para el rito, culta, extinta, revitalizada), sus usos fechados con su fuente y lo que el atlas tiene de ella.', ''] + [
    '- %s: %s' % (md_link(l['nombre'], 'lenguas/%s/' % l['id']), recorta(l.get('nota') or NIVEL.get(l['nivel'], ''), 140)) for l in LCAT['lenguas'] if l['nivel'] in ('lengua', 'sin_clasificar')]
L += ['', '## Las grandes preguntas', ''] + ['- ' + md_link(q['q'], 'pensamiento/preguntas/%s/' % SQ[q['id']]) for q in PZ['preguntas']]
L += ['', '## Optional', '', '- ' + md_link('Texto completo en Markdown (llms-full.txt)', 'llms-full.txt'),
      '- ' + md_link('Mapa del sitio', 'sitemap.xml'), '- [Datos abiertos (JSON y CSV)](https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/tree/main/datos)',
      '- ' + md_link('Página interactiva (mapa, gráficos y lector)', '')]
SALIDA['llms.txt'] = '\n'.join(L) + '\n'

F_ = [f'# {SITIO}: texto completo', '', f'Versión {VERSION} ({FECHA}). Autor: {AUTOR}. Licencia de la obra del proyecto: CC BY 4.0. Fuente: {BASE}', '',
      'Este archivo reúne solo la obra del proyecto (fichas, fuentes, escuelas, preguntas y comparaciones): no reproduce los textos de terceros de uso no comercial. Las menciones del Talmud, el Documento de Damasco o el Zhuangzi que aparecen aquí son referencias y resúmenes del proyecto, no esos textos.', '',
      'Grados de relación: misma figura; influencia probable (amplio acuerdo académico); paralelo (semejanza sin dependencia demostrada); hipótesis (conexión debatida). En las fichas de motivos, ideas y prácticas, además: mismo motivo (sin afirmar que sea la misma figura); influencia documentada (el texto deja constancia del contacto); desarrollo interno (dentro de una misma tradición); respuesta polémica (responde contra otra posición).', '', '# Fichas', '']
for f in FIG:
    x = FICHAS[f['id']]
    F_ += ['## %s' % x['n'], '', 'URL: %s/fichas/%s/' % (BASE, SF[f['id']]), '', x['d'], '']
    for r in sorted(x['r'], key=lambda r: SI[r[0]]['a']):
        s = SI[r[0]]
        F_.append('- **%s** (%s, %s), %s: %s [%s; %s]%s' % (s['n'], LANES.get(s['l'], ''), cuando(s), r[1], r[2], REL[r[3]], VER.get(r[4] if len(r) > 4 else 'n', ''), (' Nota: ' + r[6]) if len(r) > 6 and r[6] else ''))
    F_.append('')
F_ += ['# Historia del pensamiento', '']
for p in sorted(ESC, key=lambda p: p['a']):
    F_ += ['## %s' % p['n'], '', 'URL: %s/pensamiento/%s/' % (BASE, SE[p['id']]), '', '- Zona: %s' % ZN[p['z']], '- Fechas: %s' % p['fd'], '- Figuras: %s' % p['fg'], '- Fuentes: %s' % p['fu'], '- Concepto central: %s' % p['cc']] + (['- Cautela: %s' % p['nt']] if p.get('nt') else []) + ['']
F_ += ['# Las grandes preguntas', '']
for q in PZ['preguntas']:
    F_ += ['## %s' % q['q'], ''] + ['- %s: %s' % (EI[s]['n'], t) for s, t in q['r']] + ['']
F_ += ['# Comparaciones', '']
for c in PZ['coincidencias']:
    F_ += ['## %s' % c['t'], '', c['tx'], '', 'Cautela: ' + c['nt'], '']
F_ += ['# El mundo en lenguajes', '', 'Clasificación según Glottolog 5.4; cada tramo y cada uso lleva su fuente. Certeza: documentado, discutido, inferido o tradición.', '']
for l in LCAT['lenguas']:
    if l['nivel'] not in ('lengua', 'sin_clasificar'): continue
    F_ += ['## %s' % l['nombre'], '', 'URL: %s/lenguas/%s/' % (BASE, l['id']), ''] + ([l['nota'], ''] if l.get('nota') else [])
    F_ += ['- %s, %s.%s' % (ESTADO.get(e['estado'], e['estado']), intervalo(e['intervalo']), (' ' + e['nota']) if e.get('nota') else '') for e in l.get('estados', [])]
    F_ += ['- %s (%s, %s): %s %s [%s]' % (intervalo(u['intervalo']), FUNCION.get(u['funcion'], u['funcion']), u['comunidad'], u.get('nota', ''), fu_corta(u['fuentes']), CERTEZA.get(u['certeza'], '')) for u in sorted(USOS_DE.get(l['id'], []), key=lambda u: inicio(u['intervalo']))] + ['']
F_ += ['# El mundo moderno', '', 'De la máquina de vapor a hoy, por capas. Certeza: documentado o discutido. URL: %s/moderno/' % BASE, '']
for c in MODD['capas']:
    F_ += ['## %s' % c['nombre'], '', c['descripcion'], '']
    F_ += ['- **%s** (%s): %s [%s; %s]' % (x['nombre'], fechas_mod(x), x['nota'], mfu_corta(x['fuentes']).replace('<', '').replace('>', ''), CERT_M[x['certeza']]) for x in sorted([x for x in MODD['elementos'] if x['capa'] == c['id']], key=lambda x: x['desde'])] + ['']
F_ += ['# Fuentes', '']
for s in sorted(FUENTES, key=lambda s: s['a']):
    F_ += ['## %s' % s['n'], '', '- Tradición: %s' % LANES.get(s['l'], ''), '- Fecha: %s' % cuando(s)] + ['- %s: %s' % (a, s[b]) for a, b in (('Lengua', 'lg'), ('Autoría', 'au'), ('Contexto', 'cx'), ('Texto', 'tx')) if s.get(b)] + ['']
SALIDA['llms-full.txt'] = '\n'.join(F_) + '\n'

# ---------- estadísticas ----------
# Cloudflare Web Analytics (sin cookies, según Cloudflare; ver «Acerca de → Privacidad»). Se añade a cada página
# antes de </body>; para quitarlo de todo el sitio basta con dejar CF_BEACON vacío y regenerar.
# la guía (índice fijo y memoria de navegación) en todas las páginas
def con_guia(txt):
    if '</body>' not in txt or '/js/guia.js' in txt: return txt
    i = txt.rfind('</body>')
    return txt[:i] + '<script src="/js/guia.js?v=%s" defer></script>\n' % VERSION + txt[i:]
for _r in list(SALIDA):
    if _r.endswith('.html'): SALIDA[_r] = con_guia(SALIDA[_r])

CF_BEACON = '''<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "961d1e8ab376412c997d12e5f0a0f6d7"}'></script><!-- End Cloudflare Web Analytics -->'''
def con_beacon(txt):
    if not CF_BEACON or '</body>' not in txt or 'noindex' in txt[:800] or 'beacon.min.js' in txt: return txt
    i = txt.rfind('</body>')
    return txt[:i] + CF_BEACON + '\n' + txt[i:]
for _r in list(SALIDA):
    if _r.endswith('.html'): SALIDA[_r] = con_beacon(SALIDA[_r])

# ---------- escritura o comprobación ----------
def main():
    comprobar = '--comprobar' in sys.argv
    malos = []
    esperados = {os.path.normpath(k) for k in SALIDA}
    for r in GENERADAS:  # páginas huérfanas
        for p in glob.glob(os.path.join(RAIZ, r, '**', 'index.html'), recursive=True):
            rr = os.path.relpath(p, RAIZ)
            if rr not in esperados:
                if comprobar: malos.append(rr + ' (sobra)')
                else: os.remove(p)
    for ruta, txt in sorted(SALIDA.items()):
        p = os.path.join(RAIZ, ruta)
        viejo = open(p, encoding='utf-8').read() if os.path.exists(p) else None
        if viejo != txt:
            if comprobar: malos.append(ruta)
            else:
                os.makedirs(os.path.dirname(p) or RAIZ, exist_ok=True)
                open(p, 'w', encoding='utf-8').write(txt)
    if not comprobar:
        for r in GENERADAS:  # carpetas vacías
            for d, ds, fs in sorted(os.walk(os.path.join(RAIZ, r)), reverse=True):
                if not ds and not fs: os.rmdir(d)
    if comprobar:
        if malos:
            print('Páginas desfasadas (%d): %s' % (len(malos), ', '.join(malos[:12])))
            print('Ejecuta: python3 scripts/web/generar.py'); sys.exit(1)
        print('web al día (%d archivos)' % len(SALIDA))
    else:
        print('Generados %d archivos; %d URL en el mapa del sitio' % (len(SALIDA), len(PAGINAS) + 1))

if __name__ == '__main__':
    main()
