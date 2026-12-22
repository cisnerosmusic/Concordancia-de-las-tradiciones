"""Costas antiguas: tierras que quedaban al descubierto cuando el nivel del mar era más bajo.

Fuente del relieve: ETOPO5 remuestreado a 20 minutos de arco e interpolado (NOAA, dominio público), en la copia
que distribuye el proyecto matplotlib/basemap (examples/etopo20data.gz, lons y lats).
Para cada nivel se toma la superficie con cota mayor que ese nivel y se le resta la tierra actual
(Natural Earth 1:50m): lo que queda es la plataforma emergida. Se excluyen el Caspio y el Aral,
que son lagos. No se corrigen el rebote isostático ni la carga de los mantos de hielo; tampoco se
dibujan los hielos: es una aproximación de escala mundial.

Los niveles y fechas son aproximados, según la curva de Lambeck y colegas (2014, PNAS 111: 15296).
Uso: python3 scripts/mapa/costas.py  (escribe la clave 'shelf' en datos/mapa-base.json)
"""
import json, math, gzip, os
import numpy as np
from rasterio import features
from rasterio.transform import Affine
from shapely.geometry import shape, box, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely.validation import make_valid

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
EXT = os.environ.get('ATLAS_EXT', os.path.join(RAIZ, '..', 'ext'))  # Natural Earth y ETOPO, descargados aparte

# nivel (m), desde, hasta (años en la escala del mapa: negativos = antes de Cristo), rótulo
NIVELES = [
    (-120, -28000, -14500, 'unos 120 m más bajo que hoy (último máximo glacial)'),
    (-80, -14500, -10500, 'unos 80 m más bajo que hoy'),
    (-50, -10500, -7500, 'unos 50 m más bajo que hoy'),
]

S = 360.0
def proj(lon, lat):
    l = math.radians(lon); p = math.radians(lat); p2 = p*p; p4 = p2*p2
    x = l*(0.8707-0.131979*p2+p4*(-0.013791+p4*(0.003971*p2-0.001529*p4)))
    y = p*(1.007226+p2*(0.015085+p4*(-0.044475+0.028874*p2-0.005916*p4)))
    return ((x+2.7355)*S, (1.3-y)*S)

def polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    if isinstance(g, MultiPolygon): return list(g.geoms)
    return [x for gg in getattr(g, 'geoms', []) for x in polys(gg)]

def cargar():
    d = np.loadtxt(gzip.open(f'{EXT}/etopo/etopo20data.gz'))
    lo = np.loadtxt(gzip.open(f'{EXT}/etopo/etopo20lons.gz'))
    la = np.loadtxt(gzip.open(f'{EXT}/etopo/etopo20lats.gz'))
    lo = np.where(lo > 180, lo-360, lo)
    k = np.argsort(lo, kind='stable'); lo = lo[k]; d = d[:, k]
    _, u = np.unique(lo, return_index=True); lo = lo[u]; d = d[:, u]
    d = d[::-1]; la = la[::-1]  # norte arriba
    return d, lo, la

def main():
    d, lo, la = cargar()
    from scipy.ndimage import zoom
    d = zoom(d, 3, order=1)  # interpolación bilineal: bordes más suaves que la rejilla de 20'
    lo = np.linspace(lo[0], lo[-1], d.shape[1]); la = np.linspace(la[0], la[-1], d.shape[0])
    dx = lo[1]-lo[0]; dy = la[1]-la[0]
    T = Affine(dx, 0, lo[0]-dx/2, 0, dy, la[0]-dy/2)
    land = json.load(open(f'{EXT}/ne/ne_50m_land.geojson'))
    LAND = unary_union([make_valid(shape(f['geometry'])) for f in land['features']]).buffer(0.15)
    LAGOS = unary_union([box(46.4, 36.4, 55.2, 47.6), box(58.0, 43.2, 62.3, 46.9)])
    CLIP = box(-180, -58, 180, 84)
    out = []
    for nivel, a, b, rot in NIVELES:
        m = (d > nivel).astype('uint8')
        g = unary_union([shape(s) for s, v in features.shapes(m, mask=m.astype(bool), transform=T) if v == 1])
        g = g.intersection(CLIP).buffer(0.15, quad_segs=3).buffer(-0.15, quad_segs=3)
        g = g.difference(LAND).difference(LAGOS)
        g = g.simplify(0.12, preserve_topology=True)
        ps = [p for p in polys(g) if p.area > 0.8]
        dd = []
        for p in ps:
            for ring in [p.exterior]+list(p.interiors):
                pts = [proj(x, y) for x, y in ring.coords]
                if len(pts) < 4: continue
                dd.append('M'+' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)+'Z')
        out.append([nivel, a, b, rot, ' '.join(dd)])
        print(nivel, len(ps), 'polígonos', len(out[-1][4])//1024, 'KB')
    p = os.path.join(RAIZ, 'datos', 'mapa-base.json')
    B = json.load(open(p))
    B['shelf'] = out
    B['shelfsrc'] = 'Costas antiguas: relieve ETOPO5 a 20 minutos de arco (NOAA, dominio público); niveles aproximados según Lambeck y colegas (2014). Sin corrección isostática ni mantos de hielo.'
    json.dump(B, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))

if __name__ == '__main__':
    main()
