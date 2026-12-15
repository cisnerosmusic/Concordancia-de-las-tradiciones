import os as _os
RAIZ_=_os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..'))  # raíz del repositorio
EXT_=_os.environ.get('ATLAS_EXT',_os.path.join(RAIZ_,'..','ext'))  # Natural Earth y ETOPO, descargados aparte
TMP_=_os.environ.get('ATLAS_TMP',_os.path.join(RAIZ_,'..','mapbuild'));_os.makedirs(TMP_,exist_ok=True)  # intermedios
import json,math
S=360.0
def proj(lon,lat):
    l=math.radians(lon);p=math.radians(lat);p2=p*p;p4=p2*p2
    x=l*(0.8707-0.131979*p2+p4*(-0.013791+p4*(0.003971*p2-0.001529*p4)))
    y=p*(1.007226+p2*(0.015085+p4*(-0.044475+0.028874*p2-0.005916*p4)))
    return ((x+2.7355)*S,(1.3*1.0-y)*S)  # y top at lat ~ 84
def dp(pts,eps):
    if len(pts)<3: return pts
    a=pts[0];b=pts[-1];dmax=0;idx=0
    ax,ay=a;bx,by=b;dx=bx-ax;dy=by-ay;L=math.hypot(dx,dy) or 1e-9
    for i in range(1,len(pts)-1):
        px,py=pts[i];d=abs(dy*px-dx*py+bx*ay-by*ax)/L if L>1e-9 else math.hypot(px-ax,py-ay)
        if d>dmax: dmax=d;idx=i
    if dmax>eps: return dp(pts[:idx+1],eps)[:-1]+dp(pts[idx:],eps)
    return [a,b]
def ring_d(ring,eps,closed=True,minpts=4):
    pts=[proj(lo,la) for lo,la in ring if la>-58]
    if len(pts)<minpts: return ''
    if eps>=0.3:
        lo=[(lo,la) for lo,la in ring if la>-58]
        inb=[(8<=a<=62 and 20<=b<=46) for a,b in lo]
        runs=[];cur=[pts[0]];st=inb[0]
        for i in range(1,len(pts)):
            cur.append(pts[i])
            if inb[i]!=st: runs.append((st,cur));cur=[pts[i]];st=inb[i]
        runs.append((st,cur));np=[]
        for st,r in runs:
            q=dp(r,0.04 if st else eps)
            np.extend(q if not np else q[1:])
        pts=np
    else: pts=dp(pts,eps)
    if closed and len(pts)<4: return ''
    out='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    return out+('Z' if closed else '')
def polys(geom):
    t=geom['type'];c=geom['coordinates']
    return [c] if t=='Polygon' else c if t=='MultiPolygon' else []
def lines(geom):
    t=geom['type'];c=geom['coordinates']
    return [c] if t=='LineString' else c if t=='MultiLineString' else []
land=json.load(open(EXT_+'/ne/ne_50m_land.geojson'))
D=[]
for f in land['features']:
    for poly in polys(f['geometry']):
        for ring in poly:
            d=ring_d(ring,0.35)
            if d: D.append(d)
RIV={'Nile','Tigris','Euphrates','Jordan','Indus','Ganges','Huang','Yangtze','Danube','Amu  Darya','Syr  Darya','Usumacinta','Mississippi','Yamuna','Rhine','Volga','Niger'}
riv=json.load(open(EXT_+'/ne/ne_10m_rivers_lake_centerlines.geojson'))
R=[]
for f in riv['features']:
    n=f['properties'].get('name')
    if n in RIV:
        for ln in lines(f['geometry']):
            d=ring_d(ln,0.25,closed=False,minpts=2)
            if d: R.append(d)
lk=json.load(open(EXT_+'/ne/ne_10m_lakes.geojson'))
LK=[]
for f in lk['features']:
    n=f['properties'].get('name')
    if n in ('Dead Sea','Sea of Galilee','Lake Van','Lake Urmia','Lake Victoria','Lake Tana','Lago Titicaca'):
        for poly in polys(f['geometry']):
            d=ring_d(poly[0],0.1,minpts=3)
            if d: LK.append(d)
x0,y0=proj(-180,0);x1,_=proj(180,0);_,yb=proj(0,-58);_,yt=proj(0,84)
out={'v':1,'w':round(x1-x0+2),'h':round(yb-yt+2),'ox':0,'oy':round(yt),'land':' '.join(D),'riv':' '.join(R),'lake':' '.join(LK),
 'src':'Natural Earth (dominio público): tierras 1:50m, ríos y lagos 1:10m. Proyección Natural Earth I.'}

json.dump(out,open(RAIZ_+'/datos/mapa-base.json','w'),ensure_ascii=False,separators=(',',':'))
print(out['w'],out['h'],out['oy'],len(out['land'])//1024,'KB land',len(out['riv'])//1024,'KB riv',len(LK))
