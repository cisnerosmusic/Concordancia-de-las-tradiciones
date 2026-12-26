#!/usr/bin/env python3
"""Revisión continua: busca huecos, redundancias, posibles contradicciones y problemas de navegación.

No sustituye a los validadores (que rechazan errores); señala candidatos para que una persona los mire.
Uso: python3 scripts/auditoria.py [--md RUTA]   (por defecto escribe el informe en la salida estándar)
"""
import json, os, re, sys, glob, collections, unicodedata, html
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: json.load(open(os.path.join(RAIZ, *p), encoding='utf-8'))

def norm(s):
    s = unicodedata.normalize('NFKD', s.lower())
    return re.sub(r'[^a-z0-9 ]', ' ', ''.join(c for c in s if not unicodedata.combining(c)))

def palabras(s):
    return {w for w in norm(s).split() if len(w) > 3}

def main():
    out = []; p = out.append
    TEMAS = {'matematicas': J('datos', 'matematicas.json'), 'dinero': J('datos', 'dinero.json'), 'musica': J('datos', 'musica.json'), 'arte': J('datos', 'arte.json'), 'arquitectura': J('datos', 'arquitectura.json'), 'literatura': J('datos', 'literatura.json'), 'ciencia': J('datos', 'ciencia.json'), 'tecnologia': J('datos', 'tecnologia.json'), 'computacion': J('datos', 'computacion.json'), 'programacion': J('datos', 'programacion.json'), 'ia': J('datos', 'ia.json'), 'clima': J('datos', 'clima.json'), 'quimica': J('datos', 'quimica.json'), 'estrellas': J('datos', 'estrellas.json'), 'poblaciones': J('datos', 'poblaciones.json'), 'covid': J('datos', 'covid.json'), 'medicina': J('datos', 'medicina.json')}

    # 1. Navegación: anclas internas de la portada
    idx = open(os.path.join(RAIZ, 'atlas', 'index.html'), encoding='utf-8').read()
    ids = set(re.findall(r'\sid="([^"]+)"', idx)) | set(re.findall(r"id:'([\w-]+)'", idx))
    try:
        F = J('datos', 'figuras.json'); ids |= set(F) if isinstance(F, dict) else {x.get('id') for x in F}
    except (OSError, ValueError): pass
    rotas = sorted({a for a in re.findall(r'href="#([A-Za-z][\w-]*)"', idx) if a not in ids and not re.match(r'^lib-', a)})
    p('## Navegación\n')
    p('- Enlaces internos de la portada que no llevan a ningún id: %s' % (', '.join(rotas) if rotas else 'ninguno.'))
    # enlaces relativos de las páginas generadas
    faltan = []
    for f in glob.glob(os.path.join(RAIZ, '*', 'index.html')) + glob.glob(os.path.join(RAIZ, '*', '*', 'index.html')):
        base = os.path.dirname(f)
        txt = open(f, encoding='utf-8').read()
        mb = re.search(r'<base href="([^"]+)"', txt)  # la sala del atlas lleva <base href="../">: sus rutas parten de la raíz
        if mb: base = os.path.normpath(os.path.join(base, mb.group(1)))
        for u in re.findall(r'href="([^"]+)"', txt):
            u = u.split('#')[0].split('?')[0]
            if not u or re.match(r'^[a-z]+:', u) or u.startswith('/') or "'" in u or '${' in u: continue  # plantillas de JavaScript, no enlaces
            t = os.path.normpath(os.path.join(base, html.unescape(u)))
            if not (os.path.exists(t) or os.path.exists(os.path.join(t, 'index.html'))): faltan.append('%s → %s' % (os.path.relpath(f, RAIZ), u))
    faltan = sorted(set(faltan))
    p('- Enlaces relativos rotos en las páginas generadas: %s' % (len(faltan) if faltan else 'ninguno.'))
    for x in faltan[:30]: p('  - %s' % x)

    # 2. Huecos
    p('\n## Huecos\n')
    for n, D in TEMAS.items():
        en_rama = {h for r in D.get('ramas', []) for h in r.get('h', [])}
        sueltos = [h['id'] for h in D['hitos'] if h['id'] not in en_rama]
        p('- %s: hitos que no están en ninguna rama o forma: %s' % (n, ', '.join(sueltos) if sueltos else 'ninguno.'))
        en_v = {h for v in D['vinculos'] for h in v['h']}
        p('- %s: hitos sin vínculo (transmisión, paralelo o debate): %d de %d.' % (n, sum(h['id'] not in en_v for h in D['hitos']), len(D['hitos'])))
        eras = [('Antigüedad', -10**9, 499), ('Edad Media', 500, 1499), ('Época moderna', 1500, 1899), ('Siglos XX y XXI', 1900, 10**9)]
        tabla = collections.defaultdict(int)
        for h in D['hitos']:
            for e, a, b in eras:
                if a <= h['a'] <= b: tabla[(h['z'], e)] += 1
        vacias = ['%s/%s' % (z['id'], e) for z in D['zonas'] for e, _, _ in eras if tabla[(z['id'], e)] == 0]
        p('- %s: zonas y épocas sin ningún hito (%d): %s' % (n, len(vacias), ', '.join(vacias)))
        sin_p = [h['id'] for h in D['hitos'] if re.search(r'\b[A-Z][a-zé]+ [A-Z]', h['t']) and h['id'] not in {x for q in D.get('personas', []) for x in q['h']}]
    # lenguas sin uso fechado
    C = J('datos', 'lenguas', 'catalogo.json')
    usadas = {u['lengua'] for u in C['usos']}
    sin = [l['id'] for l in C['lenguas'] if l['nivel'] in ('lengua', 'variedad', 'aislada') and l['id'] not in usadas]
    p('- lenguas: lenguas o variedades sin ningún uso fechado (%d de %d): %s' % (len(sin), sum(l['nivel'] in ('lengua', 'variedad', 'aislada') for l in C['lenguas']), ', '.join(sin)))

    # 3. Redundancias
    p('\n## Redundancias\n')
    todos = [(n, h) for n, D in TEMAS.items() for h in D['hitos']]
    pares = []
    for i in range(len(todos)):
        for k in range(i + 1, len(todos)):
            (n1, a), (n2, b) = todos[i], todos[k]
            w1, w2 = palabras(a['t'] + ' ' + a['tx'][:200]), palabras(b['t'] + ' ' + b['tx'][:200])
            j = len(w1 & w2) / max(1, len(w1 | w2))
            if j >= .22 and abs(a['a'] - b['a']) <= 60: pares.append((j, '%s:%s' % (n1, a['id']), '%s:%s' % (n2, b['id'])))
    p('- Hitos que se parecen mucho (mismas palabras y fechas cercanas): %s' % ('ninguno.' if not pares else ''))
    _cz = {}
    for c in json.load(open(os.path.join(RAIZ, 'datos', 'cruces.json'), encoding='utf-8'))['cruces']:
        ks = {'%s:%s' % (d.get('k'), d.get('id')) for d in c.get('de', [])}
        for k1 in ks:
            for k2 in ks: _cz[(k1, k2)] = c['id']
    for j, x, y in sorted(pares, reverse=True)[:20]: p('  - %s y %s (%.2f)%s' % (x, y, j, ' · ya enlazados por el cruce «%s»' % _cz[(x, y)] if (x, y) in _cz else ''))
    for n, D in TEMAS.items():
        por_enlace = collections.defaultdict(list)
        for f in D['fuentes']:
            if f.get('enlace'): por_enlace[f['enlace']].append(f['id'])
        dup = [v for v in por_enlace.values() if len(v) > 1]
        p('- %s: fuentes repetidas con distinto id: %s' % (n, '; '.join(', '.join(v) for v in dup) if dup else 'ninguna.'))
    # mismas fuentes entre temas con id distinto
    m = {f['enlace']: f['id'] for f in TEMAS['matematicas']['fuentes'] if f.get('enlace')}
    cruz = ['%s / %s' % (m[f['enlace']], f['id']) for f in TEMAS['dinero']['fuentes'] if f.get('enlace') in m and m[f['enlace']] != f['id']]
    p('- Una misma fuente con id distinto en matemáticas y dinero: %s' % (', '.join(cruz) if cruz else 'ninguna.'))

    # 4. Posibles contradicciones: un mismo año o nombre con datos distintos
    p('\n## Posibles contradicciones\n')
    nombres = collections.defaultdict(set)
    for n, D in TEMAS.items():
        for h in D['hitos']:
            for nm, a, b in re.findall(r'([A-ZÁÉÍÓÚ][\w\-áéíóúāīūṭḍṣñ]+(?: [A-ZÁÉÍÓÚ][\w\-áéíóú]+)?) \((?:hacia )?(\d{3,4})[–-](\d{3,4})\)', h['tx']):
                nombres[nm].add((a, b, '%s:%s' % (n, h['id'])))
    hay = False
    for nm, v in sorted(nombres.items()):
        fechas = {(a, b) for a, b, _ in v}
        if len(fechas) > 1:
            hay = True; p('- %s aparece con fechas de vida distintas: %s' % (nm, '; '.join('%s–%s en %s' % x for x in sorted(v))))
    # una persona con años de vida («1567 a 1643») y un hito suyo fechado antes de nacer o mucho después de morir;
    # que los años de vida no aparezcan en los hitos no es una contradicción (nacer y morir no suelen ser hitos)
    def vida(c):
        if 'siglo' in c: return None
        t = re.findall(r'(\d{1,4})( a\. C\.)?', c)
        if len(t) != 2: return None
        if c.rstrip().endswith('a. C.') and c.count('a. C.') == 1: ys = [-int(x) for x, _ in t]
        else: ys = [-int(x) if bc else int(x) for x, bc in t]
        return (min(ys), max(ys))
    for n, D in TEMAS.items():
        H = {h['id']: h for h in D['hitos']}
        for q in D.get('personas', []):
            v = vida(q['cuando'])
            if not v: continue
            for i in q['h']:
                a = H[i]['a']; b = H[i].get('b', a)
                ape = q['n'].split()[-1]
                if ape in H[i].get('tx', '') or ape in H[i].get('t', ''): continue  # el hito cuenta lo que hizo esa persona (excavó, mejoró, tradujo…)
                if b < v[0] - 5 or a > v[1] + 60:
                    hay = True; p('- %s, ficha %s (%s): el hito %s está fechado en %s, fuera de su vida.' % (n, q['id'], q['cuando'], i, a))
    if not hay: p('- Ninguna detectada por las comprobaciones automáticas.')
    p('\n(Nota: estas comprobaciones solo señalan candidatos; la decisión es de una persona.)')
    texto = '\n'.join(out) + '\n'
    if '--md' in sys.argv:
        ruta = sys.argv[sys.argv.index('--md') + 1]
        open(ruta, 'w', encoding='utf-8').write('# Revisión continua: informe automático\n\nGenerado por `scripts/auditoria.py`; no se edita a mano.\n\n' + texto)
    else:
        sys.stdout.write(texto)

if __name__ == '__main__':
    main()
