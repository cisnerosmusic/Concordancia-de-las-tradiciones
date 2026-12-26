#!/usr/bin/env python3
"""Valida datos/curiosidad/humor.json (Fase V, «La curiosidad como puerta»).

Uso:  python3 scripts/curiosidad/validar.py [datos/curiosidad/humor.json]

Comprueba la forma de las estaciones, las fichas, los mecanismos y los chistes; que cada ficha lleve su
etiqueta (doc, hip, sat o fic) y sus puertas; que lo documentado y lo hipotético tengan fuentes; que la
ficción intencional solo viva en el Instituto de la estación 8 (única excepción a la regla 1, aprobada por
el autor); que los hitos enlazados existan y las reglas de estilo (ni raya larga ni «, y»).
No juzga el contenido: eso lo hace una persona.
"""
import json, os, re, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ETIQUETAS = {'doc': 'DOCUMENTADO', 'hip': 'HIPÓTESIS O DEBATE', 'sat': 'SÁTIRA', 'fic': 'FICCIÓN INTENCIONAL'}
PUERTAS = {'reir': 'Quiero reírme', 'entender': 'Quiero entender', 'experimentar': 'Quiero experimentar'}
ESTADOS = {'vigente': 'Vigente', 'modificada': 'Vigente con cambios', 'derogada': 'Derogada', 'historica': 'Histórica', 'no_verificada': 'No verificada', 'falsa': 'Falsa: nunca existió así'}
TIPOS = {'satira': 'Sátira', 'observacion': 'Observación', 'hipotesis': 'Hipótesis', 'principio': 'Regla de experiencia'}
HUM_PE = {'resuelta': 'Resuelta', 'discutida': 'Discutida', 'abierta': 'Abierta'}
NIVELES = {1: 'Humor cotidiano', 2: 'Humor cultural', 3: 'Humor especializado'}
TEMAS = ('matematicas', 'dinero', 'musica', 'arte', 'arquitectura', 'literatura', 'ciencia', 'tecnologia', 'computacion',
         'programacion', 'ia', 'clima', 'quimica', 'estrellas', 'poblaciones', 'medicina', 'covid')


def validar(D, raiz=RAIZ):
    m = []
    def jl(p): return json.load(open(os.path.join(raiz, p), encoding='utf-8'))
    def texto(etq, t):
        if not isinstance(t, str) or not t.strip(): m.append('%s: texto vacío' % etq); return
        if '\u2014' in t: m.append('%s: usa raya larga' % etq)
        if re.search(r',\s+y\s', t): m.append('%s: usa «, y» (regla de estilo del proyecto)' % etq)
    texto('nota', D.get('nota'))
    FU = {}
    for f in D.get('fuentes', []):
        for k in ('id', 'autoria', 'titulo', 'anio', 'enlace', 'licencia', 'consulta'):
            if k not in f: m.append('fuente %s: falta «%s»' % (f.get('id'), k))
        if f.get('id') in FU: m.append('fuente repetida «%s»' % f.get('id'))
        if not str(f.get('enlace', '')).startswith('https://'): m.append('fuente %s: el enlace debe empezar por https://' % f.get('id'))
        FU[f.get('id')] = f
    ES = {}
    for i, e in enumerate(D.get('estaciones', [])):
        x = 'estación %s' % e.get('id')
        if e.get('id') in ES: m.append('%s: id repetido' % x)
        ES[e.get('id')] = e
        if e.get('n') != i + 1: m.append('%s: el número debe ser %d' % (x, i + 1))
        for k in ('t', 'sub', 'q', 'tx', 'alt'): texto('%s «%s»' % (x, k), e.get(k))
        for suf in ('', '-p'):
            if not os.path.exists(os.path.join(raiz, 'img', 'secciones', 'humor', '%s%s.webp' % (e.get('img'), suf))): m.append('%s: falta la imagen img/secciones/humor/%s%s.webp' % (x, e.get('img'), suf))
        if e.get('estado') not in ('abierta', 'proxima'): m.append('%s: estado «%s» desconocido (abierta o proxima)' % (x, e.get('estado')))
    if len(ES) != 8: m.append('la fase tiene ocho estaciones; hay %d' % len(ES))
    HITOS = {}
    usadas, vistos = set(), set()
    for f in D.get('fichas', []):
        x = 'ficha %s' % f.get('id')
        if f.get('id') in vistos: m.append('%s: id repetido' % x)
        vistos.add(f.get('id'))
        if f.get('e') not in ES: m.append('%s: la estación «%s» no existe' % (x, f.get('e')))
        elif ES[f['e']]['estado'] != 'abierta': m.append('%s: su estación aún no está abierta' % x)
        if f.get('et') not in ETIQUETAS: m.append('%s: falta la etiqueta (doc, hip, sat o fic)' % x)
        if f.get('et') == 'fic' and not (f.get('e') == 'lab' and f.get('instituto') is True):
            m.append('%s: la ficción intencional solo puede vivir en el Instituto (estación lab, «instituto»: true)' % x)
        if f.get('instituto') and f.get('et') != 'fic': m.append('%s: lo que vive en el Instituto lleva la etiqueta fic' % x)
        p = f.get('p')
        if not p or not isinstance(p, list) or any(q not in PUERTAS for q in p): m.append('%s: puertas mal indicadas (reir, entender, experimentar)' % x)
        if f.get('nv') not in NIVELES: m.append('%s: nivel %r desconocido (1, 2 o 3)' % (x, f.get('nv')))
        for k in ('t', 'tx'): texto('%s «%s»' % (x, k), f.get(k))
        for k in ('no', 'prueba'):
            if k in f: texto('%s «%s»' % (x, k), f[k])
        if f.get('et') in ('doc', 'hip', 'sat') and not f.get('fu'): m.append('%s: lo documentado, lo hipotético y la sátira llevan fuentes' % x)
        L = f.get('ley')
        if f.get('e') == 'leyes' and not L: m.append('%s: las fichas de leyes llevan el bloque «ley»' % x)
        if L:
            for k in ('jur', 'norma', 'estado', 'comprobada', 'oficial'):
                if not L.get(k): m.append('%s: a «ley» le falta «%s»' % (x, k))
            if L.get('estado') not in ESTADOS: m.append('%s: estado de la ley «%s» desconocido' % (x, L.get('estado')))
            if L.get('estado') not in ('falsa', 'no_verificada') and not L.get('texto'): m.append('%s: una ley real lleva su texto original' % x)
            if L.get('oficial') not in f.get('fu', []): m.append('%s: la fuente oficial de la ley debe estar entre las fuentes de la ficha' % x)
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(L.get('comprobada', ''))): m.append('%s: fecha de comprobación mal escrita' % x)
            for k in ('jur', 'norma'): texto('%s ley «%s»' % (x, k), L.get(k))
            if f.get('juego'): texto('%s «juego»' % x, f['juego'])
        Rr = f.get('real')
        if f.get('e') == 'realidad' and not Rr: m.append('%s: las fichas de la estación 5 llevan el bloque «real»' % x)
        if Rr:
            if Rr.get('col') not in ('errores', 'inventos', 'descubrimientos', 'ig', 'anecdotas'): m.append('%s: colección «%s» desconocida' % (x, Rr.get('col')))
            for k in ('insolito', 'evidencia', 'disciplina', 'aprende'): texto('%s real «%s»' % (x, k), Rr.get(k))
        Au = f.get('aut')
        if f.get('e') == 'arte' and not Au: m.append('%s: las fichas de la estación 6 llevan el bloque «aut»' % x)
        if Au:
            for k in ('quien', 'cuando', 'aprende'): texto('%s aut «%s»' % (x, k), Au.get(k))
            if not Au.get('mec'): m.append('%s: di qué mecanismos usa' % x)
            for k in Au.get('mec', []):
                if k not in {mm['id'] for mm in D.get('mecanismos', [])}: m.append('%s: el mecanismo «%s» no existe' % (x, k))
        Pa = f.get('par')
        if f.get('e') == 'paradojas' and not Pa: m.append('%s: las fichas de la estación 7 llevan el bloque «par»' % x)
        if Pa:
            if Pa.get('tipo') not in ('logica', 'contradiccion', 'contraintuitivo', 'abierto'): m.append('%s: tipo de paradoja «%s» desconocido' % (x, Pa.get('tipo')))
            if Pa.get('estado') not in ('resuelta', 'discutida', 'abierta'): m.append('%s: estado «%s» desconocido' % (x, Pa.get('estado')))
            for k in ('plant', 'intuicion', 'expl'): texto('%s par «%s»' % (x, k), Pa.get(k))
        P = f.get('pseudo')
        if f.get('e') == 'murphy' and not P: m.append('%s: las fichas de leyes no oficiales llevan el bloque «pseudo»' % x)
        if P:
            for k in ('formula', 'origen'): texto('%s pseudo «%s»' % (x, k), P.get(k))
            if P.get('tipo') not in TIPOS: m.append('%s: tipo «%s» desconocido' % (x, P.get('tipo')))
            if not f.get('no'): m.append('%s: las leyes no oficiales dicen qué no demuestran' % x)
        if f.get('hist'):
            texto('%s «hist_t»' % x, f.get('hist_t'))
            for k, tt in enumerate(f['hist'] + f.get('ver', [])): texto('%s historia %d' % (x, k + 1), tt)
            if f.get('et') == 'fic' and not f.get('ver'): m.append('%s: una historia de ficción con sustancia dice qué es verdad en ella («ver»)' % x)
        for i in f.get('fu', []):
            usadas.add(i)
            if i not in FU: m.append('%s: la fuente «%s» no existe' % (x, i))
        for c in f.get('con', []):
            if not (isinstance(c, list) and len(c) == 2 and c[0] in TEMAS): m.append('%s: conexión mal formada %r' % (x, c)); continue
            if c[0] not in HITOS: HITOS[c[0]] = {h['id'] for h in jl('datos/%s.json' % c[0])['hitos']}
            if c[1] not in HITOS[c[0]]: m.append('%s: el hito «%s» de %s no existe' % (x, c[1], c[0]))
    ME = set()
    for k in D.get('mecanismos', []):
        if k.get('id') in ME: m.append('mecanismo %s: id repetido' % k.get('id'))
        ME.add(k.get('id'))
        texto('mecanismo %s' % k.get('id'), k.get('n')); texto('mecanismo %s' % k.get('id'), k.get('tx'))
    CH = set()
    for c in D.get('chistes', []):
        x = 'chiste %s' % c.get('id')
        if c.get('id') in CH: m.append('%s: id repetido' % x)
        CH.add(c.get('id'))
        if c.get('origen') not in ('popular', 'atlas'): m.append('%s: origen «%s» desconocido (popular o atlas)' % (x, c.get('origen')))
        pa = c.get('partes') or []
        if len(pa) < 2: m.append('%s: hacen falta al menos dos partes' % x)
        for t in pa: texto('%s parte' % x, t)
        if not (isinstance(c.get('giro'), int) and 0 < c['giro'] < len(pa)): m.append('%s: «giro» debe señalar una parte posterior a la primera' % x)
        if not c.get('mec'): m.append('%s: sin mecanismos' % x)
        for k in c.get('mec', []):
            if k not in ME: m.append('%s: el mecanismo «%s» no existe' % (x, k))
        texto('%s «lectura»' % x, c.get('lectura'))
    LE = D.get('lista_eeuu')
    if LE:
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(LE.get('comprobada', ''))): m.append('lista_eeuu: fecha de comprobación mal escrita')
        texto('lista_eeuu «nota»', LE.get('nota'))
        vi = set()
        for it in LE.get('items', []):
            x = 'lista_eeuu %s' % it.get('id')
            if it.get('id') in vi: m.append('%s: id repetido' % x)
            vi.add(it.get('id'))
            for k in ('jur', 'norma', 'x', 'fn'): texto('%s «%s»' % (x, k), it.get(k))
            if it.get('estado') not in ('vigente', 'modificada', 'derogada', 'resolucion', 'proyecto'): m.append('%s: estado «%s» desconocido' % (x, it.get('estado')))
            if not str(it.get('url', '')).startswith('https://'): m.append('%s: el enlace debe empezar por https://' % x)
        if len(vi) < 30: m.append('lista_eeuu: el autor pidió al menos 30 leyes; hay %d' % len(vi))
    LP = D.get('lista_paradojas')
    if LP:
        texto('lista_paradojas «nota»', LP.get('nota'))
        ESCU = {e['id'] for e in jl('datos/pensamiento.json')['escuelas']}
        vp = set()
        for it in LP.get('items', []):
            x = 'paradoja %s' % it.get('id')
            if it.get('id') in vp: m.append('%s: id repetido' % x)
            vp.add(it.get('id'))
            for k in ('n', 'q', 'des', 'aut', 'fecha'): texto('%s «%s»' % (x, k), it.get(k))
            if it.get('estado') not in HUM_PE: m.append('%s: estado «%s» desconocido' % (x, it.get('estado')))
            if not (it.get('esc') or it.get('ctx') or it.get('sinesc')): m.append('%s: di su escuela, su contexto o que no surge de una escuela' % x)
            if it.get('sinesc'): texto('%s «sinesc»' % x, it['sinesc'])
            for k in it.get('esc', []) + it.get('ctx', []):
                if k not in ESCU: m.append('%s: la escuela «%s» no existe en datos/pensamiento.json' % (x, k))
            for c in it.get('con', []):
                if not (isinstance(c, list) and len(c) == 2 and c[0] in TEMAS): m.append('%s: conexión mal formada %r' % (x, c)); continue
                if c[0] not in HITOS: HITOS[c[0]] = {h['id'] for h in jl('datos/%s.json' % c[0])['hitos']}
                if c[1] not in HITOS[c[0]]: m.append('%s: el hito «%s» de %s no existe' % (x, c[1], c[0]))
            for e2 in it.get('enl', []):
                texto('%s enlace' % x, e2[0])
                if not os.path.exists(os.path.join(raiz, e2[1].split('#')[0], 'index.html')): m.append('%s: la página «%s» no existe' % (x, e2[1]))
            if not it.get('fu'): m.append('%s: sin fuentes' % x)
            for i in it.get('fu', []):
                usadas.add(i)
                if i not in FU: m.append('%s: la fuente «%s» no existe' % (x, i))
    LC = D.get('lecturas')
    if LC:
        texto('lecturas «nota»', LC.get('nota'))
        for it in LC.get('items', []):
            x = 'lectura %s' % it.get('titulo')
            for k in ('autor', 'titulo', 'por'): texto('%s «%s»' % (x, k), it.get(k))
            if not isinstance(it.get('anio'), int): m.append('%s: año mal escrito' % x)
            if not str(it.get('url', '')).startswith('https://'): m.append('%s: el enlace debe empezar por https://' % x)
    for i in FU:
        if i not in usadas: m.append('fuente «%s» sin usar' % i)
    pi = os.path.join(raiz, 'datos', 'curiosidad', 'instituto.md')
    if os.path.exists(pi):
        ti = open(pi, encoding='utf-8').read()
        if not ti.startswith('# '): m.append('instituto.md: debe empezar por el título («# …»)')
        for n, l in enumerate(ti.split('\n'), 1):
            if l.strip(): texto('instituto.md, línea %d' % n, l)
    return m


if __name__ == '__main__':
    p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'datos', 'curiosidad', 'humor.json')
    D = json.load(open(p, encoding='utf-8'))
    M = validar(D)
    for x in M: print('ERROR', p, x)
    if M: sys.exit(1)
    print('%s: datos válidos (%d estaciones, %d fichas, %d chistes, %d fuentes)' % (p, len(D['estaciones']), len(D['fichas']), len(D['chistes']), len(D['fuentes'])))
