# Build ground surface (TIN) from spot levels, mask, find closed depressions (priority-flood)
import sys, json, heapq, numpy as np, cv2
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
W_=sys.argv[1]; sys.path.insert(0,W_); from geo import *
L=json.load(open(W_+'/levels.json')); lot=np.array(json.load(open(W_+'/lot.json')))
g=1.0; W=int((E1-E0)/g); H=int((N0-N1)/g)
lotmask=np.zeros((H,W),np.uint8); cv2.fillPoly(lotmask,[np.c_[(lot[:,0]-E0)/g,(N0-lot[:,1])/g].astype(np.int32)],1)
lotbuf=cv2.dilate(lotmask,np.ones((9,9),np.uint8))
def inlot(o,m): 
    x=int((o['E']-E0)/g); y=int((N0-o['N'])/g); return 0<=x<W and 0<=y<H and m[y,x]
G=[o for o in L if not o['il'] and inlot(o,lotbuf)]
print('ground pts in lot',len(G),'of',sum(1 for o in L if not o['il']))
P=np.array([(o['E'],o['N']) for o in G]); Z=np.array([o['z'] for o in G])
t=cKDTree(P); out=np.zeros(len(G),bool)
for i,nb in enumerate(t.query_ball_point(P,20)):
    nb=[j for j in nb if j!=i]
    if len(nb)>=3 and Z[i]<np.median(Z[nb])-1.0: out[i]=True
print('pit outliers (likely drain/sump beds):',[(G[i]['z'],G[i]['E'],G[i]['N']) for i in np.where(out)[0]])
for i,o in enumerate(G): o['pit']=bool(out[i])
P2=P[~out]; Z2=Z[~out]
f=LinearNDInterpolator(P2,Z2)
xs=E0+(np.arange(W)+0.5)*g; ys=N0-(np.arange(H)+0.5)*g; XX,YY=np.meshgrid(xs,ys)
D=f(XX,YY); dist,_=cKDTree(P2).query(np.c_[XX.ravel(),YY.ravel()]); dist=dist.reshape(H,W)
mask=(lotmask>0)&np.isfinite(D)&(dist<=30)
D=np.where(mask,D,np.nan)
print('covered ha',mask.sum()*g*g/1e4,'lot ha',lotmask.sum()*g*g/1e4)
zin=D[mask]; print('surface pct',np.percentile(zin,[0,2,10,25,50,75,90,98,100]).round(2))
# priority flood (outlets = mask edge)
F=np.full((H,W),np.inf); seen=~mask; heap=[]
edge=mask&~ndi.binary_erosion(mask)
for y,x in zip(*np.where(edge)): heapq.heappush(heap,(D[y,x],y,x)); seen[y,x]=True; F[y,x]=D[y,x]
while heap:
    z,y,x=heapq.heappop(heap)
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
        yy,xx=y+dy,x+dx
        if 0<=yy<H and 0<=xx<W and not seen[yy,xx]:
            seen[yy,xx]=True; F[yy,xx]=max(D[yy,xx],z); heapq.heappush(heap,(F[yy,xx],yy,xx))
dep=np.where(mask,F-D,0); dep[~np.isfinite(dep)]=0
lab,n=ndi.label(dep>0.05)
res=[]
for i in range(1,n+1):
    m=lab==i; a=m.sum()*g*g; dmax=dep[m].max()
    if a<200 or dmax<0.15: continue
    yy,xx=np.where(m); k=dep[m].argmax()
    res.append(dict(id=i,area=float(a),depth=float(dmax),vol=float(dep[m].sum()*g*g),zmin=float(D[m].min()),spill=float(F[m].max()),
                    E=float(xs[xx[k]]),N=float(ys[yy[k]]),npts=int(sum(1 for p in P2 if m[int((N0-p[1])/g),int((p[0]-E0)/g)] ))))
res.sort(key=lambda r:-r['vol'])
for r in res[:30]: print({k:(round(v,2) if isinstance(v,float) else v) for k,v in r.items()})
print('n depressions',len(res))
np.save(W_+'/dem.npy',D); np.save(W_+'/dep.npy',dep); np.save(W_+'/lab.npy',lab)
json.dump(dict(dep=res,pts=G),open(W_+'/dem.json','w'))
