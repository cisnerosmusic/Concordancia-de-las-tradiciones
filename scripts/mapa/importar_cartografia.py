"""Importa las capas externas de la propuesta «Cartografía comparada de la humanidad» (v2.1, 25 de diciembre de 2026),
que el autor preparó a partir de fuentes abiertas, y las guarda en datos/externo/ como datos fuente del mapa (/mapa/).
Solo se importan las capas externas: lo que la propuesta tomaba del Atlas se genera otra vez desde datos/ en cada versión.
Uso: python3 scripts/mapa/importar_cartografia.py RUTA/Cartografia-comparada-de-la-humanidad-v2.1.html
"""
import base64, gzip, json, os, re, sys
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(RAIZ, 'datos', 'externo')
s = open(sys.argv[1], encoding='utf-8').read()
D = json.loads(gzip.decompress(base64.b64decode(re.search(r'const PACKED="([^"]+)"', s).group(1))))
os.makedirs(os.path.join(OUT, 'cliopatria'), exist_ok=True)
def w(nombre, obj):
    with open(os.path.join(OUT, nombre), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
L = D['layers']
w('paises-natural-earth.json', {'fuente': 'Natural Earth, Admin 0 Countries 1:110m (dominio público), proyección Natural Earth I del Atlas',
    'p': [[c['id'], c['title'], c['path']] for c in D['countries']]})
for y, rows in D['cliopatria'].items():
    w('cliopatria/%s.json' % y, {'anio': int(y), 'p': rows})
w('cliopatria/indice.json', {'fuente': 'Cliopatria alineado v1.2: Bennett, Mutch et al. (2025), Scientific Data 12, 247; GIS Center, UC Merced Library (2026). CC BY 4.0. Geometría simplificada para el mapa del Atlas.',
    'guardados': sorted(int(y) for y in D['cliopatria']), 'todos': D['cliopatriaYears'], 'servicio': D['clioService']})
def area(o, keys):
    return {k: o[k] for k in keys if o.get(k) is not None}
w('glottography.json', {'fuente': 'Glottography, Ranacher et al. (2025), CC BY 4.0; derivado de Asher y Moseley (2007) y de los mapas históricos citados en cada elemento.',
    'p': [area(o, ['id', 'title', 'group', 'path', 'a', 'b', 'histLang', 'langRef', 'c', 'origin', 'desc', 'src']) for o in L['lenguas_areas']]})
w('contacto.json', {'fuente': 'Asher y Moseley (2007), mapas de las lenguas al contacto europeo, vía Glottography (Ranacher et al. 2025), CC BY 4.0. Fechas regionales variables.',
    'p': [[o['id'], o['title'], o.get('group', ''), o['path']] for o in L['lenguas_trad']]})
w('iecor.json', {'fuente': 'IE-CoR 1.2, Anderson et al. (2025), Scientific Data, CC BY 4.0: muestras históricas de lenguas indoeuropeas con su ventana de calibración.',
    'p': [area(o, ['id', 'title', 'group', 'a', 'b', 'x', 'y', 'c', 'desc', 'langRef']) for o in L['lenguas'] if o['id'].startswith('iecor')]})
w('pleiades.json', {'fuente': 'Pleiades, Ancient World Mapping Center e Institute for the Study of the Ancient World, CC BY 3.0. Fechas de las referencias de localización.',
    'p': D['pleiades']})
w('radiocarbono.json', {'fuente': 'PEOPLE 3000, base p3k14c 2022.06 (Bird et al. 2022, Scientific Data 9: 27), agregada en celdas de 2 grados. Edades BP sin calibrar.',
    'total': D['radiocarbonTotal'], 'p': D['radiocarbon']})
w('centros.json', {'fuente': 'Centros del conocimiento seleccionados en la propuesta, con su fuente en cada elemento.',
    'p': [area(o, ['id', 'title', 'a', 'b', 'x', 'y', 'c', 'desc', 'src', 'approx']) for o in L['conocimiento']]})
w('rutas-comercio.json', {'fuente': 'Redes de comercio esquemáticas, con su fuente en cada elemento.',
    'p': [area(o, ['id', 'title', 'a', 'b', 'points', 'c', 'desc', 'src']) for o in L['comercio'] if not o['id'].startswith('ruta-')]})
print('Importado en', OUT)
