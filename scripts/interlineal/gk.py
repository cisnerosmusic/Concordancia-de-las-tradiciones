import csv,sys
F='/tmp/dl/Nestle1904/morph/Nestle1904.csv'
_d=None
def data():
    global _d
    if _d is None:
        _d={}
        with open(F,encoding='utf-8-sig') as f:
            r=csv.reader(f,delimiter='\t');next(r)
            for row in r:
                if len(row)<6:continue
                _d.setdefault(row[0],[]).append((row[1],row[2],row[4].split('&')[0],row[5]))
    return _d
def verse(bcv): return data().get(bcv)
CASE={'N':'nom.','G':'gen.','D':'dat.','A':'ac.','V':'voc.'};NUM={'S':'sg.','P':'pl.'};GEN={'M':'m.','F':'f.','N':'n.'}
TEN={'P':'presente','I':'imperfecto','F':'futuro','A':'aoristo','R':'perfecto','L':'pluscuamperfecto','X':'sin tiempo'}
VOI={'A':'activo','M':'medio','P':'pasivo','E':'medio o pasivo','D':'medio deponente','O':'pasivo deponente','N':'medio o pasivo deponente','Q':'activo impersonal','X':''}
MOO={'I':'indicativo','S':'subjuntivo','O':'optativo','M':'imperativo','N':'infinitivo','P':'participio','R':'participio imperativo'}
POS={'N':'sustantivo','A':'adjetivo','T':'artículo','P':'pronombre personal','R':'pronombre relativo','D':'demostrativo','I':'interrogativo','X':'indefinido','F':'reflexivo','S':'posesivo','K':'correlativo','C':'recíproco','Q':'correlativo interrogativo'}
SIMPLE={'CONJ-N':'conjunción negativa','ADV-I':'adverbio interrogativo','CONJ':'conjunción','PREP':'preposición','ADV':'adverbio','PRT':'partícula','PRT-N':'partícula negativa','COND':'conjunción condicional','INJ':'interjección','HEB':'palabra hebrea','ARAM':'palabra aramea'}
def dec(m):
    if m in SIMPLE: return SIMPLE[m]
    p=m.split('-')
    if p[0]=='V':
        t=p[1];
        while t and t[0].isdigit(): t=t[1:]
        s=" ".join(x for x in ["verbo,",TEN.get(t[0],""),MOO.get(t[2],""),VOI.get(t[1],"")] if x)
        if len(p)>2:
            q=p[2]
            if q[0].isdigit(): s+=f", {q[0]}.ª {NUM.get(q[1],'')}"
            else: s+=' '+' '.join(x for x in [CASE.get(q[0:1],''),NUM.get(q[1:2],''),GEN.get(q[2:3],'')] if x)
        return s
    if p[0] in POS:
        q=p[1] if len(p)>1 else ''
        if q=='PRI': return 'nombre propio indeclinable'
        if q=='NUI': return 'numeral indeclinable'
        if len(p)>2 and p[2]=='C': return POS[p[0]]+' comparativo '+' '.join(x for x in [CASE.get(q[0:1],''),NUM.get(q[1:2],''),GEN.get(q[2:3],'')] if x)
        base=POS[p[0]]
        if q and q[0].isdigit(): return f"{base} {q[0]}.ª "+' '.join(x for x in [CASE.get(q[1:2],''),NUM.get(q[2:3],''),GEN.get(q[3:4],'')] if x)
        return (base+' '+' '.join(x for x in [CASE.get(q[0:1],''),NUM.get(q[1:2],''),GEN.get(q[2:3],'')] if x)).strip()
    return m
if __name__=='__main__':
    for bcv in sys.argv[1:]:
        print('==',bcv)
        for i,(t,m,s,l) in enumerate(verse(bcv) or []): print(i,t,m,'|',dec(m),'|',l,s)

import unicodedata as U,re as _re
_M={'α':'a','β':'b','γ':'g','δ':'d','ε':'e','ζ':'z','η':'ē','θ':'th','ι':'i','κ':'k','λ':'l','μ':'m','ν':'n','ξ':'x','ο':'o','π':'p','ρ':'r','σ':'s','ς':'s','τ':'t','υ':'y','φ':'ph','χ':'ch','ψ':'ps','ω':'ō'}
_ACC={'́':'́','̀':'̀','͂':'̂'}
def tl(word):
    el='’' if word.rstrip(',.;·').endswith('’') else ''
    w=_re.sub(r"[,.;·’'·]",'',word)
    if w.endswith('’'): w=w[:-1]
    d=U.normalize('NFD',w)
    # agrupar letras con sus diacríticos
    L=[]
    for ch in d:
        if U.combining(ch) and L: L[-1][1].append(ch)
        else: L.append([ch,[]])
    out=[];rough=False
    for i,(c,mk) in enumerate(L):
        low=c.lower();cap=c!=low
        if '̔' in mk: rough=True
        prev=L[i-1][0].lower() if i else ''
        if low=='υ' and prev in 'αεηο' and '̈' not in mk: base='u'
        elif low=='γ' and i+1<len(L) and L[i+1][0].lower() in 'γκξχ': base='n'
        else: base=_M.get(low,low)
        acc=''.join(_ACC[m] for m in mk if m in _ACC)
        if acc:
            base=base[:-1]+U.normalize('NFC',base[-1]+acc) if len(base)>1 else U.normalize('NFC',base+acc)
        if cap: base=base[0].upper()+base[1:]
        out.append(base)
    s=''.join(out)
    if rough:
        if s[0].lower()=='r': s=s[0]+'h'+s[1:]
        else: s=('H'+s[0].lower()+s[1:]) if s[0].isupper() else 'h'+s
    return s+el
