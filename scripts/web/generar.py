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
BASE = 'https://concordancia.ernestocisneros.art'
SITIO = 'Atlas Comparado de las Culturas'
AUTOR = 'Ernesto Cisneros Cino'
MESES = {m: i + 1 for i, m in enumerate('enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split())}
GENERADAS = ['caminos', 'fichas', 'fuentes', 'pensamiento', 'textos', 'palabras', 'acerca', 'buscar', 'lenguas']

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
idx = leer('index.html')
m = re.search(r'Atlas Comparado de las Culturas · v(\d+\.\d+\.\d+) · borrador en verificación del (\d+) de (\w+) de (\d{4})', idx)
VERSION = m.group(1); FECHA = '%s-%02d-%02d' % (m.group(4), MESES[m.group(3)], int(m.group(2)))
LANES = dict(re.findall(r"\['(\w+)','([^']+)'\]", re.search(r'const LANES=\[(.*?)\];', idx).group(1)))
FAM = [('fig', 'Figuras'), ('mit', 'Motivos míticos'), ('ide', 'Ideas'), ('pra', 'Prácticas'), ('pod', 'Poder y orden'), ('sab', 'Saber y memoria')]
REL = {'m': 'Misma figura', 'i': 'Influencia probable', 'p': 'Paralelo', 'h': 'Hipótesis'}
VER = {'v': 'Verificado', 'p': 'En parte', 'n': 'Pendiente'}
FIG = jl('datos/figuras.json')
FICHAS = {f['id']: jl('datos/fichas/%s.json' % f['id']) for f in FIG}
FUENTES = jl('datos/fuentes.json'); SI = {s['id']: s for s in FUENTES}
PZ = jl('datos/pensamiento.json'); ESC = PZ['escuelas']; EI = {p['id']: p for p in ESC}
PAL = jl('datos/palabras.json')
IND = jl('biblioteca/rv/indice.json')
ZN = {'eur': 'Europa y Mediterráneo', 'nea': 'Oriente Próximo y norte de África', 'ind': 'India', 'chn': 'China', 'jtb': 'Tíbet y Japón', 'afr': 'África subsahariana', 'ame': 'América', 'oce': 'Oceanía'}
SN = {1: 'Los fundamentos (hasta 600 a. C.)', 2: 'La gran expansión (600–200 a. C.)', 3: 'La Antigüedad tardía (200 a. C.–600)', 4: 'Las tradiciones medievales (600–1450)', 5: 'África, América y Oceanía', 6: 'Del Renacimiento a la Ilustración (1450–1760)', 7: 'Otras corrientes'}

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

def pagina(ruta, titulo, desc, cuerpo, ld=None, crumbs=(), prio='0.6', tipo='article', abrir=None, og=None, oculta=False):  # oculta: sin indexar ni entrar en el mapa del sitio
    ogu, ogw, ogh, oga = og or (BASE + '/og.png', 1200, 630, SITIO)
    prof = ruta.count('/'); rel = '../' * prof
    canon = BASE + '/' + ruta
    pub, mod = fechas(ruta, cuerpo)
    for x in ld or []:
        if 'dateModified' in x and x.get('@type') != 'Dataset': x['datePublished'], x['dateModified'] = pub, mod
    if ruta and tipo == 'article':
        cuerpo += '\n<aside class="cita"><h2>Cómo citar esta página</h2><p>Cisneros Cino, Ernesto. «%s». <i>%s</i>, versión %s, actualizado el <time datetime="%s">%s</time>. <a href="%s">%s</a></p></aside>' % (E(titulo), SITIO, VERSION, mod, fecha_larga(mod), canon, canon)
    tit = titulo if len(titulo) <= 62 else titulo[:60].rsplit(' ', 1)[0] + '…'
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
<nav aria-label="Secciones"><a href="{rel}caminos/">Caminos</a><a href="{rel}fichas/">Fichas</a><a href="{rel}pensamiento/">Historia del pensamiento</a><a href="{rel}fuentes/">Fuentes</a><a href="{rel}textos/">Textos</a><a href="{rel}palabras/">Palabras</a><a href="{rel}lenguas/">Lenguas</a><a href="{rel}acerca/">Acerca</a><a href="{rel}buscar/">Buscar</a></nav></div></header>
<main id="contenido" class="in">
<nav class="migas" aria-label="Ruta">{nav}</nav>
{cuerpo}
{ab}
</main>
<footer class="pie"><div class="in"><p>{SITIO} · v{VERSION} · borrador en verificación · actualizado el <time datetime="{FECHA}">{int(FECHA[8:])} de {list(MESES)[int(FECHA[5:7]) - 1]} de {FECHA[:4]}</time>.</p>
<p>© {FECHA[:4]} <a href="{rel}acerca/">{AUTOR}</a> · <a href="https://creativecommons.org/licenses/by/4.0/deed.es" rel="license">CC BY 4.0</a> (obra del proyecto; algunos textos de terceros solo admiten uso no comercial: <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/LICENCIAS.md">licencias</a>) · <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones">Repositorio</a> · <a href="{rel}llms.txt">llms.txt</a></p></div></footer>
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

# ---------- fichas ----------
ESC_POR_FICHA = {}
for p in ESC:
    for f in p.get('f', []): ESC_POR_FICHA.setdefault(f, []).append(p)
FICHAS_POR_FUENTE = {}
for fid, f in FICHAS.items():
    for r in f['r']: FICHAS_POR_FUENTE.setdefault(r[0], []).append((fid, r))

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
    fam = dict(FAM)[f['fam']]
    cuerpo = f'''<article>
<p class="kick">{E(fam)}</p>
<h1>{E(f['n'])}</h1>
<p class="resp">{E(f['d'])}</p>
{'<h2>Nombres en las lenguas de origen</h2><ul class="nm">' + nm + '</ul>' if nm else ''}
<h2>{E(f['n'])} en las fuentes</h2>
<p class="nota">{len(filas)} fuentes ordenadas por fecha. Relación: misma figura, influencia probable, paralelo o hipótesis. Verificación: «Verificado» significa contrastado con fuentes secundarias fiables y, cuando se indica, con una edición; «En parte», que falta ese cotejo. Ninguna fila ha sido revisada todavía por especialistas.</p>
<div class="tabla"><table><thead><tr><th>Fuente</th><th>Referencia</th><th>Qué cuenta</th><th>Relación</th><th>Verificación</th></tr></thead><tbody>{tr}</tbody></table></div>
{typ}{lex}{escs}{bib}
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
    cuerpo = f'''<article><p class="kick">{E(LANES.get(s['l'], ''))} · {E(cuando(s))}</p><h1>{E(s['n'])}</h1>
<p class="resp">{E(s.get('cx', ''))}</p><dl class="ficha">{dl}</dl>{us}</article>'''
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
    cuerpo = f'''<article><p class="kick">{E(ZN[p['z']])} · {E(SN[p['s']])}</p><h1>{E(p['n'])}</h1>{o}
<p class="resp"><b>Concepto central.</b> {E(p['cc'])}</p>
<dl class="ficha"><dt>Fechas</dt><dd>{E(p['fd'])}</dd><dt>Figuras</dt><dd>{E(p['fg'])}</dd><dt>Fuentes</dt><dd>{E(p['fu'])}</dd>{'<dt>Cautela</dt><dd>%s</dd>' % E(p['nt']) if p.get('nt') else ''}</dl>
{qh}{ch}{fh}{lh}</article>'''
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
desc = 'Diecisiete grandes preguntas de la filosofía y las respuestas de las escuelas de pensamiento del mundo, de Grecia y la India a China, el islam y África.'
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
desc = 'Historia del pensamiento mundial: %d escuelas y tradiciones, de la sabiduría egipcia y mesopotámica a la Ilustración, con fechas revisadas, figuras, fuentes y concepto central.' % len(ESC)
pagina('pensamiento/', 'Historia del pensamiento', recorta(desc), '<h1>Historia del pensamiento</h1><p class="resp">%s</p><p><a href="preguntas/">Las grandes preguntas</a> · <a href="comparaciones/">Comparaciones</a></p>%s' % (E(desc), secs),
       [{'@type': 'CollectionPage', 'name': 'Historia del pensamiento', 'url': BASE + '/pensamiento/', 'inLanguage': 'es'}], [('Historia del pensamiento', 'pensamiento/')], '0.9', 'website', ('#pensamiento', 'Ver el gráfico interactivo'))

# ---------- textos (Biblioteca) ----------
IL = IND['introL']
for k, o in OBRAS.items():
    ruta = 'textos/%s/' % SO[k]; nombre = obra_nombre(k)
    desc = recorta('%s. %s' % (nombre, o['intro'][0]))
    dl = ''.join('<dt>%s</dt><dd>%s</dd>' % (E(a), E(b)) for a, b in zip(IL, o['intro']))
    lb = ''.join('<li><a href="../../#lib-%s-%s">%s</a></li>' % (l[0], (l[6][0] if len(l) > 6 and l[6] else 1), E(l[1])) for l in LIBROS[k])
    cuerpo = f'''<article><p class="kick">Biblioteca</p><h1>{E(nombre)}</h1><p class="resp">{E(o['intro'][0])}</p>
<dl class="ficha">{dl}<dt>Edición</dt><dd>{E(o['edicion'])}</dd><dt>Licencia</dt><dd>{E(o['licencia'])}</dd></dl>
<h2>Leer el texto</h2><p class="nota">El texto completo se lee en el lector de la página interactiva.</p><ul class="cols">{lb}</ul></article>'''
    ld = [articulo(nombre, desc, ruta, {'@type': 'Book', 'name': nombre, 'bookEdition': o['edicion']})]
    pagina(ruta, nombre + ': texto e introducción', desc, cuerpo, ld, [('Textos', 'textos/'), (nombre, ruta)], '0.6', abrir=('#lib-w-' + k, 'Abrir en la Biblioteca interactiva'))
tl = ''.join('<li><a href="%s/">%s</a><p>%s</p></li>' % (SO[k], E(obra_nombre(k)), E(recorta(o['intro'][0], 150))) for k, o in OBRAS.items())
desc = 'La Biblioteca del atlas: %d obras de Mesopotamia, Egipto, Irán, la India, China, Japón, Grecia, el mundo bíblico y América, con introducción y edición de dominio público.' % len(OBRAS)
pagina('textos/', 'Textos de la Biblioteca', recorta(desc), '<h1>Textos de la Biblioteca</h1><p class="resp">%s</p><ul class="tarj">%s</ul>' % (E(desc), tl),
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

# ---------- lenguas: el capítulo «El mundo en lenguajes» (serie 0.8), publicado en construcción desde la 0.8.4 ----------
LCAT = jl('datos/lenguas/catalogo.json')
_lt = 'Lenguas del mundo a través del tiempo'
_ln = ', '.join('%d %s' % (len(LCAT.get(k, [])), n) for k, n in (('lenguas', 'lenguas y variedades'), ('usos', 'usos'), ('relaciones', 'relaciones'), ('testimonios', 'testimonios'), ('fuentes', 'fuentes propias')))
cuerpo = ('<article><p class="kick">Capítulo en construcción · versión 0.8</p><h1>%s</h1>'
          '<p class="cq">¿Cuántas veces cambió de lengua una historia antes de llegar a nosotros?</p>'
          '<p>Un capítulo nuevo del atlas, tratado como tema transversal: la historia de las lenguas habladas y escritas, desde las reconstrucciones defendibles hasta hoy, ligada a las culturas, tradiciones, fichas y obras del atlas. Tendrá su propio mapa, separado de «El mundo en el tiempo», con cuatro lecturas (comunidades y familias, expansión y contacto, lenguas y religiones, evidencia y silencios); una genealogía navegable sin raíz universal, tablas comparativas, un ensayo y caminos de lectura. Los dos mapas se conectan con enlaces de ida y vuelta. En la portada, el capítulo irá justo después de «Palabras que se pierden al traducir».</p>'
          '<p><b>Estado.</b> El capítulo está publicado en construcción: su sección de la portada, justo después de «Palabras que se pierden al traducir», ya muestra su propio mapa, el de las escrituras del mundo en el tiempo, con el texto de presentación. Las lenguas habladas entrarán con los pilotos, cada dato con su fuente. Al principio, solo texto; el sonido vendrá en una fase posterior, con los permisos de cada grabación.</p><p class="abrir"><a class="btn" href="../#lenguas">Abrir el capítulo y su mapa</a></p>'
          '<h2>Hecho</h2><ul><li>Fase 0 (versión 0.7.12): inventario del repositorio, entidades reales de los pilotos y puntos de integración.</li>'
          '<li>Fase 1 (versión 0.8.0): esquema de datos, vocabularios controlados y validador, con doce casos de prueba. El validador detecta referencias rotas, ciclos en la genealogía, intervalos invertidos, hechos sin fuente y datos desconocidos sin motivo.</li><li>Versión 0.8.1: el mapa de lenguas será propio, separado del mapa general; las lenguas, un capítulo transversal.</li><li>Versión 0.8.2: las escrituras, como registros propios del esquema.</li><li>Versión 0.8.5: primer caso, 1 Enoc en arameo, griego y geʽez, con sus usos en el mapa del capítulo, su tabla de testimonios y la línea de vida del geʽez.</li><li>Versión 0.8.4: el capítulo se publica en la portada, en construcción, con su mapa de las escrituras.</li><li>Versión 0.8.3: la escritura sale del mapa general y se concentra en el mapa del capítulo; cada registro puede enlazar con fichas, obras, pueblos del mapa, escuelas y caminos; cada lengua puede contar sus estados (viva, solo ritual, culta, extinta, revitalizada). Dieciocho casos de prueba.</li></ul>'
          '<p>Catálogo actual: %s. Ningún dato entra sin una fuente verificada. Primer caso cargado: las lenguas de 1 Enoc (arameo, griego y geʽez) y la vida del geʽez como lengua de lo sagrado.</p>'
          '<h2>Lenguas de lo sagrado</h2><p>Una zona propia del capítulo: las lenguas que sirvieron a las religiones, las que después quedaron solo para el rito, las que desaparecieron o pasaron a ser lenguas muertas y las que volvieron a hablarse. Un prisma nuevo sobre el atlas, desde la perspectiva del habla humana.</p>'
          '<h2>Próximo</h2><ul><li>Más lenguas de lo sagrado y más usos en el mapa del capítulo.</li><li>Piloto A, de África occidental al Caribe: qué se canta o se recita en lengua lucumí, qué se sabe de su relación con el yoruba de África occidental y con qué fuentes.</li>'
          '</ul>'
          '<p>Documentación: <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/docs/lenguas/fase-0.md">fase 0</a> · <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/docs/lenguas/esquema.md">esquema de datos</a>.</p></article>') % (_lt, _ln)
pagina('lenguas/', _lt, 'El mundo en lenguajes: capítulo del atlas, en construcción, sobre la historia de las lenguas habladas y escritas, con su propio mapa de las escrituras.', cuerpo, None, [(_lt, 'lenguas/')], '0.5', 'website')

# ---------- acerca ----------
cuerpo = f'''<article><h1>Acerca del atlas</h1>
<p class="resp">El {SITIO} es un proyecto de investigación independiente de {AUTOR}, compositor, artista multidisciplinar e investigador cubano radicado en Miami. Compara figuras, mitos, ideas y prácticas en las fuentes escritas y orales de las culturas del mundo, con la fecha y la autoría de cada fuente y su grado de certeza.</p>
<h2>Proyecto en construcción, abierto a la colaboración</h2>
<p>El atlas es una investigación en curso: un borrador que se verifica fila a fila y se publica por versiones. Está abierto a quien quiera entrar de buena fe y aportar ideas, fuentes, correcciones o información. La forma de hacerlo (abrir un <i>issue</i> en el repositorio con la ficha, la fila, el problema y la fuente que lo respalda) está en <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/CONTRIBUTING.md">cómo colaborar</a>. Cada cierto tiempo el sitio y el repositorio se someten a auditorías externas, también de sistemas de IA, para buscar mejoras desde varias perspectivas; sus conclusiones se contrastan antes de aplicarse.</p>
<h2>Método</h2>
<p>Cada afirmación se apoya en una fuente con referencia. Las relaciones entre tradiciones se clasifican en cuatro grados: misma figura, influencia probable, paralelo sin dependencia demostrada e hipótesis. Cuando no hay conexión documentada, no se inventa. Las fechas siguen el consenso académico aproximado; cuando se discuten, se dice. Cada fila lleva su estado de verificación: «Verificado» significa contrastado con fuentes secundarias fiables y, cuando se indica, con una edición; «En parte», que falta ese cotejo. Ninguna ficha ha sido revisada todavía por especialistas; una coincidencia entre dos sistemas de IA no cuenta como verificación. El detalle está en la <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/METODOLOGIA.md">metodología</a>.</p>
<p>Los textos de la Biblioteca proceden de ediciones de dominio público, de transcripciones con licencia libre o de transcripciones que solo admiten uso no comercial; cada obra indica su edición y su licencia; las traducciones propias están marcadas como tales.</p>
<h2>Qué contiene</h2>
<ul><li><a href="../fichas/">{len(FIG)} fichas temáticas</a> con sus fuentes.</li><li><a href="../fuentes/">{len(FUENTES)} fuentes</a> con fecha, lengua, autoría y contexto.</li><li><a href="../pensamiento/">{len(ESC)} escuelas de pensamiento</a>, <a href="../pensamiento/preguntas/">{len(PZ['preguntas'])} grandes preguntas</a> y <a href="../pensamiento/comparaciones/">{len(PZ['coincidencias'])} comparaciones</a>.</li><li><a href="../textos/">{len(OBRAS)} obras en la Biblioteca</a>.</li><li>Un mapa del mundo en el tiempo, desde hace 315.000 años, en la <a href="../">página interactiva</a>.</li></ul>
<h2>Autor</h2>
<p>{AUTOR} (La Habana, 1971) es compositor y productor musical; ha musicalizado largometrajes, telenovelas, documentales y teatro. Escribe ensayo y es investigador independiente (<a href="https://orcid.org/0009-0002-2833-1787">ORCID 0009-0002-2833-1787</a>). Más en <a href="https://ernestocisneros.art">ernestocisneros.art</a>.</p>
<p>Una nota personal del autor: <a href="como-empezo/">cómo empezó este atlas</a>.</p>
<h2>Cómo citar</h2>
<p>Cisneros Cino, Ernesto. <i>{SITIO}</i>, versión {VERSION} (borrador), {FECHA[:4]}. {BASE}</p>
<p>Cada página de consulta lleva al final su propia forma de cita, con su fecha de actualización. Los metadatos de cita del repositorio están en <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/CITATION.cff">CITATION.cff</a>.</p>
<h2>Datos abiertos y licencias</h2>
<p>Los datos están en el <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones">repositorio público</a> en formatos abiertos (JSON y CSV). La obra del proyecto es CC BY 4.0. El material de terceros conserva su licencia: cinco carpetas de la Biblioteca (el Talmud en español y en arameo, el Documento de Damasco, el ge’ez de 1 Enoc y el Zhuangzi) y los pasajes que proceden de ellas solo admiten uso no comercial (véase <a href="https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/LICENCIAS.md">LICENCIAS.md</a>). Los buscadores y los asistentes de IA son bienvenidos: véanse <a href="../llms.txt">llms.txt</a> y <a href="../robots.txt">robots.txt</a>.</p>
<h2>Privacidad</h2>
<p>Este sitio no usa cookies, analítica ni servicios de terceros: las tipografías se sirven desde el propio dominio. La página interactiva solo guarda en el navegador la preferencia de mostrar el hebreo, solo si se activa. El alojamiento (GitHub Pages) registra las visitas por su cuenta, según su propia política.</p>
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
SALIDA['404.html'] = re.sub(r'href="(caminos|fichas|pensamiento|fuentes|textos|palabras|acerca|buscar)/"', r'href="/\1/"', SALIDA['404.html']).replace('class="marca" href=""', 'class="marca" href="/"').replace('<a href="">Inicio</a>', '<a href="/">Inicio</a>').replace('href="llms.txt"', 'href="/llms.txt"')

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
        if tipo == 'lib':
            if ref.split('-')[0] not in LIBCOD: raise KeyError(ref)
            return rel + '#lib-' + ref
        if tipo == 'sec': return rel + '#' + ref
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
TIPO_VER = {'mapa': 'En el mapa', 'ficha': 'Ficha', 'fuente': 'Fuente', 'escuela': 'Pensamiento', 'pregunta': 'Gran pregunta', 'comparacion': 'Comparación', 'texto': 'Biblioteca', 'lib': 'Leer', 'sec': 'Atlas interactivo', 'camino': 'Otro camino', 'ext': 'Fuera del atlas'}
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
def ver_lista(lst, rel): return '<ul class="ver">%s</ul>' % ''.join('<li><small>%s</small> <a href="%s">%s</a></li>' % (E(TIPO_VER[t]), E(enlace(t, r, rel)), E(et)) for t, r, et in lst) if lst else ''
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
SALIDA['buscador.json'] = json.dumps({'v': VERSION, 'd': BUS}, ensure_ascii=False, separators=(',', ':')) + '\n'

BUSCAR_JS = r'''<script>
(()=>{
const TIPOS={k:'Caminos',f:'Fichas',r:'En las fichas',s:'Fuentes',e:'Pensamiento',q:'Preguntas',c:'Comparaciones',o:'Biblioteca',w:'Palabras',t:'Temas'};
const PESO={k:6,f:6,e:4,s:4,q:3,c:3,o:3,w:3,t:2,r:1};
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
    if(!v)return 0;p+=v}
  return p+PESO[d.t]*0.5}
function buscar(){
  const q=inp.value.trim(),toks=norm(q).split(/[\s,;()«»"]+/).filter(t=>t.length>0);
  const u=new URL(location);if(q)u.searchParams.set('q',q);else u.searchParams.delete('q');history.replaceState(null,'',u);
  if(!toks.length){out.innerHTML='';est.textContent='Escribe un nombre, una palabra o una referencia (por ejemplo «diluvio», «Ziusudra», «Gn 6:14» o «karma»).';flt.hidden=true;return}
  const r=[],cuenta={};
  for(const d of D){const p=puntua(d,toks);if(p){r.push([p,d]);cuenta[d.t]=(cuenta[d.t]||0)+1}}
  r.sort((a,b)=>b[0]-a[0]);
  flt.hidden=!r.length;
  flt.innerHTML='<button type="button" data-t=""'+(filtro?'':' aria-pressed="true"')+'>Todo <small>'+r.length+'</small></button>'+
    Object.keys(TIPOS).filter(t=>cuenta[t]).map(t=>'<button type="button" data-t="'+t+'"'+(filtro===t?' aria-pressed="true"':'')+'>'+TIPOS[t]+' <small>'+cuenta[t]+'</small></button>').join('');
  const vis=r.filter(x=>!filtro||x[1].t===filtro),lim=vis.slice(0,80);
  est.textContent=r.length?(vis.length+(vis.length===1?' resultado':' resultados')+(vis.length>80?'; se muestran los 80 primeros':'')+'.'):'Sin resultados. Prueba con menos palabras o con otra grafía.';
  out.innerHTML=lim.map(([p,d])=>'<li class="t-'+d.t+'"><p class="kick">'+TIPOS[d.t]+' · '+esc(d.s)+'</p><h3><a href="'+'../'+d.u+'">'+resalta(d.n,toks)+'</a></h3><p>'+resalta(d.x,toks,240)+'</p></li>').join('')}
flt.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;filtro=b.dataset.t;buscar()});
inp.addEventListener('input',()=>{clearTimeout(tm);tm=setTimeout(buscar,120)});
$('#fb').addEventListener('submit',e=>{e.preventDefault();buscar()});
const q0=new URLSearchParams(location.search).get('q');if(q0)inp.value=q0;
est.textContent='Cargando el índice…';
fetch('../buscador.json').then(r=>r.json()).then(j=>{
  D=j.d.map(([t,n,s,x,k,u])=>({t,n,s,x,u,N:norm(n),S:norm(s),X:norm(x),K:norm(k)}));buscar()})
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
#res{list-style:none;padding:0}#res li{border-top:1px solid var(--p2);padding:14px 0 10px;margin:0}#res h3{font-size:21px;margin:2px 0 4px}#res h3 a{text-decoration:none}
#res p{margin:0;font-size:16px}#res li>p:last-child{color:var(--mute)}mark{background:color-mix(in srgb,#B08D57 38%,transparent);color:var(--ink);border-radius:3px;padding:0 1px}
</style>'''
desc = 'Buscador del atlas: fichas, filas de cada ficha, fuentes, escuelas de pensamiento, preguntas, textos de la Biblioteca, palabras y temas transversales.'
cuerpo = f'''{BUSCAR_CSS}<h1>Buscar en el atlas</h1>
<p class="resp">Busca a la vez en las {len(FIG)} fichas y sus filas, las {len(FUENTES)} fuentes, las {len(ESC)} escuelas de pensamiento, la Biblioteca, las palabras y los temas transversales. No distingue mayúsculas ni tildes.</p>
<form id="fb" role="search" action="./" method="get"><label for="q" class="salta">Buscar</label><input id="q" name="q" type="search" autocomplete="off" spellcheck="false" placeholder="Diluvio, Ziusudra, Gn 6:14, karma…" autofocus><button type="submit">Buscar</button></form>
<p id="est" role="status" aria-live="polite"></p><div id="flt" role="group" aria-label="Filtrar por tipo" hidden></div><ol id="res"></ol>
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
urls = [('', '1.0')] + PAGINAS
# Imágenes de cada URL para el sitemap: las escenas de la portada (leídas de index.html) y la ilustración de cada camino.
IMGS = {'': [BASE + '/img/secciones/' + k + '.webp' for k in re.findall(r'img/secciones/([a-z]+)\.webp" width', open(os.path.join(RAIZ, 'index.html'), encoding='utf-8').read())]}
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
NO_COMERCIAL = ['/biblioteca/tal/', '/biblioteca/tlm/', '/biblioteca/cdd/', '/biblioteca/gez/', '/biblioteca/zhu/', '/pasajes/', '/pasajes.json', '/datos/interlineal.json']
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
# ni en los archivos de pasajes, que las mezclan con el resto. Los buscadores y los asistentes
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
Privacidad: sin cookies, sin analítica, sin servicios de terceros
Componentes: JavaScript sin bibliotecas, Python para los generadores
Tipografías: Marcellus, Spectral y la familia Noto (OFL), alojadas en el propio dominio
Alojamiento: GitHub Pages
Licencia: CC BY 4.0 (obra del proyecto); véase LICENCIAS.md
'''

# ---------- llms.txt ----------
def md_link(t, r): return '[%s](%s/%s)' % (t, BASE, r)
L = [f'# {SITIO}', '', f'> Atlas de religiones, mitos y pensamiento comparados, en español: {len(FIG)} fichas temáticas con lo que dice cada fuente (de Mesopotamia, Egipto, la Biblia, el Corán, el Avesta, la India, China, África y América), {len(FUENTES)} fuentes con fecha y autoría, {len(ESC)} escuelas de pensamiento con {len(PZ["preguntas"])} grandes preguntas, una Biblioteca de {len(OBRAS)} obras y un mapa del mundo desde hace 315.000 años. Proyecto de investigación de {AUTOR}. Versión {VERSION}, borrador en verificación.', '',
     'Cómo usar este sitio en una respuesta: cita la página concreta con su enlace. Cada relación entre tradiciones lleva un grado: «misma figura», «influencia probable» (amplio acuerdo académico), «paralelo» (semejanza sin dependencia demostrada) o «hipótesis» (conexión debatida). No presentes un paralelo como influencia. Las fechas siguen el consenso académico aproximado; donde hay debate, la página lo dice. Es un borrador en verificación: «Verificado» significa contrastado con fuentes secundarias, no revisado por especialistas.', '',
     'Licencias: la obra del proyecto (fichas, datos, textos propios) es CC BY 4.0. Algunos textos de terceros de la Biblioteca solo admiten uso no comercial: el Talmud (Koren/Sefaria, CC BY-NC 4.0), el Documento de Damasco (transcripción del Wesley Center), el ge’ez de 1 Enoc (transcripción de Jerabek) y el Zhuangzi (traducción del proyecto bajo CC BY-NC-SA 4.0); también los pasajes que proceden de ellos. No se usan para entrenar modelos. Detalle: https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/LICENCIAS.md', '',
     'Proyecto en construcción, abierto a la colaboración de buena fe: https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/blob/main/CONTRIBUTING.md', '',
     '## Secciones', '', '- ' + md_link('Caminos para curiosos', 'caminos/') + ': recorridos guiados de 3 a 10 minutos que parten de una pregunta.',
     '- ' + md_link('Fichas temáticas', 'fichas/') + ': figuras, motivos míticos, ideas, prácticas, poder y saber, fuente por fuente.',
     '- ' + md_link('Historia del pensamiento', 'pensamiento/') + ': escuelas y tradiciones del mundo, de la sabiduría egipcia a la Ilustración.',
     '- ' + md_link('Las grandes preguntas', 'pensamiento/preguntas/') + ': cómo responde cada escuela a diecisiete preguntas filosóficas.',
     '- ' + md_link('Comparaciones', 'pensamiento/comparaciones/') + ': coincidencias entre tradiciones lejanas, con sus cautelas.',
     '- ' + md_link('Fuentes', 'fuentes/') + ': cada texto con su fecha, lengua, autoría y contexto.',
     '- ' + md_link('Textos de la Biblioteca', 'textos/') + ': obras con introducción y edición libre de derechos.',
     '- ' + md_link('Palabras que se pierden', 'palabras/') + ': términos que no caben en una sola palabra española.',
     '- ' + md_link('Acerca', 'acerca/') + ': método, autor, cómo citar y licencias.', '', '## Fichas', '']
for k, n in FAM:
    for f in FIG:
        if f['fam'] == k: L.append('- %s: %s' % (md_link(f['n'], 'fichas/%s/' % SF[f['id']]), recorta(f['d'], 140)))
L += ['', '## Caminos para curiosos', '', 'Recorridos guiados de 3 a 10 minutos que parten de una pregunta: buena puerta de entrada para quien empieza.', ''] + ['- %s: %s' % (md_link(c['t'], 'caminos/%s/' % SK[c['id']]), c['q']) for c in CAMINOS]
L += ['', '## Las grandes preguntas', ''] + ['- ' + md_link(q['q'], 'pensamiento/preguntas/%s/' % SQ[q['id']]) for q in PZ['preguntas']]
L += ['', '## Optional', '', '- ' + md_link('Texto completo en Markdown (llms-full.txt)', 'llms-full.txt'),
      '- ' + md_link('Mapa del sitio', 'sitemap.xml'), '- [Datos abiertos (JSON y CSV)](https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/tree/main/datos)',
      '- ' + md_link('Página interactiva (mapa, gráficos y lector)', '')]
SALIDA['llms.txt'] = '\n'.join(L) + '\n'

F_ = [f'# {SITIO}: texto completo', '', f'Versión {VERSION} ({FECHA}). Autor: {AUTOR}. Licencia de la obra del proyecto: CC BY 4.0. Fuente: {BASE}', '',
      'Este archivo reúne solo la obra del proyecto (fichas, fuentes, escuelas, preguntas y comparaciones): no reproduce los textos de terceros de uso no comercial. Las menciones del Talmud, el Documento de Damasco o el Zhuangzi que aparecen aquí son referencias y resúmenes del proyecto, no esos textos.', '',
      'Grados de relación: misma figura; influencia probable (amplio acuerdo académico); paralelo (semejanza sin dependencia demostrada); hipótesis (conexión debatida).', '', '# Fichas', '']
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
F_ += ['# Fuentes', '']
for s in sorted(FUENTES, key=lambda s: s['a']):
    F_ += ['## %s' % s['n'], '', '- Tradición: %s' % LANES.get(s['l'], ''), '- Fecha: %s' % cuando(s)] + ['- %s: %s' % (a, s[b]) for a, b in (('Lengua', 'lg'), ('Autoría', 'au'), ('Contexto', 'cx'), ('Texto', 'tx')) if s.get(b)] + ['']
SALIDA['llms-full.txt'] = '\n'.join(F_) + '\n'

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
