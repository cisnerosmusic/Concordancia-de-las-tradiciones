#!/usr/bin/env python3
"""Independencias de los países (desde 1760) para «El mundo moderno».

Lee el campo «Independence» y la capital del CIA World Factbook en la copia abierta
https://github.com/factbook/factbook.json (CC0; los textos del Factbook son de dominio público)
y escribe datos/moderno/independencias.json. No se edita a mano.

Uso: python3 scripts/moderno/independencias.py RUTA/factbook.json
"""
import glob, json, os, re, subprocess, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MESES = 'January February March April May June July August September October November December'.split()
ES_MES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
NOM = dict(x.split('=') for x in '''ag=Argelia;ao=Angola;bc=Botsuana;bn=Benín;by=Burundi;cd=Chad;cf=Congo (Brazzaville);cg=República Democrática del Congo;cm=Camerún;cn=Comoras;ct=República Centroafricana;cv=Cabo Verde;dj=Yibuti;eg=Egipto;ek=Guinea Ecuatorial;er=Eritrea;ga=Gambia;gb=Gabón;gh=Ghana;gv=Guinea;iv=Costa de Marfil;ke=Kenia;li=Liberia;lt=Lesoto;ly=Libia;ma=Madagascar;mi=Malaui;ml=Malí;mo=Marruecos;mp=Mauricio;mr=Mauritania;mz=Mozambique;ng=Níger;ni=Nigeria;od=Sudán del Sur;pu=Guinea-Bisáu;rw=Ruanda;se=Seychelles;sf=Sudáfrica;sg=Senegal;sl=Sierra Leona;so=Somalia;su=Sudán;to=Togo;tp=Santo Tomé y Príncipe;ts=Túnez;tz=Tanzania;ug=Uganda;uv=Burkina Faso;wa=Namibia;wz=Esuatini;za=Zambia;zi=Zimbabue;as=Australia;bp=Islas Salomón;cw=Islas Cook;fj=Fiyi;fm=Micronesia;kr=Kiribati;ne=Niue;nh=Vanuatu;nr=Nauru;nz=Nueva Zelanda;ps=Palaos;rm=Islas Marshall;tn=Tonga;tv=Tuvalu;ws=Samoa;ac=Antigua y Barbuda;bb=Barbados;bf=Bahamas;bh=Belice;cs=Costa Rica;cu=Cuba;do=Dominica;dr=República Dominicana;es=El Salvador;gj=Granada;gt=Guatemala;ha=Haití;ho=Honduras;jm=Jamaica;nu=Nicaragua;pm=Panamá;sc=San Cristóbal y Nieves;st=Santa Lucía;td=Trinidad y Tobago;vc=San Vicente y las Granadinas;aj=Azerbaiyán;am=Armenia;gg=Georgia;kg=Kirguistán;kz=Kazajistán;rs=Rusia;ti=Tayikistán;tx=Turkmenistán;uz=Uzbekistán;bm=Birmania;bx=Brunéi;cb=Camboya;ch=China;id=Indonesia;ja=Japón;kn=Corea del Norte;ks=Corea del Sur;la=Laos;mg=Mongolia;my=Malasia;pp=Papúa Nueva Guinea;rp=Filipinas;sn=Singapur;tt=Timor Oriental;vm=Vietnam;al=Albania;au=Austria;be=Bélgica;bk=Bosnia y Herzegovina;bo=Bielorrusia;bu=Bulgaria;cy=Chipre;da=Dinamarca;ei=Irlanda;en=Estonia;ez=Chequia;fi=Finlandia;fr=Francia;gm=Alemania;gr=Grecia;hr=Croacia;hu=Hungría;ic=Islandia;it=Italia;kv=Kosovo;lg=Letonia;lh=Lituania;lo=Eslovaquia;ls=Liechtenstein;lu=Luxemburgo;md=Moldavia;mj=Montenegro;mk=Macedonia del Norte;mt=Malta;no=Noruega;pl=Polonia;ri=Serbia;ro=Rumanía;si=Eslovenia;up=Ucrania;vt=Ciudad del Vaticano;ae=Emiratos Árabes Unidos;ba=Baréin;ir=Irán;is=Israel;iz=Irak;jo=Jordania;ku=Kuwait;le=Líbano;qa=Catar;sa=Arabia Saudí;sy=Siria;tu=Turquía;ym=Yemen;ca=Canadá;mx=México;us=Estados Unidos;ar=Argentina;bl=Bolivia;br=Brasil;ci=Chile;co=Colombia;ec=Ecuador;gy=Guyana;ns=Surinam;pa=Paraguay;pe=Perú;uy=Uruguay;ve=Venezuela;af=Afganistán;bg=Bangladés;bt=Bután;ce=Sri Lanka;in=India;mv=Maldivas;np=Nepal;pk=Pakistán'''.split(';'))
ART = {'cg': 'la', 'ct': 'la', 'cf': 'el', 'bp': 'las', 'cw': 'las', 'rm': 'las', 'bf': 'las', 'ae': 'los', 'in': 'la', 'vt': 'la', 'dr': 'la', 'us': 'los'}
def con_art(c):
    return (ART[c] + ' ' if c in ART else '') + NOM[c]
DE = {'the UK': 'el Reino Unido', 'UK protectorate status': 'el protectorado británico', 'France': 'Francia', 'Spain': 'España', 'the Soviet Union': 'la Unión Soviética', 'Portugal': 'Portugal', 'Yugoslavia': 'Yugoslavia', 'Japan': 'Japón', 'the Ottoman Empire': 'el Imperio otomano', 'Soviet Russia': 'la Rusia soviética', 'the Netherlands': 'los Países Bajos', 'the State Union of Serbia and Montenegro': 'la Unión de Serbia y Montenegro', 'Belgium': 'Bélgica', 'Ethiopia': 'Etiopía', 'Sudan': 'Sudán', 'Haiti': 'Haití', 'Colombia': 'Colombia', 'China': 'China', 'the US': 'los Estados Unidos', 'US administration': 'la administración estadounidense', 'Russia': 'Rusia', 'Serbia': 'Serbia', 'Brazil': 'Brasil', 'Pakistan': 'Pakistán', 'British India': 'la India británica', 'Malaysian Federation': 'la Federación de Malasia', 'Egypt and the UK': 'Egipto y el Reino Unido', 'France and the UK': 'Francia y el Reino Unido', 'Soviet Russia and Germany': 'la Rusia soviética y Alemania', 'South African mandate': 'el mandato sudafricano', 'the federation of UK colonies': 'la federación de colonias británicas', 'Great Britain': 'Gran Bretaña', 'Denmark': 'Dinamarca', 'the Holy Roman Empire': 'el Sacro Imperio Romano Germánico', 'the Netherlands)': 'los Países Bajos',
      'League of Nations mandate under British administration': 'el mandato británico de la Sociedad de Naciones', 'League of Nations mandate under French administration': 'el mandato francés de la Sociedad de Naciones',
      'UN trusteeship': 'un fideicomiso de la ONU', 'French-administered UN trusteeship': 'un fideicomiso de la ONU administrado por Francia', 'UN trusteeship under Belgian administration': 'un fideicomiso de la ONU administrado por Bélgica',
      'Belgium-administered UN trusteeship': 'un fideicomiso de la ONU administrado por Bélgica', 'the US-administered UN trusteeship': 'un fideicomiso de la ONU administrado por los Estados Unidos',
      'New Zealand-administered UN trusteeship': 'un fideicomiso de la ONU administrado por Nueva Zelanda', 'the Australia-administered UN trusteeship': 'un fideicomiso de la ONU administrado por Australia',
      'the Australia-, NZ-, and UK-administered UN trusteeship': 'un fideicomiso de la ONU administrado por Australia, Nueva Zelanda y el Reino Unido', 'UK control over Afghan foreign affairs': 'el control británico de su política exterior'}
# metrópoli para el color del hito (claves de la paleta de imperios del mapa)
MET = {'el Reino Unido': 'gb', 'el protectorado británico': 'gb', 'la India británica': 'gb', 'la federación de colonias británicas': 'gb', 'Gran Bretaña': 'gb', 'Francia': 'fr', 'España': 'es', 'Portugal': 'pt', 'la Unión Soviética': 'ru', 'la Rusia soviética': 'ru', 'Rusia': 'ru', 'los Países Bajos': 'nl', 'Bélgica': 'be', 'Japón': 'jp', 'el Imperio otomano': 'ot', 'los Estados Unidos': 'us', 'la administración estadounidense': 'us', 'Dinamarca': 'dk',
       'el mandato británico de la Sociedad de Naciones': 'gb', 'el mandato francés de la Sociedad de Naciones': 'fr', 'un fideicomiso de la ONU administrado por Francia': 'fr',
       'un fideicomiso de la ONU administrado por Bélgica': 'be', 'un fideicomiso de la ONU administrado por los Estados Unidos': 'us'}
EXCLUIR = {'ee'}  # la Unión Europea
FECHA = re.compile(r'(?:(\d{1,2}) )?(' + '|'.join(MESES) + r')? ?(\d{4})(?= \(|\s*$|;|\s)')

def coord(t):
    m = re.match(r'\s*(\d+) (\d+) ([NS]), (\d+) (\d+) ([EW])', t or '')
    if not m: return None
    la = int(m.group(1)) + int(m.group(2)) / 60; lo = int(m.group(4)) + int(m.group(5)) / 60
    return [round(-lo if m.group(6) == 'W' else lo, 2), round(-la if m.group(3) == 'S' else la, 2)]

def main(src):
    commit = subprocess.run(['git', '-C', src, 'log', '-1', '--format=%H %cs'], capture_output=True, text=True).stdout.split()
    out, fuera = [], []
    for f in sorted(glob.glob(os.path.join(src, '*', '*.json'))):
        cod = os.path.basename(f)[:2]
        if len(os.path.basename(f)) != 7: continue
        if cod in EXCLUIR: continue
        g = json.load(open(f, encoding='utf-8')).get('Government', {})
        t = re.sub(r'\s+', ' ', g.get('Independence', {}).get('text', '')).strip()
        if not t or t.lower().startswith('none') or cod not in NOM: continue
        # la primera fecha del texto a partir de 1760, con su aclaración entre paréntesis
        sel = None
        for m in re.finditer(r'(?:(?:ca\. )?(\d{1,2}) )?(?:(' + '|'.join(MESES) + r') )?(\d{3,4})(?![\d,])( ?\([^)]*\))?', t):
            if int(m.group(3)) >= 1760 and 'B.C' not in t[m.end():m.end() + 5]:
                sel = m; break
        if not sel: fuera.append(NOM[cod]); continue
        d, mes, a, par = sel.group(1), sel.group(2), sel.group(3), (sel.group(4) or '').strip(' ()')
        desde = a + ('-%02d' % (MESES.index(mes) + 1) if mes else '') + ('-%02d' % int(d) if d and mes else '')
        fe = ((d + ' de ') if d and mes else '') + ((ES_MES[MESES.index(mes)] + ' de ') if mes else '') + a
        mde = re.search(r'\bfrom (.+)$', par)
        indep = bool(mde) or not par or re.search(r'independen|dissolved|split|declared', par)
        de = DE.get(re.split(r';|,| \(', mde.group(1))[0].strip()) if mde else None
        nombre = (('Independencia de ' if indep else 'Fecha nacional de ') + con_art(cod)).replace(' de el ', ' del ')
        art = 'el ' if mes else ''
        if not par:
            nota = ('El World Factbook da como fecha de independencia de %s %s%s.' % (con_art(cod), art, fe)).replace(' de el ', ' del ')
        elif indep:
            nota = ('El %s %s se independiza' % (fe, con_art(cod)) if mes else 'En %s %s se independiza' % (fe, con_art(cod))) + (' de %s.' % de if de else '.')
            nota = nota.replace(' de el ', ' del ')
            if ART.get(cod) in ('los', 'las'): nota = nota.replace(' se independiza', ' se independizan')
        else:
            nota = 'El World Factbook no da para %s una independencia de otra potencia después de 1760; su primera fecha desde entonces es %s%s.' % (con_art(cod), art, fe)
        nota += ' Texto del Factbook: «%s».' % t if len(t) <= 220 else ' Texto del Factbook (abreviado): «%s…».' % t[:217].rstrip()
        x = {'id': 'in-' + cod, 'capa': 'indp', 'tipo': 'evento', 'nombre': nombre, 'desde': desde,
             'lugar': coord(g.get('Capital', {}).get('geographic coordinates', {}).get('text')),
             'certeza': 'h', 'nota': nota, 'fuentes': ['cia-factbook']}
        if de and de in MET: x['metropoli'] = MET[de]
        if not x['lugar']: fuera.append(NOM[cod]); continue
        out.append(x)
    out.sort(key=lambda x: (x['desde'], x['id']))
    D = {'nota': 'Independencias y fechas nacionales de los países desde 1760, según el campo «Independence» del CIA World Factbook (copia abierta factbook.json, CC0). Generado por scripts/moderno/independencias.py; no se edita a mano. El lugar es la capital actual. Fuera, por no tener una fecha desde 1760 en ese campo: ' + ', '.join(sorted(fuera)) + '.',
         'fuente': {'commit': commit[0] if commit else '', 'fecha_commit': commit[1] if len(commit) > 1 else ''},
         'elementos': out}
    open(os.path.join(RAIZ, 'datos', 'moderno', 'independencias.json'), 'w', encoding='utf-8').write(json.dumps(D, ensure_ascii=False, indent=1) + '\n')
    print('independencias: %d países (%d con independencia de otra potencia); fuera: %d' % (len(out), sum(1 for x in out if x['nombre'].startswith('Independencia')), len(fuera)))

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
