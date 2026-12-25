"""Descarga y resume las fuentes externas nuevas del mapa (/mapa/) en datos/externo/.
Cada bloque dice su fuente y su licencia; los resúmenes guardan solo lo que el mapa dibuja.
Uso: python3 scripts/mapa/externo_descargas.py [dplace] [acnur] [bancomundial] [comercio] [maritimas] [chronas] [noaa] [cables]
(sin argumentos, todo). Necesita red y el paquete pycountry.
"""
import csv, io, json, math, os, sys, time, urllib.request
import pycountry
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(RAIZ, 'datos', 'externo')
QUE = set(sys.argv[1:]) or {'dplace', 'acnur', 'bancomundial', 'comercio', 'maritimas', 'chronas', 'noaa', 'cables'}
def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'atlas-comparado/1.0'}), timeout=90) as r:
                return r.read()
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(3)
def w(nombre, obj):
    with open(os.path.join(OUT, nombre), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
def iso2(a3):
    c = pycountry.countries.get(alpha_3=a3)
    return c.alpha_2 if c else None
HOY = time.strftime('%Y-%m-%d')

if 'dplace' in QUE:
    # D-PLACE, repositorio dplace-data (versión 2.2), CC BY 4.0 (archivo LICENSE.txt del repositorio).
    # Las versiones posteriores en formato CLDF son CC BY-NC 4.0: no se usan, para que la capa siga siendo de uso libre.
    base = 'https://raw.githubusercontent.com/D-PLACE/dplace-data/master/datasets/'
    def rows(ds, f): return list(csv.DictReader(io.StringIO(get(base + ds + '/' + f).decode('utf-8'))))
    VARS = {'EA': ['EA042', 'EA030', 'EA033', 'EA034'], 'Binford': [], 'SCCS': [], 'WNAI': []}
    out = {}
    for ds in ('EA', 'Binford', 'SCCS', 'WNAI'):
        soc = rows(ds, 'societies.csv')
        vs = VARS[ds]
        val, nombres, codigos = {}, {}, {}
        if vs:
            for r in rows(ds, 'data.csv'):
                if r['var_id'] in vs: val.setdefault(r['soc_id'], {})[r['var_id']] = r['code']
            for r in rows(ds, 'variables.csv'):
                if r['id'] in vs: nombres[r['id']] = r.get('title') or r.get('name') or r['id']
            for r in rows(ds, 'codes.csv'):
                if r['var_id'] in vs: codigos.setdefault(r['var_id'], {})[r['code']] = r.get('description') or r.get('name')
        p = []
        for r in soc:
            try: lat, lon = float(r['Lat']), float(r['Long'])
            except ValueError: continue
            fy = r.get('main_focal_year', '').strip()
            fy = int(fy) if fy.lstrip('-').isdigit() else None
            p.append([r['id'], r['pref_name_for_society'], round(lon, 3), round(lat, 3), fy, r.get('glottocode', '')] + [val.get(r['id'], {}).get(v) for v in vs])
        out[ds] = {'variables': [[v, nombres.get(v, v), codigos.get(v, {})] for v in vs], 'p': p}
        print('dplace', ds, len(p))
    w('dplace.json', {'fuente': 'D-PLACE (Kirby et al. 2016, PLOS ONE 11: e0158391), repositorio dplace-data versión 2.2, CC BY 4.0: Atlas Etnográfico (Murdock et al. 1999), cazadores-recolectores de Binford (2001), muestra intercultural estándar (Murdock y White 1969) y pueblos del oeste de Norteamérica (Jorgensen 1980). Descargado el %s.' % HOY,
                      'ea': out['EA'], 'binford': out['Binford'], 'sccs': out['SCCS'], 'wnai': out['WNAI']})

if 'acnur' in QUE:
    # ACNUR, Refugee Data Finder (API pública): refugiados y solicitantes de asilo por país de origen y de asilo. CC BY 4.0.
    anios = [1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024]
    flujos = {}
    for y in anios:
        d = json.loads(get('https://api.unhcr.org/population/v1/population/?limit=20000&yearFrom=%d&yearTo=%d&coo_all=true&coa_all=true' % (y, y)))
        rows = []
        for it in d['items']:
            o, a = it.get('coo_iso'), it.get('coa_iso')
            if not o or not a or o == a or o in ('-', 'UKN', 'STA') or a == '-': continue
            n = sum(int(it[k]) for k in ('refugees', 'asylum_seekers') if str(it.get(k, '0')).isdigit())
            if n >= 50000: rows.append([o, a, n])
        rows.sort(key=lambda r: -r[2]); flujos[y] = rows[:60]
        print('acnur', y, len(rows))
    w('acnur.json', {'fuente': 'ACNUR, Refugee Data Finder (api.unhcr.org/population/v1), refugiados y solicitantes de asilo por país de origen y de asilo, a fin de cada año; CC BY 4.0. Se guardan los 60 corredores mayores de cada año con al menos 50.000 personas. Descargado el %s.' % HOY,
                     'anios': anios, 'f': flujos})

if 'bancomundial' in QUE:
    # Banco Mundial, World Development Indicators (API pública), CC BY 4.0.
    ind = {'migrantes': 'SM.POP.TOTL.ZS', 'comercio': 'NE.TRD.GNFS.ZS'}
    out = {}
    for k, code in ind.items():
        d = json.loads(get('https://api.worldbank.org/v2/country/all/indicator/%s?format=json&per_page=20000&date=1960:2025' % code))
        serie = {}
        for r in d[1]:
            a3 = r.get('countryiso3code')
            if not a3 or r['value'] is None or not pycountry.countries.get(alpha_3=a3): continue
            serie.setdefault(a3, {})[int(r['date'])] = round(r['value'], 1)
        out[k] = {a3: sorted([y, v] for y, v in s.items()) for a3, s in serie.items()}
        print('bm', k, len(out[k]))
    w('banco-mundial.json', {'fuente': 'Banco Mundial, World Development Indicators: SM.POP.TOTL.ZS (población nacida en otro país, %% del total; estimaciones de la ONU cada cinco años) y NE.TRD.GNFS.ZS (comercio de bienes y servicios, %% del PIB); CC BY 4.0. Descargado el %s.' % HOY,
                             'migrantes': out['migrantes'], 'comercio': out['comercio']})

if 'comercio' in QUE:
    # UN Comtrade, consulta pública (preview): exportaciones de bienes, total, entre las mayores economías.
    rep = ['USA', 'CHN', 'DEU', 'JPN', 'KOR', 'FRA', 'GBR', 'ITA', 'NLD', 'CAN', 'MEX', 'IND', 'BRA', 'RUS', 'SAU', 'ARE', 'SGP', 'AUS', 'ZAF', 'NGA', 'IDN', 'TUR', 'ESP', 'CHE', 'VNM', 'THA', 'MYS', 'ARG', 'CHL', 'EGY']
    num = {c.alpha_3: int(c.numeric) for c in pycountry.countries}
    num['CHE'] = 757; num['FRA'] = 251; num['USA'] = 842; num['IND'] = 699; num['NOR'] = 579
    inv = {v: k for k, v in num.items()}
    flujos = {}
    for y in (2000, 2010, 2023):
        rows = []
        for r3 in rep:
            url = 'https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=%d&period=%d&flowCode=X&cmdCode=TOTAL' % (num[r3], y)
            try: d = json.loads(get(url))
            except Exception as e: print('fallo', r3, y, e); continue
            for it in d.get('data', []):
                p = inv.get(it.get('partnerCode'))
                v = it.get('primaryValue') or 0
                if p and p != r3 and v >= 15e9: rows.append([r3, p, round(v / 1e9, 1)])
            time.sleep(1.2)
        rows.sort(key=lambda r: -r[2]); flujos[y] = rows[:80]
        print('comtrade', y, len(rows))
    w('comercio.json', {'fuente': 'UN Comtrade (Naciones Unidas), consulta pública: exportaciones de bienes, valor total en miles de millones de dólares corrientes, declaradas por 30 grandes economías. Se guardan los 80 flujos mayores de cada año con al menos 15.000 millones. Uso con cita, según las condiciones de UN Comtrade. Descargado el %s.' % HOY,
                        'anios': [2000, 2010, 2023], 'f': flujos})

if 'maritimas' in QUE:
    # Benden (2022), Global Shipping Lanes, Zenodo 10.5281/zenodo.6361763, CC BY 4.0 (salvo Statista).
    g = json.loads(get('https://raw.githubusercontent.com/newzealandpaul/Shipping-Lanes/main/data/Shipping_Lanes_v1.geojson'))
    def simp(pts, eps=0.25):
        if len(pts) < 3: return pts
        a, b = pts[0], pts[-1]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1e-9
        i, dm = 0, 0
        for k in range(1, len(pts) - 1):
            d = abs(dy * pts[k][0] - dx * pts[k][1] + b[0] * a[1] - b[1] * a[0]) / L
            if d > dm: i, dm = k, d
        return simp(pts[:i + 1], eps)[:-1] + simp(pts[i:], eps) if dm > eps else [a, b]
    p = []
    for f in g['features']:
        t = f['properties'].get('Type')
        geo = f['geometry']; lines = geo['coordinates'] if geo['type'] == 'MultiLineString' else [geo['coordinates']]
        for ln in lines:
            s = [[round(x, 2), round(y, 2)] for x, y in simp(ln, 0.25 if t == 'Major' else 0.4)]
            if len(s) > 1: p.append([t, s])
    w('rutas-maritimas.json', {'fuente': 'Benden, P. (2022), Global Shipping Lanes, Zenodo, doi 10.5281/zenodo.6361763, a partir del mapa de los océanos de la CIA (2012); CC BY 4.0 (con exclusión de Statista). Líneas simplificadas. Descargado el %s.' % HOY, 'p': p})
    print('maritimas', len(p))

if 'chronas' in QUE:
    # Chronas (chronas.org), API pública: provincias y, para cada año, gobernante, cultura y religión. Datos CC BY-SA 4.0
    # (DATA-LICENSE.md del repositorio chronas-api), derivados en buena parte de Wikipedia. Se guarda un corte cada 50 años.
    api = 'https://api.chronas.org/v1/'
    def simp(pts, eps):
        if len(pts) < 3: return pts
        a, b = pts[0], pts[-1]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1e-9
        i, dm = 0, 0
        for k in range(1, len(pts) - 1):
            d = abs(dy * pts[k][0] - dx * pts[k][1] + b[0] * a[1] - b[1] * a[0]) / L
            if d > dm: i, dm = k, d
        return simp(pts[:i + 1], eps)[:-1] + simp(pts[i:], eps) if dm > eps else [a, b]
    pv = json.loads(get(api + 'metadata?type=g&f=provinces'))['provinces']['features']
    prov = []
    for f in pv:
        g = f['geometry']; polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'] if g['type'] == 'MultiPolygon' else []
        anillos = []
        for poly in polys:
            for ring in poly[:1]:
                pts = [[round(x, 2), round(y, 2)] for x, y in ring]
                if pts and pts[0] == pts[-1]: pts = pts[:-1]
                if len(pts) < 3: continue
                h = len(pts) // 2  # un anillo cerrado se simplifica en dos mitades
                r = simp(pts[:h + 1], 0.06)[:-1] + simp(pts[h:] + [pts[0]], 0.06)[:-1]
                if len(r) >= 3: anillos.append(r)
        if anillos: prov.append([f['properties']['name'], anillos])
    idx = {p[0]: i for i, p in enumerate(prov)}
    meta = {k: json.loads(get(api + 'metadata?type=g&f=' + k))[k] for k in ('ruler', 'culture', 'religion', 'religionGeneral')}
    cortes = {}
    for y in range(-2000, 2001, 50):
        d = json.loads(get(api + 'areas/%d' % y))
        cortes[y] = [[idx[n], v[0] or '', v[1] or '', v[2] or ''] for n, v in d.items() if n in idx]
        time.sleep(0.6)
    usados = {k: set() for k in ('ruler', 'culture', 'religion')}
    for rows in cortes.values():
        for _, r, c, g in rows:
            usados['ruler'].add(r); usados['culture'].add(c); usados['religion'].add(g)
    def m(k, x):
        v = meta[k].get(x)
        return [v[0], v[1], v[2]] + ([v[3]] if k == 'religion' and len(v) > 3 else []) if v else None
    w('chronas.json', {'fuente': 'Chronas (chronas.org, Joachim y Dietmar Aumann y colaboradores), API pública: provincias y gobernante, cultura y religión de cada año; datos CC BY-SA 4.0, derivados en buena parte de Wikipedia. Un corte cada 50 años de 2000 a. C. a 2000. Geometría simplificada. Descargado el %s.' % HOY,
                       'provincias': prov, 'cortes': cortes,
                       'gobernantes': {x: m('ruler', x) for x in sorted(usados['ruler']) if x and m('ruler', x)},
                       'culturas': {x: m('culture', x) for x in sorted(usados['culture']) if x and m('culture', x)},
                       'religiones': {x: m('religion', x) for x in sorted(usados['religion']) if x and m('religion', x)},
                       'religiones_grupo': {k: [v[0], v[1], v[2]] for k, v in meta['religionGeneral'].items()}})
    print('chronas', len(prov), len(cortes))

if 'noaa' in QUE:
    # NOAA, National Centers for Environmental Information (NCEI/WDS): bases de terremotos significativos, erupciones volcánicas
    # significativas y tsunamis históricos. Datos del Gobierno de los Estados Unidos: dominio público.
    api = 'https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/'
    def todo(t):
        out, page = [], 1
        while True:
            d = json.loads(get(api + t + '?itemsPerPage=200&page=%d' % page))
            out += d['items']
            if page >= d.get('totalPages', 1): return out
            page += 1; time.sleep(0.3)
    def muertos(it): return it.get('deathsTotal') if it.get('deathsTotal') is not None else it.get('deaths')
    def mes(it): return [it.get('month'), it.get('day')]
    T = [[it['id'], it['year'], it['latitude'], it.get('longitude'), it.get('eqMagnitude'), muertos(it), it.get('locationName') or it.get('country') or '', it.get('tsunamiEventId'), it.get('intensity')] + mes(it)
         for it in todo('earthquakes') if it.get('latitude') is not None and it.get('longitude') is not None and it.get('year') is not None]
    V = [[it['id'], it['year'], it['latitude'], it.get('longitude'), it.get('vei'), muertos(it), (it.get('name') or '') + (', ' + it['location'] if it.get('location') else ''), it.get('morphology')] + mes(it)
         for it in todo('volcanoes') if it.get('latitude') is not None and it.get('longitude') is not None and it.get('year') is not None]
    S = [[it['id'], it['year'], it['latitude'], it.get('longitude'), it.get('maxWaterHeight'), muertos(it), it.get('locationName') or it.get('country') or '', it.get('causeCode'), it.get('eventValidity')] + mes(it)
         for it in todo('tsunamis/events') if it.get('latitude') is not None and it.get('longitude') is not None and it.get('year') is not None]
    w('noaa-desastres.json', {'fuente': 'NOAA, National Centers for Environmental Information (NCEI/WDS): Global Significant Earthquake Database (doi 10.7289/V5TD9V7K), Significant Volcanic Eruptions Database (doi 10.7289/V5JW8BSH) y Global Historical Tsunami Database (doi 10.7289/V5PN93H7). Dominio público. Descargado el %s.' % HOY,
                              'terremotos': T, 'volcanes': V, 'tsunamis': S})
    print('noaa', len(T), len(V), len(S))

if 'cables' in QUE:
    # Cables submarinos de telecomunicaciones de OpenStreetMap (© colaboradores de OpenStreetMap, ODbL 1.0), vía Overpass.
    # Se toman los cables marcados como de telecomunicaciones: seamark:cable_submarine:category (telephone, fibre_optic,
    # fiber_optic, optical) o communication/telecom=line bajo el agua. La cartografía de OSM es desigual: está completa cerca
    # de muchas costas (sale de las cartas náuticas) y a trozos en alta mar.
    import urllib.parse
    srv = 'https://maps.mail.ru/osm/tools/overpass/api/interpreter'
    cat = 'telephone|fibre_optic|fiber_optic|optical|telecommunication|communication'
    vistos, lineas = set(), []
    def simp2(pts, eps=0.03):
        if len(pts) < 3: return pts
        a, b = pts[0], pts[-1]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1e-9
        i, dm = 0, 0
        for k in range(1, len(pts) - 1):
            d = abs(dy * pts[k][0] - dx * pts[k][1] + b[0] * a[1] - b[1] * a[0]) / L
            if d > dm: i, dm = k, d
        return simp2(pts[:i + 1], eps)[:-1] + simp2(pts[i:], eps) if dm > eps else [a, b]
    for la in range(-90, 90, 30):
        for lo in range(-180, 180, 30):
            q = '[out:json][timeout:60];(way["seamark:cable_submarine:category"~"^(%s)$"](%d,%d,%d,%d);way["communication"="line"]["location"~"underwater|submarine"](%d,%d,%d,%d);way["telecom"="line"]["location"~"underwater|submarine"](%d,%d,%d,%d););out tags geom;' % ((cat,) + (la, lo, la + 30, lo + 30) * 3)
            for intento in range(3):
                try:
                    d = json.loads(get(srv + '?data=' + urllib.parse.quote(q))); break
                except Exception as e:
                    d = None; time.sleep(5)
            print('tesela', la, lo, len(d.get('elements', [])) if d else 'fallo', flush=True)
            if not d: continue
            for e in d.get('elements', []):
                if e['id'] in vistos or not e.get('geometry'): continue
                vistos.add(e['id'])
                pts = simp2([[round(g['lon'], 3), round(g['lat'], 3)] for g in e['geometry']])
                t = e.get('tags', {})
                lineas.append([e['id'], t.get('name') or t.get('seamark:name') or '', t.get('operator') or '', pts])
            time.sleep(1)
    w('cables-osm.json', {'fuente': 'OpenStreetMap (© colaboradores de OpenStreetMap), ODbL 1.0: cables submarinos de telecomunicaciones, consultados con Overpass. Líneas simplificadas. Descargado el %s.' % HOY, 'p': lineas})
    print('cables', len(lineas))

# Coordenadas de referencia por país (código ISO de tres letras): la capital según datos/moderno/paises.json (World Factbook).
# Las usan los flujos de ACNUR y de UN Comtrade y la tabla del Banco Mundial; se añaden a esos archivos.
if QUE & {'acnur', 'comercio', 'bancomundial', 'coordenadas'}:
    pa = json.load(open(os.path.join(RAIZ, 'datos', 'moderno', 'paises.json'), encoding='utf-8'))['paises']
    cap = {}
    for p in pa:
        c = pycountry.countries.get(alpha_2=p.get('iso2') or '')
        if c and p.get('lugar'): cap[c.alpha_3] = [round(p['lugar'][0], 2), round(p['lugar'][1], 2), p['nombre']]
    cap.setdefault('HKG', [114.17, 22.32, 'Hong Kong']); cap.setdefault('ESH', [-13.2, 27.15, 'Sáhara Occidental']); cap.setdefault('PSE', [35.2, 31.9, 'Palestina']); cap.setdefault('UNK', [21.17, 42.67, 'Kosovo'])
    for nombre in ('acnur.json', 'comercio.json'):
        pth = os.path.join(OUT, nombre)
        if not os.path.exists(pth): continue
        d = json.load(open(pth, encoding='utf-8'))
        usados = {c for rows in d['f'].values() for r in rows for c in r[:2]}
        d['c'] = {k: cap[k] for k in sorted(usados) if k in cap}
        falta = sorted(usados - set(d['c']))
        if falta: print(nombre, 'sin capital:', falta)
        w(nombre, d)
