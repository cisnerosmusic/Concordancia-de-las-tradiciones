#!/usr/bin/env python3
"""Fechas coloniales de COLDAT para completar la potencia colonial del mapa político.

Lee COLDAT_dyads (Becker, Bastian, «Colonial Dates Dataset (COLDAT)», Harvard Dataverse,
doi:10.7910/DVN/T9SDEW, versión 3 del 21 de septiembre de 2023, CC0) y escribe
datos/moderno/coldat.json con las díadas país-potencia que tuvieron dominio colonial.
No se edita a mano: se regenera con una descarga nueva.

Uso: python3 scripts/moderno/coldat.py RUTA/COLDAT_dyads.csv
"""
import csv, json, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def n(v): return int(v) if v not in ('', 'NA') else None

def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    R = [r for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')) if r['col'] == '1']
    D = [{'pais': r['country'], 'potencia': r['colonizer'], 'inicio_max': n(r['colstart_max']), 'fin_max': n(r['colend_max']),
          'inicio_media': n(r['colstart_mean']), 'fin_media': n(r['colend_mean'])} for r in R]
    D.sort(key=lambda x: (x['pais'], x['potencia']))
    out = {'nota': 'Díadas país-potencia con dominio colonial europeo según COLDAT: para cada país actual, la potencia (belgium, britain, france, germany, italy, netherlands, portugal, spain) y los años de inicio y fin del dominio, en dos versiones: la más amplia que dan sus fuentes («_max») y la media de sus fuentes («_media»). Un país cuenta como colonia de una potencia si esta dominó al menos el 10 % de su superficie actual. Generado por scripts/moderno/coldat.py; no se edita a mano.',
           'fuente': {'autoria': 'Becker, Bastian', 'titulo': 'Colonial Dates Dataset (COLDAT)', 'editor': 'Harvard Dataverse', 'doi': '10.7910/DVN/T9SDEW', 'enlace': 'https://doi.org/10.7910/DVN/T9SDEW', 'version': '3 (21 de septiembre de 2023)', 'licencia': 'CC0 1.0'},
           'diadas': D}
    with open(os.path.join(RAIZ, 'datos', 'moderno', 'coldat.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
    print('coldat: %d díadas coloniales en %d países' % (len(D), len({x['pais'] for x in D})))

if __name__ == '__main__': main()
