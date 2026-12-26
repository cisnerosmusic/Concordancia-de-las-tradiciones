"""Nombres de lugar de la NOAA en castellano para el mapa general.

La NOAA escribe los lugares en inglés y en mayúsculas («JORDAN:  BAB-A-DARAA,AL-KARAK», «SYRIAN COASTS»,
«Etna, Italy»). Aquí se traducen los países, las regiones y las palabras geográficas comunes (mar, isla, costa,
golfo, norte, sur…). Lo que no está en el diccionario es un topónimo local: se deja en su forma, con mayúsculas
normales. Los datos originales quedan intactos en datos/externo/noaa-desastres.json.
"""
import re

PAISES = {
    'AFGHANISTAN': 'Afganistán', 'ALBANIA': 'Albania', 'ALGERIA': 'Argelia', 'ANTIGUA': 'Antigua', 'ARGENTINA': 'Argentina',
    'ARMENIA': 'Armenia', 'AUSTRALIA': 'Australia', 'AUSTRIA': 'Austria', 'AZERBAIJAN': 'Azerbaiyán', 'AZORES': 'Azores',
    'BANGLADESH': 'Bangladés', 'BARBADOS': 'Barbados', 'BELGIUM': 'Bélgica', 'BHUTAN': 'Bután', 'BOLIVIA': 'Bolivia',
    'BOSNIA-HERZEGOVINA': 'Bosnia y Herzegovina', 'BRAZIL': 'Brasil', 'BRITISH VIRGIN ISLANDS': 'Islas Vírgenes Británicas',
    'BULGARIA': 'Bulgaria', 'BURMA': 'Birmania', 'BURUNDI': 'Burundi', 'CAMEROON': 'Camerún', 'CANADA': 'Canadá',
    'CANARY ISLANDS': 'Canarias', 'CAPE VERDE': 'Cabo Verde', 'CENTRAL AFRICAN REPUBLIC': 'República Centroafricana',
    'CHILE': 'Chile', 'CHINA': 'China', 'CIS': 'antigua URSS', 'COLOMBIA': 'Colombia', 'COMOROS': 'Comoras', 'CONGO': 'Congo',
    'COSTA RICA': 'Costa Rica', "COTE D'IVOIRE": 'Costa de Marfil', 'CROATIA': 'Croacia', 'CUBA': 'Cuba', 'CYPRUS': 'Chipre',
    'CZECH REPUBLIC': 'República Checa', 'DJIBOUTI': 'Yibuti', 'DOMINICA': 'Dominica', 'DOMINICAN REPUBLIC': 'República Dominicana',
    'ECUADOR': 'Ecuador', 'EGYPT': 'Egipto', 'EL SALVADOR': 'El Salvador', 'ENGLAND': 'Inglaterra', 'ERITREA': 'Eritrea',
    'ETHIOPIA': 'Etiopía', 'FIJI': 'Fiyi', 'FIJI ISLANDS': 'Fiyi', 'FRANCE': 'Francia', 'FRENCH GUIANA': 'Guayana Francesa',
    'FRENCH POLYNESIA': 'Polinesia Francesa', 'GEORGIA': 'Georgia', 'GERMANY': 'Alemania', 'GHANA': 'Ghana', 'GREECE': 'Grecia',
    'GREENLAND': 'Groenlandia', 'GRENADA': 'Granada (Antillas)', 'GUADELOUPE': 'Guadalupe', 'GUAM': 'Guam', 'GUATEMALA': 'Guatemala',
    'GUINEA': 'Guinea', 'HAITI': 'Haití', 'HONDURAS': 'Honduras', 'HUNGARY': 'Hungría', 'ICELAND': 'Islandia', 'INDIA': 'India',
    'INDONESIA': 'Indonesia', 'IRAN': 'Irán', 'IRAQ': 'Irak', 'IRELAND': 'Irlanda', 'ISRAEL': 'Israel', 'ITALY': 'Italia',
    'JAMAICA': 'Jamaica', 'JAPAN': 'Japón', 'JORDAN': 'Jordania', 'KAZAKHSTAN': 'Kazajistán', 'KENYA': 'Kenia', 'KIRIBATI': 'Kiribati',
    'KYRGYZSTAN': 'Kirguistán', 'LAOS': 'Laos', 'LEBANON': 'Líbano', 'LIBYA': 'Libia', 'MACEDONIA': 'Macedonia', 'MADAGASCAR': 'Madagascar',
    'MALAWI': 'Malaui', 'MALAYSIA': 'Malasia', 'MARTINIQUE': 'Martinica', 'MEXICO': 'México', 'MICRONESIA': 'Micronesia',
    'MICRONESIA, FED. STATES OF': 'Estados Federados de Micronesia', 'MONGOLIA': 'Mongolia', 'MONTENEGRO': 'Montenegro',
    'MOROCCO': 'Marruecos', 'MOZAMBIQUE': 'Mozambique', 'MYANMAR': 'Birmania', 'MYANMAR (BURMA)': 'Birmania', 'MYNAMAR (BURMA)': 'Birmania',
    'NEPAL': 'Nepal', 'NETHERLANDS': 'Países Bajos', 'THE NETHERLANDS': 'Países Bajos', 'NEW CALEDONIA': 'Nueva Caledonia',
    'NEW ZEALAND': 'Nueva Zelanda', 'NICARAGUA': 'Nicaragua', 'NORTH KOREA': 'Corea del Norte', 'NORTHERN MARIANA ISLANDS': 'Islas Marianas del Norte',
    'NORWAY': 'Noruega', 'OMAN': 'Omán', 'PAKISTAN': 'Pakistán', 'PANAMA': 'Panamá', 'PAPUA NEW GUINEA': 'Papúa Nueva Guinea',
    'PERU': 'Perú', 'PHILIPPINES': 'Filipinas', 'POLAND': 'Polonia', 'PORTUGAL': 'Portugal', 'PUERTO RICO': 'Puerto Rico',
    'ROMANIA': 'Rumanía', 'RUSSIA': 'Rusia', 'RWANDA': 'Ruanda', 'SAINT KITTS AND NEVIS': 'San Cristóbal y Nieves', 'ST KITTS': 'San Cristóbal',
    'SAINT LUCIA': 'Santa Lucía', 'SAINT VINCENT': 'San Vicente', 'SAMOA': 'Samoa', 'SAMOA ISLANDS': 'Samoa', 'SAUDI ARABIA': 'Arabia Saudí',
    'SERBIA': 'Serbia', 'SIERRA LEONE': 'Sierra Leona', 'SLOVAKIA': 'Eslovaquia', 'SLOVENIA': 'Eslovenia', 'SOLOMON ISLANDS': 'Islas Salomón',
    'SOUTH AFRICA': 'Sudáfrica', 'SOUTH KOREA': 'Corea del Sur', 'SOUTH SUDAN': 'Sudán del Sur', 'SPAIN': 'España', 'SRI LANKA': 'Sri Lanka',
    'SUDAN': 'Sudán', 'SWAZILAND': 'Suazilandia', 'SWEDEN': 'Suecia', 'SWITZERLAND': 'Suiza', 'SYRIA': 'Siria', 'TAIWAN': 'Taiwán',
    'TAJIKISTAN': 'Tayikistán', 'TANZANIA': 'Tanzania', 'THAILAND': 'Tailandia', 'TIBET': 'Tíbet', 'TOGO': 'Togo', 'TONGA': 'Tonga',
    'TONGA ISLANDS': 'Tonga', 'TRINIDAD': 'Trinidad', 'TUNISIA': 'Túnez', 'TURKEY': 'Turquía', 'TURKMENISTAN': 'Turkmenistán',
    'UGANDA': 'Uganda', 'UK': 'Reino Unido', 'UKRAINE': 'Ucrania', 'UNITED KINGDOM': 'Reino Unido', 'URUGUAY': 'Uruguay',
    'USA': 'Estados Unidos', 'UZBEKISTAN': 'Uzbekistán', 'VANUATU': 'Vanuatu', 'VANUATU ISLANDS': 'Vanuatu', 'VENEZUELA': 'Venezuela',
    'VIETNAM': 'Vietnam', 'VIRGIN ISLANDS': 'Islas Vírgenes', 'YEMEN': 'Yemen', 'ZAMBIA': 'Zambia', 'ASIA': 'Asia', 'AFRICA': 'África',
    'EUROPE': 'Europa', 'BALKANS': 'Balcanes', 'ASIA MINOR': 'Asia Menor', 'ARABIA': 'Arabia', 'ANTARCTICA': 'Antártida',
    'NEW GUINEA': 'Nueva Guinea', 'NEW BRITAIN': 'Nueva Bretaña', 'JAVA': 'Java', 'SUMATRA': 'Sumatra', 'SULAWESI': 'Célebes',
    'CELEBES': 'Célebes', 'MOLUCCAS': 'Molucas', 'CRETE': 'Creta', 'SICILY': 'Sicilia', 'SARDINIA': 'Cerdeña', 'CORSICA': 'Córcega',
    'RHODES': 'Rodas', 'SCOTLAND': 'Escocia', 'WALES': 'Gales', 'KAMCHATKA': 'Kamchatka', 'SIBERIA': 'Siberia', 'MARIANA': 'Marianas',
    'GALAPAGOS': 'Galápagos', 'HOKKAIDO': 'Hokkaido', 'HONSHU': 'Honshu', 'KYUSHU': 'Kiushu', 'SHIKOKU': 'Shikoku', 'LUZON': 'Luzón',
    'MINDANAO': 'Mindanao', 'ALEUTIAN': 'Aleutianas', 'KURIL': 'Kuriles', 'RYUKYU': 'Ryukyu', 'TROAD': 'Tróade', 'SPORADES': 'Espóradas', 'DODECANESE': 'Dodecaneso', 'CYCLADES': 'Cícladas', 'SANTORINI': 'Santorini', 'THERA': 'Tera',
    'PELOPONNESE': 'Peloponeso', 'BOSPORUS': 'Bósforo', 'DARDANELLES': 'Dardanelos', 'TRINIDAD; GRENADA': 'Trinidad y Granada',
}
ESPECIALES = {  # nombres compuestos con forma propia en castellano
    'MEXICO CITY': 'Ciudad de México', 'NORTH ISLAND': 'isla Norte', 'SOUTH ISLAND': 'isla Sur', 'N ISLAND': 'isla Norte', 'S ISLAND': 'isla Sur',
    'CAPE PROVINCE': 'provincia del Cabo', 'ENGLISH CHANNEL': 'canal de la Mancha', 'NILE DELTA': 'delta del Nilo', 'INDUS DELTA': 'delta del Indo',
    'DELTA OF THE INDUS': 'delta del Indo', 'CHANNEL ISLANDS': 'islas del Canal', 'RANN OF KUTCH': 'Rann de Kutch', 'COAST': 'costa', 'COASTS': 'costas',
    'ISLAND': 'isla', 'ISLANDS': 'islas', 'OFF COAST': 'frente a la costa', 'NEW SOUTH WALES': 'Nueva Gales del Sur', 'PERSIAN GULF COAST': 'costa del golfo Pérsico',
    'PORT-OF-SPAIN': 'Puerto España', 'CAROLINE ISLANDS': 'islas Carolinas', 'CAROLINE IS': 'islas Carolinas', 'S HIGHLANDS': 'Tierras Altas del Sur', 'SOUTHERN HIGHLANDS': 'Tierras Altas del Sur', 'E HIGHLANDS': 'Tierras Altas Orientales',
    'EASTERN HIGHLANDS': 'Tierras Altas Orientales', 'W HIGHLANDS': 'Tierras Altas Occidentales', 'WESTERN HIGHLANDS': 'Tierras Altas Occidentales',
    'N-CENTRAL': 'centro norte', 'CENTRAL-SOUTH': 'centro sur', 'LOWER EGYPT': 'Bajo Egipto', 'LOWER AUSTRIA': 'Baja Austria', 'UPPER SINDH': 'Alto Sind',
    'FAR EASTERN RUSSIA': 'Extremo Oriente ruso', 'GUATEMALA CITY': 'Ciudad de Guatemala', 'PANAMA CITY': 'Ciudad de Panamá', 'QUEZON CITY': 'Quezon City',
}
ESTADOS = {  # Estados Unidos y Canadá: nombre y, entre paréntesis, el país
    'ALABAMA': 'Alabama', 'ALASKA': 'Alaska', 'AK': 'Alaska', 'ARKANSAS': 'Arkansas', 'CALIFORNIA': 'California', 'CA': 'California',
    'COLORADO': 'Colorado', 'CONNECTICUT': 'Connecticut', 'HAWAII': 'Hawái', 'HI': 'Hawái', 'IDAHO': 'Idaho', 'ILLINOIS': 'Illinois',
    'KENTUCKY': 'Kentucky', 'MAINE': 'Maine', 'MASSACHUSETTS': 'Massachusetts', 'MISSOURI': 'Misuri', 'MONTANA': 'Montana',
    'NEVADA': 'Nevada', 'NEW HAMPSHIRE': 'Nuevo Hampshire', 'NEW JERSEY': 'Nueva Jersey', 'NEW YORK': 'Nueva York',
    'NORTH CAROLINA': 'Carolina del Norte', 'OKLAHOMA': 'Oklahoma', 'OREGON': 'Oregón', 'OR': 'Oregón', 'PENNSYLVANIA': 'Pensilvania',
    'SOUTH CAROLINA': 'Carolina del Sur', 'TEXAS': 'Texas', 'UTAH': 'Utah', 'VIRGINIA': 'Virginia', 'WASHINGTON': 'Washington',
    'WA': 'Washington', 'WYOMING': 'Wyoming', 'BC': 'Columbia Británica', 'BRITISH COLUMBIA': 'Columbia Británica',
    'NEWFOUNDLAND': 'Terranova', 'NS': 'Nueva Escocia', 'NOVA SCOTIA': 'Nueva Escocia', 'QUEBEC': 'Quebec',
}
MARES = {
    'BLACK SEA': 'mar Negro', 'RED SEA': 'mar Rojo', 'DEAD SEA': 'mar Muerto', 'AEGEAN SEA': 'mar Egeo', 'IONIAN SEA': 'mar Jónico',
    'MARMARA SEA': 'mar de Mármara', 'SEA OF MARMARA': 'mar de Mármara', 'ADRIATIC SEA': 'mar Adriático', 'TYRRHENIAN SEA': 'mar Tirreno',
    'LIGURIAN SEA': 'mar de Liguria', 'LEVANTIAN SEA': 'mar Levantino', 'CASPIAN SEA': 'mar Caspio', 'NORTH SEA': 'mar del Norte',
    'SOUTH CHINA SEA': 'mar de la China Meridional', 'EAST CHINA SEA': 'mar de la China Oriental', 'SEA OF JAPAN': 'mar de Japón',
    'YELLOW SEA': 'mar Amarillo', 'CORAL SEA': 'mar del Coral', 'CARIBBEAN SEA': 'mar Caribe', 'CELEBES SEA': 'mar de Célebes',
    'MEDITERRANEAN SEA': 'mar Mediterráneo', 'ARABIAN SEA': 'mar Arábigo', 'PHILIPPINE SEA': 'mar de Filipinas', 'BALTIC SEA': 'mar Báltico',
    'INDIAN OCEAN': 'océano Índico', 'PACIFIC OCEAN': 'océano Pacífico', 'ATLANTIC OCEAN': 'océano Atlántico',
    'NORTH ATLANTIC RIDGE': 'dorsal mesoatlántica norte', 'SCOTIA SEA': 'mar de Escocia', 'GULF OF MEXICO': 'golfo de México',
    'PERSIAN GULF': 'golfo Pérsico', 'AEGEAN ISLANDS': 'islas del Egeo', 'IONIAN ISLANDS': 'islas Jónicas', 'IONIAN COASTS': 'costas del Jónico', 'GULF OF ADEN': 'golfo de Adén', 'BAY OF BENGAL': 'golfo de Bengala',
}
RUMBO = {'N': 'norte', 'S': 'sur', 'E': 'este', 'W': 'oeste', 'NE': 'noreste', 'NW': 'noroeste', 'SE': 'sureste', 'SW': 'suroeste',
         'C': 'centro', 'NORTH': 'norte', 'SOUTH': 'sur', 'EAST': 'este', 'WEST': 'oeste', 'NORTHERN': 'norte', 'SOUTHERN': 'sur',
         'EASTERN': 'este', 'WESTERN': 'oeste', 'CENTRAL': 'centro', 'NORTHEASTERN': 'noreste', 'NORTHWESTERN': 'noroeste',
         'SOUTHEASTERN': 'sureste', 'SOUTHWESTERN': 'suroeste', 'NORTHEAST': 'noreste', 'NORTHWEST': 'noroeste', 'SOUTHEAST': 'sureste', 'SOUTHWEST': 'suroeste'}
# sustantivo geográfico al final (X SEA) o al principio (GULF OF X)
DETRAS = [('ISLANDS', 'islas %s'), ('IS', 'islas %s'), ('ISLAND', 'isla %s'), ('SEA', 'mar de %s'), ('COASTS', 'costas de %s'),
          ('COAST', 'costa de %s'), ('GULF', 'golfo de %s'), ('BAY', 'bahía de %s'), ('PENINSULA', 'península de %s'),
          ('RIVER', 'río %s'), ('LAKE', 'lago %s'), ('STRAIT', 'estrecho de %s'), ('TRENCH', 'fosa de %s'), ('RIDGE', 'dorsal de %s'),
          ('VALLEY', 'valle de %s'), ('REGION', 'región de %s'), ('PROVINCE', 'provincia de %s'), ('BORDER', 'frontera de %s'),
          ('MOUNTAINS', 'montes %s'), ('ARCHIPELAGO', 'archipiélago de %s'), ('HARBOR', 'puerto de %s'), ('HARBOUR', 'puerto de %s'),
          ('PACIFIC', '%s (Pacífico)'), ('OCEAN', 'océano %s'), ('STRAITS', 'estrecho de %s'), ('PROVINCES', 'provincias de %s'),
          ('VOLCANO', 'volcán %s'), ('COUNTY', 'condado de %s'), ('PREFECTURE', 'prefectura de %s'), ('DISTRICT', 'distrito de %s'),
          ('DELTA', 'delta del %s'), ('CHANNEL', 'canal de %s'), ('HIGHLANDS', 'tierras altas de %s'), ('POINT', 'punta %s'), ('AREA', 'zona de %s'), ('CITY', 'ciudad de %s')]
ARTICULO = {'isla': 'la', 'islas': 'las', 'mar': 'el', 'costa': 'la', 'costas': 'las', 'golfo': 'el', 'bahía': 'la', 'península': 'la',
            'río': 'el', 'lago': 'el', 'estrecho': 'el', 'océano': 'el', 'región': 'la', 'provincia': 'la', 'provincias': 'las',
            'fosa': 'la', 'dorsal': 'la', 'valle': 'el', 'frontera': 'la', 'montes': 'los', 'archipiélago': 'el', 'volcán': 'el',
            'condado': 'el', 'prefectura': 'la', 'puerto': 'el', 'distrito': 'el', 'delta': 'el', 'canal': 'el', 'tierras': 'las', 'punta': 'la', 'zona': 'la', 'ciudad': 'la', 'cabo': 'el', 'centro': 'el', 'norte': 'el', 'sur': 'el', 'este': 'el', 'oeste': 'el', 'noreste': 'el', 'noroeste': 'el', 'sureste': 'el', 'suroeste': 'el'}
DELANTE = [('THE ', '%s'), ('COASTS OF ', 'costas de %s'), ('DELTA OF THE ', 'delta del %s'), ('PENINSULA OF ', 'península de %s'), ('ISLANDS OF ', 'islas de %s'), ('CAPE ', 'cabo %s'), ('COAST OF ', 'costa de %s'), ('GULF OF ', 'golfo de %s'), ('BAY OF ', 'bahía de %s'), ('STRAIT OF ', 'estrecho de %s'), ('SEA OF ', 'mar de %s'),
           ('ISLAND OF ', 'isla de %s'), ('LAKE ', 'lago %s'), ('MOUNT ', 'monte %s'), ('OFF ', 'frente a %s'), ('NEAR ', 'cerca de %s'), ('COAST ', 'costa de %s')]
MENORES = {'of', 'de', 'del', 'la', 'el', 'and', 'y', 'da', 'do', 'di', 'du', 'des', 'le', 'van', 'von', 'al', 'en'}


def _cap(s):
    """«BAB-A-DARAA» → «Bab-a-Daraa»; las siglas cortas de estado o provincia («BC», «WA») se respetan."""
    def pal(w, i):
        if not w: return w
        if re.fullmatch(r"[A-Z]{2}", w) and i > 0: return w
        lo = w.lower()
        if i > 0 and lo in MENORES: return lo
        return '-'.join(p[:1].upper() + p[1:] for p in lo.split('-'))
    ws = s.split(' ')
    return ' '.join(pal(w, i) for i, w in enumerate(ws))


def _nucleo(s):
    s = s.strip().strip('.')
    u = s.upper()
    for d in (ESPECIALES, PAISES, ESTADOS, MARES):
        if u in d: return d[u]
    return None


def _adj(x):
    """«SYRIAN» → «Siria»; si no es un gentilicio conocido, el nombre traducido."""
    x = x.strip()
    if x.endswith('IAN'):
        for k, v in PAISES.items():
            if len(k) > 3 and x.startswith(k[:-1]): return v
    return frase(x)


def de(t):
    """«isla Luzón» → «de la isla Luzón»; «mar Negro» → «del mar Negro»; «Chile» → «de Chile»."""
    w = t.split(' ')[0].lower()
    if w in ARTICULO:
        a = ARTICULO[w]
        return ('del ' if a == 'el' else 'de %s ' % a) + t[:1].lower() + t[1:]
    return 'de ' + t


def frase(s):
    """Traduce un trozo («S. KURIL ISLANDS», «OSAKA BAY», «SYRIAN COASTS»)."""
    s = re.sub(r'\s+', ' ', s.strip())
    if not s: return ''
    if _nucleo(s): return _nucleo(s)
    m = re.match(r'^(.*?)\s*\(([^)]*)\)\s*$', s)
    if m and m.group(1): return '%s (%s)' % (frase(m.group(1)), frase(m.group(2)))
    u = s.upper().replace(' AND ', ' Y ')
    n = _nucleo(u)
    if n: return n
    if u.rstrip('.') in RUMBO and len(u.rstrip('.')) > 2: return RUMBO[u.rstrip('.')]
    m = re.match(r'^(N|S|E|W|NE|NW|SE|SW|SSE|SSW|NNE|NNW)\.?\s+OF\.?$', u)
    if m: return RUMBO.get(m.group(1), RUMBO.get(m.group(1)[-2:], ''))
    # «OFF E COAST OF HONSHU» → «frente a la costa este de Honshu»
    m = re.match(r'^(OFF |NEAR )?(N|S|E|W|NE|NW|SE|SW|NORTH|SOUTH|EAST|WEST|NORTHERN|SOUTHERN|EASTERN|WESTERN)\.?\s+(COASTS?)\s+(?:OF\s+)?(.+)$', u)
    if m:
        pre = {'OFF ': 'frente a la ', 'NEAR ': 'cerca de la '}.get(m.group(1) or '', '')
        return '%s%s %s de %s' % (pre, 'costas' if m.group(3) == 'COASTS' else 'costa', RUMBO[m.group(2)], frase(m.group(4)))
    m = re.match(r'^(N|S|E|W|NE|NW|SE|SW|C)\.?\s+(?:OF\s+)?(.+)$', u) or re.match(r'^(%s)\s+(?:OF\s+)?(.+)$' % '|'.join(k for k in RUMBO if len(k) > 2), u)
    if m and m.group(1) in RUMBO:
        return '%s %s' % (RUMBO[m.group(1)], de(frase(m.group(2))))
    for pre, fmt in DELANTE:
        if u.startswith(pre): return fmt % frase(u[len(pre):])
    u = u.rstrip('.')
    for suf, fmt in DETRAS:
        if u.endswith(' ' + suf):
            base = u[:-len(suf) - 1]
            if ' Y ' in base: return fmt % ' y '.join(_adj(x) for x in base.split(' Y '))
            if base.endswith('IAN') and suf in ('COASTS', 'COAST', 'SEA'):  # SYRIAN COASTS → costas de Siria
                for k, v in PAISES.items():
                    if base.startswith(k[:-1]) and len(k) > 3: return fmt % v
            if ' Y ' in base: return fmt % ' y '.join(frase(x) for x in base.split(' Y '))
            return fmt % (_nucleo(base) or frase(base))
    if '-' in u and not _nucleo(u):
        partes = [p for p in u.split('-') if p]
        if len(partes) > 1 and all(_nucleo(p) for p in partes): return ' y '.join(_nucleo(p) for p in partes)
    return _cap(s)


def lugar(s):
    """Nombre completo de un terremoto o tsunami de la NOAA → castellano."""
    if not s: return 'lugar sin nombre en la NOAA'
    s = re.sub(r'\s+', ' ', s).strip().replace('MICRONESIA, FED. STATES OF', 'MICRONESIA, FED. STATES OF'.replace(', ', ' ')).replace('MICRONESIA FED. STATES OF', 'MICRONESIA')
    if ':' in s:
        pais, resto = s.split(':', 1)
        paises = [frase(p) for p in re.split(r';|,', pais) if p.strip()]
        sitios = [frase(p) for p in re.split(r',|:|;|\bAND\b', resto) if p.strip()]
        sitios = [x for x in sitios if x not in paises]
        if len(sitios) > 1 and sitios[-1].startswith('provincias de '): sitios[-1] = sitios[-1][14:]
        # un rumbo suelto («CHILE: NORTHERN») se une al país: «norte de Chile»
        RV = set(RUMBO.values())
        # un rumbo detrás de un sitio («HONSHU: S OF») se une a ese sitio: «sur de Honshu»
        junt = []
        for x in sitios:
            if x in RV and junt and junt[-1] not in RV: junt[-1] = '%s %s' % (x, de(junt[-1]))
            else: junt.append(x)
        sitios = junt
        rumbos = [x for x in sitios if x in RV]
        sitios = [x for x in sitios if x not in rumbos]
        if rumbos and len(paises) == 1:
            dond = '%s de %s' % (rumbos[0], paises[0])
            return ', '.join(sitios + [dond])
        txt = ', '.join(sitios + rumbos)
        return ('%s (%s)' % (txt, ', '.join(paises))) if txt else ', '.join(paises)
    return ', '.join(frase(p) for p in re.split(r';|,', s) if p.strip())


def volcan(s):
    """«Etna, Italy» → «Etna (Italia)»; «Lewotolo, Lesser Sunda Is» → «Lewotolo (islas menores de la Sonda)»."""
    if not s: return 'volcán sin nombre'
    if ',' not in s: return s
    nom, reg = s.rsplit(',', 1)
    return '%s (%s)' % (nom.strip(), region_volcan(reg.strip()))


REGV = {'Indian O-W': 'oeste del océano Índico', 'Lesser Sunda Is': 'islas menores de la Sonda', 'W Indies': 'Antillas',
        'SE Asia': 'sudeste de Asia', 'Banda Sea': 'mar de Banda', 'Red Sea': 'mar Rojo', 'Ryukyu Is': 'islas Ryukyu',
        'Kuril Is': 'islas Kuriles', 'Aleutian Is': 'islas Aleutianas', 'Hawaiian Is': 'Hawái', 'Canary Is': 'Canarias',
        'Cape Verde Is': 'Cabo Verde', 'Kermadec Is': 'islas Kermadec', 'Azores': 'Azores', 'Galapagos': 'Galápagos',
        'Alaska Peninsula': 'península de Alaska', 'Antarctica': 'Antártida', 'Kamchatka': 'Kamchatka', 'Java': 'Java',
        'Sumatra': 'Sumatra', 'New Guinea': 'Nueva Guinea', 'Trinidad': 'Trinidad', 'Chile-Is': 'islas de Chile'}


def region_volcan(r):
    if r in REGV: return REGV[r]
    r2 = re.sub(r'-SW Pa\w*$', '', r)  # «Samoa-SW Pacific», «Solomon Is-SW Pacifi» (cortado en la fuente)
    m = re.match(r'^(.+?)-(N|S|E|W|NE|NW|SE|SW|C)( of)?$', r2)
    if m:
        base = REGV.get(m.group(1)) or frase(m.group(1).replace(' Is', ' Islands'))
        return '%s %s' % (RUMBO[m.group(2)], de(base))
    m = re.match(r'^(.+?)-(.+)$', r2)
    if m:
        a = REGV.get(m.group(1)) or frase(m.group(1).replace(' Is', ' Islands'))
        b = frase(m.group(2).replace('US', 'USA').replace('C Pacific', 'Pacific Ocean'))
        if m.group(2) == 'US' or m.group(1) == 'US': return '%s, Estados Unidos' % frase(m.group(2) if m.group(1) == 'US' else m.group(1))
        return '%s, %s' % (a, b)
    if r2 != r: return '%s, Pacífico suroccidental' % (REGV.get(r2) or frase(r2.replace(' Is', ' Islands')))
    return REGV.get(r) or frase(r.replace(' Is', ' Islands'))


TIPOS = {'Stratovolcano': 'estratovolcán', 'Complex volcano': 'volcán complejo', 'Shield volcano': 'volcán en escudo', 'Caldera': 'caldera',
         'Submarine volcano': 'volcán submarino', 'Subglacial volcano': 'volcán subglacial', 'Pyroclastic shield': 'escudo piroclástico',
         'Lava dome': 'domo de lava', 'Volcanic complex': 'complejo volcánico', 'Tuff cone': 'cono de toba', 'Fissure vent': 'fisura eruptiva',
         'Volcanic field': 'campo volcánico', 'Pyroclastic cone': 'cono piroclástico', 'Maar': 'maar', 'Compound volcano': 'volcán compuesto',
         'Lava cone': 'cono de lava', 'Cinder cone': 'cono de escoria', 'Crater rows': 'hileras de cráteres', 'Mud volcano': 'volcán de lodo',
         'Pumice cone': 'cono de pómez', 'Submarine volcanoes': 'volcanes submarinos'}


def traducir(d):
    """Copia de noaa-desastres.json con los nombres en castellano (posición 6) y el tipo de volcán (posición 7)."""
    out = dict(d)
    out['terremotos'] = [r[:6] + [lugar(r[6])] + r[7:] for r in d['terremotos']]
    out['tsunamis'] = [r[:6] + [lugar(r[6])] + r[7:] for r in d['tsunamis']]
    out['volcanes'] = [r[:6] + [volcan(r[6]), TIPOS.get(r[7], (r[7] or '').lower() or None)] + r[8:] for r in d['volcanes']]
    out['nota'] = 'Nombres de lugar traducidos al castellano a partir de los de la NOAA; los topónimos locales se dejan como los escribe la fuente.'
    return out
