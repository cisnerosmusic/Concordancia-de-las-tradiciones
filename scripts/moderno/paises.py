#!/usr/bin/env python3
"""Tabla de países de «El mundo moderno».

Lee del CIA World Factbook (copia abierta factbook.json, CC0; textos de dominio público) la capital,
los idiomas, las religiones, la población, la bandera y la síntesis histórica de cada país soberano,
los símbolos, colores e himno nacionales de cada país soberano, toma de la lista de la UNESCO
(datos/moderno/patrimonio.json) sus sitios del Patrimonio Mundial, los enlaza con su
independencia (datos/moderno/independencias.json) y con su nombre en los mapas de fronteras, aplica la
traducción al español hecha a mano en datos/moderno/paises-es.json y escribe datos/moderno/paises.json.
No se edita a mano.

Uso: python3 scripts/moderno/paises.py RUTA/factbook.json
"""
import glob, html, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from independencias import NOM, coord, RAIZ

NOM = dict(NOM, sp='España', po='Portugal', sz='Suiza', uk='Reino Unido', nl='Países Bajos', sw='Suecia', an='Andorra', mn='Mónaco', sm='San Marino', th='Tailandia', et='Etiopía', mu='Omán', nr='Nauru')
# nombres con que los mapas de fronteras (historical-basemaps) dibujan algunos países
MAPA = {'cf': ['Congo'], 'cg': ['Zaire', 'Democratic Republic of the Congo'], 'tz': ['Tanzania, United Republic of'], 'kn': ["Korea, Democratic People's Republic of"],
        'ks': ['Korea, Republic of'], 'iv': ['Ivory Coast'], 'ga': ['Gambia, The'], 'wz': ['Swaziland'], 'mk': ['Macedonia'], 'bf': ['Bahamas'], 'td': ['Trinidad'],
        'ez': ['Czech Republic'], 'uk': ['United Kingdom', 'UK', 'United Kingdom of Great Britain and Ireland'], 'us': ['United States', 'USA', 'United States of America'],
        'rs': ['Russia', 'Russian Federation'], 'bm': ['Burma', 'Myanmar'], 'vm': ['Vietnam', 'Viet Nam'], 'la': ['Laos'], 'bx': ['Brunei']}
_ESD = json.load(open(os.path.join(RAIZ, 'datos', 'moderno', 'paises-es.json'), encoding='utf-8'))
ES, AVT = _ESD['paises'], _ESD.get('avisos', {})
CAMPO = {'capital': 'Capital', 'idiomas': 'Idiomas', 'religiones': 'Religiones', 'simbolos': 'Símbolos nacionales', 'colores': 'Colores nacionales',
         'himno_titulo': 'Himno', 'himno_historia': 'Himno', 'bandera': 'Bandera', 'historia': 'Historia'}
NOTA = re.compile(r'\(Nota del proyecto: ((?:[^()]|\([^()]*\))*)\)')

def avisos(i, t):
    # las notas del proyecto de cada país, con su tipo (errata de la fuente, hecho posterior que no recoge, aclaración)
    n = [(k, m.group(1).strip()) for k, v in t.items() if isinstance(v, str) for m in NOTA.finditer(v)]
    tipos = AVT.get(i, [])
    if len(n) != len(tipos): sys.exit('paises-es.json: %s tiene %d notas del proyecto y %d tipos en «avisos»' % (i, len(n), len(tipos)))
    if any(x not in ('errata', 'posterior', 'aclaracion') for x in tipos): sys.exit('paises-es.json: tipo de aviso desconocido en %s' % i)
    return [{'campo': CAMPO[k], 'tipo': y, 'texto': v[:1].upper() + v[1:].rstrip('.') + '.'} for (k, v), y in zip(n, tipos)]

def poblacion(t):
    # «49,474,805 (2025 est.)» → «49.474.805 (est. 2025)»
    t = re.sub(r'(?<=\d),(?=\d{3})', '.', t)
    return re.sub(r'\((\d{4}) est\.\)', r'(est. \1)', t)

def traducir(x):
    t = ES.get(x['id'])
    if not t: return
    for k in ('capital', 'idiomas', 'religiones', 'simbolos', 'colores'):
        if k in t: x[k] = t[k]
    if x['himno']: x['himno'].update(titulo=t.get('himno_titulo', x['himno']['titulo']), historia=t.get('himno_historia', x['himno']['historia']))
    x['traducido'] = ['idiomas', 'religiones', 'rasgos']
    for k in ('historia', 'bandera'):
        if k in t: x[k] = t[k]; x['traducido'].append(k)
    av = avisos(x['id'], t)
    if av: x['avisos'] = av

PAT = json.load(open(os.path.join(RAIZ, 'datos', 'moderno', 'patrimonio.json'), encoding='utf-8'))['sitios']
CATN = {'cultural': ('cultural', 'culturales'), 'natural': ('natural', 'naturales'), 'mixto': ('mixto', 'mixtos')}

def patrimonio(iso):
    # los sitios del Patrimonio Mundial del país, según la UNESCO (datos/moderno/patrimonio.json)
    S = sorted((s for s in PAT if iso in s['paises']), key=lambda s: (s['inscrito'], s['id']))
    n = {k: sum(1 for s in S if s['categoria'] == k) for k in CATN}
    total = str(len(S))
    if S: total += ' (%s)' % ', '.join('%d %s' % (v, CATN[k][v != 1]) for k, v in n.items() if v)
    pel = sum(1 for s in S if s['peligro'])
    if pel: total += '; %d en la Lista del Patrimonio Mundial en Peligro' % pel
    out = {'total': total, 'sitios': [dict({'id': s['id'], 'nombre': s['es'] or s['en'], 'anio': s['inscrito']}, **({'en': True} if not s['es'] else {}), **({'peligro': True} if s['peligro'] else {}),
                                           **({'compartido': len(s['paises'])} if len(s['paises']) > 1 else {})) for s in S]}
    if iso == 'XK':
        k = [s for s in PAT if 'Kosovo' in s['en']]
        out['nota'] = ('Kosovo no es Estado parte de la Convención del Patrimonio Mundial; la UNESCO inscribe los «%s» (%d) a nombre de Serbia.' % (k[0]['es'], k[0]['inscrito'])) if k else ''
    return out

INDE = {x['id'][3:]: x for x in json.load(open(os.path.join(RAIZ, 'datos', 'moderno', 'independencias.json'), encoding='utf-8'))['elementos']}

def limpio(t):
    t = re.sub(r'<br\s*/?>', ' ', t or ''); t = re.sub(r'<[^>]+>', '', t)
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()

def main(src):
    commit = subprocess.run(['git', '-C', src, 'log', '-1', '--format=%H %cs'], capture_output=True, text=True).stdout.split()
    out = []
    for f in sorted(glob.glob(os.path.join(src, '*', '*.json'))):
        c = os.path.basename(f)[:2]
        if len(os.path.basename(f)) != 7: continue
        if c not in NOM: continue
        d = json.load(open(f, encoding='utf-8')); g = d.get('Government', {}); ps = d.get('People and Society', {})
        cn = g.get('Country name', {})
        en = [limpio(cn.get(k, {}).get('text')) for k in ('conventional short form', 'conventional long form')]
        en = [x for x in en if x and x != 'none']
        m = re.search(r'\.([a-z]{2})\b', limpio(d.get('Communications', {}).get('Internet country code', {}).get('text'))); tld = m.group(1).upper() if m else ''
        iso = {'UK': 'GB'}.get(tld, tld) if re.fullmatch(r'[A-Z]{2}', tld or '') else ''
        cap = g.get('Capital', {})
        x = {'id': c, 'nombre': NOM[c], 'en': en[0] if en else '', 'iso2': iso,
             'mapa': sorted(set(MAPA.get(c, []) + en)),
             'capital': limpio(cap.get('name', {}).get('text')).split(';')[0],
             'lugar': coord(cap.get('geographic coordinates', {}).get('text')),
             'idiomas': limpio(ps.get('Languages', {}).get('Languages', {}).get('text') or ps.get('Languages', {}).get('text')),
             'religiones': limpio(ps.get('Religions', {}).get('text')),
             'poblacion': limpio((ps.get('Population', {}).get('total') or ps.get('Population', {})).get('text')),
             'bandera': limpio(g.get('Flag', {}).get('text') or g.get('Flag description', {}).get('text')),
             'historia': limpio(d.get('Introduction', {}).get('Background', {}).get('text'))}
        an = g.get('National anthem(s)') or g.get('National anthem') or {}
        x.update({'simbolos': limpio(g.get('National symbol(s)', {}).get('text')), 'colores': limpio(g.get('National color(s)', {}).get('text')),
                  'himno': {k: limpio(an.get(f, {}).get('text')) for k, f in (('titulo', 'title'), ('autores', 'lyrics/music'), ('historia', 'history'))} if an else {},
                  'patrimonio': patrimonio(x['iso2'])})
        x['poblacion'] = poblacion(x['poblacion'])
        traducir(x)
        ie = INDE.get(c)
        if ie: x['independencia'] = {'id': ie['id'], 'desde': ie['desde'], 'nombre': ie['nombre'], 'propia': ie['nombre'].startswith('Independencia')}
        out.append(x)
    out.sort(key=lambda x: x['nombre'])
    D = {'nota': 'Países soberanos (y algunos Estados en libre asociación) con datos del CIA World Factbook, en su copia abierta factbook.json (CC0; los textos del Factbook son de dominio público). Idiomas, religiones, símbolos, colores e himno van traducidos al español por el proyecto (datos/moderno/paises-es.json); los autores del himno, tal como los da la fuente. Los sitios del Patrimonio Mundial no vienen del Factbook sino de la lista de la UNESCO (datos/moderno/patrimonio.json, CC BY-SA 4.0), con sus nombres oficiales en español. La bandera y la síntesis histórica también están traducidas (el campo «traducido» dice qué campos lo están). El campo «avisos» reúne las notas del proyecto de cada país: erratas de la fuente, hechos posteriores que no recoge y aclaraciones. La síntesis histórica es la del Factbook, publicación del gobierno de los Estados Unidos: sus juicios son los de la fuente. Generado por scripts/moderno/paises.py; no se edita a mano.',
         'fuente': {'commit': commit[0] if commit else '', 'fecha_commit': commit[1] if len(commit) > 1 else ''}, 'paises': out}
    open(os.path.join(RAIZ, 'datos', 'moderno', 'paises.json'), 'w', encoding='utf-8').write(json.dumps(D, ensure_ascii=False, indent=1) + '\n')
    print('países: %d (%d con independencia o fecha nacional enlazada)' % (len(out), sum(1 for x in out if 'independencia' in x)))

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
