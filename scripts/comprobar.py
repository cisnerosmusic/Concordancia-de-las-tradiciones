#!/usr/bin/env python3
"""Comprobación única del Atlas Comparado de las Culturas.

Un solo comando para cualquier persona o agente de IA (Claude, ChatGPT, Codex, Copilot, Cursor,
Gemini, Grok, Perplexity u otros) antes de proponer un cambio:

  python3 scripts/comprobar.py              comprueba todo sin modificar nada
  python3 scripts/comprobar.py --regenerar  regenera primero los archivos generados (si editaste datos de origen)
  python3 scripts/comprobar.py --estilo     lista además cada «, y» encontrado (aviso, no error)
  python3 scripts/comprobar.py --solo-estilo  solo la revisión de estilo
  python3 scripts/comprobar.py --navegador  añade la prueba del mapa en un navegador (requiere Playwright y un servidor en el puerto 8766)

Solo usa la biblioteca estándar de Python 3. Sale con código 1 si algo falla. Cada fallo va acompañado
de una pista en español llano para corregirlo. Las reglas están en AGENTS.md; el plan, en docs/hoja-de-ruta.md.
"""
import glob, os, re, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable or 'python3'
ARGS = set(sys.argv[1:])
RAYA = '\u2014'
COMA_Y = re.compile(r', y\b')

# Archivos que redactan el proyecto y sus colaboradores. La Biblioteca queda fuera: guarda textos
# de terceros tal como los publicaron sus editores; no se corrigen.
ESTILO = (['atlas/index.html', 'README.md', 'AGENTS.md', 'CONTRIBUTING.md', 'METODOLOGIA.md']
          + sorted(glob.glob(os.path.join(RAIZ, 'docs', '**', '*.md'), recursive=True))
          + sorted(glob.glob(os.path.join(RAIZ, 'datos', '**', '*.json'), recursive=True)))
# Generados a partir de otros archivos o copiados de fuentes externas sin traducir: se revisan en su origen.
NO_ESTILO = ('datos/externo/', 'datos/lenguas/habladas/', 'datos/moderno/fronteras/', 'datos/moderno/paises.json', 'datos/interlineal.json',
             'datos/figuras.json', 'datos/licencias.json', 'datos/moderno/patrimonio.json', 'datos/filas.csv')
# Las citas literales entre comillas latinas se respetan tal como las publicó su editor: no se miran.
CITA = re.compile(r'«[^«»]*»')

PASOS = [
    ('Integridad de los datos',
     [PY, 'scripts/datos/integridad.py'],
     'Referencias rotas, identificadores repetidos, fechas invertidas o un validador temático (lenguas, mundo moderno, '
     'matemáticas, dinero) que no pasa. Corrige el dato que indica el mensaje en su archivo de origen.'),
    ('Datos abiertos (datos/ y LICENCIAS.md)',
     [PY, 'scripts/datos/exportar.py', '--comprobar'],
     'Los archivos de datos/ o LICENCIAS.md no coinciden con su origen. No los edites a mano: ejecuta '
     '«python3 scripts/comprobar.py --regenerar». Las licencias se cambian en scripts/datos/licencias.py.'),
    ('Páginas web y archivos para buscadores',
     [PY, 'scripts/web/generar.py', '--comprobar'],
     'Las páginas generadas (fichas/, fuentes/, llms.txt, sitemap.xml…) no están al día. No las edites a mano: '
     'ejecuta «python3 scripts/comprobar.py --regenerar».'),
]
REGENERAR = [[PY, 'scripts/web/generar.py'], [PY, 'scripts/datos/exportar.py', '--raiz', '.'], [PY, 'scripts/web/generar.py'], [PY, 'scripts/auditoria.py', '--md', 'docs/revision-continua.md']]


def rel(p):
    return os.path.relpath(p if os.path.isabs(p) else os.path.join(RAIZ, p), RAIZ).replace(os.sep, '/')


def ejecutar(cmd):
    r = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def estilo():
    """La raya larga es un error; «, y» es un aviso (puede estar en una cita literal de otra obra)."""
    errores, avisos = [], []
    for p in ESTILO:
        r = rel(p)
        if r.startswith(NO_ESTILO) or not os.path.exists(os.path.join(RAIZ, r)): continue
        for n, linea in enumerate(open(os.path.join(RAIZ, r), encoding='utf-8'), 1):
            if RAYA in linea: errores.append('%s:%d: raya larga (U+2014). Sustitúyela por paréntesis, comas o dos puntos.' % (r, n))
            for m in COMA_Y.finditer(CITA.sub(lambda c: '«' + 'x' * (len(c.group(0)) - 2) + '»', linea)):
                avisos.append('%s:%d: «, y» en «…%s…»' % (r, n, linea[max(0, m.start() - 40):m.end() + 20].strip()))
    return errores, avisos


ESQUEMAS = [('docs/esquemas/tema-transversal.schema.json', ['datos/matematicas.json', 'datos/dinero.json', 'datos/musica.json', 'datos/arte.json', 'datos/arquitectura.json', 'datos/literatura.json', 'datos/ciencia.json', 'datos/tecnologia.json', 'datos/computacion.json', 'datos/programacion.json', 'datos/ia.json', 'datos/clima.json', 'datos/quimica.json', 'datos/estrellas.json', 'datos/poblaciones.json', 'datos/covid.json', 'datos/medicina.json']),
            ('docs/esquemas/ficha.schema.json', sorted(glob.glob(os.path.join(RAIZ, 'datos', 'fichas', '*.json')))),
            ('docs/esquemas/moderno.schema.json', ['datos/moderno/mundo.json']),
            ('docs/esquemas/curiosidad.schema.json', ['datos/curiosidad/humor.json']),
            ('docs/esquemas/lenguas.schema.json', ['datos/lenguas/catalogo.json'])]


def esquemas():
    """Comprueba que los esquemas publicados para agentes siguen describiendo los datos reales.
    Solo si está instalado el paquete jsonschema (opcional); los validadores del proyecto no lo necesitan."""
    try:
        import json, jsonschema
    except ImportError:
        return None
    err = []
    for sch, archivos in ESQUEMAS:
        V = jsonschema.Draft202012Validator(json.load(open(os.path.join(RAIZ, sch), encoding='utf-8')))
        for a in archivos:
            for e in V.iter_errors(json.load(open(os.path.join(RAIZ, a), encoding='utf-8'))):
                err.append('%s (%s): %s' % (rel(a), '/'.join(map(str, e.path)), e.message[:160]))
    return err


def main():
    fallos = 0
    print('Atlas Comparado de las Culturas: comprobación\n')
    if '--regenerar' in ARGS:
        print('· Regenerando los archivos generados…')
        for c in REGENERAR:
            rc, out = ejecutar(c)
            if rc:
                print('  FALLO al regenerar con «%s»:\n%s' % (' '.join(c[1:]), out)); return 1
        print('  hecho\n')
    if '--solo-estilo' not in ARGS:
        for nombre, cmd, pista in PASOS:
            rc, out = ejecutar(cmd)
            if rc:
                fallos += 1
                print('✗ %s\n%s\n  Pista: %s\n' % (nombre, '\n'.join('  ' + l for l in out.splitlines()[-30:]), pista))
            else:
                print('✓ %s' % nombre)
    if '--solo-estilo' not in ARGS:
        ex = esquemas()
        if ex is None:
            print('· Esquemas JSON: no comprobados (instala el paquete opcional jsonschema para hacerlo)')
        elif ex:
            fallos += 1
            print('✗ Esquemas JSON (docs/esquemas/): %d diferencias' % len(ex))
            for m in ex[:30]: print('  ' + m)
            print('  Pista: si el cambio de forma es intencionado, actualiza el esquema en docs/esquemas/ en el mismo cambio.')
        else:
            print('✓ Esquemas JSON (docs/esquemas/)')
    err, av = estilo()
    if err:
        fallos += 1
        print('✗ Estilo: %d raya(s) larga(s)' % len(err))
        for m in err[:50]: print('  ' + m)
    else:
        print('✓ Estilo: sin raya larga')
    if av:
        print('  Aviso: %d «, y» fuera de citas. No bloquea, pero en texto propio se reescribe.' % len(av))
        if '--estilo' in ARGS:
            for m in av: print('  ' + m)
        else:
            print('  Para verlos uno por uno: python3 scripts/comprobar.py --solo-estilo --estilo')
    if '--navegador' in ARGS:
        rc, out = ejecutar([PY, 'scripts/pruebas/mapa.py'])
        ok = rc == 0 and out.splitlines()[-1:] == ['0 fallos']
        if not ok:
            fallos += 1
            print('✗ Mapa en el navegador\n%s\n  Pista: necesita Playwright y «python3 -m http.server 8766» en la raíz.' % out[-2000:])
        else:
            print('✓ Mapa en el navegador')
    print('\n%s' % ('Todo correcto. Puedes proponer el cambio (pull request o issue).' if not fallos else
                    '%d comprobación(es) con fallos. Corrígelas antes de proponer el cambio.' % fallos))
    return 1 if fallos else 0


if __name__ == '__main__':
    sys.exit(main())
