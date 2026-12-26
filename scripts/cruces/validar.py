#!/usr/bin/env python3
"""Valida datos/cruces.json: los cruces entre disciplinas del atlas.

Un cruce une hitos o elementos de dos o más disciplinas distintas (matemáticas, dinero, música, arte, el mapa
«El mundo en el tiempo» o una sección del atlas) y explica por qué se tocan. Comprueba que cada extremo existe
y que su nombre coincide con el del dato original, que hay al menos dos disciplinas distintas, el tipo de cruce,
las fuentes (existentes y todas usadas) y las reglas de estilo (sin raya larga, sin «, y»).
Uso: python3 scripts/cruces/validar.py   (sale con código 1 si hay errores)
"""
import json, os, re, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TIPOS = {'transmision', 'paralelo', 'debate', 'contexto'}
TEMAS = ('poblaciones', 'matematicas', 'dinero', 'musica', 'arte', 'arquitectura', 'literatura', 'ciencia', 'tecnologia', 'computacion', 'programacion', 'ia', 'clima', 'quimica', 'estrellas', 'medicina', 'covid')
RE_ID = re.compile(r'^[a-z0-9][a-z0-9-]*$')

def validar(D, raiz=RAIZ):
    err = []; e = err.append
    J = lambda *p: json.load(open(os.path.join(raiz, *p), encoding='utf-8'))
    hit = {t: {h['id']: h for h in J('datos', t + '.json')['hitos']} for t in TEMAS}
    M = J('datos', 'mapa.json'); mapa = {x[0]: x for x in M['E'] + M['R']}
    mod = {x['id']: x for x in J('datos', 'moderno', 'mundo.json')['elementos']}
    LEN = {x['id']: x for x in J('datos', 'lenguas', 'catalogo.json')['lenguas']}
    idx = open(os.path.join(raiz, 'atlas', 'index.html'), encoding='utf-8').read()
    secs = set(re.findall(r'<section[^>]*\bid="([^"]+)"', idx))
    fu = {}
    for f in D.get('fuentes', []):
        if f.get('id') in fu: e('fuente repetida: %s' % f.get('id'))
        for k in ('id', 'autoria', 'titulo', 'anio', 'licencia'):
            if f.get(k) in (None, ''): e('fuente %s: falta «%s»' % (f.get('id'), k))
        fu[f.get('id')] = f
    usadas, ids = set(), set()
    def estilo(i, x):
        for k, v in x.items():
            if isinstance(v, str) and '\u2014' in v: e('%s: «%s» contiene una raya (—)' % (i, k))
            if isinstance(v, str) and re.search(r', y\b', v): e('%s: «%s» usa «, y» (regla de estilo del proyecto)' % (i, k))
    for c in D.get('cruces', []):
        i = c.get('id', '?')
        if not RE_ID.match(i): e('cruce con id no válido: %r' % i)
        if i in ids: e('cruce repetido: %s' % i)
        ids.add(i)
        for k in ('t', 'tx'):
            if not c.get(k): e('%s: falta «%s»' % (i, k))
        if c.get('tipo') not in TIPOS: e('%s: tipo no válido %r' % (i, c.get('tipo')))
        estilo(i, c)
        ks = set()
        for x in c.get('de', []):
            k, xi, n = x.get('k'), x.get('id'), x.get('n')
            ks.add(k)
            if k in TEMAS:
                h = hit[k].get(xi)
                if not h: e('%s: no existe el hito %s en %s' % (i, xi, k))
                elif h['t'] != n: e('%s: el nombre de %s/%s es «%s», no «%s»' % (i, k, xi, h['t'], n))
            elif k == 'mapa':
                m = mapa.get(xi)
                if not m: e('%s: no existe %s en el mapa' % (i, xi))
                else:
                    if m[3] != n: e('%s: el nombre de mapa/%s es «%s», no «%s»' % (i, xi, m[3], n))
                    if x.get('a') != m[1]: e('%s: el año de mapa/%s es %s, no %s' % (i, xi, m[1], x.get('a')))
            elif k == 'moderno':
                m = mod.get(xi)
                if not m: e('%s: no existe %s en el mundo moderno' % (i, xi))
                else:
                    if m['nombre'] != n: e('%s: el nombre de moderno/%s es «%s», no «%s»' % (i, xi, m['nombre'], n))
                    if x.get('a') != int(m['desde'][:4]): e('%s: el año de moderno/%s es %s, no %s' % (i, xi, m['desde'][:4], x.get('a')))
            elif k == 'sec':
                if xi not in secs: e('%s: no existe la sección #%s en index.html' % (i, xi))
                if not n: e('%s: la sección %s necesita nombre' % (i, xi))
            elif k == 'lengua':
                l = LEN.get(xi)
                if not l: e('%s: no existe la lengua %s en el catálogo' % (i, xi))
                elif l['nombre'] != n: e('%s: el nombre de lengua/%s es «%s», no «%s»' % (i, xi, l['nombre'], n))
            else: e('%s: disciplina no válida %r' % (i, k))
        if len(ks) < 2: e('%s: un cruce necesita al menos dos disciplinas distintas (tiene %s)' % (i, sorted(ks)))
        if not c.get('fu'): e('%s: sin fuentes' % i)
        for f in c.get('fu', []):
            if f not in fu: e('%s: fuente desconocida %s' % (i, f))
            usadas.add(f)
    for f in fu:
        if f not in usadas: e('fuente sin usar: %s' % f)
    return err

if __name__ == '__main__':
    D = json.load(open(os.path.join(RAIZ, 'datos', 'cruces.json'), encoding='utf-8'))
    err = validar(D)
    for m in err: print('ERROR datos/cruces.json', m)
    if err: sys.exit(1)
    print('datos/cruces.json: datos válidos (%d cruces, %d fuentes)' % (len(D['cruces']), len(D['fuentes'])))
