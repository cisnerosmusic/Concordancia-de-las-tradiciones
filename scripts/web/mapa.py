"""Mapa «El mundo en el tiempo» (/mapa/): datos y página.

Lo llama scripts/web/generar.py en cada versión. Todo lo que es del atlas se toma de datos/ (los hitos y rutas del mapa,
los territorios, las religiones, las escrituras, las lenguas, los capítulos y temas transversales, el mundo moderno y los cruces):
cuando algo entra en el atlas, entra en el mapa sin tocar nada aquí. Las capas externas vienen de datos/externo/
(véase datos/externo/LEEME.md) y se copian en mapa/d/ con el formato que dibuja la página, para cargarlas solo cuando se encienden.
La página sale de la plantilla scripts/web/mapa.html.
"""
import json, os, re, sys

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TEMAS = [  # capítulos e historias con hitos: (archivo, nombre de la capa, color, página)
    ('poblaciones', 'Los caminos de las poblaciones', '#e0a36a', 'poblaciones'),
    ('musica', 'Historia de la música', '#e49acf', 'musica'),
    ('arte', 'Historia del arte', '#f08a7e', 'arte'),
    ('arquitectura', 'Historia de la arquitectura', '#d9b48a', 'arquitectura'),
    ('literatura', 'Historia de la literatura', '#c9a0dc', 'literatura'),
    ('matematicas', 'Historia de las matemáticas', '#9fc5f8', 'matematicas'),
    ('dinero', 'Historia del dinero', '#e6c86e', 'dinero'),
    ('ciencia', 'Historia de las ciencias', '#8fd3c7', 'ciencia'),
    ('clima', 'El clima y la Tierra', '#7abde1', 'clima'),
    ('quimica', 'La química y los elementos', '#b9e07a', 'quimica'),
    ('estrellas', 'Las estrellas y el origen de los átomos', '#c9c2ff', 'estrellas'),
    ('medicina', 'Historia de la medicina', '#ff9fb0', 'medicina'),
    ('tecnologia', 'Historia de la tecnología', '#ed9e69', 'tecnologia'),
    ('computacion', 'Historia de la computación', '#7fd1e8', 'computacion'),
    ('programacion', 'Los lenguajes de programación', '#a7b8ff', 'programacion'),
    ('ia', 'Historia de la inteligencia artificial', '#ffd27a', 'ia'),
]
GLOBALES = {'poblaciones'}  # capítulos de escala continental: se ven también en la vista del mundo
ETIPO = {  # tipo de los hitos del mapa del atlas -> capa
    'religion': 'religion', 'guerra': 'guerras', 'texto': 'textos', 'pueblo': 'pueblos', 'politica': 'poder',
    'ciudad': 'ciudades', 'yac': 'ciudades', 'tecnica': 'tecnica', 'industria': 'tecnica', 'catastrofe': 'catastrofes'}
RTIPO = {'mig': 'migraciones', 'viaje': 'migraciones', 'dep': 'migraciones', 'camp': 'campanas', 'dif': 'difusion'}

# Capas: id, nombre, color, símbolo, categoría, nota, por defecto, difusa (bordes imprecisos: se dibuja con degradado), archivo externo
CAPAS = [
    ['politica', 'Fronteras políticas', '#ccb680', 'area', 'Geografía humana', 'Hoy: Natural Earth, con las fronteras de su versión publicada (el atlas las fecha en 2011). Desde 1783: fronteras de historical-basemaps. Antes: cortes de Cliopatria. Entre dos cortes, el mapa funde uno con otro.', 1, 0, None],
    ['territorios', 'Pueblos y reinos del atlas', '#d8c58e', 'area', 'Geografía humana', 'Contornos aproximados de los pueblos y reinos del mapa del atlas.', 0, 0, None],
    ['religiones_hoy', 'Religiones hoy, por país', '#b79be8', 'area', 'Geografía humana', 'Religión mayoritaria de cada país según el World Factbook; el degradado recuerda que la religión no se detiene en la frontera. No muestra las minorías.', 0, 1, None],
    ['religiones_areas', 'Religiones en la historia · áreas', '#a893e6', 'area', 'Geografía humana', 'Áreas aproximadas del atlas; bordes difusos porque las creencias se mezclan.', 0, 1, None],
    ['religion', 'Religiones · hitos', '#c6a4e5', 'point', 'Geografía humana', 'Hitos documentados, discutidos o tradicionales.', 0, 0, None],
    ['lenguas_areas', 'Familias de lenguas · áreas', '#60bb96', 'area', 'Geografía humana', 'Glottography: áreas de familias, no fronteras exclusivas. Con el tiempo cambian los cortes disponibles.', 0, 1, 'glottography'],
    ['lenguas_contacto', 'Lenguas al contacto europeo', '#7bba98', 'area', 'Geografía humana', 'Asher y Moseley (2007): referencia de fechas variables por región; no cambia con el año.', 0, 1, 'contacto'],
    ['lenguas', 'Lenguas habladas · Glottolog', '#6dc8a5', 'point', 'Geografía humana', 'Un punto de referencia por lengua (Glottolog 5.4); no un área ni un censo.', 0, 0, 'glottolog'],
    ['lenguas_peligro', 'Lenguas en peligro · Glottolog', '#f2a65a', 'point', 'Geografía humana', 'Lenguas habladas hoy con su grado de peligro según Glottolog (escala AES): cuanto más rojo, más cerca de perderse.', 0, 0, 'glottolog'],
    ['lenguas_extintas', 'Lenguas extintas · Glottolog', '#a99f94', 'point', 'Geografía humana', 'Lenguas que ya nadie habla, con el año de su extinción cuando Glottolog lo da: antes de ese año el punto es lleno; después, un anillo.', 0, 0, 'glottolog'],
    ['lenguas_usos', 'Lenguas en la historia', '#8fe0c0', 'point', 'Geografía humana', 'Usos históricos de las lenguas del catálogo del atlas y muestras de IE-CoR.', 0, 0, 'iecor'],
    ['escrituras', 'Sistemas de escritura', '#e4ba70', 'area', 'Geografía humana', 'Áreas aproximadas de uso de cada escritura.', 0, 1, None],
    ['pueblos', 'Pueblos y culturas · hitos', '#d9a77a', 'point', 'Geografía humana', 'Hitos del mapa del atlas.', 0, 0, None],
    ['sociedades', 'Sociedades del Atlas Etnográfico', '#c7a26b', 'point', 'Geografía humana', 'D-PLACE: 1.291 sociedades descritas por la etnografía, cada una en su año focal (sobre todo entre 1850 y 1950). El color puede mostrar el modo de vida, el tipo de asentamiento, la organización política o la creencia en un dios supremo.', 0, 0, 'dplace'],
    ['binford', 'Cazadores-recolectores de Binford', '#e9d27a', 'point', 'Geografía humana', 'D-PLACE: 339 pueblos cazadores-recolectores descritos por Lewis Binford (2001), cada uno en su año focal.', 0, 0, 'dplace'],
    ['sccs', 'Muestra intercultural estándar', '#c3b2f0', 'point', 'Geografía humana', 'D-PLACE: las 186 sociedades que Murdock y White (1969) eligieron para comparar culturas sin repetir vecinas.', 0, 0, 'dplace'],
    ['wnai', 'Pueblos del oeste de Norteamérica', '#9ad1b5', 'point', 'Geografía humana', 'D-PLACE: 172 pueblos indígenas del oeste de Norteamérica según Jorgensen (1980).', 0, 0, 'dplace'],
    ['ch_gobernantes', 'Gobernantes por provincia · Chronas', '#d6b36a', 'area', 'Geografía humana', 'Chronas: quién gobernaba cada provincia, un corte cada 50 años de 2000 a. C. a 2000. Datos de la comunidad, derivados de Wikipedia: revísalos con las fuentes.', 0, 0, 'chronas'],
    ['ch_culturas', 'Culturas por provincia · Chronas', '#8fc79a', 'area', 'Geografía humana', 'Chronas: la cultura de cada provincia en cada corte; bordes difusos porque las culturas se mezclan.', 0, 1, 'chronas'],
    ['ch_religiones', 'Religiones por provincia · Chronas', '#b79be8', 'area', 'Geografía humana', 'Chronas: la religión principal de cada provincia en cada corte; bordes difusos. Es una simplificación: en casi todas partes convivían varias.', 0, 1, 'chronas'],
    ['migraciones', 'Migraciones y viajes', '#e4ae68', 'route', 'Geografía humana', 'Rutas del atlas: crecen a medida que avanza el tiempo.', 0, 0, None],
    ['exploraciones', 'Viajes de Colón y conquista de América', '#ff9d5c', 'route', 'Geografía humana', 'Los cuatro viajes de Colón (1492–1504) y las primeras expediciones españolas y portuguesas por América, hasta 1543: cada ruta crece entre sus fechas; las etapas llevan su fecha en la ficha. Discontinua: recorrido aproximado o discutido.', 0, 0, None],
    ['recorridos', 'Grandes recorridos', '#f2c47c', 'route', 'Geografía humana', 'Los relatos del mapa del atlas (Homo sapiens, el Pacífico, América, el bantú, el budismo, el islam…), paso a paso.', 0, 0, None],
    ['refugiados', 'Refugiados y asilo · ACNUR', '#ff8f6b', 'route', 'Geografía humana', 'Corredores mayores de refugiados y solicitantes de asilo, de 1990 a 2024, animados del país de origen (anillo) al de destino (punto lleno). El grosor y el número de puntos en movimiento crecen con las personas; los mayores llevan su cifra. Entre dos años con dato, el mapa interpola.', 0, 0, 'acnur'],
    ['migrantes', 'Población nacida en otro país', '#e89f6a', 'area', 'Geografía humana', 'Porcentaje de la población de cada país nacida en el extranjero (estimaciones de la ONU, vía Banco Mundial), cada cinco años de 1990 a 2024; entre dos años el color cambia de forma gradual. Antes de 1990 no hay datos.', 0, 0, 'bm'],
    ['ciudades', 'Ciudades y yacimientos', '#e1c0a5', 'point', 'Civilización y conocimiento', 'Del mapa del atlas.', 0, 0, None],
    ['pleiades', 'Lugares antiguos · Pleiades', '#dbba91', 'point', 'Civilización y conocimiento', 'Lugares del mundo antiguo, sobre todo del Mediterráneo y Oriente Próximo: así es la cobertura de la fuente.', 0, 0, 'pleiades'],
    ['radiocarbono', 'Dataciones por radiocarbono', '#bb906d', 'point', 'Civilización y conocimiento', 'PEOPLE 3000 (p3k14c): número de dataciones por celda de 2 grados en la época elegida; mide la investigación, no la población.', 0, 0, 'radiocarbono'],
    ['textos', 'Textos y escrituras · hitos', '#f0d28c', 'point', 'Civilización y conocimiento', 'Del mapa del atlas.', 0, 0, None],
    ['tecnica', 'Técnica e industria · hitos', '#ed9e69', 'point', 'Civilización y conocimiento', 'Del mapa del atlas.', 0, 0, None],
    ['difusion', 'Difusión de técnicas y lenguas', '#68d5bc', 'route', 'Civilización y conocimiento', 'Cómo viajan las técnicas y las lenguas. Técnicas (agricultura, metalurgia, la rueda y el caballo, papel e imprenta, la industria): cada lugar aparece en su fecha y se queda, porque la técnica no desaparece; anillo doble, origen documentado; punto, transmisión, con una línea del origen que crece hasta su fecha; anillo discontinuo, invención paralela sin contacto probado, que no se une a nada. Lenguas: las expansiones bantú, austronesia, tupí-guaraní, númica y de los alfareros emparentados con los arawak, que también están en «Migraciones»; si las dos capas están encendidas, se dibujan una sola vez.', 0, 0, None],
    ['hilos', 'Temas del mapa', '#fff2a3', 'point', 'Civilización y conocimiento', 'El diluvio, la creación, el Sol, los orishas…: cada lugar del tema aparece en su fecha. Anillo doble: origen documentado; punto: transmisión, con una línea del origen que crece cuando la transmisión llega a su destino; anillo discontinuo: paralelo sin contacto probado, que no se une a nada.', 0, 0, None],
    ['centros', 'Centros del conocimiento', '#fff7c4', 'point', 'Civilización y conocimiento', 'Selección con su fuente.', 0, 0, None],
    ['cruces', 'Cruces entre disciplinas', '#ffffff', 'route', 'Civilización y conocimiento', 'Los hitos de capítulos distintos que el atlas une en un cruce, en orden cronológico: cada tramo aparece cuando existe el hito más reciente y se apaga después. Continua: transmisión; discontinua: paralelo, debate o contexto común, que no son influencia.', 0, 0, None],
] + [['t_' + t, n, c, 'point', 'Las historias', 'Hitos del capítulo; los que el texto no sitúa en un lugar concreto aparecen como región aproximada.', 0, 0, None] for t, n, c, _ in TEMAS] + [
    ['comercio_hist', 'Rutas de comercio históricas', '#ddc9a2', 'route', 'Comercio', 'Corredores esquemáticos.', 0, 0, None],
    ['maritimas', 'Rutas marítimas actuales', '#86b7d6', 'route', 'Comercio', 'Benden (2022), a partir del mapa de los océanos de la CIA (2012). Más grueso: más tráfico.', 0, 0, 'maritimas'],
    ['cables', 'Cables submarinos de internet · OpenStreetMap', '#6fe0d0', 'route', 'Comercio', 'Cables submarinos de telecomunicaciones cartografiados en OpenStreetMap: unos 1.400 tramos, siete de cada diez en aguas europeas. Faltan muchos cables, sobre todo en Asia oriental, África y los grandes océanos: el vacío es de la cartografía abierta, no del fondo del mar (el trazado completo solo lo publica TeleGeography, con licencia de pago).', 0, 0, 'cables'],
    ['comercio', 'Comercio entre grandes economías', '#f2b84b', 'route', 'Comercio', 'Exportaciones de bienes mayores de 15.000 millones de dólares (UN Comtrade): 2000, 2010 y 2023, interpolados.', 0, 0, 'comercio'],
    ['apertura', 'Comercio en % del PIB', '#d6a95f', 'area', 'Comercio', 'Exportaciones más importaciones sobre el PIB de cada país (Banco Mundial), de 1960 a hoy.', 0, 0, 'bm'],
    ['poder', 'Poder y política · hitos', '#c78970', 'point', 'Guerras, poder y mundo moderno', 'Del mapa del atlas.', 0, 0, None],
    ['guerras', 'Guerras y campañas', '#b997ae', 'point', 'Guerras, poder y mundo moderno', 'Batallas y campañas del atlas.', 0, 0, None],
    ['campanas', 'Campañas militares', '#c98fb0', 'route', 'Guerras, poder y mundo moderno', 'Rutas de las campañas del atlas: crecen a medida que avanza el tiempo.', 0, 0, None],
    ['moderno', 'El mundo moderno', '#83adc5', 'point', 'Guerras, poder y mundo moderno', 'Hechos del capítulo «El mundo moderno», de la Revolución industrial a hoy.', 0, 0, None],
    ['independencias', 'Independencias y fechas nacionales', '#e8c547', 'point', 'Guerras, poder y mundo moderno', 'Del World Factbook, en la capital.', 0, 0, None],
    ['estados', 'Estados desaparecidos', '#b4a098', 'point', 'Guerras, poder y mundo moderno', 'Capital de referencia de cada estado.', 0, 0, None],
    ['clima', 'Clima: hielos, Sahara verde y costas', '#7abde1', 'area', 'La Tierra', 'Contornos esquemáticos: los hielos crecen y se retiran, el Sahara reverdece y se seca de forma gradual, el mar sube y baja.', 0, 1, None],
    ['catastrofes', 'Catástrofes del atlas', '#e07a5f', 'point', 'La Tierra', 'Erupciones, terremotos y otras catástrofes contadas en el mapa del atlas.', 0, 0, None],
    ['terremotos', 'Terremotos · NOAA', '#e8a04f', 'point', 'La Tierra', 'Terremotos significativos de 2150 a. C. a hoy (NOAA): con víctimas, daños graves, magnitud 7,5 o más, o que causaron un tsunami. De lejos, solo los mayores; de cerca, todos. Los registros antiguos se concentran donde había escritura y archivos.', 0, 0, 'noaa'],
    ['volcanes', 'Erupciones volcánicas · NOAA', '#e0603f', 'point', 'La Tierra', 'Erupciones significativas de 4360 a. C. a hoy (NOAA): con víctimas, daños o efectos lejanos. Tamaño según el índice de explosividad (VEI).', 0, 0, 'noaa'],
    ['tsunamis', 'Tsunamis · NOAA', '#5fb0e0', 'point', 'La Tierra', 'Tsunamis históricos de 2000 a. C. a hoy (NOAA), con su causa y su grado de certeza.', 0, 0, 'noaa'],
]


def _j(nombre):
    return json.load(open(os.path.join(RAIZ, nombre), encoding='utf-8'))


def _corta(t, n=420):
    t = re.sub(r'\s+', ' ', t or '').strip()
    if len(t) <= n: return t
    c = t[:n]; k = max(c.rfind('. '), c.rfind('; '))
    return (c[:k + 1] if k > n * .45 else c.rsplit(' ', 1)[0] + '…')


def _anio(v):
    if v is None or v == '': return None
    if isinstance(v, (int, float)): return int(v)
    m = re.match(r'^(-?\d+)', str(v))
    return int(m.group(1)) if m else None


def construir(VERSION, FECHA):
    """Devuelve {ruta: contenido} para mapa/index.html y mapa/d/*.json."""
    out = {}
    M = _j('datos/mapa.json')
    items = []
    epos = {}
    rpos = {}
    edat = {}
    rini = {}
    etit = {}
    edes = {}
    # Hitos del mapa del atlas
    for e in M['E']:
        i, a, b, t, ti, lon, lat, c, d = e[:9]
        lk = [[n, '/atlas/' + u if u.startswith('#') else u] for n, u in (e[9] if len(e) > 9 else [])]
        items.append({'i': 'e-' + i, 'l': ETIPO.get(ti, 'poder'), 't': t, 'a': a, 'b': b, 'x': lon, 'y': lat, 'c': c, 'd': d, 's': lk, 'u': '/atlas/#mundo?a=%d&s=%s' % (a, i), 'n': 2})
        epos[i] = (lon, lat)
        edat[i] = a
        etit[i] = t
        edes[i] = d
    # Rutas
    EXPL = set(M.get('EX', []))
    for r in M['R']:
        i, a, b, t, ti, c, pts, d = r[:8]
        lk = [[n, '/atlas/' + u if u.startswith('#') else u] for n, u in (r[8] if len(r) > 8 else [])]
        if i in EXPL and any(len(p) > 2 and p[2] for p in pts): d = (d + ' ' if d else '') + 'Etapas: ' + ' → '.join(p[2] for p in pts if len(p) > 2 and p[2]) + '.'
        items.append({'i': 'r-' + i, 'l': 'exploraciones' if i in EXPL else RTIPO.get(ti, 'migraciones'), 't': t, 'a': a, 'b': b, 'r': [[p[0], p[1]] for p in pts], 'c': c, 'd': d, 's': lk, 'u': '/atlas/#mundo?a=%d&s=%s' % (a, i), 'n': 1})
        rpos[i] = (pts[-1][0], pts[-1][1])
        edat.setdefault(i, a)
        etit.setdefault(i, t)
        edes.setdefault(i, d)
        rini[i] = (pts[0][0], pts[0][1])
    # Pueblos y reinos (contornos)
    for z in M['Z']:
        i, t, a, b, lon, lat, path = z[:7]
        items.append({'i': 'z-' + i, 'l': 'territorios', 't': t, 'a': a, 'b': b, 'p': path, 'c': z[9], 'd': z[10], 'g': z[8], 'x': lon, 'y': lat, 'n': 1, 'u': '/atlas/#mundo?a=%d&s=%s' % (a, i)})
    # Grandes recorridos: cada paso apunta a un hito o a una ruta
    for n in M['N']:
        pasos = []
        for y, ref, tx in n[2]:
            p = epos.get(ref) or rpos.get(ref)
            if p: pasos.append([p[0], p[1], y, tx])
        if len(pasos) > 1:
            items.append({'i': 'n-' + n[0], 'l': 'recorridos', 't': n[1], 'a': pasos[0][2], 'b': pasos[-1][2], 'r': [[p[0], p[1]] for p in pasos], 'k': [p[2] for p in pasos], 'pasos': [p[3] for p in pasos], 'c': 'i', 'd': 'Relato del mapa del atlas en %d pasos.' % len(pasos), 'u': '/atlas/#mundo', 'n': 1})
    # Temas del mapa: los lugares de cada tema aparecen en su fecha, marcados por su papel (origen, transmisión, paralelo).
    # Solo se traza línea del origen a cada transmisión, entre sus dos fechas: un paralelo no se une a nada (regla 2).
    ROL = {'o': 'origen documentado', 't': 'transmisión desde el origen', 'p': 'paralelo sin contacto probado', '': 'lugar del mismo tema, sin una transmisión establecida desde el origen'}
    for t in M['T']:
        capa = 'difusion' if t[1] == 'tec' else 'hilos'  # las técnicas van a «Difusión de técnicas y lenguas»
        # cada miembro es [hito, papel] o [hito, papel, año en este tema] (p. ej., Gilgamesh entra en el diluvio con la versión estándar)
        fijo = {m[0]: (m[3] if len(m) > 3 else None) for m in t[5] if len(m) > 2}  # [hito, papel, año, nombre en este tema]
        els = [(m[0], m[1], epos.get(m[0]) or rpos.get(m[0]), m[2] if len(m) > 2 else edat.get(m[0])) for m in t[5]]
        els = [x for x in els if x[2]]
        ori = next((x for x in els if x[1] == 'o'), None)
        for pid, rol, pp, pa in els:
            if rol == 't' and ori and ori[3] is not None and pa is not None and pa < ori[3]:
                rol = ''  # una transmisión no puede ser anterior a su origen: se muestra sin línea
            propio = '' if pid in fijo else (edes.get(pid) or '').strip()  # con año propio del tema, el texto del hito no vale
            nom = (fijo.get(pid) or etit.get(pid, pid)) + (' (hacia %s)' % (('%d a. C.' % -pa) if pa < 0 else pa) if pid in fijo else '')
            items.append({'i': 'h-%s-%s' % (t[0], pid), 'l': capa, 't': '%s · %s' % (t[2], nom), 'a': pa, 'b': pa, 'x': pp[0], 'y': pp[1], 'c': 'h' if rol in ('o', 't') else 't',
                          'd': '%sPapel en el tema «%s»: %s. %s' % ((propio + ' ') if propio else '', t[2], ROL.get(rol, ROL['']), _corta(t[4], 300)), 'u': '/atlas/' + t[3] if t[3] else '/atlas/#mundo', 'n': 2, 'rol': rol, 'tema': t[0]})
            if rol == 't' and ori and ori[3] is not None and pa is not None and pid != ori[0]:
                a0, b0 = min(ori[3], pa), max(ori[3], pa)
                items.append({'i': 'hl-%s-%s' % (t[0], pid), 'l': capa, 't': '%s · de %s a %s' % (t[2], etit.get(ori[0], ori[0]), fijo.get(pid) or etit.get(pid, pid)), 'a': a0, 'b': b0, 'r': [[ori[2][0], ori[2][1]], [pp[0], pp[1]]], 'c': 'h',
                              'd': 'Transmisión documentada dentro del tema «%s»: de %s a %s. %s' % (t[2], etit.get(ori[0], ori[0]), fijo.get(pid) or etit.get(pid, pid), _corta(t[4], 300)), 'u': '/atlas/' + t[3] if t[3] else '/atlas/#mundo', 'n': 2, 'arc': 1, 'rol': 't', 'tema': t[0]})
    # Lenguas que se extienden con sus hablantes: la misma ruta de «Migraciones», también en «Difusión».
    # Si las dos capas están encendidas, se dibuja una sola vez (campo dup).
    LENGUAS_RUTA = ('ban', 'ban2', 'aus', 'numi', 'tupg', 'tupn', 'arw')
    for it in [x for x in items if x['i'] in ['r-' + k for k in LENGUAS_RUTA]]:
        items.append(dict(it, i='dl-' + it['i'][2:], l='difusion', dup='migraciones'))
    # Religiones en la historia (áreas)
    for c in _j('datos/mapa-capas.json')['C']:
        items.append({'i': 'ra-' + c[0], 'l': 'religiones_areas', 't': c[2], 'a': c[3], 'b': c[4], 'c': c[5], 'd': c[6], 'p': c[7], 'x': c[8][0], 'y': c[8][1], 'g': c[0], 'n': 1, 'u': '/atlas/#mundo'})
    # Escrituras
    for c in _j('datos/lenguas/escrituras-mapa.json')['C']:
        items.append({'i': 'es-' + c[0], 'l': 'escrituras', 't': c[2], 'a': c[3], 'b': c[4], 'c': c[5], 'd': c[6], 'p': c[7], 'g': c[0], 'n': 1, 'u': '/lenguas/'})
    # Lenguas en la historia: usos del catálogo
    cat = _j('datos/lenguas/catalogo.json')
    geo = {g['id']: g for g in cat['geometrias']}
    lng = {l['id']: l for l in cat['lenguas']}
    for u in cat['usos']:
        lu = u.get('lugar')
        g = geo.get(lu) if isinstance(lu, str) else (lu if isinstance(lu, dict) and lu.get('coords') else None)
        if not g or g.get('tipo') != 'punto': continue
        iv = u.get('intervalo') or {}
        L = lng.get(u['lengua'], {})
        items.append({'i': 'uso-' + u['id'], 'l': 'lenguas_usos', 't': '%s · %s' % (L.get('nombre', u['lengua']), u.get('comunidad', '')), 'a': iv.get('desde'), 'b': iv.get('hasta'), 'x': g['coords'][0], 'y': g['coords'][1], 'c': u.get('certeza', 'i'), 'd': u.get('nota', ''), 'pr': 'r' if g.get('precision') == 'aproximada' else None, 'u': '/lenguas/', 'n': 3})
    # Capítulos e historias: hitos con lugar
    LUG = _j('datos/lugares.json')
    nombres = sorted(LUG['lugares'], key=len, reverse=True)
    rx = re.compile(r'(?<![\wáéíóúñ])(' + '|'.join(re.escape(n) for n in nombres) + r')(?![\wáéíóúñ])')
    rxp = re.compile(r'(?<![\wáéíóúñ])(' + '|'.join(re.escape(n) for n in sorted(LUG['paises'], key=len, reverse=True)) + r')(?![\wáéíóúñ])')
    sin = set(LUG.get('sin_lugar', []))
    tpos = {}
    sin_lugar = {}
    for t, nom, col, ruta in TEMAS:
        T = _j('datos/%s.json' % t)
        for h in T['hitos']:
            k = t + ':' + h['id']
            if k in sin: continue
            pr = None
            if k in LUG['fijos']: p = LUG['fijos'][k]
            elif h.get('mapa') and (h['mapa'] if isinstance(h['mapa'], str) else '') in epos: p = epos[h['mapa']]
            else:
                m = rx.search(h['t']) or rx.search(h.get('tx', ''))
                mp = None if m else (rxp.search(h['t']) or rxp.search(h.get('tx', '')))
                if m: p = LUG['lugares'][m.group(1)]
                elif mp: p = LUG['paises'][mp.group(1)]; pr = 'p'
                elif h.get('z') in LUG['zonas']: p = LUG['zonas'][h['z']]; pr = 'r'
                else: sin_lugar.setdefault(t, []).append(h['id']); continue
            if pr:  # lugar aproximado: se reparte un poco para que no se amontonen en el mismo centro (siempre se marca como aproximado)
                hs = sum(ord(ch) * (k + 1) for k, ch in enumerate(k))
                rad = 2.2 if pr == 'r' else 0.9
                p = [round(p[0] + ((hs % 97) / 48.5 - 1) * rad, 2), round(p[1] + (((hs // 97) % 89) / 44.5 - 1) * rad * .7, 2)]
            items.append({'i': 't-%s-%s' % (t, h['id']), 'l': 't_' + t, 't': h['t'], 'a': h.get('a'), 'b': h.get('b'), 'x': p[0], 'y': p[1], 'c': h.get('c', 'i'), 'd': _corta(h.get('tx', '')), 'pr': pr, 'u': '/%s/#%s' % (ruta, h['id']), 'n': 2 if t in GLOBALES else 3, 'stay': 1 if t in GLOBALES else None})
            tpos[(t, h['id'])] = (p[0], p[1], h.get('a'), h.get('b'))
    # Cruces entre disciplinas: los hitos de cada cruce se unen en orden cronológico; cada tramo aparece cuando existe el
    # hito más reciente de los dos y se apaga después. Solo la transmisión va con línea continua.
    RUTA = {t: ruta for t, n, c, ruta in TEMAS}
    TIPO = {'transmision': 'Transmisión', 'paralelo': 'Paralelo', 'debate': 'Debate', 'contexto': 'Contexto común'}
    for cr in _j('datos/cruces.json')['cruces']:
        hs = []
        for d in cr.get('de', []):
            p = tpos.get((d.get('k'), d.get('id')))
            if p and p[2] is not None: hs.append((p[2], p[0], p[1], d.get('n') or d.get('id'), d.get('k'), d.get('id')))
        hs.sort()
        for j in range(1, len(hs)):
            p0, p1 = hs[j - 1], hs[j]
            if (p0[1], p0[2]) == (p1[1], p1[2]): continue
            items.append({'i': 'cr-%s-%d' % (cr['id'], j), 'l': 'cruces', 't': '%s · %s y %s' % (cr['t'], p0[3], p1[3]), 'a': p0[0], 'b': p1[0], 'r': [[p0[1], p0[2]], [p1[1], p1[2]]],
                          'c': 'h' if cr.get('tipo') == 'transmision' else 'd', 'd': '%s. %s' % (TIPO.get(cr.get('tipo'), 'Cruce'), _corta(cr.get('tx', ''))), 'u': '/%s/#%s' % (RUTA.get(p1[4], p1[4]), p1[5]), 'n': 2, 'arc': 1})
    # Mundo moderno
    W = _j('datos/moderno/mundo.json')
    for e in W['elementos']:
        a, b = _anio(e.get('desde')), _anio(e.get('hasta'))
        it = {'i': 'm-' + e['id'], 'l': 'moderno', 't': e['nombre'], 'a': a, 'b': b, 'c': e.get('certeza', 'h'), 'd': _corta(e.get('nota', ''), 520), 'u': '/atlas/#moderno', 'n': 2}
        if e.get('puntos'): it['r'] = [[p[0], p[1]] for p in e['puntos']]; it['l'] = 'guerras' if e.get('capa') in ('nap', 'gm', 'gf') else 'migraciones'
        elif e.get('lugar'): it['x'], it['y'] = e['lugar'][0], e['lugar'][1]
        else: continue
        items.append(it)
    for e in W['estados']:
        if e.get('lugar'): items.append({'i': 'st-' + e['id'], 'l': 'estados', 't': e['nombre'], 'a': _anio(e.get('desde')), 'b': _anio(e.get('hasta')), 'x': e['lugar'][0], 'y': e['lugar'][1], 'c': e.get('certeza', 'h'), 'd': _corta(e.get('nota', '')), 'u': '/atlas/#moderno', 'n': 2})
    for e in _j('datos/moderno/independencias.json')['elementos']:
        if e.get('lugar'): items.append({'i': e['id'], 'l': 'independencias', 't': e['nombre'], 'a': _anio(e.get('desde')), 'b': None, 'x': e['lugar'][0], 'y': e['lugar'][1], 'c': e.get('certeza', 'h'), 'd': _corta(e.get('nota', '')), 'u': '/atlas/#moderno', 'n': 2, 'perm': 1})
    # Religiones hoy, por país: la mayoritaria según el World Factbook (traducido en paises-es)
    pes = _j('datos/moderno/paises-es.json')['paises']
    ne = _j('datos/externo/paises-natural-earth.json')['p']
    rel = {}
    FAM = [('musulman', 'Islam'), ('islam', 'Islam'), ('suní', 'Islam'), ('chií', 'Islam'), ('católic', 'Cristianismo'), ('cristian', 'Cristianismo'), ('protestant', 'Cristianismo'), ('ortodox', 'Cristianismo'),
           ('evangél', 'Cristianismo'), ('anglican', 'Cristianismo'), ('luteran', 'Cristianismo'), ('hindú', 'Hinduismo'), ('hinduis', 'Hinduismo'), ('budis', 'Budismo'), ('judí', 'Judaísmo'), ('judaís', 'Judaísmo'),
           ('sintoís', 'Sintoísmo'), ('folk', 'Religiones tradicionales'), ('tradicional', 'Religiones tradicionales'), ('popular', 'Religiones populares'), ('ningun', 'Sin religión'), ('ateo', 'Sin religión'), ('sin afiliación', 'Sin religión'), ('sin religión', 'Sin religión')]
    import unicodedata
    def low(s): return s.lower()
    pmap = {}
    for p in _j('datos/moderno/paises.json')['paises']:
        q = pes.get(p['id']) if isinstance(pes, dict) else None
        if q: pmap[low(p.get('nombre', ''))] = q
    ALIAS = {'rumania': 'rumanía', 'república checa': 'chequia', 'arabia saudita': 'arabia saudí', 'república del congo': 'congo (brazzaville)', 'suazilandia': 'esuatini', 'república turca del norte de chipre': 'chipre', 'somalilandia': 'somalia'}
    FAM = [('iglesia', 'Cristianismo'), ('apostólic', 'Cristianismo'), ('pentecost', 'Cristianismo'), ('adventist', 'Cristianismo'), ('metodist', 'Cristianismo'), ('bautist', 'Cristianismo'), ('presbiterian', 'Cristianismo')] + FAM
    for iso3, nom, path in ne:
        p = pmap.get(ALIAS.get(low(nom), low(nom)))
        txt = (p or {}).get('religiones') or ''
        if not txt: continue
        plano = re.sub(r'\([^()]*\)', '', re.sub(r'\([^()]*\([^()]*\)[^()]*\)', '', txt))
        partes = [x.strip() for x in re.split(r',\s+', plano) if x.strip()]
        SINREL = ('ninguna', 'sin religión', 'sin afiliación', 'no creyente', 'ateo', 'agnóstic')
        mejor = None
        suma = {}
        for i, pt in enumerate(partes):
            lp = low(pt)
            if 'especificar' in lp or lp.startswith('otra'): continue
            m = re.search(r'(\d+(?:,\d+)?)(?:\s*-\s*(\d+(?:,\d+)?))?\s*%', pt)
            v = float((m.group(2) or m.group(1)).replace(',', '.')) if m else None
            f = 'Sin religión' if any(k in lp for k in SINREL) else next((ff for k, ff in FAM if k in lp), None)
            if 'tradicionalmente' in lp: f = None
            if not f: continue
            suma.setdefault(f, [0, i])
            if v is not None: suma[f][0] += v
        if suma:
            f = max(suma, key=lambda k: (suma[k][0], -suma[k][1]))
            mejor = (f, round(suma[f][0], 1) or None)
        fam, pct = mejor if mejor else (None, None)
        if fam: rel[iso3] = [fam, pct, _corta(txt, 300), nom]
    out['mapa/d/religiones-hoy.json'] = json.dumps({'fuente': 'World Factbook de la CIA (dominio público), traducido por el proyecto: datos/moderno/paises-es.json. Se toma la primera religión de la lista con su porcentaje.', 'r': rel}, ensure_ascii=False, separators=(',', ':'))
    # Centros y rutas de comercio de la propuesta
    for o in _j('datos/externo/centros.json')['p']:
        items.append({'i': 'ce-' + o['id'], 'l': 'centros', 't': o['title'], 'a': o.get('a'), 'b': o.get('b'), 'x': o['x'], 'y': o['y'], 'c': o.get('c', 'h'), 'd': o.get('desc', ''), 's': o.get('src', []), 'n': 2, 'pr': 'r' if o.get('approx') else None})
    for o in _j('datos/externo/rutas-comercio.json')['p']:
        items.append({'i': 'co-' + o['id'], 'l': 'comercio_hist', 't': o['title'], 'a': o.get('a'), 'b': o.get('b'), 'r': o['points'], 'c': o.get('c', 'i'), 'd': o.get('desc', ''), 's': o.get('src', []), 'n': 1, 'keep': 1})
    for r in M['R']:
        if r[4] == 'dif' and any(k in r[3].lower() for k in ('comercio', 'seda', 'sal', 'ámbar', 'especias')):
            pass
    # Clima: hielos y Sahara verde, con transición gradual; costas antiguas
    B = _j('datos/mapa-base.json')
    RAMPA = {'hielo': (5000, 7000), 'sahara': (2500, 1800)}  # años de crecimiento y de retirada (aproximados; véase la nota)
    for c in B.get('clima', []):
        ri, ro = RAMPA.get(c[0], (500, 500))
        items.append({'i': 'cl-' + c[0], 'l': 'clima', 't': c[3], 'a': c[1], 'b': c[2], 'p': c[4], 'c': 'i', 'ri': ri, 'ro': ro, 'g': c[0], 'd': c[3] + '. ' + B.get('climasrc', ''), 'n': 1})
    for s in B.get('shelf', []):
        items.append({'i': 'sh%d' % s[0], 'l': 'clima', 't': 'Costa antigua: mar ' + s[3], 'a': s[1], 'b': s[2], 'p': s[4], 'c': 'i', 'ri': max(800, (s[2] - s[1]) // 4), 'ro': max(800, (s[2] - s[1]) // 4), 'g': 'costa', 'd': B.get('shelfsrc', ''), 'n': 1})
    out['mapa/d/atlas.json'] = json.dumps({'v': VERSION, 'capas': CAPAS, 'temas': [[('t_' + t), ruta] for t, n, c, ruta in TEMAS], 'clima': M['K'], 'eras': M['ERAS'], 'items': items,
                                           'sin_lugar': sin_lugar, 'base': {k: B[k] for k in ('w', 'h', 'oy', 'land', 'lake', 'riv')}}, ensure_ascii=False, separators=(',', ':'))
    # ---- capas externas, en el formato de la página
    pol = []
    pol.append({'y': 2011, 'f': 'ne', 'src': 'Natural Earth (dominio público), fronteras de referencia actuales'})
    fe = _j('datos/moderno/fronteras-es.json')['nombres']
    for fn in sorted(os.listdir(os.path.join(RAIZ, 'datos', 'moderno', 'fronteras'))):
        if not re.match(r'^\d+\.json$', fn): continue
        F = _j('datos/moderno/fronteras/' + fn)
        y = F['anio']
        out['mapa/d/pol-m-%d.json' % y] = json.dumps({'y': y, 'p': [[fe.get(e[0], e[1] or e[0]), e[3]] for e in F['entidades']]}, ensure_ascii=False, separators=(',', ':'))
        pol.append({'y': y, 'f': 'm-%d' % y, 'src': 'historical-basemaps (André Ourednik, GPL-3.0), corte de %d' % y})
    ci = _j('datos/externo/cliopatria/indice.json')
    for y in ci['guardados']:
        if y >= 1783: continue
        C = _j('datos/externo/cliopatria/%d.json' % y)
        out['mapa/d/pol-c-%d.json' % y] = json.dumps({'y': y, 'p': [[r[1], r[4], r[3], r[2]] for r in C['p']]}, ensure_ascii=False, separators=(',', ':'))
        pol.append({'y': y, 'f': 'c-%d' % y, 'src': 'Cliopatria v1.2 (CC BY 4.0), corte de %d' % y})
    pol.sort(key=lambda p: p['y'])
    out['mapa/d/pol-ne.json'] = json.dumps({'y': 2011, 'p': [[n, path, iso] for iso, n, path in ne]}, ensure_ascii=False, separators=(',', ':'))
    out['mapa/d/politica.json'] = json.dumps({'cortes': pol, 'cliopatria_todos': ci['todos'], 'servicio': ci['servicio']}, ensure_ascii=False, separators=(',', ':'))
    # Glottolog: todas las regiones
    gl = []
    for fn in sorted(os.listdir(os.path.join(RAIZ, 'datos', 'lenguas', 'habladas'))):
        H = _j('datos/lenguas/habladas/' + fn)
        grupos = H['grupos']
        for l in H['L']:
            if l[2] is None: continue
            g = grupos[l[4]] if isinstance(l[4], int) and l[4] < len(grupos) else ['', '']
            gl.append([l[0], l[1], l[2], l[3], g[1] or g[0], g[0], l[5], l[8]])
    out['mapa/d/glottolog.json'] = json.dumps({'aes': H['aes'], 'p': gl}, ensure_ascii=False, separators=(',', ':'))
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mapa'))
    import noaa_es  # nombres de lugar de la NOAA en castellano (scripts/mapa/noaa_es.py)
    for k in ('glottography', 'contacto', 'iecor', 'pleiades', 'radiocarbono', 'dplace', 'acnur', 'comercio', 'rutas-maritimas', 'noaa-desastres', 'cables-osm'):
        dat = _j('datos/externo/%s.json' % k)
        if k == 'noaa-desastres': dat = noaa_es.traducir(dat)
        out['mapa/d/%s.json' % {'rutas-maritimas': 'maritimas', 'noaa-desastres': 'noaa', 'cables-osm': 'cables'}.get(k, k)] = json.dumps(dat, ensure_ascii=False, separators=(',', ':'))
    # Chronas: provincias proyectadas una vez; cada corte, con índices a las tablas de nombres
    import math
    def proj(lon, lat):
        l = math.radians(lon); p = math.radians(lat); p2 = p * p; p4 = p2 * p2
        x = l * (0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4)))
        y = p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4)))
        return (x + 2.7355) * 360, (1.3 - y) * 360
    CH = _j('datos/externo/chronas.json')
    paths = []
    for nombre, anillos in CH['provincias']:
        paths.append([nombre, ''.join('M' + 'L'.join('%.1f %.1f' % proj(x, y) for x, y in r) + 'Z' for r in anillos)])
    tab = {'g': sorted(CH['gobernantes']), 'c': sorted(CH['culturas']), 'r': sorted(CH['religiones'])}
    pos = {k: {x: i for i, x in enumerate(v)} for k, v in tab.items()}
    out['mapa/d/chronas.json'] = json.dumps({'fuente': CH['fuente'], 'p': paths, 'anios': sorted(int(y) for y in CH['cortes']),
        'g': [[x] + CH['gobernantes'][x] for x in tab['g']], 'c': [[x] + CH['culturas'][x] for x in tab['c']], 'r': [[x] + CH['religiones'][x] for x in tab['r']],
        'rg': CH['religiones_grupo']}, ensure_ascii=False, separators=(',', ':'))
    for y, rows in CH['cortes'].items():
        out['mapa/d/chronas-%s.json' % y] = json.dumps([[i, pos['g'].get(g, -1), pos['c'].get(c, -1), pos['r'].get(r, -1)] for i, g, c, r in rows], separators=(',', ':'))
    BM = _j('datos/externo/banco-mundial.json')
    out['mapa/d/bm.json'] = json.dumps(BM, ensure_ascii=False, separators=(',', ':'))
    # Página
    t = open(os.path.join(RAIZ, 'scripts', 'web', 'mapa.html'), encoding='utf-8').read()
    t = t.replace('{{VERSION}}', VERSION).replace('{{FECHA}}', FECHA)
    out['mapa/index.html'] = t
    return out, {'items': len(items), 'sin_lugar': sum(len(v) for v in sin_lugar.values()), 'region': sum(1 for i in items if i.get('pr') == 'r' and i['l'].startswith('t_')), 'pais': sum(1 for i in items if i.get('pr') == 'p')}
