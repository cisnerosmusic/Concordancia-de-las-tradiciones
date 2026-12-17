#!/usr/bin/env python3
"""Fronteras políticas aproximadas para el mapa de «El mundo moderno».

Lee los GeoJSON de historical-basemaps (Ourednik, GPL-3.0; https://github.com/aourednik/historical-basemaps),
los proyecta con la misma proyección del atlas, los simplifica y escribe un archivo por año en
datos/moderno/fronteras/ más un índice. Los datos derivados conservan la licencia GPL-3.0 del original.

Uso: python3 scripts/moderno/fronteras.py RUTA/historical-basemaps
"""
import json, math, os, subprocess, sys
from shapely.geometry import shape, Polygon, MultiPolygon

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ANIOS = [1783, 1800, 1815, 1880, 1900, 1914, 1920, 1930, 1938, 1945, 1960, 1994, 2000, 2010]
TOL = 1.1  # tolerancia de simplificación, en unidades del mapa (1° ≈ 5,6 unidades en el ecuador)
MIN_AREA = 6.0  # polígonos más pequeños se descartan (islas diminutas)

def PR(lon, lat):
    l = lon * math.pi / 180; p = lat * math.pi / 180; p2 = p * p; p4 = p2 * p2
    x = (l * (0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4))) + 2.7355) * 360
    y = (1.3 - p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4)))) * 360
    return x, y

def proyectar(g):
    def anillo(c): return [PR(max(-180, min(180, x)), max(-89.9, min(89.9, y))) for x, y in c]
    polys = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    out = []
    for p in polys:
        q = Polygon(anillo(p.exterior.coords), [anillo(i.coords) for i in p.interiors])
        if not q.is_valid: q = q.buffer(0)
        q = q.simplify(TOL, preserve_topology=True)
        for r in ([q] if q.geom_type == 'Polygon' else list(getattr(q, 'geoms', []))):
            if r.geom_type == 'Polygon' and r.area >= MIN_AREA: out.append(r)
    return out

def d(polys):
    s = []
    for p in polys:
        for ring in [p.exterior] + list(p.interiors):
            c = [(round(x, 1), round(y, 1)) for x, y in ring.coords[:-1]]
            if len(c) < 3: continue
            s.append('M' + 'L'.join('%g %g' % xy for xy in c) + 'Z')
    return ''.join(s)

def main(src):
    commit = subprocess.run(['git', '-C', src, 'log', '-1', '--format=%H %cs'], capture_output=True, text=True).stdout.split()
    dst = os.path.join(RAIZ, 'datos', 'moderno', 'fronteras'); os.makedirs(dst, exist_ok=True)
    total = 0
    for a in ANIOS:
        G = json.load(open(os.path.join(src, 'geojson', 'world_%d.geojson' % a), encoding='utf-8'))
        F = []
        for f in G['features']:
            pr = f['properties']; n = pr.get('NAME')
            if not n or not f.get('geometry'): continue
            try: polys = proyectar(shape(f['geometry']))
            except Exception: continue
            if not polys: continue
            F.append([n, pr.get('SUBJECTO') or n, pr.get('BORDERPRECISION') or 1, d(polys)])
        F.sort(key=lambda x: (x[1], x[0]))
        txt = json.dumps({'anio': a, 'licencia': 'GPL-3.0 (derivado de historical-basemaps, de André Ourednik)', 'entidades': F}, ensure_ascii=False, separators=(',', ':'))
        open(os.path.join(dst, '%d.json' % a), 'w', encoding='utf-8').write(txt + '\n'); total += len(txt)
    idx = {'nota': 'Fronteras políticas aproximadas, derivadas de historical-basemaps (André Ourednik), proyectadas y simplificadas por scripts/moderno/fronteras.py. Cada entidad: [nombre, potencia de la que depende, precisión de la frontera (1 aproximada, 2 bastante precisa, 3 fijada por el derecho internacional), trazado]. Los nombres están en inglés, como en el original; el mapa los muestra en español con datos/moderno/fronteras-es.json. El propio proyecto de origen advierte que es un trabajo en curso que conviene cotejar con otras fuentes.',
           'fuente': {'autoria': 'Ourednik, André', 'titulo': 'historical-basemaps: Historical boundaries of world countries and cultural regions', 'enlace': 'https://github.com/aourednik/historical-basemaps', 'commit': commit[0] if commit else '', 'fecha_commit': commit[1] if len(commit) > 1 else '', 'licencia': 'GPL-3.0'},
           'anios': ANIOS,
           'avisos': {'1783': 'En los mapas de 1783 a 1815 la fuente dibuja a veces un imperio y sus colonias como una sola pieza: entonces la colonia sale con el tono pleno de la metrópoli.',
                      '1800': 'En los mapas de 1783 a 1815 la fuente dibuja a veces un imperio y sus colonias como una sola pieza: entonces la colonia sale con el tono pleno de la metrópoli.',
                      '1815': 'En los mapas de 1783 a 1815 la fuente dibuja a veces un imperio y sus colonias como una sola pieza: entonces la colonia sale con el tono pleno de la metrópoli.',
                      '1880': 'El mapa de 1880 de la fuente indica la potencia de pocos territorios: buena parte de los dominios coloniales sale en gris.',
                      '1900': 'El mapa de 1900 de la fuente casi no indica la potencia colonial de cada territorio: casi toda África sale en gris, aunque ya estaba repartida. Algunos territorios conservan la potencia de un mapa anterior (Cuba, por ejemplo, sigue como española).'}}
    open(os.path.join(dst, 'indice.json'), 'w', encoding='utf-8').write(json.dumps(idx, ensure_ascii=False, indent=1) + '\n')
    print('fronteras: %d años, %d KB' % (len(ANIOS), total // 1024))

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
