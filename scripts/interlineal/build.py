import json,re,sys
sys.path.insert(0,'/home/claude/interlin')
from oshb import verse,lex
from morph import dec
from entries import E,PAL
L=lex()
SRC='Texto hebreo y arameo: Códice de Leningrado (Westminster Leningrad Codex, dominio público). Lemas y morfología: Open Scriptures Hebrew Bible (CC BY 4.0). Glosas y traducción literal del proyecto, a partir de las definiciones de Brown-Driver-Briggs y de Strong (dominio público).'
BK={'Gen':'GEN','Exod':'EXO','Isa':'ISA','Job':'JOB','Dan':'DAN','Lev':'LEV','Ps':'PSA','Song':'SNG','Jer':'JER','Neh':'NEH'}
B='/home/claude/concordancia/biblioteca/'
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
    out.append(dict(id=e['id'],lg='heb',ref=e['ref'],bk=code,c=e['c'],v=e['v'],key=e['key'],t=toks,lit=e['lit'],rv=rv,breve=e['breve'],nota=e['nota'],fig=e['fig'],pal=[k for k,v in PAL.items() if v==e['id']]))
json.dump(dict(v=2,src={'heb':SRC},I=out),open('/home/claude/concordancia/datos/interlineal.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'entradas',sum(len(o['t']) for o in out),'palabras')
for o in out:
    for k in ('lit','breve','nota'):
        s=json.dumps(o[k],ensure_ascii=False)
        if ', y ' in s or '—' in s: print('ESTILO',o['id'],k)
