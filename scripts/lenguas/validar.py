"""Validador de los datos de lenguas (serie 0.8).

Uso:
  python3 scripts/lenguas/validar.py             valida datos/lenguas/catalogo.json
  python3 scripts/lenguas/validar.py ARCHIVO     valida otro catálogo
  python3 scripts/lenguas/validar.py --pruebas   ejecuta los casos de scripts/lenguas/pruebas/

El esquema está explicado en docs/lenguas/esquema.md; los valores admitidos, en
datos/lenguas/vocabulario.json. Cada error lleva un código:

  E-ESQUEMA      falta un campo obligatorio o tiene un tipo que no corresponde
  E-VOCAB        un valor no está en el vocabulario controlado
  E-ID           identificador mal formado o repetido
  E-REF          referencia a algo que no existe
  E-CICLO        ciclo en la genealogía (una lengua acaba siendo antepasada de sí misma)
  E-JERARQUIA    nivel incompatible con el de su antepasado inmediato
  E-INTERVALO    intervalo invertido o mal escrito
  E-FUENTE       un hecho sin ninguna fuente que lo respalde
  E-DESCONOCIDO  un valor desconocido sin el motivo

Un dato que falta nunca se convierte en cero ni en la fecha actual: o se da, o se declara
desconocido con su motivo ({"desconocido": "motivo"}).
"""
import json, os, re, sys

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
VOC = json.load(open(os.path.join(RAIZ, 'datos', 'lenguas', 'vocabulario.json'), encoding='utf-8'))
ATLAS_FUENTES = {f['id'] for f in json.load(open(os.path.join(RAIZ, 'datos', 'fuentes.json'), encoding='utf-8'))}
ATLAS_FICHAS = {n[:-5] for n in os.listdir(os.path.join(RAIZ, 'datos', 'fichas')) if n.endswith('.json')}
ATLAS_OBRAS = set(json.load(open(os.path.join(RAIZ, 'biblioteca', 'rv', 'indice.json'), encoding='utf-8'))['obras'])
TIPOS = ('fuentes', 'geometrias', 'escrituras', 'lenguas', 'usos', 'relaciones', 'testimonios')
CAPAS_MAPA = {c[0] for c in json.load(open(os.path.join(RAIZ, 'datos', 'mapa-capas.json'), encoding='utf-8'))['C'] if c[1] == 'esc'}
RE_ID = re.compile(r'^[a-z][a-z0-9-]{1,48}$')
PADRE_OK = {'familia': set(), 'protolengua': {'familia', 'rama', 'protolengua'}, 'rama': {'familia', 'rama', 'protolengua'},
            'lengua': {'familia', 'rama', 'protolengua'}, 'variedad': {'lengua', 'variedad'}, 'aislada': set(), 'sin_clasificar': set()}

def validar(cat):
    err = []
    def e(cod, msg): err.append((cod, msg))
    if not isinstance(cat, dict):
        return [('E-ESQUEMA', 'el catálogo debe ser un objeto')]
    ids = {}
    for t in TIPOS:
        lst = cat.get(t, [])
        if not isinstance(lst, list): e('E-ESQUEMA', '«%s» debe ser una lista' % t); lst = []
        ids[t] = {}
        for r in lst:
            i = r.get('id') if isinstance(r, dict) else None
            if not isinstance(i, str) or not RE_ID.match(i): e('E-ID', '%s: identificador mal formado: %r' % (t, i)); continue
            if i in ids[t]: e('E-ID', '%s: identificador repetido: %s' % (t, i)); continue
            ids[t][i] = r

    def campo(t, r, k, tipo=str, opcional=False):
        v = r.get(k)
        if v is None:
            if not opcional: e('E-ESQUEMA', '%s %s: falta «%s»' % (t, r['id'], k))
            return None
        if tipo and not isinstance(v, tipo): e('E-ESQUEMA', '%s %s: «%s» tiene un tipo incorrecto' % (t, r['id'], k)); return None
        return v

    def vocab(t, r, k, voc, opcional=False):
        v = campo(t, r, k, str, opcional)
        if v is not None and v not in VOC[voc]: e('E-VOCAB', '%s %s: «%s» no admite %r (vocabulario «%s»)' % (t, r['id'], k, v, voc))
        return v

    def desconocido(t, r, k, v):
        if isinstance(v, dict) and 'desconocido' in v:
            if not isinstance(v['desconocido'], str) or not v['desconocido'].strip():
                e('E-DESCONOCIDO', '%s %s: «%s» se declara desconocido sin motivo' % (t, r['id'], k))
            return True
        return False

    def intervalo(t, r, k, opcional=False):
        v = r.get(k)
        if v is None:
            if not opcional: e('E-ESQUEMA', '%s %s: falta «%s» (si no se sabe, {"desconocido": "motivo"})' % (t, r['id'], k))
            return
        if desconocido(t, r, k, v): return
        if not isinstance(v, dict) or 'desde' not in v or 'hasta' not in v:
            e('E-ESQUEMA', '%s %s: «%s» necesita «desde» y «hasta»' % (t, r['id'], k)); return
        a, b = v['desde'], v['hasta']
        if not isinstance(a, int) or isinstance(a, bool) or not (isinstance(b, int) and not isinstance(b, bool) or b == 'hoy'):
            e('E-INTERVALO', '%s %s: «%s» debe tener años enteros («hasta» admite "hoy")' % (t, r['id'], k)); return
        if b != 'hoy' and a > b: e('E-INTERVALO', '%s %s: «%s» está invertido (%d > %d)' % (t, r['id'], k, a, b))
        if 'aprox' in v and not isinstance(v['aprox'], bool): e('E-ESQUEMA', '%s %s: «aprox» debe ser verdadero o falso' % (t, r['id']))

    def fuentes(t, r, k='fuentes'):
        v = r.get(k)
        if not isinstance(v, list) or not v: e('E-FUENTE', '%s %s: no tiene fuentes' % (t, r['id'])); return
        for f in v:
            if isinstance(f, str) and f.startswith('atlas:'):
                if f[6:] not in ATLAS_FUENTES: e('E-REF', '%s %s: la fuente del atlas %s no existe' % (t, r['id'], f))
            elif f not in ids['fuentes']: e('E-REF', '%s %s: la fuente %s no existe' % (t, r['id'], f))

    def ref(t, r, k, destino, opcional=False):
        v = r.get(k)
        if v is None:
            if not opcional: e('E-ESQUEMA', '%s %s: falta «%s»' % (t, r['id'], k))
            return None
        if desconocido(t, r, k, v): return None
        if v not in ids[destino]: e('E-REF', '%s %s: «%s» apunta a %s, que no existe en «%s»' % (t, r['id'], k, v, destino)); return None
        return v

    def ref_atlas(t, r, k):
        v = r.get(k)
        if v is None: return
        pref, _, x = str(v).partition(':')
        ok = (pref == 'ficha' and x in ATLAS_FICHAS) or (pref == 'obra' and x in ATLAS_OBRAS) or (pref == 'fuente' and x in ATLAS_FUENTES)
        if not ok: e('E-REF', '%s %s: «%s» = %r no existe en el atlas (use ficha:, obra: o fuente:)' % (t, r['id'], k, v))

    for r in ids['fuentes'].values():
        for k in ('autoria', 'titulo', 'licencia', 'consulta'): campo('fuente', r, k)
        a = r.get('anio')
        if not (isinstance(a, int) and not isinstance(a, bool)) and not desconocido('fuente', r, 'anio', a): e('E-ESQUEMA', 'fuente %s: «anio» debe ser un año o desconocido' % r['id'])

    for r in ids['geometrias'].values():
        tp = vocab('geometria', r, 'tipo', 'geometria')
        if tp == 'punto':
            c = r.get('coords')
            if not (isinstance(c, list) and len(c) == 2 and all(isinstance(x, (int, float)) for x in c) and -180 <= c[0] <= 180 and -90 <= c[1] <= 90):
                e('E-ESQUEMA', 'geometria %s: un punto necesita [lon, lat] válidos' % r['id'])
        elif tp == 'area':
            c = r.get('coords')
            if not (isinstance(c, list) and c and all(isinstance(a, list) and len(a) >= 3 for a in c)): e('E-ESQUEMA', 'geometria %s: un área necesita anillos de al menos 3 puntos' % r['id'])
        if tp in ('punto', 'area'): vocab('geometria', r, 'precision', 'precision'); fuentes('geometria', r)
        intervalo('geometria', r, 'intervalo', opcional=True)

    for r in ids['escrituras'].values():
        campo('escritura', r, 'nombre'); vocab('escritura', r, 'tipo', 'escritura'); intervalo('escritura', r, 'intervalo'); fuentes('escritura', r)
        ref('escritura', r, 'deriva_de', 'escrituras', opcional=True)
        if r.get('capa_mapa') is not None and r['capa_mapa'] not in CAPAS_MAPA: e('E-REF', 'escritura %s: la capa del mapa %s no existe' % (r['id'], r['capa_mapa']))
    for i in ids['escrituras']:  # ciclos de derivación
        vistos, x = [], i
        while x is not None and x in ids['escrituras']:
            if x in vistos: e('E-CICLO', 'derivación circular de escrituras: %s' % ' → '.join(vistos[vistos.index(x):] + [x])); break
            vistos.append(x); x = ids['escrituras'][x].get('deriva_de')

    for r in ids['lenguas'].values():
        campo('lengua', r, 'nombre')
        vocab('lengua', r, 'modalidad', 'modalidad')
        niv = vocab('lengua', r, 'nivel', 'nivel')
        cl = r.get('clasificacion')
        if not isinstance(cl, dict): e('E-ESQUEMA', 'lengua %s: falta «clasificacion» (fuentes y versión)' % r['id'])
        else:
            fuentes('lengua', dict(cl, id=r['id']))
            if not isinstance(cl.get('version'), str) or not cl['version'].strip(): e('E-ESQUEMA', 'lengua %s: la clasificación necesita «version» (por ejemplo, «Glottolog 5.1»)' % r['id'])
        p = r.get('padre')
        if niv in ('rama', 'lengua', 'variedad', 'protolengua') and p is None and niv != 'protolengua':
            e('E-ESQUEMA', 'lengua %s: el nivel «%s» necesita «padre» (si no se sabe, nivel «sin_clasificar»)' % (r['id'], niv))
        if p is not None:
            if p not in ids['lenguas']: e('E-REF', 'lengua %s: el padre %s no existe' % (r['id'], p))
            elif niv in PADRE_OK and ids['lenguas'][p].get('nivel') not in PADRE_OK[niv]:
                e('E-JERARQUIA', 'lengua %s (%s) no puede depender de %s (%s)' % (r['id'], niv, p, ids['lenguas'][p].get('nivel')))
        ex = r.get('externos', {})
        if ex.get('glottolog') and not re.match(r'^[a-z0-9]{4}[0-9]{4}$', ex['glottolog']): e('E-ID', 'lengua %s: código de Glottolog mal formado' % r['id'])
        if ex.get('iso639_3') and not re.match(r'^[a-z]{3}$', ex['iso639_3']): e('E-ID', 'lengua %s: código ISO 639-3 mal formado' % r['id'])
    for i in ids['lenguas']:  # ciclos genealógicos
        vistos, x = [], i
        while x is not None and x in ids['lenguas']:
            if x in vistos: e('E-CICLO', 'genealogía circular: %s' % ' → '.join(vistos[vistos.index(x):] + [x])); break
            vistos.append(x); x = ids['lenguas'][x].get('padre')

    for r in ids['usos'].values():
        ref('uso', r, 'lengua', 'lenguas'); campo('uso', r, 'comunidad')
        vocab('uso', r, 'funcion', 'funcion'); vocab('uso', r, 'evidencia', 'evidencia'); vocab('uso', r, 'certeza', 'certeza')
        ref('uso', r, 'lugar', 'geometrias'); intervalo('uso', r, 'intervalo'); ref('uso', r, 'escritura', 'escrituras', opcional=True)
        ref_atlas('uso', r, 'tradicion'); ref_atlas('uso', r, 'obra')
        if r.get('funcion') == 'otra' and not r.get('nota'): e('E-ESQUEMA', 'uso %s: la función «otra» necesita una nota' % r['id'])
        fuentes('uso', r)

    for r in ids['relaciones'].values():
        vocab('relacion', r, 'tipo', 'relacion'); ref('relacion', r, 'origen', 'lenguas'); ref('relacion', r, 'destino', 'lenguas')
        if r.get('origen') is not None and r.get('origen') == r.get('destino'): e('E-REF', 'relacion %s: origen y destino son la misma lengua' % r['id'])
        campo('relacion', r, 'justificacion'); vocab('relacion', r, 'certeza', 'certeza'); intervalo('relacion', r, 'intervalo'); fuentes('relacion', r)

    for r in ids['testimonios'].values():
        campo('testimonio', r, 'descripcion'); intervalo('testimonio', r, 'fecha'); ref('testimonio', r, 'lugar', 'geometrias')
        campo('testimonio', r, 'soporte'); ref('testimonio', r, 'lengua', 'lenguas'); ref('testimonio', r, 'escritura', 'escrituras', opcional=True); vocab('testimonio', r, 'acceso', 'acceso'); fuentes('testimonio', r)
    return err

def pruebas():
    carpeta = os.path.join(RAIZ, 'scripts', 'lenguas', 'pruebas'); mal = 0; n = 0
    for nom in sorted(os.listdir(carpeta)):
        if not nom.endswith('.json'): continue
        n += 1; caso = json.load(open(os.path.join(carpeta, nom), encoding='utf-8'))
        cods = sorted({c for c, _ in validar(caso['datos'])}); esp = sorted(set(caso['espera']))
        ok = cods == esp
        print(('ok    ' if ok else 'FALLA ') + '%s: %s' % (nom, caso['que']) + ('' if ok else ' (esperaba %s, obtuvo %s)' % (esp, cods)))
        mal += not ok
    print('%d casos, %d fallos' % (n, mal)); return mal == 0

if __name__ == '__main__':
    if '--pruebas' in sys.argv: sys.exit(0 if pruebas() else 1)
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'datos', 'lenguas', 'catalogo.json')
    errs = validar(json.load(open(ruta, encoding='utf-8')))
    for c, m in errs: print(c, m)
    cat = json.load(open(ruta, encoding='utf-8'))
    print('Lenguas: %s (%s)' % ('%d problemas' % len(errs) if errs else 'catálogo válido', ', '.join('%d %s' % (len(cat.get(t, [])), t) for t in TIPOS)))
    sys.exit(1 if errs else 0)
