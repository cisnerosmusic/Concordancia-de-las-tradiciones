#!/usr/bin/env python3
"""Aloja las tipografías en el propio dominio (fonts/), sin Google Fonts.

Descarga las fuentes originales del repositorio google/fonts (licencia OFL), las recorta a los
caracteres que el atlas usa de verdad y escribe fonts/*.woff2 y fonts/tipografias.css.
Cada familia lleva su unicode-range: el navegador solo descarga una escritura (chino, ge’ez,
avéstico…) cuando la página la muestra.

Uso:  python3 scripts/web/tipografias.py
Requiere: pip install fonttools brotli
Vuelve a ejecutarlo cuando entren textos en una escritura nueva o con caracteres chinos nuevos.
"""
import glob, os, re, sys, urllib.request
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib import instancer

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CACHE = os.environ.get('CACHE_TIPOS', '/tmp/tipos-origen')
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'

def rng(*pares): return [c for a, z in pares for c in range(a, z + 1)]
LATIN = rng((0x20, 0x7E), (0xA0, 0x24F), (0x1E00, 0x1EFF), (0x2000, 0x206F), (0x20AC, 0x20AC), (0x2122, 0x2122), (0x2190, 0x2193), (0x2212, 0x2212))

# texto real del sitio: lo que no aparece aquí no se incluye en los recortes de escrituras grandes
ARCH = [os.path.join(RAIZ, 'atlas', 'index.html'), os.path.join(RAIZ, 'index.html'), os.path.join(RAIZ, 'pasajes.json')] + sorted(glob.glob(os.path.join(RAIZ, 'datos', '**', '*.json'), recursive=True)) + sorted(glob.glob(os.path.join(RAIZ, 'biblioteca', '**', '*.json'), recursive=True))
TXT = ''.join(open(f, encoding='utf-8').read() for f in ARCH)
USADOS = set(map(ord, TXT))
def usados(*pares): return sorted(c for c in USADOS if any(a <= c <= z for a, z in pares))

# familia, archivo de salida, origen, ejes (None = estática), peso CSS, estilo, unicode-range (pares), recorte (None = todo el rango)
T = [
    ('Spectral', 'spectral-400', 'spectral/Spectral-Regular.ttf', None, '400', 'normal', None, LATIN),
    ('Spectral', 'spectral-600', 'spectral/Spectral-SemiBold.ttf', None, '600', 'normal', None, LATIN),
    ('Spectral', 'spectral-400i', 'spectral/Spectral-Italic.ttf', None, '400', 'italic', None, LATIN),
    ('Marcellus', 'marcellus-400', 'marcellus/Marcellus-Regular.ttf', None, '400', 'normal', None, LATIN),
    ('Noto Serif', 'noto-serif', 'notoserif/NotoSerif[wdth,wght].ttf', {'wdth': 100, 'wght': (400, 600)}, '400 600', 'normal',
     [(0x300, 0x36F), (0x370, 0x3FF), (0x400, 0x4FF), (0x1D00, 0x1DBF), (0x1E00, 0x1EFF), (0x1F00, 0x1FFF), (0x2C60, 0x2C7F), (0xA720, 0xA7FF)], None),
    ('Noto Serif Hebrew', 'noto-serif-hebrew', 'notoserifhebrew/NotoSerifHebrew[wdth,wght].ttf', {'wdth': 100, 'wght': (400, 600)}, '400 600', 'normal', [(0x590, 0x5FF), (0xFB1D, 0xFB4F)], None),
    ('Noto Naskh Arabic', 'noto-naskh-arabic', 'notonaskharabic/NotoNaskhArabic[wght].ttf', {'wght': (400, 600)}, '400 600', 'normal', [(0x600, 0x6FF), (0x750, 0x77F), (0x8A0, 0x8FF), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)], None),
    ('Noto Serif Ethiopic', 'noto-serif-ethiopic', 'notoserifethiopic/NotoSerifEthiopic[wdth,wght].ttf', {'wdth': 100, 'wght': 400}, '400', 'normal', [(0x1200, 0x139F), (0x2D80, 0x2DDF)], 'usados'),
    ('Noto Serif Devanagari', 'noto-serif-devanagari', 'notoserifdevanagari/NotoSerifDevanagari[wdth,wght].ttf', {'wdth': 100, 'wght': 400}, '400', 'normal', [(0x900, 0x97F), (0xA8E0, 0xA8FF)], None),
    ('Noto Sans Avestan', 'noto-sans-avestan', 'notosansavestan/NotoSansAvestan-Regular.ttf', None, '400', 'normal', [(0x10B00, 0x10B3F), (0x2E30, 0x2E31)], None),
    ('Noto Sans Coptic', 'noto-sans-coptic', 'notosanscoptic/NotoSansCoptic-Regular.ttf', None, '400', 'normal', [(0x2C80, 0x2CFF), (0x3E2, 0x3EF)], None),
    ('Noto Serif TC', 'noto-serif-tc', 'notoseriftc/NotoSerifTC[wght].ttf', {'wght': 400}, '400', 'normal', [(0x3000, 0x303F), (0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF), (0xFF00, 0xFFEF), (0x20000, 0x2FA1F)], 'usados'),
]

def origen(r):
    p = os.path.join(CACHE, r.replace('/', '__'))
    if not os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True)
        print('descargando', r)
        urllib.request.urlretrieve(GF + r.replace('[', '%5B').replace(']', '%5D'), p)
    return p

def hexr(pares): return ','.join('U+%04X' % a if a == z else 'U+%04X-%04X' % (a, z) for a, z in pares)
def pares(cs):
    out = []
    for c in sorted(set(cs)):
        if out and c == out[-1][1] + 1: out[-1][1] = c
        else: out.append([c, c])
    return [tuple(x) for x in out]

def main():
    dst = os.path.join(RAIZ, 'fonts'); os.makedirs(dst, exist_ok=True)
    css = ['/* Tipografías del atlas, alojadas en el propio dominio (licencia SIL Open Font License; fuente: github.com/google/fonts).',
           '   Generado por scripts/web/tipografias.py: no editar a mano. */']
    for fam, nom, r, ejes, peso, est, ur, rec in T:
        f = TTFont(origen(r), lazy=False)
        if rec == 'usados': cs = usados(*ur)
        elif ur: cs = rng(*ur)
        else: cs = list(rec)
        o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['*']; o.name_IDs = ['*']; o.notdef_outline = True
        o.drop_tables += ['meta']
        s = subset.Subsetter(o); s.populate(unicodes=cs); s.subset(f)
        if ejes: f = instancer.instantiateVariableFont(f, ejes)
        cmap = set(f.getBestCmap())
        f.flavor = 'woff2'; f.save(os.path.join(dst, nom + '.woff2'))
        rango = hexr(pares(cmap)) if rec == 'usados' else (hexr(ur) if ur else hexr(pares(cmap)))
        css.append('@font-face{font-family:"%s";font-style:%s;font-weight:%s;font-display:swap;src:url(%s.woff2) format("woff2");unicode-range:%s}' % (fam, est, peso, nom, rango))
        print('%-24s %7d bytes  %d glifos' % (nom, os.path.getsize(os.path.join(dst, nom + '.woff2')), len(cmap)))
    open(os.path.join(dst, 'tipografias.css'), 'w', encoding='utf-8').write('\n'.join(css) + '\n')

if __name__ == '__main__':
    main()
