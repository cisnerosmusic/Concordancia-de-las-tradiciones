"""Cifras de hablantes de las lenguas del árbol, según Wikidata (CC0).

Glottolog no da número de hablantes. Wikidata sí, en la propiedad P1098
(«número de hablantes»), con calificadores de año (P585) y de alcance (P518:
lengua materna, segunda lengua, un país…) y, a veces, una referencia.

Uso:
  python3 scripts/lenguas/hablantes.py --descargar   # consulta Wikidata y guarda la copia cruda
  python3 scripts/lenguas/hablantes.py               # genera desde la última copia cruda

La copia cruda se guarda fuera del repositorio, en $ATLAS_EXT/wikidata
(por defecto ../ext/wikidata), con la fecha de la consulta en el nombre.

Regla para elegir una cifra por lengua (glottocode):
  1. Se descartan las declaraciones con rango «obsoleto», las que no son un
     número y las que se refieren a una parte (un país, la segunda lengua, el
     total con segunda lengua, la lengua extranjera).
  2. Entre las que quedan (lengua materna o sin especificar), gana la de rango
     «preferido»; después, la que dice expresamente «lengua materna»; después,
     la del año más reciente; después, la que tiene fuente.
  3. Aparte se guarda la cifra más reciente de segunda lengua, si la hay. No
     se suma a la primera.

  4. Un año posterior al de la consulta (una proyección) o anterior a 1500 (un
     error de carga) no cuenta como año: la cifra queda sin año y, si hay
     otra, se prefiere la otra.

También guarda los nombres en español que Wikidata da a esas lenguas (sin
«idioma» ni «lengua» delante y con mayúscula inicial), para mostrarlos en
lugar del nombre inglés de Glottolog. Solo para lenguas, no para ramas.

Salida: datos/lenguas/hablantes.json
  {"v":1, "consulta":"AAAA-MM-DD", "H":{glottocode:[n, año|null, l1, fuente, n2|null, año2|null]},
   "E":{glottocode:"nombre en español"}}
  l1 = 1 si Wikidata dice «lengua materna», 0 si no especifica.
"""
import glob, json, os, re, subprocess, sys, datetime, urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
EXT = os.environ.get('ATLAS_EXT', os.path.join(RAIZ, '..', 'ext'))
DIR = os.path.join(EXT, 'wikidata')
UA = 'AtlasComparadoBot/0.6 (https://concordancia.ernestocisneros.art; research)'
CONSULTA = '''SELECT ?item ?gc ?st ?n ?rank ?part ?partLabel ?time ?src ?srcLabel ?url WHERE {
 ?item wdt:P1394 ?gc; p:P1098 ?st. ?st ps:P1098 ?n; wikibase:rank ?rank.
 OPTIONAL{?st pq:P518 ?part} OPTIONAL{?st pq:P585 ?time}
 OPTIONAL{?st prov:wasDerivedFrom ?ref. OPTIONAL{?ref pr:P248 ?src} OPTIONAL{?ref pr:P854 ?url}}
 SERVICE wikibase:label { bd:serviceParam wikibase:language "es,en". }
}'''
L1 = {'Q36870'}            # lengua materna
L1B = {'Q1180545'}         # hablante nativo
L2 = {'Q125421'}           # segunda lengua
NOMBRES = 'SELECT ?gc ?l WHERE { ?item wdt:P1394 ?gc; rdfs:label ?l. FILTER(LANG(?l)="es") }'


def descargar():
    os.makedirs(DIR, exist_ok=True)
    hoy = datetime.date.today().isoformat()
    for nombre, q in (('crudo', CONSULTA), ('nombres', NOMBRES)):
        url = 'https://query.wikidata.org/sparql?' + urllib.parse.urlencode({'query': q})
        subprocess.run(['curl', '-sf', '-m', '280', '-o', os.path.join(DIR, '%s-%s.json' % (nombre, hoy)),
                        '-H', 'Accept: application/sparql-results+json', '-A', UA, url], check=True)
    return os.path.join(DIR, 'crudo-%s.json' % hoy)


def fuente(x):
    if x.get('srcLabel'):
        return x['srcLabel']['value']
    if x.get('url'):
        h = urllib.parse.urlparse(x['url']['value']).netloc
        return re.sub(r'^www\.', '', h)
    return ''


def main():
    crudo = descargar() if '--descargar' in sys.argv else (sorted(glob.glob(os.path.join(DIR, 'crudo-*.json'))) or [None])[-1]
    if not crudo:
        sys.exit('No hay copia de Wikidata en %s: ejecute con --descargar.' % DIR)
    fecha = re.search(r'crudo-(\d{4}-\d\d-\d\d)', crudo).group(1)
    filas = json.load(open(crudo, encoding='utf-8'))['results']['bindings']
    st = {}
    for x in filas:
        try:
            n = float(x['n']['value'])
        except ValueError:
            continue
        s = st.setdefault(x['st']['value'], {'gc': x['gc']['value'], 'n': n, 'partes': set(), 'fuente': '',
                                            'rango': x['rank']['value'].rsplit('#', 1)[1], 'año': None})
        if x.get('part'):
            s['partes'].add(x['part']['value'].rsplit('/', 1)[1])
        t = x.get('time', {}).get('value', '')
        if re.match(r'^\d{4}', t):
            a = int(t[:4])
            if a > int(fecha[:4]):
                s['futuro'] = True
            elif a >= 1500:
                s['año'] = a
        s['fuente'] = s['fuente'] or fuente(x)
    por = {}
    for s in st.values():
        if s['rango'] == 'DeprecatedRank':
            continue
        por.setdefault(s['gc'], []).append(s)
    H = {}
    for gc, ss in sorted(por.items()):
        uno = [s for s in ss if not s['partes'] or s['partes'] <= (L1 | L1B)]
        dos = [s for s in ss if s['partes'] and s['partes'] <= L2]
        if not uno:
            continue
        uno.sort(key=lambda s: (not s.get('futuro'), s['rango'] == 'PreferredRank', bool(s['partes']), s['año'] or 0, bool(s['fuente'])), reverse=True)
        a = uno[0]
        fila = [round(a['n']), a['año'], 1 if a['partes'] else 0, a['fuente'], None, None]
        if dos:
            dos.sort(key=lambda s: (not s.get('futuro'), s['año'] or 0, s['rango'] == 'PreferredRank'), reverse=True)
            fila[4], fila[5] = round(dos[0]['n']), dos[0]['año']
        H[gc] = fila
    arbol = json.load(open(os.path.join(RAIZ, 'datos', 'lenguas', 'arbol.json'), encoding='utf-8'))
    hojas = {x[0] for x in arbol['N'] if len(x) == 5}
    E = {}
    fn = os.path.join(DIR, 'nombres-%s.json' % fecha)
    if os.path.exists(fn):
        for x in sorted(json.load(open(fn, encoding='utf-8'))['results']['bindings'], key=lambda x: (x['gc']['value'], x['l']['value'])):
            gc, l = x['gc']['value'], x['l']['value'].strip()
            if gc not in hojas or gc in E:
                continue
            l = re.sub(r'^(idioma|lengua)\s+', '', l, flags=re.I)
            if not l or re.match(r'^(lenguas|dialecto)\b', l, re.I):
                continue
            E[gc] = l[0].upper() + l[1:]
    out = {'v': 1, 'fuente': 'Wikidata (CC0): propiedad P1098 y etiquetas en español, consulta del %s' % fecha, 'consulta': fecha, 'H': H, 'E': E}
    with open(os.path.join(RAIZ, 'datos', 'lenguas', 'hablantes.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    print('hablantes: %d glottocodes con cifra (%d con año, %d con fuente), %d nombres en español, copia del %s'
          % (len(H), sum(1 for v in H.values() if v[1]), sum(1 for v in H.values() if v[3]), len(E), fecha))


if __name__ == '__main__':
    main()
