#!/usr/bin/env python3
"""Publica una versión nueva del Atlas: número y fecha en todos los sitios donde deben verse.

Uso: python3 scripts/version.py VERSION.json

VERSION.json (todas las claves de texto en español, sin raya larga ni «, y»):
  {
    "v": "1.0.5",                      versión nueva (la anterior se lee de README.md)
    "titulo": "…",                     título de la entrada en CHANGELOG.md
    "cambios": "- …\\n- …",             cuerpo de la entrada en CHANGELOG.md (markdown)
    "readme": "…",                     una línea para la lista de versiones del README
    "plan": "…",                       una línea para la tabla de docs/moderno/plan.md
    "li": "<li><strong>…</strong> (1.0.5): …</li>",   línea para la hoja de ruta de index.html ("" para ninguna)
    "extra": [["archivo", "texto exacto", "sustituto"], …]   opcional
  }

Actualiza: cabecera, pie y Biblioteca de index.html; «Hecho, de la X.Y.0 a la …» de la serie en curso;
la hoja de ruta de la portada (añade la línea tras la de la versión anterior); README (cabecera, cita y
lista); docs/moderno/plan.md; CHANGELOG.md. Usa la fecha de hoy. Después hay que ejecutar
«python3 scripts/comprobar.py --regenerar».
"""
import datetime, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
CORTO = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sept', 'oct', 'nov', 'dic']
MES = '(?:%s)' % '|'.join(MESES)
MC = '(?:%s)' % '|'.join(CORTO)


# estado de la obra que figura junto a la versión (desde la 5.1.0, «edición de referencia»; antes, «borrador en verificación»)
ESTADO = 'edición de referencia'
ALT = '(?:borrador en verificación|edición de referencia)'


def leer(p): return open(os.path.join(RAIZ, p), encoding='utf-8').read()
def escribir(p, s): open(os.path.join(RAIZ, p), 'w', encoding='utf-8').write(s)


def sub1(p, patron, nuevo, s=None):
    s = leer(p) if s is None else s
    s2, n = re.subn(patron, nuevo, s, count=1)
    if n != 1: sys.exit('No encuentro en %s: %s' % (p, patron))
    return s2


def main():
    if len(sys.argv) != 2: print(__doc__); return 2
    c = json.load(open(sys.argv[1], encoding='utf-8'))
    v = c['v']
    pv = re.search(r'\*\*Versión (\d+\.\d+\.\d+) · (?:borrador|edición de referencia)', leer('README.md')).group(1)
    if v == pv: sys.exit('La versión %s ya es la actual' % v)
    hoy = datetime.date.today()
    largo, corto = '%d de %s de %d' % (hoy.day, MESES[hoy.month - 1], hoy.year), '%d %s %d' % (hoy.day, CORTO[hoy.month - 1], hoy.year)
    e = re.escape(pv)
    s = sub1('atlas/index.html', r'<span class="ver">v%s · %s · \d+ %s \d{4}' % (e, ALT, MC), '<span class="ver">v%s · %s · %s' % (v, ESTADO, corto))
    s = sub1('atlas/index.html', r'libver">v%s' % e, 'libver">v%s' % v, s)
    s = sub1('atlas/index.html', r'v%s · %s del \d+ de %s de \d{4}' % (e, ALT, MES), 'v%s · %s del %s' % (v, ESTADO, largo), s)
    serie = lambda x: '.'.join(x.split('.')[:2])
    if serie(v) == serie(pv) or re.search(r'Hecho, de la \d+\.\d+\.0 a la %s\.' % e, s):  # la línea «Hecho» que termina en la versión anterior
        s = sub1('atlas/index.html', r'(Hecho, de la \d+\.\d+\.0 a la )%s\.' % e, r'\g<1>%s.' % v, s)
    if c.get('li'):
        m = re.search(r'<li><strong>[^<]*</strong> \(%s\)' % e, s)
        if not m:  # la versión anterior no tuvo línea propia: se busca la última línea de la serie en curso
            ms = list(re.finditer(r'<li><strong>[^<]*</strong> \(%s\.\d+\)' % re.escape(serie(pv)), s))
            m = ms[-1] if ms else None
        if not m: sys.exit('No encuentro en la hoja de ruta la línea de la versión %s' % pv)
        j = s.index('</li>', m.start()) + 5
        s = s[:j] + '\n' + c['li'] + s[j:]
    s = re.sub(r'/js/guia\.js(\?v=[0-9.]+)?"', '/js/guia.js?v=%s"' % v, s)  # que la sala no use una guía vieja en caché
    escribir('atlas/index.html', s)
    r = sub1('README.md', r'\*\*Versión %s · %s · \d+ de %s de \d{4}\*\*' % (e, ALT, MES), '**Versión %s · %s · %s**' % (v, ESTADO, largo))
    r = sub1('README.md', r'versión %s \((?:borrador|edición de referencia)\)' % e, 'versión %s (%s)' % (v, ESTADO), r)
    r = sub1('README.md', r'\n- %s: ' % e, '\n- %s: %s\n- %s: ' % (v, c['readme'].replace('\\', r'\\'), pv), r)
    escribir('README.md', r)
    p = sub1('docs/moderno/plan.md', r'Versión %s · \d+ de %s de \d{4}' % (e, MES), 'Versión %s · %s' % (v, largo))
    m = re.search(r'\n\| (\d+) \| %s \|[^\n]*' % e, p)
    if not m: sys.exit('No encuentro la fila %s en docs/moderno/plan.md' % pv)
    p = p[:m.end()] + '\n| %d | %s | %s |' % (int(m.group(1)) + 1, v, c['plan']) + p[m.end():]
    escribir('docs/moderno/plan.md', p)
    for arch, a, b in c.get('extra', []):
        t = leer(arch)
        if t.count(a) != 1: sys.exit('«extra»: el texto debe aparecer una vez en %s' % arch)
        escribir(arch, t.replace(a, b))
    # documentos que citan la versión actual (si el patrón no aparece, no se toca)
    h = leer('docs/hoja-de-ruta.md')
    h2 = re.sub(r'## Estado de las fases \(versión [0-9.]+, [^)]*\)', '## Estado de las fases (versión %s, %s)' % (v, largo), h, count=1)
    if h2 != h: escribir('docs/hoja-de-ruta.md', h2)
    r = leer('README.md')
    r2 = re.sub(r'Cifras contadas en los archivos de datos de la versión [0-9.]+ \([^)]*\)', 'Cifras contadas en los archivos de datos de la versión %s (%s)' % (v, largo), r, count=1)
    if r2 != r: escribir('README.md', r2)
    if os.path.exists(os.path.join(RAIZ, 'CITATION.cff')):
        cf = leer('CITATION.cff')
        cf = re.sub(r'(?m)^version: "[^"]*"', 'version: "%s"' % v, cf)
        cf = re.sub(r'(?m)^date-released: "[^"]*"', 'date-released: "%s"' % hoy.isoformat(), cf)
        escribir('CITATION.cff', cf)
    ch = leer('CHANGELOG.md')
    ch = ch.replace('# Registro de cambios\n\n', '# Registro de cambios\n\n## v%s · %s · %s\n\n%s\n\n' % (v, hoy.isoformat(), c['titulo'], c['cambios']), 1)
    escribir('CHANGELOG.md', ch)
    print('Versión %s (antes %s), %s. Ahora: python3 scripts/comprobar.py --regenerar' % (v, pv, largo))
    return 0


if __name__ == '__main__':
    sys.exit(main())
