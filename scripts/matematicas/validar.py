#!/usr/bin/env python3
"""Valida los temas transversales con gráfico de hitos: datos/matematicas.json (historia de las matemáticas)
y datos/dinero.json (el dinero), que comparten esquema.

Comprueba identificadores, zonas, fechas, certeza, fuentes (existentes y todas usadas), vínculos entre hitos,
enlaces al mapa «El mundo en el tiempo» y las reglas de estilo del proyecto (sin raya larga, sin «, y»).
Uso: python3 scripts/matematicas/validar.py [datos/dinero.json]   (sin argumento valida los dos; sale con código 1 si hay errores)
"""
import json, os, re, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RE_ID = re.compile(r'^[a-z0-9][a-z0-9-]*$')
CERTEZA = {'h', 'd', 't', 'i'}
TIPOS = {'transmision', 'paralelo', 'debate'}

def validar(D, raiz=RAIZ):
    err = []; e = err.append
    M = json.load(open(os.path.join(raiz, 'datos', 'mapa.json'), encoding='utf-8'))
    mapa = {x[0] for x in M['Z'] + M['E'] + M['R']}
    moderno = {x['id'] for x in json.load(open(os.path.join(raiz, 'datos', 'moderno', 'mundo.json'), encoding='utf-8'))['elementos']}
    mat = {x['id'] for x in json.load(open(os.path.join(raiz, 'datos', 'matematicas.json'), encoding='utf-8'))['hitos']}
    zonas = {z['id'] for z in D.get('zonas', [])}
    for z in D.get('zonas', []):
        for k in ('id', 'n', 'color'):
            if not z.get(k): e('zona sin «%s»: %r' % (k, z))
    fu = {}
    for f in D.get('fuentes', []):
        if f.get('id') in fu: e('fuente repetida: %s' % f.get('id'))
        for k in ('id', 'autoria', 'titulo', 'anio', 'licencia'):
            if f.get(k) in (None, ''): e('fuente %s: falta «%s»' % (f.get('id'), k))
        fu[f.get('id')] = f
    usadas, hid = set(), set()
    def estilo(i, x):
        for k, v in x.items():
            if isinstance(v, str) and '\u2014' in v: e('%s: «%s» contiene una raya (—)' % (i, k))
            if isinstance(v, str) and re.search(r', y\b', v): e('%s: «%s» usa «, y» (regla de estilo del proyecto)' % (i, k))
    for x in D.get('hitos', []):
        i = x.get('id', '?')
        if not RE_ID.match(i): e('hito con id no válido: %r' % i)
        if i in hid: e('hito repetido: %s' % i)
        hid.add(i)
        for k in ('t', 'z', 'a', 'c', 'tx', 'fu'):
            if x.get(k) in (None, '', []): e('%s: falta «%s»' % (i, k))
        if x.get('z') not in zonas: e('%s: zona desconocida %r' % (i, x.get('z')))
        if x.get('c') not in CERTEZA: e('%s: certeza no válida %r' % (i, x.get('c')))
        if not isinstance(x.get('a'), int) or ('b' in x and (not isinstance(x['b'], int) or x['b'] < x['a'])): e('%s: fechas no válidas' % i)
        if isinstance(x.get('a'), int) and x['a'] > 2026: e('%s: fecha futura' % i)
        for f in x.get('fu', []):
            if f not in fu: e('%s: la fuente %s no existe' % (i, f))
            usadas.add(f)
        for m in x.get('mapa', []):
            if m not in mapa: e('%s: %r no está en el mapa «El mundo en el tiempo»' % (i, m))
        for m in x.get('moderno', []):
            if m not in moderno: e('%s: %r no está en el mapa «El mundo moderno»' % (i, m))
        for m in x.get('mat', []):
            if m not in mat: e('%s: %r no es un hito de «Historia de las matemáticas»' % (i, m))
        estilo(i, x)
    vid = set()
    for v in D.get('vinculos', []):
        i = v.get('id', '?')
        if i in vid: e('vínculo repetido: %s' % i)
        vid.add(i)
        if v.get('tipo') not in TIPOS: e('vínculo %s: tipo no válido %r' % (i, v.get('tipo')))
        if len(v.get('h', [])) < 2: e('vínculo %s: necesita al menos dos hitos' % i)
        for h in v.get('h', []):
            if h not in hid: e('vínculo %s: el hito %s no existe' % (i, h))
        for f in v.get('fu', []):
            if f not in fu: e('vínculo %s: la fuente %s no existe' % (i, f))
            usadas.add(f)
        if not v.get('fu'): e('vínculo %s: sin fuentes' % i)
        estilo(i, v)
    rid = {r.get('id') for r in D.get('ramas', [])}
    vistas = set()
    for r in D.get('ramas', []):
        i = r.get('id', '?')
        if not RE_ID.match(i): e('rama con id no válido: %r' % i)
        if i in vistas: e('rama repetida: %s' % i)
        vistas.add(i)
        for k in ('n', 'tx', 'fu'):
            if not r.get(k): e('rama %s: falta «%s»' % (i, k))
        if r.get('de') is not None and (r['de'] not in rid or r['de'] == i): e('rama %s: la rama madre %r no existe' % (i, r.get('de')))
        for h in r.get('h', []):
            if h not in hid: e('rama %s: el hito %s no existe' % (i, h))
        for f in r.get('fu', []):
            if f not in fu: e('rama %s: la fuente %s no existe' % (i, f))
            usadas.add(f)
        estilo('rama ' + i, {k: v for k, v in r.items() if isinstance(v, str)})
        for t in r.get('sub', []): estilo('rama ' + i, {'sub': t})
        if 'facil' in r and not (isinstance(r['facil'], str) and r['facil'].strip()): e('rama %s: «facil» vacío' % i)
    pid = set()
    for x in D.get('personas', []):
        i = x.get('id', '?')
        if not RE_ID.match(i): e('persona con id no válido: %r' % i)
        if i in pid: e('persona repetida: %s' % i)
        pid.add(i)
        for k in ('n', 'cuando', 'z', 'tx', 'h', 'fu'):
            if x.get(k) in (None, '', []): e('persona %s: falta «%s»' % (i, k))
        if x.get('z') not in zonas: e('persona %s: zona desconocida %r' % (i, x.get('z')))
        for h in x.get('h', []):
            if h not in hid: e('persona %s: el hito %s no existe' % (i, h))
        hfu = {f for h in x.get('h', []) for f in next((y.get('fu', []) for y in D.get('hitos', []) if y.get('id') == h), [])}
        for f in x.get('fu', []):
            if f not in fu: e('persona %s: la fuente %s no existe' % (i, f))
            elif f not in hfu: e('persona %s: la fuente %s no es de ninguno de sus hitos (las fichas resumen sus hitos)' % (i, f))
            usadas.add(f)
        estilo('persona ' + i, {k: v for k, v in x.items() if isinstance(v, str)})
    # fichas explicativas (solo en algunos temas, como el clima): cada una cita fuentes del tema y hitos existentes
    for x in D.get('fichas', []):
        i = x.get('id', '?')
        for k in ('n', 'facil', 'tx', 'fu'):
            if x.get(k) in (None, '', []): e('ficha %s: falta «%s»' % (i, k))
        for h in x.get('hitos', []):
            if h not in hid: e('ficha %s: el hito %s no existe' % (i, h))
        for f in x.get('fu', []):
            if f not in fu: e('ficha %s: la fuente %s no existe' % (i, f))
            usadas.add(f)
        estilo('ficha ' + i, {k: v for k, v in x.items() if isinstance(v, str)})
        for c in x.get('cifras', []): estilo('ficha ' + i, {'cifras': ' '.join(c)})
        L = x.get('lectura')
        if L:
            for f in L.get('fu', []):
                if f not in fu: e('ficha %s, lectura: la fuente %s no existe' % (i, f))
                usadas.add(f)
            estilo('ficha %s, lectura' % i, {'t': L.get('t', ''), 'p': ' '.join(L.get('p', []))})
    # tradiciones sin fecha segura: se cuentan aparte, fuera de la línea del tiempo
    for x in D.get('sinfecha', []):
        i = x.get('id', '?')
        for k in ('t', 'donde', 'cuando', 'tx', 'fu'):
            if x.get(k) in (None, '', []): e('sin fecha %s: falta «%s»' % (i, k))
        for h in x.get('hitos', []):
            if h not in hid: e('sin fecha %s: el hito %s no existe' % (i, h))
        for f in x.get('fu', []):
            if f not in fu: e('sin fecha %s: la fuente %s no existe' % (i, f))
            usadas.add(f)
        estilo('sin fecha ' + i, {k: v for k, v in x.items() if isinstance(v, str)})
    for f in fu:
        if f not in usadas: e('la fuente %s no se usa' % f)
    return err

if __name__ == '__main__':
    mal = False
    for ruta in sys.argv[1:] or ['datos/matematicas.json', 'datos/dinero.json', 'datos/musica.json', 'datos/arte.json', 'datos/arquitectura.json', 'datos/literatura.json', 'datos/ciencia.json', 'datos/tecnologia.json', 'datos/computacion.json', 'datos/programacion.json', 'datos/ia.json', 'datos/clima.json', 'datos/quimica.json', 'datos/estrellas.json', 'datos/poblaciones.json', 'datos/covid.json', 'datos/medicina.json']:
        D = json.load(open(os.path.join(RAIZ, ruta), encoding='utf-8'))
        err = validar(D)
        for m in err: print('ERROR', ruta, m)
        mal = mal or bool(err)
        if not err: print('%s: datos válidos (%d zonas, %d hitos, %d vínculos, %d ramas o formas, %d personas, %d fuentes)' % (ruta, len(D['zonas']), len(D['hitos']), len(D['vinculos']), len(D.get('ramas', [])), len(D.get('personas', [])), len(D['fuentes'])))
    if mal: sys.exit(1)
