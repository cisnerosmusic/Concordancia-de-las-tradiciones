"""Rejilla de la capa «Silencios» del mapa.

Divide la tierra emergida en celdas de 5 grados. Para cada celda guarda su contorno proyectado
(Natural Earth I, como el resto del mapa), su centro y la fecha aproximada desde la que hay Homo sapiens
en esa región. El navegador marca como silencio la celda poblada donde, en el año elegido, el atlas no tiene
ningún pueblo, reino, yacimiento, acontecimiento ni etapa de ruta: un silencio de las fuentes o del propio
atlas, nunca un territorio vacío.

Las fechas de llegada son aproximadas, por grandes regiones, y salen de los yacimientos del mapa
(Jebel Irhoud, Misliya, Madjedbebe, Mandrin y Bacho Kiro, Ust-Ishim y Tianyuan, Yana, White Sands,
los paleoinuit, Aotearoa); las de Madagascar y las Antillas se discuten.
Uso: python3 scripts/mapa/silencios.py  (escribe las claves 'cells' y 'cellsrc' en datos/mapa-base.json)
"""
import json, math, os
from shapely.geometry import shape, box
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

# región, lon0, lon1, lat0, lat1, año desde el que hay Homo sapiens (escala del mapa). Gana la primera que coincide.
LLEGADA = [
    ('Aotearoa', 165, 180, -48, -34, 1250),
    ('Hawái', -162, -154, 18, 23, 1200),
    ('Islandia', -25, -13, 62, 67, 870),
    ('Madagascar', 42, 51, -26, -11, 500),
    ('Antillas', -85, -60, 17, 24, -4000),
    ('Groenlandia y Ártico de Canadá', -140, -10, 62, 84, -2500),
    ('América', -180, -30, -60, 84, -21000),
    ('África del norte y occidental', -20, 32, -36, 37, -313000),
    ('África oriental y austral', 32, 52, -36, 12, -313000),
    ('Egipto y Sudán', 32, 37, 12, 31, -313000),
    ('Levante', 32, 40, 29, 38, -175000),
    ('Arabia', 34, 60, 12, 30, -125000),
    ('Europa y Anatolia', -25, 45, 35, 72, -54000),
    ('Siberia del norte', 45, 180, 55, 78, -32000),
    ('Japón', 128, 146, 30, 46, -38000),
    ('Irán, Asia central y oriental', 40, 150, 23, 55, -45000),
    ('Sur de Asia', 60, 92, 5, 35, -65000),
    ('Sudeste asiático y Sahul', 92, 180, -50, 23, -65000),
]

def llegada(lo, la):
    for _, a, b, c, d, y in LLEGADA:
        if a <= lo < b and c <= la < d: return y
    return None

def main():
    land = json.load(open(EXT+'/ne/ne_50m_land.geojson'))
    LAND = unary_union([make_valid(shape(f['geometry'])) for f in land['features']])
    out = []
    for lo0 in range(-180, 180, 5):
        for la0 in range(-55, 80, 5):
            c = box(lo0, la0, lo0+5, la0+5)
            if LAND.intersection(c).area < 0.2*25: continue
            y = llegada(lo0+2.5, la0+2.5)
            if y is None: continue
            pts = [proj(lo0+t, la0) for t in (0, 2.5, 5)]+[proj(lo0+5, la0+t) for t in (2.5, 5)]+[proj(lo0+5-t, la0+5) for t in (2.5, 5)]+[proj(lo0, la0+2.5)]
            d = 'M'+' L'.join(f'{x:.1f} {y_:.1f}' for x, y_ in pts)+'Z'
            cx, cy = proj(lo0+2.5, la0+2.5)
            out.append([d, round(cx, 1), round(cy, 1), y])
    p = os.path.join(RAIZ, 'datos', 'mapa-base.json')
    B = json.load(open(p))
    B['cells'] = out
    B['cellsrc'] = 'Silencios: celdas de 5 grados con al menos un 20 % de tierra (Natural Earth); fechas de llegada de Homo sapiens aproximadas por regiones, según los yacimientos del mapa.'
    json.dump(B, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(out), 'celdas')

if __name__ == '__main__':
    main()
