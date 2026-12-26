#!/usr/bin/env python3
"""Fusiona una propuesta parcial (camino B de docs/agentes.md) con su archivo de origen.

Una propuesta trae solo las entradas nuevas, agrupadas por colección:
  {"hitos": [...], "vinculos": [...], "ramas": [...], "fuentes": [...]}      (matemáticas, dinero)
  {"elementos": [...], "fuentes": [...]}                                     (mundo moderno)

Uso:
  python3 scripts/fusionar.py PROPUESTA.json datos/matematicas.json             añade las entradas nuevas
  python3 scripts/fusionar.py PROPUESTA.json datos/matematicas.json --reemplazar  además sustituye las que ya existen con el mismo id
  python3 scripts/fusionar.py PROPUESTA.json datos/matematicas.json --probar     solo dice lo que haría

Cada entrada se identifica por su «id». Sin --reemplazar, un id que ya existe es un error: así no se pisa
nada por descuido. Las colecciones que el archivo no tiene también son un error. Después de fusionar,
ejecuta «python3 scripts/comprobar.py --regenerar»: la fusión no valida el contenido.
Se niega a escribir en la rama main: las propuestas se integran en una rama de trabajo y llegan a main
solo por un pull request que revisa el supervisor (docs/portero.md). --en-main lo permite, solo para el supervisor.
"""
import json, os, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fusionar(destino, propuesta, reemplazar=False):
    informe, errores = [], []
    for col, entradas in propuesta.items():
        if not isinstance(entradas, list):
            errores.append('«%s» debe ser una lista de entradas' % col); continue
        if col not in destino or not isinstance(destino[col], list):
            errores.append('el archivo no tiene la colección «%s»' % col); continue
        pos = {x.get('id'): i for i, x in enumerate(destino[col]) if isinstance(x, dict)}
        for x in entradas:
            i = x.get('id') if isinstance(x, dict) else None
            if not i:
                errores.append('%s: hay una entrada sin «id»' % col)
            elif i in pos and not reemplazar:
                errores.append('%s: el id «%s» ya existe (usa --reemplazar si quieres sustituirlo)' % (col, i))
            elif i in pos:
                destino[col][pos[i]] = x; informe.append('%s: sustituido «%s»' % (col, i))
            else:
                destino[col].append(x); pos[i] = len(destino[col]) - 1; informe.append('%s: añadido «%s»' % (col, i))
    return informe, errores


def main(a):
    if len(a) < 2:
        print(__doc__); return 2
    prop_p, dest_p = a[0], os.path.join(RAIZ, a[1]) if not os.path.isabs(a[1]) else a[1]
    propuesta = json.load(open(prop_p, encoding='utf-8'))
    destino = json.load(open(dest_p, encoding='utf-8'))
    informe, errores = fusionar(destino, propuesta, '--reemplazar' in a)
    for m in informe: print('· ' + m)
    for m in errores: print('ERROR ' + m)
    if errores:
        print('No se ha modificado nada.'); return 1
    if '--probar' in a:
        print('Prueba: no se ha modificado nada.'); return 0
    # la integración se hace siempre en una rama de trabajo, nunca en main: el supervisor revisa el PR antes de publicar
    try:
        rama = subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
    except OSError:
        rama = ''
    if rama in ('main', 'master') and '--en-main' not in a:
        print('ERROR estás en la rama «%s». Crea una rama de trabajo (git switch -c portero/AAAA-MM-DD) y fusiona allí.' % rama); return 1
    with open(dest_p, 'w', encoding='utf-8') as f:
        json.dump(destino, f, ensure_ascii=False, indent=1); f.write('\n')
    print('Hecho. Ahora: python3 scripts/comprobar.py --regenerar')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
