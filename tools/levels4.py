# Step 4: decode values, find IL prefixes, attach survey points, world coords
import sys, pickle, math, json, collections, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,sys.argv[1]); from geo import *
outdir=sys.argv[1]
allg,allp=pickle.load(open(outdir+'/glyphs.pkl','rb'))
labs,shapes,T=pickle.load(open(outdir+'/lab3.pkl','rb'))
DIG='1657408932'
dec=collections.defaultdict(dict); bad=0; dists=[]
for li,pos,L2,hor in shapes:
    best=(9,None)
    for ti,t in enumerate(T):
        if len(t[0])==len(L2):
            dd=np.abs(t[0]-L2).mean()
            if dd<best[0]: best=(dd,DIG[ti])
    dists.append(best[0])
    dec[li][pos]=best[1] if best[0]<0.45 else None
print('match dist pct',np.percentile(dists,[50,90,99,100]).round(3))
pre={}
for pi,G in allg.items():
    bb=np.array([[g[:,0].min(),g[:,1].min(),g[:,0].max(),g[:,1].max()] for g in G])
    pre[pi]=(np.c_[(bb[:,0]+bb[:,2])/2,(bb[:,1]+bb[:,3])/2], cKDTree(np.c_[(bb[:,0]+bb[:,2])/2,(bb[:,1]+bb[:,3])/2]), cKDTree(np.array(allp[pi])), np.array(allp[pi]))
allmem={pi:set() for pi in allg}
for pi,di,p,u in labs: allmem[pi]|=set(p)|{di}
out=[]; offs=[]; nil=0; nrej=0
for li,(pi,di,p,u) in enumerate(labs):
    ds=dec[li]
    if any(ds.get(i) is None for i in range(5)): nrej+=1; continue
    z=float(f"{ds[0]}{ds[1]}.{ds[2]}{ds[3]}{ds[4]}")
    cen,tg,tp,P=pre[pi]; c0=cen[di]; dn=np.array([-u[1],u[0]])
    mem=set(p)|{di}
    npre=0
    for k in tg.query_ball_point(c0,24):
        if k in mem or k in allmem[pi]: continue
        a=(cen[k]-c0)@u; b=(cen[k]-c0)@dn
        if -22<a<-9.6 and abs(b+2.1)<2.6: npre+=1
    il = npre>=2
    # survey point: nearest to label start-top area
    a0=c0+u*(-8.3)+dn*(1.7)   # standard insertion point
    dd,j=tp.query(a0)
    pt=P[j] if dd<11 else None
    if pt is not None: offs.append(((pt-c0)@u,(pt-c0)@dn))
    xy=pt if pt is not None else a0
    E=E_of(xy[0]); N=N_north(xy[1]) if pi==35 else N_south(xy[1])
    out.append(dict(z=z,E=round(E,2),N=round(N,2),il=il,pg=pi+1,pt=pt is not None,rot=round(math.degrees(math.atan2(u[1],u[0])),1)))
    nil+=il
offs=np.array(offs)
print('labels',len(out),'IL',nil,'rejected',nrej,'with point',int(sum(o['pt'] for o in out)))
print('offset a pct',np.percentile(offs[:,0],[5,25,50,75,95]).round(1),'b',np.percentile(offs[:,1],[5,25,50,75,95]).round(1))
zs=np.array([o['z'] for o in out if not o['il']])
print('ground z: n',len(zs),'min',zs.min(),'max',zs.max(),'pct',np.percentile(zs,[1,5,25,50,75,95,99]).round(2))
print('hist',np.histogram(zs,bins=[0,10,13,14,14.5,15,15.5,16,16.5,17,17.5,18,19,20,25,100]))
print('rot!=0',sum(1 for o in out if abs(o['rot'])>1))
import pymupdf, re
d=pymupdf.open(sys.argv[2]); nt=0
for pi in (35,36):
    for b in d[pi].get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans']).strip().replace(' ','.')
            m=re.fullmatch(r'(IL[:=.]*)?(\d\d\.\d{2,3})',t)
            if not m: continue
            x=(l['bbox'][0]+l['bbox'][2])/2; y=(l['bbox'][1]+l['bbox'][3])/2
            if not (60<x<1973 and 51<y<1635): continue
            out.append(dict(z=float(m.group(2)),E=round(E_of(x),2),N=round(N_north(y) if pi==35 else N_south(y),2),il=bool(m.group(1)),pg=pi+1,pt=False,rot=round(math.degrees(math.atan2(l['dir'][1],l['dir'][0])),1),txt=True)); nt+=1
print('text labels added',nt,[ (o['z'],o['il']) for o in out if o.get('txt')])
print('TOTAL',len(out),'ground',sum(1 for o in out if not o['il']),'IL',sum(1 for o in out if o['il']))
json.dump(out,open(outdir+'/levels.json','w'))
