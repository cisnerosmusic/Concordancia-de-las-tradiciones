#!/usr/bin/env python3
"""Tabla de países de «El mundo moderno».

Lee del CIA World Factbook (copia abierta factbook.json, CC0; textos de dominio público) la capital,
los idiomas, las religiones, la población, la bandera y la síntesis histórica de cada país soberano,
los enlaza con su independencia (datos/moderno/independencias.json) y con su nombre en los mapas
de fronteras, y escribe datos/moderno/paises.json. No se edita a mano.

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
        ie = INDE.get(c)
        if ie: x['independencia'] = {'id': ie['id'], 'desde': ie['desde'], 'nombre': ie['nombre'], 'propia': ie['nombre'].startswith('Independencia')}
        out.append(x)
    out.sort(key=lambda x: x['nombre'])
    D = {'nota': 'Países soberanos (y algunos Estados en libre asociación) con datos del CIA World Factbook, en su copia abierta factbook.json (CC0; los textos del Factbook son de dominio público). Los campos idiomas, religiones, población, bandera e historia están en inglés, como en el original: su traducción está pendiente. Generado por scripts/moderno/paises.py; no se edita a mano.',
         'fuente': {'commit': commit[0] if commit else '', 'fecha_commit': commit[1] if len(commit) > 1 else ''}, 'paises': out}
    open(os.path.join(RAIZ, 'datos', 'moderno', 'paises.json'), 'w', encoding='utf-8').write(json.dumps(D, ensure_ascii=False, indent=1) + '\n')
    print('países: %d (%d con independencia o fecha nacional enlazada)' % (len(out), sum(1 for x in out if 'independencia' in x)))

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
