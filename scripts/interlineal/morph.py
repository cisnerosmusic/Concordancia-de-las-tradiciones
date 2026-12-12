# Decodifica códigos morfológicos de OSHB al español
G={'m':'m.','f':'f.','b':'m./f.','c':'común'}
N={'s':'sg.','p':'pl.','d':'dual'}
ST={'a':'absoluto','c':'constructo','d':'determinado'}
STEM={'q':'qal','N':'nifal','p':'piel','P':'pual','h':'hifil','H':'hofal','t':'hitpael','o':'polel','O':'polal','r':'hitpolel','m':'poel','M':'poal','k':'palel','K':'pulal','Q':'qal pasivo','l':'pilpel','L':'polpal','f':'hitpalpel','D':'nitpael','j':'pealal','i':'pilel','u':'hotpaal','c':'tifil','v':'hishtafel','w':'nitpael','y':'hitpoel','z':'hitpaal'}
TY={'p':'perfecto','q':'perfecto con waw','i':'imperfecto','w':'imperfecto con waw','h':'cohortativo','j':'yusivo','v':'imperativo','r':'participio activo','s':'participio pasivo','a':'infinitivo absoluto','c':'infinitivo constructo'}
P={'1':'1.ª','2':'2.ª','3':'3.ª'}
PT={'a':'afirmación','d':'artículo','e':'exhortación','i':'interrogativa','j':'interjección','m':'partícula demostrativa','n':'negación','o':'marca de objeto directo','r':'relativo'}
ASTEM={'q':'peal','Q':'peil','u':'hitpeel','p':'pael','P':'hitpaal','a':'afel','h':'hafel','s':'safel','e':'shafel','H':'hofal','i':'itpeel','t':'hitpaal','v':'ishtafal','w':'hitafal','o':'polel','z':'itpoel','r':'hitpolel','f':'hitpalpel','b':'hofal','c':'tifel','m':'poel','l':'palpel','L':'itpalpel','O':'itpolel','G':'itafal'}
AR=False
def seg(s):
    k=s[0];r=s[1:]
    if k=='N':
        t={'c':'sustantivo','g':'gentilicio','p':'nombre propio','x':'sustantivo'}.get(r[:1],'sustantivo')
        if r[:1]=='p':return t
        return ' '.join(x for x in [t,G.get(r[1:2],''),N.get(r[2:3],''),ST.get(r[3:4],'')] if x)
    if k=='V':
        st=(ASTEM if AR else STEM).get(r[:1],r[:1]);ty=TY.get(r[1:2],'')
        rest=r[2:]
        if ty.startswith('participio'): return f'verbo {st}, {ty} '+' '.join(x for x in [G.get(rest[0:1],''),N.get(rest[1:2],''),ST.get(rest[2:3],'')] if x)
        if ty.startswith('infinitivo'): return f'verbo {st}, {ty}'
        return f'verbo {st}, {ty} '+' '.join(x for x in [P.get(rest[0:1],''),G.get(rest[1:2],''),N.get(rest[2:3],'')] if x)
    if k=='A': return 'adjetivo '+' '.join(x for x in [G.get(r[1:2],''),N.get(r[2:3],''),ST.get(r[3:4],'')] if x)
    if k=='P': return 'pronombre '+' '.join(x for x in [P.get(r[1:2],''),G.get(r[2:3],''),N.get(r[3:4],'')] if x)
    if k=='S':
        if r[:1]=='p': return 'sufijo '+' '.join(x for x in [P.get(r[1:2],''),G.get(r[2:3],''),N.get(r[3:4],'')] if x)
        return {'d':'he direccional','h':'he paragógica','n':'nun paragógica'}.get(r[:1],'sufijo')
    if k=='T': return PT.get(r[:1],'partícula')
    if k=='R': return 'preposición' + (' con artículo' if r[:1]=='d' else '')
    if k=='C': return 'conjunción'
    if k=='D': return 'adverbio'
    return s
def dec(m):
    global AR
    AR=m[0]=='A'
    lang='arameo: ' if m[0]=='A' else ''
    return lang+' + '.join(seg(s).strip() for s in m[1:].split('/'))
