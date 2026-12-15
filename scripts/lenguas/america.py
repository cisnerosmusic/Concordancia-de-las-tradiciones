#!/usr/bin/env python3
"""Lenguas indígenas de América según Glottolog 5.4 (CLDF).

Lee la descarga de glottolog-cldf v5.4 (CC BY 4.0) desde ATLAS_EXT
(por omisión ../ext/glottolog/g54/cldf) y escribe datos/lenguas/america.json.

Qué entra: lenguas (nivel «language») de las macroáreas «North America» y
«South America» de Glottolog, de categoría hablada como primera lengua,
sin clasificar o sin atestiguar. Qué no entra: lenguas de señas, registros
contables («Bookkeeping»), pidgins, lenguas mixtas, registros de habla y
lenguas de familias llegadas de fuera (indoeuropeas y criollas de base
europea, atlántico-congo como el lucumí, austronesias como el rapanui). Las coordenadas son el punto representativo que da Glottolog:
no son territorios ni fechas.

Uso: python3 scripts/lenguas/america.py
"""
import csv, json, os, sys, collections

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
EXT = os.environ.get('ATLAS_EXT', os.path.join(RAIZ, '..', 'ext'))
CLDF = os.path.join(EXT, 'glottolog', 'g54', 'cldf')
SALIDA = os.path.join(RAIZ, 'datos', 'lenguas', 'america.json')

# Nombres en castellano de las familias más numerosas; las demás conservan el de Glottolog.
ES = {
    'Otomanguean': 'Otomangue', 'Arawakan': 'Arawak', 'Tupian': 'Tupí', 'Uto-Aztecan': 'Yutoazteca',
    'Algic': 'Álgica', 'Athabaskan-Eyak-Tlingit': 'Atabascana-eyak-tlingit', 'Pano-Tacanan': 'Pano-tacana',
    'Quechuan': 'Quechua', 'Cariban': 'Caribe', 'Mayan': 'Maya', 'Nuclear-Macro-Je': 'Macro-yê',
    'Chibchan': 'Chibcha', 'Tucanoan': 'Tucano', 'Salishan': 'Salish', 'Mixe-Zoque': 'Mixe-zoque',
    'Siouan': 'Siux', 'Totonacan': 'Totonaca', 'Iroquoian': 'Iroquesa', 'Eskimo-Aleut': 'Esquimo-aleutiana',
    'Aymaran': 'Aimara', 'Araucanian': 'Mapuche (araucana)', 'Muskogean': 'Muskogui', 'Cochimi-Yuman': 'Cochimí-yumana',
    'Chocoan': 'Chocó', 'Barbacoan': 'Barbacoa', 'Wakashan': 'Wakash', 'Kiowa-Tanoan': 'Kiowa-tanoana',
    'Guaicuruan': 'Guaicurú', 'Mataguayan': 'Mataco-mataguaya', 'Yanomamic': 'Yanomami', 'Huitotoan': 'Huitoto',
}
FUERA = {'Indo-European', 'Atlantic-Congo', 'Austronesian'}  # llegadas de fuera: europeas, africanas (el lucumí) y el rapanui
CATEGORIAS = {'Spoken_L1_Language': '', 'Unclassifiable': 'sin_clasificar', 'Unattested': 'sin_atestiguar'}
NORTE = {'US', 'CA', 'GL', 'RU', 'DK'}
CENTRO = {'MX', 'GT', 'BZ', 'SV', 'HN', 'NI', 'CR', 'PA'}
CARIBE = {'CU', 'JM', 'HT', 'DO', 'PR', 'TT', 'AW', 'KY', 'DM', 'VI', 'VC', 'BQ', 'AG', 'NL', 'BS', 'BB', 'GD', 'LC', 'KN'}
AES = {'1': 'no amenazada', '2': 'amenazada', '3': 'en retroceso', '4': 'moribunda', '5': 'casi extinta', '6': 'extinta'}


def region(paises):
    p = (paises or '').split(';')[0]
    if p in NORTE: return 'n'
    if p in CENTRO: return 'c'
    if p in CARIBE: return 'k'
    return 's'


def main():
    if not os.path.isdir(CLDF):
        sys.exit('No encuentro %s: descarga glottolog-cldf v5.4 (git clone --depth 1 --branch v5.4 '
                 'https://github.com/glottolog/glottolog-cldf %s)' % (CLDF, os.path.dirname(CLDF)))
    L = {r['ID']: r for r in csv.DictReader(open(os.path.join(CLDF, 'languages.csv'), encoding='utf-8'))}
    V = collections.defaultdict(dict)
    for r in csv.DictReader(open(os.path.join(CLDF, 'values.csv'), encoding='utf-8')):
        if r['Parameter_ID'] in ('category', 'aes'):
            V[r['Language_ID']][r['Parameter_ID']] = r['Value']
    filas = []
    for r in L.values():
        if r['Macroarea'] not in ('North America', 'South America') or r['Level'] != 'language' or not r['Latitude']:
            continue
        cat = V[r['ID']].get('category')
        if cat not in CATEGORIAS:
            continue
        fam = L[r['Family_ID']]['Name'] if r['Family_ID'] else ''
        if fam in FUERA:
            continue
        if fam in ('Unclassifiable', 'Unattested') or not fam:
            fam = 'aislada' if r['Is_Isolate'] == 'true' else ('sin_atestiguar' if fam == 'Unattested' else 'sin_clasificar')
        filas.append((r, fam, cat))
    cuenta = collections.Counter(f for _, f, _ in filas)
    fams = sorted(cuenta, key=lambda f: (f in ('aislada', 'sin_clasificar', 'sin_atestiguar'), -cuenta[f], f))
    idx = {f: i for i, f in enumerate(fams)}
    salida = {
        'v': 1,
        'fuente': 'Glottolog 5.4 (Hammarström, Forkel, Haspelmath y Bank), descarga CLDF v5.4, CC BY 4.0',
        'nota': 'Punto representativo de cada lengua según Glottolog; no marca un territorio. Estado de peligro: '
                'AES de Glottolog. Se excluyen lenguas de señas, pidgins, lenguas mixtas y lenguas de familias llegadas de fuera (europeas, africanas y el rapanui).',
        'aes': AES,
        'regiones': {'n': 'Norteamérica', 'c': 'México y Centroamérica', 'k': 'Caribe', 's': 'Sudamérica'},
        'familias': [[f, ES.get(f, {'aislada': 'Lenguas aisladas', 'sin_clasificar': 'Sin clasificar', 'sin_atestiguar': 'Sin atestiguar (solo nombre)'}.get(f, f)), cuenta[f]] for f in fams],
        'L': [],
    }
    for r, fam, cat in sorted(filas, key=lambda x: x[0]['ID']):
        salida['L'].append([
            r['ID'], r['Name'], round(float(r['Longitude']), 3), round(float(r['Latitude']), 3), idx[fam],
            int(V[r['ID']]['aes']) if V[r['ID']].get('aes') else 0, region(r['Countries']), r['ISO639P3code'] or '',
            int(r['First_Year_Of_Documentation']) if r['First_Year_Of_Documentation'] else None,
            int(r['Last_Year_Of_Documentation']) if r['Last_Year_Of_Documentation'] else None,
        ])
    with open(SALIDA, 'w', encoding='utf-8') as f:
        json.dump(salida, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    ext = sum(1 for x in salida['L'] if x[5] == 6)
    print('america.json: %d lenguas, %d familias o grupos, %d extintas' % (len(salida['L']), len(fams), ext))


if __name__ == '__main__':
    main()
