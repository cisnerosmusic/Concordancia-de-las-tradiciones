import re,sys,xml.etree.ElementTree as ET
NS={'o':'http://www.bibletechnologies.net/2003/OSIS/namespace'}
D='/tmp/dl/'
_lex=None
def lex():
    global _lex
    if _lex is None:
        t=ET.parse(D+'strongs/hebrew/StrongHebrewG.xml');_lex={}
        for div in t.iter('{%s}div'%NS['o']):
            if div.get('type')!='entry':continue
            w=div.find('o:w',NS)
            if w is None:continue
            n=w.get('ID','').lstrip('H')
            items=[i.text or '' for i in div.iter('{%s}item'%NS['o'])]
            ex=[ ''.join(x.itertext()) for x in div.findall('o:note',NS)]
            _lex[n]=dict(lemma=w.get('lemma'),xlit=w.get('xlit'),items=items,notes=ex)
    return _lex
def verse(book,ch,v):
    t=ET.parse(D+f'morphhb/wlc/{book}.xml')
    for vs in t.iter('{%s}verse'%NS['o']):
        if vs.get('osisID')==f'{book}.{ch}.{v}':
            out=[]
            for w in vs:
                tag=w.tag.split('}')[1]
                if tag=='w': out.append((''.join(w.itertext()),w.get('lemma'),w.get('morph')))
            return out
if __name__=='__main__':
    b,c,v=sys.argv[1:4];L=lex()
    for txt,lem,m in verse(b,c,v):
        nums=re.findall(r'\d+',lem or '')
        print(txt.replace('/','·'),lem,m)
        for n in nums:
            e=L.get(n) or L.get(n.lstrip('0'))
            if e: print('    ',n,e['lemma'],e['xlit'],'|',' ; '.join(e['items'][:6])[:300])
