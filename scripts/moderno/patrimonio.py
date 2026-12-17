#!/usr/bin/env python3
"""Lista del Patrimonio Mundial para la tabla de países de «El mundo moderno».

Lee la exportación JSON del conjunto de datos abiertos «World Heritage List» de la UNESCO
(https://data.unesco.org/explore/dataset/whc001/, CC BY-SA 4.0) y escribe datos/moderno/patrimonio.json
con lo que usa la tabla: número de inscripción, nombre oficial en español (y en inglés), países,
categoría, año de inscripción y si está en la Lista del Patrimonio Mundial en Peligro.
No se edita a mano: se regenera con una exportación nueva.

Uso: python3 scripts/moderno/patrimonio.py RUTA/whc001.json FECHA_DE_LOS_DATOS (AAAA-MM-DD)
"""
import json, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CAT = {'Cultural': 'cultural', 'Natural': 'natural', 'Mixed': 'mixto'}
# erratas tipográficas evidentes del nombre en español de la UNESCO, corregidas y marcadas con «corregido» (el original queda en «es_unesco»)
CORR = {732: ('ciudad,iglesia', 'ciudad, iglesia'), 819: ('Willemstad,centro', 'Willemstad, centro'),
        1008: ('caféen', 'café en'), 1550: ('Asmara:una', 'Asmara: una')}

def bien(v): return v not in (None, '', 'None')

def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    D = json.load(open(sys.argv[1], encoding='utf-8'))
    S = []
    for x in D:
        S.append({'id': int(x['id_no']), 'es': x['name_es'].strip() if bien(x['name_es']) else None, 'en': x['name_en'].strip(),
                  'paises': sorted(x['iso_codes'] or []), 'categoria': CAT[x['category']], 'inscrito': int(x['date_inscribed']),
                  'peligro': x['danger'] == 'true'})
    S.sort(key=lambda s: s['id'])
    for s in S:
        if s['id'] in CORR:
            a, b = CORR[s['id']]
            if a not in (s['es'] or ''): sys.exit('patrimonio.py: la corrección de %d ya no se aplica (¿la UNESCO la ha corregido?)' % s['id'])
            s['es_unesco'] = s['es']; s['es'] = s['es'].replace(a, b); s['corregido'] = True
    out = {'nota': 'Lista del Patrimonio Mundial según el conjunto de datos abiertos de la UNESCO («World Heritage List», CC BY-SA 4.0), con los nombres oficiales en español; '
                   'donde la UNESCO no da el nombre en español, «es» es nulo y se usa el inglés. «paises» lleva los códigos ISO 3166-1 de los Estados partes; '
                   '«corregido» marca las erratas tipográficas evidentes que el proyecto corrige en el nombre en español (falta de espacio, letras pegadas); el original va en «es_unesco». '
                   'Un sitio sin código es el que la UNESCO inscribe sin Estado parte (la Ciudad Vieja de Jerusalén y sus murallas, propuesta por Jordania). '
                   'Generado por scripts/moderno/patrimonio.py; no se edita a mano.',
           'fuente': {'autoria': 'UNESCO', 'titulo': 'World Heritage List (conjunto de datos abiertos whc001)', 'enlace': 'https://data.unesco.org/explore/dataset/whc001/', 'licencia': 'CC BY-SA 4.0', 'datos_al': sys.argv[2]},
           'sitios': S}
    with open(os.path.join(RAIZ, 'datos', 'moderno', 'patrimonio.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
    print('patrimonio: %d sitios (%d sin nombre en español)' % (len(S), sum(1 for s in S if not s['es'])))

if __name__ == '__main__': main()
