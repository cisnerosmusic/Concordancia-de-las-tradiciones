#!/usr/bin/env python3
"""Comprueba la integridad referencial de los datos del atlas.

Uso:  python3 scripts/datos/integridad.py

Falla (código 1) si encuentra referencias rotas: filas de fichas que citan una fuente que no existe,
códigos de relación o de verificación desconocidos, escuelas que enlazan fichas o libros inexistentes,
preguntas o comparaciones que citan escuelas inexistentes, identificadores repetidos o fechas invertidas.
No juzga el contenido: solo que todo lo que se nombra exista.
"""
import json, os, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
def jl(p): return json.load(open(os.path.join(RAIZ, p), encoding='utf-8'))

errores = []
def mal(m): errores.append(m)

FIG = jl('datos/figuras.json'); FUENTES = jl('datos/fuentes.json'); PZ = jl('datos/pensamiento.json'); IND = jl('biblioteca/rv/indice.json')
SI = {s['id'] for s in FUENTES}; FI = {f['id'] for f in FIG}
LIBROS = {l[0] for l in IND['libros']}

for nombre, ids in (('fuentes', [s['id'] for s in FUENTES]), ('fichas', [f['id'] for f in FIG]), ('escuelas', [p['id'] for p in PZ['escuelas']])):
    vistos = set()
    for i in ids:
        if i in vistos: mal('%s: identificador repetido «%s»' % (nombre, i))
        vistos.add(i)

for s in FUENTES:
    if s['a'] > s['b']: mal('fuente %s: la fecha inicial (%s) es posterior a la final (%s)' % (s['id'], s['a'], s['b']))

for f in FIG:
    p = os.path.join(RAIZ, 'datos', 'fichas', f['id'] + '.json')
    if not os.path.exists(p): mal('ficha %s: falta datos/fichas/%s.json' % (f['id'], f['id'])); continue
    x = json.load(open(p, encoding='utf-8'))
    if x['id'] != f['id']: mal('ficha %s: el archivo dice id «%s»' % (f['id'], x['id']))
    if not x.get('r'): mal('ficha %s: no tiene filas' % f['id'])
    for i, r in enumerate(x.get('r', [])):
        if r[0] not in SI: mal('ficha %s, fila %d: la fuente «%s» no existe' % (f['id'], i + 1, r[0]))
        if r[3] not in 'miphoder' or len(r[3]) != 1: mal('ficha %s, fila %d: relación desconocida «%s»' % (f['id'], i + 1, r[3]))
        if r[3] == 'm' and f.get('fam') != 'fig': mal('ficha %s, fila %d: «misma figura» solo vale en las fichas de figuras; aquí, «mismo motivo» (o)' % (f['id'], i + 1))
        if r[3] in 'oder' and f.get('fam') == 'fig': mal('ficha %s, fila %d: el grado «%s» es para motivos, ideas y prácticas' % (f['id'], i + 1, r[3]))
        if len(r) > 4 and r[4] not in ('v', 'p', 'n'): mal('ficha %s, fila %d: verificación desconocida «%s»' % (f['id'], i + 1, r[4]))
        if not r[1].strip() or not r[2].strip(): mal('ficha %s, fila %d: falta la referencia o el texto' % (f['id'], i + 1))

EI = {p['id'] for p in PZ['escuelas']}
for p in PZ['escuelas']:
    if p['a'] > p['b']: mal('escuela %s: fechas invertidas' % p['id'])
    for f in p.get('f', []):
        if f not in FI: mal('escuela %s: la ficha «%s» no existe' % (p['id'], f))
    for l in p.get('l', []):
        if l[0] not in LIBROS: mal('escuela %s: el libro «%s» no está en la Biblioteca' % (p['id'], l[0]))
for q in PZ['preguntas']:
    for r in q['r']:
        if r[0] not in EI: mal('pregunta %s: la escuela «%s» no existe' % (q['id'], r[0]))
for c in PZ['coincidencias']:
    for e in c['e']:
        if e not in EI: mal('comparación %s: la escuela «%s» no existe' % (c['id'], e))

for l in IND['libros']:
    d = os.path.join(RAIZ, 'biblioteca', l[4])
    if not os.path.isdir(d): mal('Biblioteca: falta la carpeta biblioteca/%s/ del libro %s' % (l[4], l[0]))
OBRAS = set(IND['obras'])
for k, o in IND['obras'].items():
    if o.get('intro') and len(o['intro']) != len(IND['introL']): mal('obra %s: la introducción tiene %d campos y deben ser %d' % (k, len(o['intro']), len(IND['introL'])))
    if not o.get('licencia'): mal('obra %s: falta la licencia' % k)

# caminos para curiosos: los enlaces los comprueba el generador; aquí, que cada camino tenga lo necesario y aparezca en la página interactiva
CAM = jl('datos/caminos.json')
IDX = open(os.path.join(RAIZ, 'atlas', 'index.html'), encoding='utf-8').read()
import re, unicodedata
def _slug(t): return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()).strip('-')[:70].strip('-')
for c in CAM['caminos']:
    for k in ('id', 't', 'q', 'intro', 'etapas', 'preguntas', 'sigue'):
        if not c.get(k): mal('camino %s: falta «%s»' % (c.get('id'), k))
    if not 3 <= len(c.get('etapas', [])) <= 8: mal('camino %s: debe tener entre 3 y 8 etapas' % c.get('id'))
    if 'caminos/%s/' % _slug(c['t']) not in IDX: mal('camino %s: no aparece en index.html (sección «Caminos para curiosos»)' % c['id'])

# Las cifras del README deben coincidir con los datos (una cifra vieja tiñe el método de descuido)
_RM = open(os.path.join(RAIZ, 'README.md'), encoding='utf-8').read()
_FU = jl('datos/fuentes.json'); _FU = _FU if isinstance(_FU, list) else _FU['fuentes']
def _cifra_readme(etq, patron, real):
    mm = re.search(patron, _RM)
    if not mm: mal('README: no encuentro la cifra de «%s»' % etq)
    elif int(mm.group(1)) != real: mal('README: «%s» dice %s y los datos tienen %d' % (etq, mm.group(1), real))
_cifra_readme('fuentes', r'\*\*Las fuentes y su contexto\*\*: (\d+) fuentes', len(_FU))
_cifra_readme('caminos', r'\*\*Caminos para curiosos\*\*: (\d+) recorridos', len(CAM['caminos']))
for _etq, _arch in (('Historia de las matemáticas', 'matematicas'), ('El dinero', 'dinero'), ('Historia de la música', 'musica'), ('Historia del arte', 'arte'),
                    ('Historia de la arquitectura', 'arquitectura'), ('Historia de la literatura', 'literatura'), ('Historia de las ciencias', 'ciencia'),
                    ('Historia de la tecnología', 'tecnologia'), ('Historia de la computación', 'computacion'), ('Historia de los lenguajes de programación', 'programacion'),
                    ('Historia de la inteligencia artificial', 'ia'), ('El clima y la Tierra', 'clima'), ('Historia de la química y de los elementos', 'quimica'),
                    ('Las estrellas y el origen de los átomos', 'estrellas'), ('Historia de la medicina', 'medicina')):
    _D = jl('datos/%s.json' % _arch)
    _cifra_readme(_etq + ', hitos', r'\*\*%s\*\*: (\d+) hitos' % re.escape(_etq), len(_D['hitos']))
    if _D.get('personas'): _cifra_readme(_etq + ', protagonistas', r'\*\*%s\*\*: [^\n]*?(\d+) protagonistas' % re.escape(_etq), len(_D['personas']))

# Datos del mundo moderno (serie 0.9)
import importlib.util as _iu
_sp = _iu.spec_from_file_location('validar_moderno', os.path.join(RAIZ, 'scripts', 'moderno', 'validar.py')); _vm = _iu.module_from_spec(_sp); _sp.loader.exec_module(_vm)
_MD = jl('datos/moderno/mundo.json'); _MD['elementos'] += jl('datos/moderno/independencias.json')['elementos']
for m in _vm.validar(_MD, RAIZ): mal('moderno: %s' % m)
# Historia de las matemáticas (tema transversal): zonas, hitos, vínculos y fuentes
_sp2 = _iu.spec_from_file_location('validar_mat', os.path.join(RAIZ, 'scripts', 'matematicas', 'validar.py')); _vmt = _iu.module_from_spec(_sp2); _sp2.loader.exec_module(_vmt)
for m in _vmt.validar(jl('datos/matematicas.json'), RAIZ): mal('matemáticas: %s' % m)
for m in _vmt.validar(jl('datos/dinero.json'), RAIZ): mal('dinero: %s' % m)
for m in _vmt.validar(jl('datos/musica.json'), RAIZ): mal('música: %s' % m)
for m in _vmt.validar(jl('datos/arte.json'), RAIZ): mal('arte: %s' % m)
for m in _vmt.validar(jl('datos/arquitectura.json'), RAIZ): mal('arquitectura: %s' % m)
for m in _vmt.validar(jl('datos/literatura.json'), RAIZ): mal('literatura: %s' % m)
for m in _vmt.validar(jl('datos/ciencia.json'), RAIZ): mal('ciencia: %s' % m)
for m in _vmt.validar(jl('datos/tecnologia.json'), RAIZ): mal('tecnologia: %s' % m)
for m in _vmt.validar(jl('datos/computacion.json'), RAIZ): mal('computacion: %s' % m)
for m in _vmt.validar(jl('datos/programacion.json'), RAIZ): mal('programacion: %s' % m)
for m in _vmt.validar(jl('datos/ia.json'), RAIZ): mal('ia: %s' % m)
for m in _vmt.validar(jl('datos/clima.json'), RAIZ): mal('clima: %s' % m)
for m in _vmt.validar(jl('datos/quimica.json'), RAIZ): mal('química: %s' % m)
for m in _vmt.validar(jl('datos/estrellas.json'), RAIZ): mal('estrellas: %s' % m)
for m in _vmt.validar(jl('datos/poblaciones.json'), RAIZ): mal('poblaciones: %s' % m)
for m in _vmt.validar(jl('datos/covid.json'), RAIZ): mal('covid: %s' % m)
for m in _vmt.validar(jl('datos/medicina.json'), RAIZ): mal('medicina: %s' % m)
# La curiosidad como puerta (Fase V): estaciones, fichas con etiqueta, mecanismos y chistes
_spcr = _iu.spec_from_file_location('validar_cr', os.path.join(RAIZ, 'scripts', 'curiosidad', 'validar.py')); _vcr = _iu.module_from_spec(_spcr); _spcr.loader.exec_module(_vcr)
for m in _vcr.validar(jl('datos/curiosidad/humor.json'), RAIZ): mal('curiosidad: %s' % m)
# El cuerpo humano (Fase IV): fichas de sistemas y etapas de la vida
_spcu = _iu.spec_from_file_location('validar_cu', os.path.join(RAIZ, 'scripts', 'cuerpo', 'validar.py')); _vcu = _iu.module_from_spec(_spcu); _spcu.loader.exec_module(_vcu)
for m in _vcu.validar(jl('datos/cuerpo.json'), RAIZ): mal('cuerpo: %s' % m)
# Entender la salud (Fase IV): grupos y fichas
_spsa = _iu.spec_from_file_location('validar_sa', os.path.join(RAIZ, 'scripts', 'salud', 'validar.py')); _vsa = _iu.module_from_spec(_spsa); _spsa.loader.exec_module(_vsa)
for m in _vsa.validar(jl('datos/salud.json'), RAIZ): mal('salud: %s' % m)
# Cruces entre disciplinas: cada extremo existe, con su nombre y su año
_sp3 = _iu.spec_from_file_location('validar_cz', os.path.join(RAIZ, 'scripts', 'cruces', 'validar.py')); _vcz = _iu.module_from_spec(_sp3); _sp3.loader.exec_module(_vcz)
for m in _vcz.validar(jl('datos/cruces.json'), RAIZ): mal('cruces: %s' % m)
# Datos de lenguas (serie 0.8): el catálogo y los casos de prueba del validador
sys.path.insert(0, os.path.join(RAIZ, 'scripts', 'lenguas'))
import validar as _vl
for c, m in _vl.validar(jl('datos/lenguas/catalogo.json')): mal('lenguas: %s %s' % (c, m))
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()) as _out:
    _ok = _vl.pruebas()
if not _ok: mal('lenguas: falla algún caso de prueba del validador:\n' + _out.getvalue())

if errores:
    print('Integridad: %d problemas' % len(errores))
    for e in errores[:60]: print(' -', e)
    sys.exit(1)
print('Integridad: sin referencias rotas (%d fichas, %d fuentes, %d escuelas, %d libros)' % (len(FIG), len(FUENTES), len(PZ['escuelas']), len(LIBROS)))
