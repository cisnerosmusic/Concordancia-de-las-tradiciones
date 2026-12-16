#!/usr/bin/env python3
"""Lenguas habladas del mundo según Glottolog 5.4 (CLDF), por regiones.

Lee la descarga de glottolog-cldf v5.4 (CC BY 4.0) desde ATLAS_EXT
(por omisión ../ext/glottolog/g54/cldf) y escribe un archivo por región en
datos/lenguas/habladas/: norteamerica, mesoamerica, sudamerica, africa,
eurasia, papunesia y australia.

Qué entra: lenguas (nivel «language») de categoría hablada como primera
lengua, sin clasificar o sin atestiguar, con el punto de referencia que da
Glottolog. Qué no entra: lenguas de señas, registros contables, pidgins,
lenguas mixtas y registros de habla. En las tres regiones de América se
dejan fuera, además, las familias llegadas de fuera (indoeuropeas y criollas
de base europea, atlántico-congo como el lucumí, austronesias como el
rapanui), porque esas vistas muestran las lenguas indígenas.

Colores: para cada región se parten las familias más grandes en sus ramas
(siguiendo el árbol de Glottolog) hasta que ningún grupo pase del 15 % de
las lenguas de la región; los doce grupos mayores llevan color.

Glottolog no fecha el origen de las lenguas: solo da, para algunas, el
primer y el último año de documentación. Así se dice en el mapa.

Las lenguas sin coordenadas en Glottolog no se dibujan, pero van en el campo
«S» de su región para que aparezcan en la lista del capítulo.

Además escribe datos/lenguas/arbol.json: el árbol de clasificación de
Glottolog para todas esas lenguas, de la familia a la lengua. Cada familia es
un árbol aparte: Glottolog no une las familias entre sí. Las lenguas aisladas,
las no clasificadas y las no atestiguadas van en tres grupos que no son
familias. Formato: «R» son las regiones; «N» son los nodos, en orden tal que
cada padre va antes que sus hijos: [glottocode, nombre, padre] para los grupos
y [glottocode, nombre, padre, región, aes] para las lenguas (padre -1 = raíz).

Uso: python3 scripts/lenguas/habladas.py
"""
import csv, json, os, sys, collections

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
EXT = os.environ.get('ATLAS_EXT', os.path.join(RAIZ, '..', 'ext'))
CLDF = os.path.join(EXT, 'glottolog', 'g54', 'cldf')
SALIDA = os.path.join(RAIZ, 'datos', 'lenguas', 'habladas')

ES = {
    'Otomanguean': 'Otomangue', 'Arawakan': 'Arawak', 'Tupian': 'Tupí', 'Uto-Aztecan': 'Yutoazteca',
    'Algic': 'Álgica', 'Athabaskan-Eyak-Tlingit': 'Atabascana-eyak-tlingit', 'Pano-Tacanan': 'Pano-tacana',
    'Quechuan': 'Quechua', 'Cariban': 'Caribe', 'Mayan': 'Maya', 'Nuclear-Macro-Je': 'Macro-yê',
    'Chibchan': 'Chibcha', 'Tucanoan': 'Tucano', 'Salishan': 'Salish', 'Mixe-Zoque': 'Mixe-zoque',
    'Siouan': 'Siux', 'Totonacan': 'Totonaca', 'Iroquoian': 'Iroquesa', 'Eskimo-Aleut': 'Esquimo-aleutiana',
    'Aymaran': 'Aimara', 'Araucanian': 'Mapuche (araucana)', 'Muskogean': 'Muskogui', 'Cochimi-Yuman': 'Cochimí-yumana',
    'Chocoan': 'Chocó', 'Barbacoan': 'Barbacoa', 'Wakashan': 'Wakash', 'Kiowa-Tanoan': 'Kiowa-tanoana',
    'Guaicuruan': 'Guaicurú', 'Mataguayan': 'Mataco-mataguaya', 'Yanomamic': 'Yanomami', 'Huitotoan': 'Huitoto',
    'Atlantic-Congo': 'Atlántico-congo', 'Afro-Asiatic': 'Afroasiática', 'Central Sudanic': 'Sudánica central',
    'Nilotic': 'Nilótica', 'Khoe-Kwadi': 'Khoe-kwadi', 'Nubian': 'Nubia', 'Saharan': 'Sahariana', 'Songhay': 'Songhay',
    'Indo-European': 'Indoeuropea', 'Sino-Tibetan': 'Sinotibetana', 'Austroasiatic': 'Austroasiática',
    'Dravidian': 'Drávida', 'Turkic': 'Túrquica', 'Uralic': 'Urálica', 'Tai-Kadai': 'Tai-kadai',
    'Nakh-Daghestanian': 'Najo-daguestánica', 'Mongolic-Khitan': 'Mongólica', 'Tungusic': 'Tungús',
    'Japonic': 'Japónica', 'Koreanic': 'Coreánica', 'Hmong-Mien': 'Hmong-mien', 'Kartvelian': 'Kartveliana',
    'Austronesian': 'Austronesia', 'Nuclear Trans New Guinea': 'Trans-Nueva Guinea nuclear',
    'Pama-Nyungan': 'Pama-ñungana', 'Narrow Bantu': 'Bantú', 'Bantoid': 'Bantoide', 'Benue-Congo': 'Benué-congo',
    'Volta-Congo': 'Volta-congo', 'Semitic': 'Semítica', 'Chadic': 'Chádica', 'Cushitic': 'Cusita', 'Berber': 'Bereber',
    'Indo-Iranian': 'Indoirania', 'Indo-Aryan': 'Indoaria', 'Iranian': 'Irania', 'Slavic': 'Eslava', 'Germanic': 'Germánica',
    'Italic': 'Itálica', 'Celtic': 'Céltica', 'Malayo-Polynesian': 'Malayo-polinesia', 'Oceanic': 'Oceánica',
    'Central-Eastern Malayo-Polynesian': 'Malayo-polinesia central-oriental', 'Western Malayo-Polynesian': 'Malayo-polinesia occidental',
    'Kwa Volta-Congo': 'Kwa', 'Gur': 'Gur', 'Adamawa': 'Adamawa', 'North Atlantic': 'Atlántica del norte',
    'East Bantu': 'Bantú oriental', 'Central-Western Bantu': 'Bantú centro-occidental', 'North Volta-Congo': 'Volta-congo del norte',
    'Wide Grassfields': 'Grassfields', 'Benue-Congo Plateau': 'Plateau (benué-congo)', 'Delta Cross': 'Delta Cross', 'Kainji': 'Kainji',
    'Bantu A-B10-B20-B30': 'Bantú A-B10-B20-B30', 'Algonquian-Blackfoot': 'Algonquina y pies negros', 'Athabaskan': 'Atabascana',
    'Burmo-Qiangic': 'Birmano-qiang', 'Iranian-Nuristani': 'Iranio-nuristaní', 'Kuki-Chin-Naga': 'Kuki-chin-naga', 'Bodic': 'Bódica (tibetanas y afines)',
    'Western Oceanic linkage': 'Oceánica occidental', 'North and Central Vanuatu': 'Vanuatu norte y centro',
    'Greater Central Philippine': 'Filipina central', 'North Borneo Malayo-Polynesian': 'Borneo del norte', 'Celebic': 'Célebes',
    'Nuclear Torricelli': 'Torricelli nuclear', 'Northern Luzon': 'Luzón del norte', 'Central Pacific linkage': 'Pacífico central',
    'Southern Melanesian': 'Melanesia del sur', 'Miwok-Costanoan': 'Miwok-costanoana', 'Pomoan': 'Pomo', 'Chumashan': 'Chumash',
    'Caddoan': 'Caddo', 'Sahaptian': 'Sahaptin', 'Yokutsan': 'Yokuts', 'Chinookan': 'Chinook', 'Shastan': 'Shasta', 'Maiduan': 'Maidu',
    'Tsimshian': 'Tsimshian', 'Kalapuyan': 'Kalapuya', 'Ta-Ne-Omotic': 'Omótica (ta-ne)', 'Surmic': 'Surmica', 'Ijoid': 'Ijoide',
    'Southeastern Pama-Nyungan': 'Pama-ñungana del sureste', 'South-West Pama-Nyungan': 'Pama-ñungana del suroeste', 'Desert Nyungic': 'Ñúngica del desierto',
    'Greater Maric': 'Márica', 'Compromise Middle Pama': 'Pama central', 'Arandic-Thura-Yura': 'Arandic-thura-yura', 'Karnic': 'Kárnica',
    'Northern Pama': 'Pama del norte', 'Gunwinyguan': 'Gunwinygu', 'Western Daly': 'Daly occidental', 'Nyulnyulan': 'Nyulnyul', 'Yuulngu': 'Yolngu',
    'Mixtec': 'Mixteca', 'Core Zapotec': 'Zapoteca', 'Western Otomanguean': 'Otomangue occidental', 'Popolocan-Mazatecan': 'Popoloca-mazateca',
    'Chatino': 'Chatino', 'Misumalpan': 'Misumalpa', 'Chapacuran': 'Chapacura', 'Arawan': 'Arawá',
    'Tibeto-Burman': 'Tibetano-birmana', 'Sinitic': 'Siníticas', 'Mon-Khmer': 'Mon-jemer',
}
PSEUDO = {'Unclassifiable': 'sin_clasificar', 'Unattested': 'sin_atestiguar'}
NOMBRE_PSEUDO = {'aislada': 'Lenguas aisladas', 'sin_clasificar': 'Sin clasificar', 'sin_atestiguar': 'Sin atestiguar (solo nombre)'}
FUERA_AMERICA = {'Indo-European', 'Atlantic-Congo', 'Austronesian'}
CATEGORIAS = {'Spoken_L1_Language', 'Unclassifiable', 'Unattested'}
NORTE = {'US', 'CA', 'GL', 'RU', 'DK'}
REGIONES = {
    'norteamerica': 'Norteamérica', 'mesoamerica': 'México, Centroamérica y el Caribe', 'sudamerica': 'Sudamérica',
    'africa': 'África', 'eurasia': 'Eurasia', 'papunesia': 'Nueva Guinea, Sudeste Asiático insular y el Pacífico',
    'australia': 'Australia',
}
AES = {'1': 'no amenazada', '2': 'amenazada', '3': 'en retroceso', '4': 'moribunda', '5': 'casi extinta', '6': 'extinta'}
MAX_PARTE = 0.15
COLORES = 12


# Si Glottolog da varias macroáreas (el inglés figura en «Africa;Eurasia;South America»), se toma la que corresponde al punto
# de referencia de la lengua según unas zonas simples; antes se tomaba la primera por orden alfabético y el inglés caía en África.
def zona(lon, lat):
    if lon < -30: return 'South America' if lat < 12 else 'North America'
    if -20 <= lon <= 52 and lat < 37 and not (lon > 34 and lat > 12): return 'Africa'
    if 110 <= lon <= 155 and lat <= -10: return 'Australia'
    if lon >= 95 and lat < 20: return 'Papunesia'
    return 'Eurasia'


def region(r):
    ms = [m for m in r['Macroarea'].split(';') if m]
    m = ms[0] if ms else ''
    if len(ms) > 1 and r['Latitude']:
        z = zona(float(r['Longitude']), float(r['Latitude']))
        if z in ms: m = z
    if m == 'North America':
        return 'norteamerica' if (r['Countries'] or '').split(';')[0] in NORTE else 'mesoamerica'
    return {'South America': 'sudamerica', 'Africa': 'africa', 'Eurasia': 'eurasia',
            'Papunesia': 'papunesia', 'Australia': 'australia'}.get(m)


def agrupar(miembros, ruta):
    """Parte los grupos mayores en sus ramas hasta que ninguno pase del MAX_PARTE del total."""
    total = len(miembros)
    grupos = collections.defaultdict(list)
    for gc in miembros:
        grupos[ruta[gc][:1]].append(gc)
    while True:
        clave, lista = max(grupos.items(), key=lambda kv: len(kv[1]))
        if len(lista) <= MAX_PARTE * total:
            break
        hijos = collections.defaultdict(list)
        for gc in lista:
            r = ruta[gc]
            hijos[r[:len(clave) + 1] if len(r) > len(clave) else clave + ('·',)].append(gc)
        if len(hijos) < 2:
            break
        del grupos[clave]
        grupos.update(hijos)
    return grupos


def main():
    if not os.path.isdir(CLDF):
        sys.exit('No encuentro %s: descarga glottolog-cldf v5.4 (git clone --depth 1 --branch v5.4 '
                 'https://github.com/glottolog/glottolog-cldf %s)' % (CLDF, os.path.dirname(CLDF)))
    L = {r['ID']: r for r in csv.DictReader(open(os.path.join(CLDF, 'languages.csv'), encoding='utf-8'))}
    V = collections.defaultdict(dict)
    for r in csv.DictReader(open(os.path.join(CLDF, 'values.csv'), encoding='utf-8')):
        if r['Parameter_ID'] in ('category', 'aes', 'classification'):
            V[r['Language_ID']][r['Parameter_ID']] = r['Value']
    nombre = lambda gc: ES.get(L[gc]['Name'], L[gc]['Name']) if gc in L else gc
    por_region = collections.defaultdict(list)
    sin_coord = collections.Counter()
    ruta = {}
    for r in L.values():
        if r['Level'] != 'language' or V[r['ID']].get('category') not in CATEGORIAS:
            continue
        reg = region(r)
        if not reg:
            continue
        fam = L[r['Family_ID']]['Name'] if r['Family_ID'] else ''
        if reg in ('norteamerica', 'mesoamerica', 'sudamerica') and fam in FUERA_AMERICA:
            continue
        if fam in PSEUDO:
            ruta[r['ID']] = (PSEUDO[fam],)
        elif not fam:
            ruta[r['ID']] = ('aislada',)
        else:
            ruta[r['ID']] = tuple((V[r['ID']].get('classification') or r['Family_ID']).split('/'))
        if not r['Latitude']:
            sin_coord[reg] += 1
        por_region[reg].append(r)
    os.makedirs(SALIDA, exist_ok=True)
    resumen = []
    for reg, titulo in REGIONES.items():
        todas = sorted(por_region[reg], key=lambda r: r['ID'])
        filas = [r for r in todas if r['Latitude']]
        sin = [r for r in todas if not r['Latitude']]
        grupos = agrupar([r['ID'] for r in todas], ruta)
        orden = sorted(grupos, key=lambda k: (k[0] in NOMBRE_PSEUDO, -len(grupos[k]), k))
        idx = {}
        for i, k in enumerate(orden):
            for gc in grupos[k]:
                idx[gc] = i
        def etiqueta(k):
            if k[0] in NOMBRE_PSEUDO:
                return NOMBRE_PSEUDO[k[0]], ''
            if k[-1] == '·':
                return 'Otras de ' + nombre(k[-2]).lower() if len(k) > 2 else nombre(k[0]), nombre(k[0]) if len(k) > 2 else ''
            return nombre(k[-1]), (nombre(k[0]) if len(k) > 1 else '')
        out = {
            'v': 1, 'region': reg, 'nombre': titulo,
            'fuente': 'Glottolog 5.4 (Hammarström, Forkel, Haspelmath y Bank), descarga CLDF v5.4, CC BY 4.0',
            'aes': AES, 'sin_coordenadas': sin_coord[reg],
            'grupos': [[*etiqueta(k), len(grupos[k])] for k in orden],
            'L': [[r['ID'], r['Name'], round(float(r['Longitude']), 3), round(float(r['Latitude']), 3), idx[r['ID']],
                   int(V[r['ID']]['aes']) if V[r['ID']].get('aes') else 0, r['ISO639P3code'] or '',
                   int(r['First_Year_Of_Documentation']) if r['First_Year_Of_Documentation'] else None,
                   int(r['Last_Year_Of_Documentation']) if r['Last_Year_Of_Documentation'] else None] for r in filas],
            'S': [[r['ID'], r['Name'], idx[r['ID']], int(V[r['ID']]['aes']) if V[r['ID']].get('aes') else 0,
                   r['ISO639P3code'] or '',
                   int(r['First_Year_Of_Documentation']) if r['First_Year_Of_Documentation'] else None,
                   int(r['Last_Year_Of_Documentation']) if r['Last_Year_Of_Documentation'] else None] for r in sin],
        }
        with open(os.path.join(SALIDA, reg + '.json'), 'w', encoding='utf-8') as f:
            json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
            f.write('\n')
        ext = sum(1 for x in out['L'] if x[5] == 6)
        anio = sum(1 for x in out['L'] if x[7])
        resumen.append('%s: %d lenguas, %d grupos, %d extintas, %d con año, %d sin coordenadas'
                       % (reg, len(filas), len(orden), ext, anio, sin_coord[reg]))
    print('\n'.join(resumen))
    arbol(L, V, ruta, por_region, nombre)


def arbol(L, V, ruta, por_region, nombre):
    regs = list(REGIONES)
    N, pos = [], {}
    def nodo(clave, gc, nom, padre):
        if clave not in pos:
            pos[clave] = len(N)
            N.append([gc, nom, padre])
        return pos[clave]
    hojas = sorted(((reg, r) for reg in regs for r in por_region[reg]), key=lambda t: ruta[t[1]['ID']])
    for reg, r in hojas:
        camino = ruta[r['ID']]
        padre = -1
        if camino[0] in NOMBRE_PSEUDO:
            padre = nodo((camino[0],), '', NOMBRE_PSEUDO[camino[0]], -1)
            camino = ()
        for i, gc in enumerate(camino):
            padre = nodo(tuple(camino[:i + 1]), gc, nombre(gc), padre)
        N.append([r['ID'], r['Name'], padre, regs.index(reg), int(V[r['ID']]['aes']) if V[r['ID']].get('aes') else 0])
    out = {'v': 1, 'fuente': 'Glottolog 5.4 (Hammarström, Forkel, Haspelmath y Bank), descarga CLDF v5.4, CC BY 4.0',
           'R': [[k, REGIONES[k]] for k in regs], 'aes': AES, 'N': N}
    with open(os.path.join(RAIZ, 'datos', 'lenguas', 'arbol.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    print('árbol: %d nodos, %d lenguas' % (len(N), sum(1 for x in N if len(x) == 5)))


if __name__ == '__main__':
    main()
