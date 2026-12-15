"""Capa «Clima» del mapa: mantos de hielo del último máximo glacial y Sahara verde.

Son contornos esquemáticos dibujados por el proyecto a escala mundial, a partir de las síntesis de
Ehlers y Gibbard (2007, Quaternary Glaciations: Extent and Chronology), Dyke (2004, para Norteamérica),
Hughes y colegas (2016, DATED-1, para Eurasia) y, para el periodo húmedo africano, deMenocal y colegas (2000).
No sirven para medir: muestran el orden de magnitud. El Sahara verde se recorta con la costa actual;
los hielos no, porque también cubrían mares que hoy son profundos o que entonces estaban secos.
Uso: python3 scripts/mapa/clima.py  (escribe la clave 'clima' en datos/mapa-base.json)
"""
import json, math, os
from shapely.geometry import shape, Polygon
from shapely.ops import unary_union
from shapely.validation import make_valid

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
EXT = os.environ.get('ATLAS_EXT', os.path.join(RAIZ, '..', 'ext'))  # Natural Earth, descargado aparte
S = 360.0
def proj(lon, lat):
    l = math.radians(lon); p = math.radians(lat); p2 = p*p; p4 = p2*p2
    x = l*(0.8707-0.131979*p2+p4*(-0.013791+p4*(0.003971*p2-0.001529*p4)))
    y = p*(1.007226+p2*(0.015085+p4*(-0.044475+0.028874*p2-0.005916*p4)))
    return ((x+2.7355)*S, (1.3-y)*S)

HIELO = [
    [[-133,55],[-128,51],[-124,48.5],[-122,47.2],[-119,48],[-114,48.8],[-110,48.5],[-104,47.5],[-100,46],[-97,44],[-93.6,41.6],[-92,44],[-90,42.5],[-89,39.5],[-86,39.5],[-84.5,39.2],[-81,40.5],[-78,41.8],[-75,41.3],[-73.5,40.6],[-70,41.3],[-66,43],[-60,44],[-55,46],[-52,48],[-55,52],[-60,56],[-64,60],[-62,66],[-70,73],[-75,77],[-70,82],[-90,82],[-110,79],[-125,76],[-125,72],[-135,69.5],[-138,66],[-140,62],[-145,60],[-150,61],[-153,59],[-145,59],[-138,58],[-135,56]],
    [[-73,78],[-60,82],[-30,83.5],[-12,81],[-18,75],[-22,70],[-30,68],[-40,65],[-43,60],[-50,62],[-53,66],[-55,70],[-60,75],[-68,77]],
    [[-24.5,64],[-22,66.5],[-16,66.8],[-13,65.3],[-15,63.4],[-20,63.3]],
    [[-11,54],[-10,52],[-6,51.6],[-3,51.5],[0,52.5],[2,53.5],[5,53.5],[8,53],[10,53],[13,52.5],[17,52.3],[21,52.5],[24,53.5],[28,54.5],[32,55],[36,57.5],[40,60],[46,62],[54,64],[60,66],[68,70],[78,73],[95,77],[105,79],[80,82],[50,81.5],[30,80.5],[15,79],[8,72],[4,67],[0,63],[-4,60],[-8,58.5],[-11,56]],
    [[5.5,45],[7,47.3],[10,47.8],[13,47.8],[16,47.5],[14,46.4],[11,46],[7.5,45.2],[6.5,44]],
    [[-73,-38],[-71,-38],[-71.2,-42],[-71.5,-46],[-71.8,-50],[-71,-53],[-69,-55],[-72,-55],[-75,-52],[-75,-46],[-74,-42]],
]
SAHARA = [[-16,16],[-17,21],[-13,27.5],[-9,30],[-1,32.5],[10,33.5],[20,31],[25,31.5],[32,31],[35,28],[37,22],[37.5,18],[33,15],[25,14.5],[15,14],[5,14.5],[-5,15]]

def path(rings):
    out = []
    for r in rings:
        pts = [proj(x, y) for x, y in r]
        out.append('M'+' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts)+'Z')
    return ' '.join(out)

def main():
    land = json.load(open(EXT+'/ne/ne_50m_land.geojson'))
    LAND = unary_union([make_valid(shape(f['geometry'])) for f in land['features']])
    g = Polygon(SAHARA).intersection(LAND)
    geoms = getattr(g, 'geoms', [g])
    sah = [list(p.exterior.coords) for p in geoms if p.area > 0.5]
    p = os.path.join(RAIZ, 'datos', 'mapa-base.json')
    B = json.load(open(p))
    B['clima'] = [
        ['hielo', -26000, -16000, 'Mantos de hielo hacia el último máximo glacial (contorno esquemático)', path(HIELO)],
        ['sahara', -12500, -3500, 'Sahara verde: sabanas, lagos y ríos durante el periodo húmedo africano (contorno esquemático)', path(sah)],
    ]
    B['climasrc'] = 'Clima: contornos esquemáticos del proyecto según Ehlers y Gibbard (2007), Dyke (2004), Hughes y colegas (2016) y deMenocal y colegas (2000).'
    json.dump(B, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('ok', len(sah))

if __name__ == '__main__':
    main()
