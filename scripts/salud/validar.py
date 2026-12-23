#!/usr/bin/env python3
"""Valida datos/salud.json (Fase IV, «Entender la salud»).

Uso:  python3 scripts/salud/validar.py [datos/salud.json]

Comprueba la forma de los grupos y de las fichas, que cada fuente citada exista y se use, que los hitos
enlazados de la medicina existan y las reglas de estilo del proyecto (ni raya larga ni «, y»).
No juzga el contenido: eso lo hace una persona.
"""
import json, os, re, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def validar(D, raiz=RAIZ):
    m = []
    MED = {h['id'] for h in json.load(open(os.path.join(raiz, 'datos', 'medicina.json'), encoding='utf-8'))['hitos']}
    FU = {}
    for f in D.get('fuentes', []):
        for k in ('id', 'autoria', 'titulo', 'anio', 'enlace', 'licencia', 'consulta'):
            if k not in f: m.append('fuente %s: falta «%s»' % (f.get('id'), k))
        if f.get('id') in FU: m.append('fuente repetida «%s»' % f['id'])
        FU[f.get('id')] = f
    def texto(etq, t):
        if not isinstance(t, str) or not t.strip(): m.append('%s: texto vacío' % etq); return
        if '\u2014' in t: m.append('%s: usa raya larga' % etq)
        if re.search(r',\s+y\s', t): m.append('%s: usa «, y» (regla de estilo del proyecto)' % etq)
    GR = set()
    for g in D.get('grupos', []):
        if g.get('id') in GR: m.append('grupo repetido «%s»' % g.get('id'))
        GR.add(g.get('id')); texto('grupo %s' % g.get('id'), g.get('n')); texto('grupo %s' % g.get('id'), g.get('tx'))
    usadas, vistos, engrupo = set(), set(), set()
    for t in D.get('temas', []):
        e = 'ficha %s' % t.get('id')
        if t.get('id') in vistos: m.append('%s: id repetido' % e)
        vistos.add(t.get('id'))
        if t.get('g') not in GR: m.append('%s: el grupo «%s» no existe' % (e, t.get('g')))
        engrupo.add(t.get('g'))
        for k in ('n', 'facil', 'tx'): texto('%s «%s»' % (e, k), t.get(k))
        for k in ('hist', 'deb'):
            if k in t: texto('%s «%s»' % (e, k), t[k])
        for c in t.get('cifras', []):
            if not (isinstance(c, list) and len(c) == 2): m.append('%s: cifra mal formada' % e); continue
            texto('%s cifra' % e, c[0]); texto('%s cifra' % e, c[1])
        for i in t.get('med', []):
            if i not in MED: m.append('%s: el hito de medicina «%s» no existe' % (e, i))
        if not t.get('fu'): m.append('%s: sin fuentes' % e)
        for f in t.get('fu', []):
            usadas.add(f)
            if f not in FU: m.append('%s: la fuente «%s» no existe' % (e, f))
    for g in GR - engrupo: m.append('grupo «%s» sin fichas' % g)
    for f in FU:
        if f not in usadas: m.append('fuente «%s» sin usar' % f)
    return m

if __name__ == '__main__':
    p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'datos', 'salud.json')
    D = json.load(open(p, encoding='utf-8'))
    M = validar(D)
    for x in M: print('ERROR', p, x)
    if M: sys.exit(1)
    print('%s: datos válidos (%d grupos, %d fichas, %d fuentes)' % (p, len(D['grupos']), len(D['temas']), len(D['fuentes'])))
