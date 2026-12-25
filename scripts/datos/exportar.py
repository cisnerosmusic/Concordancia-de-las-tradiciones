"""Regenera los archivos derivados del atlas: datos/ abiertos, LICENCIAS.md y los archivos que la página carga bajo demanda.

Fuentes de verdad: index.html (fuentes, temas, cristianismo, palabras, orden de las fichas), datos/fichas/<id>.json (cada ficha completa),
pasajes.json (todos los pasajes) y datos/interlineal.json (generado por scripts/interlineal/).
Derivados: datos/figuras.json, filas.csv, fuentes.json, fuentes.csv, temas.json, cristianismo.json, palabras.json, licencias.json,
LICENCIAS.md, pasajes/NN.json (pasajes.json repartido en 16 archivos) y datos/interlineal-indice.json.

Uso (desde la raíz del repositorio):
  python3 scripts/datos/exportar.py              escribe los archivos
  python3 scripts/datos/exportar.py --comprobar  no escribe; falla si algo está desfasado
  --raiz DIR                                     trabaja sobre otra copia del sitio
Requiere Node.js (lee las constantes de index.html sin ejecutar la página).
"""
import csv,io,json,os,subprocess,sys
AQUI=os.path.dirname(os.path.abspath(__file__));RAIZ=os.path.abspath(os.path.join(AQUI,'..','..'))
if '--raiz' in sys.argv: RAIZ=os.path.abspath(sys.argv[sys.argv.index('--raiz')+1])
PJN=16
def pjh(k):
    h=0
    for c in k: h=(h*31+ord(c))%1000003
    return h%PJN
sys.path.insert(0,AQUI)
from licencias import CLASES,BIBLIOTECA,ARCHIVOS

def volcar():
    r=subprocess.run(['node',os.path.join(AQUI,'volcar.js'),os.path.join(RAIZ,'atlas','index.html')],capture_output=True,text=True,check=True)
    return json.loads(r.stdout)

def js(o): return json.dumps(o,ensure_ascii=False,indent=1)+'\n'
def tabla(cab,filas):
    b=io.StringIO();w=csv.writer(b,quoting=csv.QUOTE_ALL,lineterminator='\n');w.writerow(cab);w.writerows(filas);return b.getvalue()
def dic(campos,fila): return dict(zip(campos,fila))

def generar():
    D=volcar();out={}
    fichas=[json.load(open(os.path.join(RAIZ,'datos','fichas',f['id']+'.json'),encoding='utf-8')) for f in D['F']]
    for f,l in zip(fichas,D['F']):
        if f['n']!=l['n']: sys.exit('El nombre de la ficha %s no coincide entre index.html y datos/fichas/'%f['id'])
        if f.get('fam')!=l.get('fam'): sys.exit('La familia de la ficha %s no coincide entre index.html y datos/fichas/'%f['id'])
    D['F']=fichas
    out['datos/figuras.json']=js(D['F'])
    out['datos/fuentes.json']=js(D['S'])
    out['datos/palabras.json']=js(D['L'])
    filas=[]
    for f in D['F']:
        for r in f.get('r',[]):
            r=list(r)+['']*(7-len(r)) if len(r)<7 else list(r)
            filas.append([f['id']]+r[:7])
    out['datos/filas.csv']=tabla(['figura','fuente','referencia','que_cuenta','relacion','verificacion','edicion','nota'],filas)
    out['datos/fuentes.csv']=tabla(['id','nombre','tradicion','desde','hasta','lengua','autoria','contexto','texto'],
        [[s.get(k,'') for k in ['id','n','l','a','b','lg','au','cx','tx']] for s in D['S']])
    cat=[];reg=''
    for x in D['MRC']:
        if len(x)==1: reg=x[0];continue
        d=dic(['pais','advocacion','lugar','tipo','fecha','nota','verificacion','destacada'],x);d['destacada']=bool(d.get('destacada'));cat.append({'region':reg,**d})
    out['datos/temas.json']=js({
     'maestros':[dic(['cultura','quien','que','tipo','gigantes','verificacion','nota'],x) for x in D['MG']],
     'marias_destacadas':[dic(['advocacion','tradicion','primera_fuente','reconocimiento','identidad','verificacion','nota'],x) for x in D['MR']],
     'marias_catalogo':cat,
     'orishas_hitos':[dic(['fecha','hecho','verificacion'],x) for x in D['OH']],
     'orishas_tradiciones':[dic(['pais','tradicion','origen','rasgos','verificacion'],x) for x in D['OT']],
     'orishas_patakies':[dic(['orisha','relato','fuente','verificacion'],x) for x in D['OP']],
     'orishas_santos':[dic(['orisha','ambito','cuba','brasil'],x) for x in D['OS']]})
    out['datos/cristianismo.json']=js({
     'ramas':[dic(['id','rama_madre','inicio','fin','carril','familia','nombre','nota','fuente'],x) for x in D['T']],
     'acontecimientos':[dic(['fecha','titulo','que_paso','por_que_importa','fuente'],x) for x in D['E']],
     'pensadores':[dic(['nombre','fechas','lugar','aporte','obra'],x) for x in D['P']],
     'bibliografia':D['B']})
    # licencias
    ix=json.load(open(os.path.join(RAIZ,'biblioteca','rv','indice.json'),encoding='utf-8'))
    carpetas=sorted(d for d in os.listdir(os.path.join(RAIZ,'biblioteca')) if os.path.isdir(os.path.join(RAIZ,'biblioteca',d)))
    falta=[c for c in carpetas if c not in BIBLIOTECA]
    if falta: sys.exit('Carpetas de biblioteca sin licencia asignada en scripts/datos/licencias.py: '+', '.join(falta))
    lic={'clases':CLASES,'biblioteca':{c:{'clase':BIBLIOTECA[c][0],'nota':BIBLIOTECA[c][1],'edicion':(ix['obras'].get(c) or {}).get('edicion',''),'licencia_original':(ix['obras'].get(c) or {}).get('licencia','')} for c in carpetas},
         'archivos':{k:{'clase':v[0],'nota':v[1]} for k,v in ARCHIVOS.items()}}
    out['datos/licencias.json']=js(lic)
    # pasajes repartidos
    P=json.load(open(os.path.join(RAIZ,'pasajes.json'),encoding='utf-8'))
    parts=[{'ediciones':{},'pasajes':{}} for _ in range(PJN)]
    for k,v in P['pasajes'].items():
        q=parts[pjh(k)];q['pasajes'][k]=v;q['ediciones'][v['e']]=P['ediciones'][v['e']]
    for n,q in enumerate(parts): out['pasajes/%02d.json'%n]=json.dumps(q,ensure_ascii=False,separators=(',',':'))
    # índice ligero del interlineal
    I=json.load(open(os.path.join(RAIZ,'datos','interlineal.json'),encoding='utf-8'))
    out['datos/interlineal-indice.json']=json.dumps({'v':I.get('v'),'I':[{k:e[k] for k in ('id','ref','lg','bk','c','v','fig','pal') if k in e} for e in I['I']]},ensure_ascii=False,separators=(',',':'))
    out['LICENCIAS.md']=md(lic)
    return out

ORDEN=['nc','gpl','cc-by-sa','cc-by','mixto','dp','proyecto']
TIT={'nc':'Solo uso no comercial','gpl':'GPL-3.0 de terceros','cc-by-sa':'CC BY-SA 4.0 de terceros','cc-by':'CC BY 4.0 de terceros (citar a sus autores)','mixto':'Archivos mixtos','dp':'Dominio público o CC0','proyecto':'Obra del proyecto (CC BY 4.0)'}
def md(lic):
    L=['# Licencias','',
       'Este archivo se genera con `scripts/datos/exportar.py`; no lo edites a mano.','',
       'La obra del proyecto (textos, traducciones, fichas, datos y código) se publica con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es): puede usarse incluso con fines comerciales, citando la autoría. **Pero el repositorio también contiene material de terceros con otras licencias, algunas solo para uso no comercial.** Antes de reutilizar una carpeta o un archivo, comprueba su clase en esta tabla. La misma información está en `datos/licencias.json`.','']
    B=lic['biblioteca'];A=lic['archivos']
    for c in ORDEN:
        bs=[k for k in B if B[k]['clase']==c];ar=[k for k in A if A[k]['clase']==c]
        if not bs and not ar: continue
        L+=['## '+TIT[c],'',CLASES[c],'','| Ruta | Nota |','|---|---|']
        L+=[f'| `biblioteca/{k}/` | {B[k]["nota"]} |' for k in bs]
        L+=[f'| `{k}` | {A[k]["nota"]} |' for k in ar]
        L+=['']
    return '\n'.join(L)

if __name__=='__main__':
    out=generar();comprobar='--comprobar' in sys.argv;mal=[]
    for ruta,txt in out.items():
        p=os.path.join(RAIZ,ruta);viejo=open(p,encoding='utf-8').read() if os.path.exists(p) else None
        if viejo!=txt:
            mal.append(ruta)
            if not comprobar:
                os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w',encoding='utf-8').write(txt)
    if comprobar:
        if mal: sys.exit('Desfasados respecto a index.html: '+', '.join(mal)+'\nEjecuta: python3 scripts/datos/exportar.py')
        print('datos/ al día')
    else: print('Actualizados:',', '.join(mal) if mal else 'nada')
