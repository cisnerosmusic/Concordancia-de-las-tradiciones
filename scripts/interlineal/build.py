import json,re,sys
import os
_AQUI=os.path.dirname(os.path.abspath(__file__));RAIZ_=os.path.normpath(os.path.join(_AQUI,'..','..'))
sys.path.insert(0,_AQUI)
from oshb import verse,lex
from morph import dec
from entries import E,PAL
from entries_gr import G,PALG
import gk
L=lex()
SRC='Texto hebreo y arameo: Códice de Leningrado (Westminster Leningrad Codex, dominio público). Lemas y morfología: Open Scriptures Hebrew Bible (CC BY 4.0). Glosas y traducción literal del proyecto, a partir de las definiciones de Brown-Driver-Briggs y de Strong (dominio público).'
BK={'Gen':'GEN','Exod':'EXO','Isa':'ISA','Job':'JOB','Dan':'DAN','Lev':'LEV','Ps':'PSA','Song':'SNG','Jer':'JER','Neh':'NEH'}
B=RAIZ_+'/biblioteca/'
out=[]
for e in E:
    vs=verse(e['b'],str(e['c']),str(e['v']))
    assert len(vs)==len(e['tr'])==len(e['gl']),(e['id'],len(vs),len(e['tr']),len(e['gl']))
    toks=[]
    for j,((txt,lem,m),t,g) in enumerate(zip(vs,e['tr'],e['gl'])):
        nums=[e['lfix'][j]] if j in e.get('lfix',{}) else re.findall(r'\d+',lem or '')
        lems=' · '.join(f"{L[n]['lemma']} (Strong {n})" for n in nums if n in L)
        toks.append([txt.replace('/',''),t,g,dec(e.get('mfix',{}).get(j,m)),lems])
    code=BK[e['b']]
    rv=[x[1] for x in json.load(open(B+f'rv/{code}.json'))['c'][str(e['c'])] if x[0]==e['v']][0]
    out.append(dict(id=e['id'],lg='heb',ref=e['ref'],bk=code,c=e['c'],v=e['v'],key=e['key'],t=toks,lit=e['lit'],rv=rv,breve=e['breve'],nota=e['nota'],fig=e['fig'],pal=[k for k,v in PAL.items() if v==e['id']]+[k for k,v in PALG.items() if e['id'] in v]))
BKG={'Matt':'MAT','Mark':'MRK','Luke':'LUK','John':'JHN','Rom':'ROM','1Cor':'1CO','Gal':'GAL','Heb':'HEB','Jude':'JUD','Rev':'REV'}
SRCG='Texto griego: Nestle 1904 (dominio público). Lemas y morfología: biblicalhumanities.org, análisis de Ulrik Sandborg-Petersen sobre el trabajo de Maurice A. Robinson (CC0). Transliteración, glosas y traducción literal del proyecto.'
for e in G:
    vs=gk.verse(e['bcv']);assert vs and len(vs)==len(e['gl']),(e['id'],len(vs or []),len(e['gl']))
    bk,cv=e['bcv'].rsplit(' ',1);c,v=cv.split(':');code=BKG[bk]
    toks=[[t,gk.tl(t),g,gk.dec(m),f"{l} (Strong {n})"] for (t,m,n,l),g in zip(vs,e['gl'])]
    rv=[x[1] for x in json.load(open(B+f'rv/{code}.json'))['c'][c] if x[0]==int(v)][0]
    out.append(dict(id=e['id'],lg='grc',ref=e['ref'],bk=code,c=int(c),v=int(v),key=e['key'],t=toks,lit=e['lit'],rv=rv,breve=e['breve'],nota=e['nota'],fig=e['fig'],pal=[k for k,vv in PALG.items() if e['id'] in vv]))
from entries_p4 import P
RVL={'cor':'Traducción del Corán en la Biblioteca','gez':'1 Enoc en la Biblioteca (desde Charles)','GAT':'Gathas en la Biblioteca (desde Mills)','ZAM':'Zamyad Yasht en la Biblioteca (desde Darmesteter)'}
SRCX={'ara':'Texto árabe: Corán en escritura uthmaní, lectura de Ḥafṣ (dominio público). Transliteración, análisis gramatical y glosas del proyecto, revisados con la gramática árabe de W. Wright (3.ª ed., 1896–1898, dominio público).',
 'gez':'Texto ge’ez: edición de Dillmann (1851, dominio público) en la transcripción de Michal Jerabek y Ran HaCohen (uso no comercial). Transliteración, análisis y glosas del proyecto, revisados con la gramática (1857) y el léxico (1865) de Dillmann, de dominio público.',
 'ave':'Texto avéstico: edición de Geldner (1886–1896, dominio público) en la transcripción de Joseph H. Peterson (CC BY 4.0). Análisis y glosas del proyecto, revisados con el diccionario de Bartholomae (1904) y la gramática de Jackson (1892), de dominio público. Las Gathas admiten traducciones muy distintas; las glosas siguen la interpretación más común.'}
import re as _r
for e in P:
    k=e['src'][0]
    if k=='cor':
        _,su,v=e['src'];d=json.load(open(B+f'cor/COR-{su}.json'));row=[x for x in d['v'] if x[0]==v][0]
        ar=row[1].replace('عِلۡمٍ','عِلۡمٍ ').split();assert len(ar)==len(e['t']),(e['id'],len(ar),len(e['t']))
        toks=[[o,t,g,m,l] for o,(t,g,m,l) in zip(ar,e['t'])];rv=row[2];bk,c=('COR',su);lab=RVL['cor']
    elif k=='gez':
        _,c,v=e['src'];g=[x for x in json.load(open(B+'gez/EN1.json'))['c'][c] if x[0]==v][0][1]
        ws=[w for w in g.replace('።','').split(' ፡ ')];ws=[w.strip() for w in ws if w.strip()]
        assert len(ws)==len(e['t']),(e['id'],len(ws),len(e['t']))
        toks=[[o,t,gg,m,l] for o,(t,gg,m,l) in zip(ws,e['t'])]
        rv=[x for x in json.load(open(B+'en1/EN1.json'))['c'][c] if x[0]==v][0][1];bk='EN1';lab=RVL['gez']
    else:
        _,code,c,v=e['src'];row=[x for x in json.load(open(B+f'ave/{code}.json'))['c'][c] if x[0]==v][0]
        sc=[w.strip(' .,') for w in row[1].split('⸱') if w.strip(' .,')];tl=row[3].rstrip('.,').replace(',','').split()
        for i in e.get('merge',[]): sc[i:i+2]=[sc[i]+'⸱'+sc[i+1]]
        assert len(sc)==len(tl)==len(e['gl'])==len(e['m'])==len(e['lem']),(e['id'],len(sc),len(tl),len(e['gl']),len(e['m']),len(e['lem']))
        toks=[[o,t,g,m,l] for o,t,g,m,l in zip(sc,tl,e['gl'],e['m'],e['lem'])]
        rv=[x for x in json.load(open(B+f'{code.lower()}/{code}.json'))['c'][c] if x[0]==v][0][1];bk=code;lab=RVL[code]
    out.append(dict(id=e['id'],lg=e['lg'],ref=e['ref'],bk=bk,c=int(c),v=v,key=e['key'],t=toks,lit=e['lit'],rv=rv,rvl=lab,breve=e['breve'],nota=e['nota'],fig=e['fig'],pal=[]))
json.dump(dict(v=4,src={'heb':SRC,'grc':SRCG,**SRCX},I=out),open(RAIZ_+'/datos/interlineal.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'entradas',sum(len(o['t']) for o in out),'palabras')
for o in out:
    for k in ('lit','breve','nota'):
        s=json.dumps(o[k],ensure_ascii=False)
        if ', y ' in s or '—' in s: print('ESTILO',o['id'],k)
