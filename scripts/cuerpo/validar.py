#!/usr/bin/env python3
"""Valida datos/cuerpo.json (Fase IV, «El cuerpo humano»).

Uso:  python3 scripts/cuerpo/validar.py [datos/cuerpo.json]

Comprueba la forma de las fichas de los sistemas y de las etapas de la vida, que cada fuente citada exista,
que los hitos enlazados de la medicina y de las ciencias existan y las reglas de estilo del proyecto
(ni raya larga ni «, y»). No juzga el contenido: eso lo hace una persona.
"""
import json, os, re, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def validar(D, raiz=RAIZ):
    m = []
    def jl(p): return json.load(open(os.path.join(raiz, p), encoding='utf-8'))
    MED = {h['id'] for h in jl('datos/medicina.json')['hitos']}
    CIE = {h['id'] for h in jl('datos/ciencia.json')['hitos']}
    FU = {}
    for f in D.get('fuentes', []):
        for k in ('id', 'autoria', 'titulo', 'anio', 'enlace', 'licencia', 'consulta'):
            if k not in f: m.append('fuente %s: falta «%s»' % (f.get('id'), k))
        if f.get('id') in FU: m.append('fuente repetida «%s»' % f['id'])
        FU[f.get('id')] = f
    usadas = set()
    def texto(etq, t):
        if not isinstance(t, str) or not t.strip(): m.append('%s: texto vacío' % etq); return
        if '\u2014' in t: m.append('%s: usa raya larga' % etq)
        if re.search(r',\s+y\s', t): m.append('%s: usa «, y» (regla de estilo del proyecto)' % etq)
    vistos = set()
    for s in D.get('sistemas', []):
        e = 'sistema %s' % s.get('id')
        if s.get('id') in vistos: m.append('%s: id repetido' % e)
        vistos.add(s.get('id'))
        for k in ('n', 'facil', 'tx', 'evol', 'quim', 'hist'): texto('%s «%s»' % (e, k), s.get(k))
        if 'deb' in s: texto('%s «deb»' % e, s['deb'])
        for c in s.get('cifras', []):
            if not (isinstance(c, list) and len(c) == 2): m.append('%s: cifra mal formada' % e); continue
            texto('%s cifra' % e, c[0]); texto('%s cifra' % e, c[1])
        for i in s.get('med', []):
            if i not in MED: m.append('%s: el hito de medicina «%s» no existe' % (e, i))
        for i in s.get('cien', []):
            if i not in CIE: m.append('%s: el hito de ciencia «%s» no existe' % (e, i))
        if not s.get('fu'): m.append('%s: sin fuentes' % e)
        for f in s.get('fu', []):
            usadas.add(f)
            if f not in FU: m.append('%s: la fuente «%s» no existe' % (e, f))
    for x in D.get('etapas', []):
        e = 'etapa %s' % x.get('id')
        if x.get('id') in vistos: m.append('%s: id repetido' % e)
        vistos.add(x.get('id'))
        for k in ('n', 'cuando', 'tx'): texto('%s «%s»' % (e, k), x.get(k))
        if 'nota' in x: texto('%s «nota»' % e, x['nota'])
        for h in x.get('hitos', []): texto('%s hito' % e, h)
        if not x.get('fu'): m.append('%s: sin fuentes' % e)
        for f in x.get('fu', []):
            usadas.add(f)
            if f not in FU: m.append('%s: la fuente «%s» no existe' % (e, f))
    for f in FU:
        if f not in usadas: m.append('fuente «%s» sin usar' % f)
    return m

if __name__ == '__main__':
    p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'datos', 'cuerpo.json')
    D = json.load(open(p, encoding='utf-8'))
    M = validar(D)
    for x in M: print('ERROR', p, x)
    if M: sys.exit(1)
    print('%s: datos válidos (%d sistemas, %d etapas, %d fuentes)' % (p, len(D['sistemas']), len(D['etapas']), len(D['fuentes'])))
