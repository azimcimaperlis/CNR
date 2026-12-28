# Step 3: dot-centric label assembly, de-rotation, template clustering
import sys, pickle, math, collections, numpy as np, cv2
from scipy.spatial import cKDTree
outdir=sys.argv[1]
allg,allp=pickle.load(open(outdir+'/glyphs.pkl','rb'))
EXP=[-7.8,-3.3,3.6,8.0,12.35]; PERP=-2.1
labs=[]
for pi,G in allg.items():
    bb=np.array([[g[:,0].min(),g[:,1].min(),g[:,0].max(),g[:,1].max()] for g in G])
    cen=np.c_[(bb[:,0]+bb[:,2])/2,(bb[:,1]+bb[:,3])/2]
    size=np.maximum(bb[:,2]-bb[:,0],bb[:,3]-bb[:,1])
    big=np.where(size>=3.9)[0]; dots=np.where(size<=0.8)[0]
    t=cKDTree(cen[big])
    nd=0
    for di in dots:
        c0=cen[di]; nb=[big[j] for j in t.query_ball_point(c0,13.6)]
        best=None
        for j in nb:
            v=cen[j]-c0; dist=np.hypot(*v)
            if dist<11.0: continue
            phi=math.asin(min(1,2.1/dist)); ang=math.atan2(v[1],v[0])+phi   # local y(down) of digits is -2.1
            u=np.array([math.cos(ang),math.sin(ang)]); dn=np.array([-u[1],u[0]])
            loc=[((cen[k]-c0)@u,(cen[k]-c0)@dn,k) for k in nb]
            pick=[]; err=0
            for e in EXP:
                cand=[(abs(a-e)+2*abs(b-PERP),k) for a,b,k in loc if abs(a-e)<1.5 and abs(b-PERP)<0.7]
                if not cand: break
                cand.sort(); pick.append(cand[0][1]); err+=cand[0][0]
            if len(pick)==5 and len(set(pick))==5 and (best is None or err<best[0]): best=(err,pick,u)
        if best:
            # refine u from first/last digit centres
            p=best[1]; labs.append((pi,int(di),p,best[2])); nd+=1
    print('page',pi+1,'dots',len(dots),'labels',nd)
    allg[pi]=(G,bb,cen,size)
# local-frame glyph shapes
def local(pi,k,di,u):
    G,bb,cen,size=allg[pi]; dn=np.array([-u[1],u[0]])
    q=(G[k]-cen[di]); L=np.c_[q@u,q@dn]
    return L
shapes=[]
for li,(pi,di,p,u) in enumerate(labs):
    for pos,k in enumerate(p):
        L=local(pi,k,di,u); L2=L-L.min(0)
        shapes.append((li,pos,L2,abs(u[0])>0.9999 and u[0]>0))
# templates from horizontal labels
T=[]  # (pts, count)
for li,pos,L2,hor in shapes:
    if not hor: continue
    for t in T:
        if len(t[0])==len(L2) and np.abs(t[0]-L2).mean()<0.2: t[1]+=1; break
    else: T.append([L2,1])
T.sort(key=lambda t:-t[1])
print('templates',[(len(t[0]),t[1]) for t in T])
pickle.dump((labs,shapes,T),open(outdir+'/lab3.pkl','wb'))
n=len(T); sc=22; img=np.full((150,110*min(n,24)),255,np.uint8)
for i,t in enumerate(T[:24]):
    pts=(t[0]*sc+[i*110+15,15]).astype(np.int32)
    cv2.polylines(img,[pts],False,0,2,cv2.LINE_AA)
    cv2.putText(img,f"{i}:{t[1]}",(i*110+5,142),cv2.FONT_HERSHEY_SIMPLEX,0.5,0,1)
cv2.imwrite(outdir+'/templates.png',img)
