import pymupdf, sys, pickle, os, json, numpy as np, cv2
sys.path.insert(0,sys.argv[2]); from redraw import *; from geo import *
from PIL import Image, ImageDraw
F,WD,OUT=sys.argv[1],sys.argv[2],sys.argv[3]; s=4.4
W=int(round((E1-E0)*s)); H=int(round((N0-N1)*s)); k=s/K
d=pymupdf.open(F)
def drawings(pn):
    f=f'{WD}/dr{pn}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    dr=d[pn-1].get_drawings(); pickle.dump(dr,open(f,'wb')); return dr
C=lambda g: (tuple(round(x,2) for x in g['color']) if g.get('color') else None)
import math, collections
BLD=((1.0,0.62,0.5),(1.0,0.75,0.0),(0.62,0.5,1.0)); WAT=((0.0,0.5,1.0),(0.0,0.75,1.0),(0.0,0.0,1.0),(0.0,0.0,0.68))
def ang(g,minlen=3.2):
    if len(g['items'])!=1 or g['items'][0][0]!='l': return None
    a,b=g['items'][0][1],g['items'][0][2]
    if math.hypot(b.x-a.x,b.y-a.y)<minlen: return None
    return round(math.degrees(math.atan2(b.y-a.y,b.x-a.x))%180)%180
HANG={}
def modes(dr,cols):
    c=collections.Counter(ang(g,8) for g in dr if g['type']=='s' and C(g) in cols); c.pop(None,None); tot=sum(c.values()) or 1
    mc=c.most_common(4); m=([mc[0][0]]+[a for a,n in mc[1:] if n/tot>0.2 and abs(a-mc[0][0])>3]) if mc and mc[0][1]>=30 else []; print('hatch angles',cols[0],mc,tot,m); return m
def is_hatch(g,key):
    a=ang(g); return a is not None and any(min(abs(a-m),180-abs(a-m))<=2 for m in HANG[key])
def layer_of(g):
    if g['type']!='s': return None
    c=C(g); w=round(g.get('width') or 0,2)
    if c==(0,0,0): return 'cad' if w==0.48 else None
    if c==(0.0,0.04,0.59): return None
    if c in BLD:
        if is_hatch(g,'b'): return 'hatch'
        r=g['rect']; return 'bld' if max(r.width,r.height)>=3.2 else 'dots'
    if c==(1.0,0.0,0.25): return 'road'
    if c in WAT: return 'whatch' if is_hatch(g,'w') else 'water'
    if c==(1.0,0.0,1.0): return 'rail'
    if c==(0.73,0.73,0.73): return 'veg'
    if c==(1.0,0.5,1.0): return None
    return 'other'
LW={'dots':0.9,'bld':0.75,'hatch':0.9,'road':0.7,'water':1.0,'whatch':0.9,'rail':0.8,'veg':0.6,'cad':0.5,'other':0.6}
cN=[(40,1338,170,1364),(1535,1338,1650,1364)]; cS=[(40,40,170,64),(1535,40,1650,64)]
whN=[(1095,250,1640,432),(1125,432,1640,600)]+cN
whS=[(1118,688,1374,778),(1283,775,1640,868),(1035,850,1375,968)]+cS
def sheet(pn,white):
    p=d[pn-1]; dr=drawings(pn); out={}
    HANG['b']=modes(dr,BLD); HANG['w']=modes(dr,WAT)
    for name in LW:
        nd=pymupdf.open(); q=nd.new_page(width=p.rect.width,height=p.rect.height); sh=q.new_shape(); n=0
        for g in dr:
            if layer_of(g)==name: draw(sh,g,color=(0,0,0),width=LW[name]); n+=1
        sh.commit(); pm=q.get_pixmap(matrix=pymupdf.Matrix(k,k),clip=pymupdf.Rect(60,51,1973,1635),alpha=False,colorspace=pymupdf.csGRAY)
        im=255-np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w).copy()
        for (a,b,c,e) in white:
            x0=int((a*1.2-60)*k); y0=int((b*1.2-51)*k); x1=int((c*1.2-60)*k); y1=int((e*1.2-51)*k)
            im[max(y0,0):max(y1,0), max(x0,0):max(x1,0)]=0
        out[name]=im; print(pn,name,n,im.shape,flush=True)
    return out
A={n:np.zeros((H,W),np.uint8) for n in LW}; sm=int((N0-SEAM)*s)
for (pn,Nf,wh,top) in [(37,N_south,whS,False),(36,N_north,whN,True)]:
    L=sheet(pn,wh); ox=int(round((E_of(60)-E0)*s)); oy=int(round((N0-Nf(51))*s))
    for n,im in L.items():
        h,w=im.shape; y0=max(oy,0); y1=min(oy+h,H); x0=max(ox,0); x1=min(ox+w,W)
        if top: y1=min(y1,sm)
        else: y0=max(y0,sm)
        A[n][y0:y1,x0:x1]=im[y0-oy:y1-oy,x0-ox:x1-ox]
np.savez_compressed(f'{WD}/layers.npz',**A); print('saved')
