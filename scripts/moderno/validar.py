#!/usr/bin/env python3
"""Valida datos/moderno/mundo.json, el capítulo «El mundo moderno» (serie 0.9).

Uso: python3 scripts/moderno/validar.py   (sale con código 1 si hay errores)
"""
import glob, json, os, re, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RE_ID = re.compile(r'^[a-z][a-z0-9-]{1,40}$')
RE_FECHA = re.compile(r'^(1[5-9]\d\d|20[0-2]\d)(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?)?$')
TIPOS = {'evento', 'periodo', 'zona', 'ruta'}
CERTEZA = {'h', 'd', 'i', 't'}

def anio(f): return int(f[:4])

def validar(D, raiz=RAIZ):
    err = []
    e = lambda m: err.append(m)
    def jl(p): return json.load(open(os.path.join(raiz, p), encoding='utf-8'))
    lenguas = {x['id'] for x in jl('datos/lenguas/catalogo.json')['lenguas']}
    M = jl('datos/mapa.json'); mapa = {x[0] for x in M['Z'] + M['E'] + M['R']}
    fichas = {n[:-5] for n in os.listdir(os.path.join(raiz, 'datos', 'fichas')) if n.endswith('.json')}
    ATL = {'lengua': lenguas, 'mapa': mapa, 'ficha': fichas}
    capas = {}
    for c in D.get('capas', []):
        if not RE_ID.match(c.get('id', '')): e('capa con id no válido: %r' % c.get('id'))
        for k in ('nombre', 'color', 'descripcion'):
            if not c.get(k): e('capa %s: falta «%s»' % (c.get('id'), k))
        capas[c['id']] = c
    fu = {}
    for f in D.get('fuentes', []):
        if not RE_ID.match(f.get('id', '')): e('fuente con id no válido: %r' % f.get('id'))
        if f['id'] in fu: e('fuente repetida: %s' % f['id'])
        for k in ('autoria', 'titulo', 'enlace', 'licencia', 'consulta'):
            if not f.get(k): e('fuente %s: falta «%s»' % (f['id'], k))
        a = f.get('anio')
        if not (isinstance(a, int) or (isinstance(a, dict) and a.get('desconocido'))): e('fuente %s: «anio» debe ser un año o {"desconocido": motivo}' % f['id'])
        fu[f['id']] = f
    usadas, ids = set(), set()
    for x in D.get('elementos', []):
        i = x.get('id', '')
        if not RE_ID.match(i): e('elemento con id no válido: %r' % i)
        if i in ids: e('elemento repetido: %s' % i)
        ids.add(i)
        if x.get('capa') not in capas: e('%s: la capa %r no existe' % (i, x.get('capa')))
        t = x.get('tipo')
        if t not in TIPOS: e('%s: tipo %r no válido (%s)' % (i, t, ', '.join(sorted(TIPOS))))
        if not x.get('nombre'): e('%s: falta «nombre»' % i)
        if not x.get('nota'): e('%s: falta «nota»' % i)
        if x.get('certeza') not in CERTEZA: e('%s: certeza %r no válida' % (i, x.get('certeza')))
        d, h = x.get('desde'), x.get('hasta')
        if not (isinstance(d, str) and RE_FECHA.match(d)): e('%s: «desde» debe ser AAAA, AAAA-MM o AAAA-MM-DD entre 1500 y 2029' % i)
        if h is not None:
            if not (isinstance(h, str) and RE_FECHA.match(h)): e('%s: «hasta» no válido' % i)
            elif isinstance(d, str) and RE_FECHA.match(d) and h < d: e('%s: «hasta» es anterior a «desde»' % i)
        if t in ('periodo', 'zona', 'ruta') and h is None: e('%s: un %s necesita «hasta»' % (i, t))
        ok_lon = lambda p: isinstance(p, list) and len(p) >= 2 and all(isinstance(v, (int, float)) for v in p[:2]) and -180 <= p[0] <= 180 and -90 <= p[1] <= 90
        if t in ('evento', 'periodo') and not ok_lon(x.get('lugar')): e('%s: «lugar» debe ser [lon, lat]' % i)
        if t == 'zona' and not (isinstance(x.get('contorno'), list) and len(x['contorno']) >= 3 and all(ok_lon(p) for p in x['contorno'])): e('%s: «contorno» necesita al menos 3 puntos [lon, lat]' % i)
        if t == 'ruta' and not (isinstance(x.get('puntos'), list) and len(x['puntos']) >= 2 and all(ok_lon(p) for p in x['puntos'])): e('%s: «puntos» necesita al menos 2 puntos [lon, lat, nombre]' % i)
        fs = x.get('fuentes')
        if not fs: e('%s: sin fuentes' % i)
        for f in fs or []:
            if f not in fu: e('%s: la fuente %s no existe' % (i, f))
            usadas.add(f)
        for v in x.get('enlaces', []):
            p, _, k = str(v).partition(':')
            if p not in ATL or k not in ATL[p]: e('%s: enlace %r no existe en el atlas (use %s)' % (i, v, ', '.join(q + ':' for q in ATL)))
        for k, v in x.items():
            if isinstance(v, str) and '\u2014' in v: e('%s: «%s» contiene una raya (—)' % (i, k))
            if isinstance(v, str) and ', y ' in v: e('%s: «%s» usa «, y» (regla de estilo del proyecto)' % (i, k))
    prev = None
    for r in D.get('eras', []):
        if not r.get('nombre') or not isinstance(r.get('desde'), int) or not isinstance(r.get('hasta'), int) or r['hasta'] <= r['desde']: e('era no válida: %r' % r)
        elif prev is not None and r['desde'] != prev: e('las eras deben ser contiguas: %s empieza en %s y la anterior termina en %s' % (r['nombre'], r['desde'], prev))
        else: prev = r['hasta']
    FRN = set()
    for fp in glob.glob(os.path.join(raiz, 'datos', 'moderno', 'fronteras', '[0-9]*.json')):
        FRN.update(x[0] for x in json.load(open(fp, encoding='utf-8'))['entidades'])
    for b in D.get('bandos', []):
        bi = b.get('id', '?')
        for k in ('nombre', 'nota', 'lados', 'fuentes'):
            if not b.get(k): e('bando %s: falta «%s»' % (bi, k))
        for k in ('desde', 'hasta'):
            if not (isinstance(b.get(k), str) and RE_FECHA.match(b[k])): e('bando %s: «%s» no válido' % (bi, k))
        for f in b.get('fuentes', []):
            if f not in fu: e('bando %s: la fuente %s no existe' % (bi, f))
            usadas.add(f)
        for l in b.get('lados', []):
            if not l.get('nombre') or not re.match(r'^#[0-9A-Fa-f]{6}$', l.get('color', '')): e('bando %s: lado sin nombre o color' % bi)
            for m in l.get('miembros', []):
                if not m.get('pais') or not m.get('nombres') or not (isinstance(m.get('desde'), str) and RE_FECHA.match(m['desde'])): e('bando %s: miembro no válido %r' % (bi, m.get('pais')))
                if m.get('hasta') and not RE_FECHA.match(m['hasta']): e('bando %s: «hasta» no válido en %s' % (bi, m['pais']))
        for k, v in b.items():
            if isinstance(v, str) and (', y ' in v or '\u2014' in v): e('bando %s: «%s» usa «, y» o raya' % (bi, k))
        lados = {l.get('nombre') for l in b.get('lados', [])}
        for o in b.get('ocupaciones', []):
            t = o.get('territorio', '?')
            for k in ('territorio', 'nombres', 'por', 'desde', 'hasta', 'fuentes', 'nota'):
                if not o.get(k): e('bando %s: ocupación de %s sin «%s»' % (bi, t, k))
            for k in ('desde', 'hasta'):
                if o.get(k) and not RE_FECHA.match(o[k]): e('bando %s: ocupación de %s: «%s» no válido' % (bi, t, k))
            if o.get('desde') and o.get('hasta') and o['hasta'] < o['desde']: e('bando %s: ocupación de %s termina antes de empezar' % (bi, t))
            if o.get('lado') is not None and o['lado'] not in lados: e('bando %s: ocupación de %s: el lado %r no existe' % (bi, t, o['lado']))
            if FRN and not any(n in FRN for n in o.get('nombres', [])): e('bando %s: ocupación de %s: ningún nombre está en el mapa de fronteras' % (bi, t))
            for f in o.get('fuentes', []):
                if f not in fu: e('bando %s: ocupación de %s: la fuente %s no existe' % (bi, t, f))
                usadas.add(f)
            for k, v in o.items():
                if isinstance(v, str) and (', y ' in v or '\u2014' in v): e('bando %s: ocupación de %s: «%s» usa «, y» o raya' % (bi, t, k))
    COLP = {'britain': 'United Kingdom', 'france': 'France', 'portugal': 'Portugal', 'spain': 'Spain', 'netherlands': 'Netherlands', 'germany': 'German Empire', 'belgium': 'Belgium', 'italy': 'Kingdom of Italy'}
    PO = D.get('potencias')
    if PO:
        cp = os.path.join(raiz, 'datos', 'moderno', 'coldat.json')
        CD = {(x['pais'], x['potencia']): x for x in json.load(open(cp, encoding='utf-8'))['diadas']} if os.path.exists(cp) else {}
        if not CD: e('potencias: falta datos/moderno/coldat.json')
        for f in PO.get('fuentes', []):
            if f not in fu: e('potencias: la fuente %s no existe' % f)
            usadas.add(f)
        for an, L in PO.items():
            if not an.isdigit(): continue
            fp = os.path.join(raiz, 'datos', 'moderno', 'fronteras', '%s.json' % an)
            if not os.path.exists(fp): e('potencias: no hay mapa de fronteras de %s' % an); continue
            EN = {x[0]: x[1] for x in json.load(open(fp, encoding='utf-8'))['entidades']}
            vistos = set()
            for x in L:
                n = x.get('entidad')
                if n in vistos: e('potencias %s: %s repetida' % (an, n))
                vistos.add(n)
                if n not in EN: e('potencias %s: %s no está en el mapa' % (an, n)); continue
                if EN[n] != n: e('potencias %s: %s ya tiene potencia en la fuente (%s)' % (an, n, EN[n]))
                if 'coldat' in x:
                    k = (x['coldat'].get('pais'), x['coldat'].get('potencia'))
                    d = CD.get(k)
                    if not d: e('potencias %s: %s: COLDAT no tiene la díada %r' % (an, n, k))
                    elif not (d['inicio_media'] <= int(an) <= d['fin_media']): e('potencias %s: %s: según COLDAT, %s no dominaba %s ese año (%s-%s)' % (an, n, k[1], k[0], d['inicio_media'], d['fin_media']))
                    if k[1] not in COLP: e('potencias %s: %s: potencia %r sin equivalente' % (an, n, k[1]))
                elif x.get('fuentes'):
                    if not x.get('potencia'): e('potencias %s: %s sin potencia' % (an, n))
                    for f in x['fuentes']:
                        if f not in fu: e('potencias %s: %s: la fuente %s no existe' % (an, n, f))
                        usadas.add(f)
                elif x.get('mapa'):
                    fq = os.path.join(raiz, 'datos', 'moderno', 'fronteras', '%s.json' % x['mapa'])
                    EQ = {y[0]: y[1] for y in json.load(open(fq, encoding='utf-8'))['entidades']} if os.path.exists(fq) else {}
                    if EQ.get(n) != x.get('potencia'): e('potencias %s: %s: el mapa de %s no la da como %s' % (an, n, x['mapa'], x.get('potencia')))
                else: e('potencias %s: %s sin base (coldat, fuentes o mapa)' % (an, n))
                for k2, v in x.items():
                    if isinstance(v, str) and (', y ' in v or '\u2014' in v): e('potencias %s: %s: «%s» usa «, y» o raya' % (an, n, k2))
    PAI = set()
    pp = os.path.join(raiz, 'datos', 'moderno', 'paises.json')
    if os.path.exists(pp): PAI = {x['id'] for x in json.load(open(pp, encoding='utf-8'))['paises']}
    for x in D.get('estados', []):
        i = x.get('id', '?')
        for k in ('nombre', 'nota', 'fuentes', 'lugar'):
            if not x.get(k): e('estado %s: falta «%s»' % (i, k))
        for k in ('desde', 'hasta'):
            if not (isinstance(x.get(k), str) and RE_FECHA.match(x[k])): e('estado %s: «%s» no válido' % (i, k))
        if x.get('certeza') not in CERTEZA: e('estado %s: certeza no válida' % i)
        for f in x.get('fuentes', []):
            if f not in fu: e('estado %s: la fuente %s no existe' % (i, f))
            usadas.add(f)
        for c in x.get('sucesores', []):
            if PAI and c not in PAI: e('estado %s: el sucesor %s no está en la tabla de países' % (i, c))
        for k, v in x.items():
            if isinstance(v, str) and (', y ' in v or '\u2014' in v): e('estado %s: «%s» usa «, y» o raya' % (i, k))
    for f in fu:
        if f not in usadas: e('fuente %s: no la usa ningún elemento' % f)
    fx = os.path.join(raiz, 'datos', 'moderno', 'fronteras', 'indice.json')
    if os.path.exists(fx):
        I = json.load(open(fx, encoding='utf-8'))
        for a in I.get('anios', []):
            if not os.path.exists(os.path.join(raiz, 'datos', 'moderno', 'fronteras', '%d.json' % a)): e('fronteras: falta el año %d' % a)
        if not I.get('fuente', {}).get('commit'): e('fronteras: el índice no registra el commit de origen')
    return err

if __name__ == '__main__':
    D = json.load(open(os.path.join(RAIZ, 'datos', 'moderno', 'mundo.json'), encoding='utf-8'))
    D['elementos'] += json.load(open(os.path.join(RAIZ, 'datos', 'moderno', 'independencias.json'), encoding='utf-8'))['elementos']
    err = validar(D)
    for m in err: print('ERROR', m)
    if err: sys.exit(1)
    print('Mundo moderno: datos válidos (%d capas, %d elementos, %d fuentes)' % (len(D['capas']), len(D['elementos']), len(D['fuentes'])))
