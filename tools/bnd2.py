import pymupdf, sys, json, numpy as np, cv2
sys.path.insert(0,sys.argv[2]); from geo import *
d=pymupdf.open(sys.argv[1]); s=1.6
W=int((E1-E0)*s); H=int((N0-N1)*s); img=np.full((H,W,3),255,np.uint8)
pts=[]
import collections; c2=collections.Counter()
for pi,Nf in ((35,N_north),(36,N_south)):
    for o in d[pi].get_drawings():
        c=o.get('fill'); 
        if o['type']!='fs' or c is None or max(c)>0.02: continue
        r=o['rect']
        if r.width>12 or r.height>12: continue
        if not (60<r.x0<1973 and 51<r.y0<1635): continue
        c2[(round(max(r.width,r.height)),len(o['items']))]+=1
        e=E_of((r.x0+r.x1)/2); n=Nf((r.y0+r.y1)/2); pts.append((e,n,max(r.width,r.height)))
        cv2.circle(img,(int((e-E0)*s),int((N0-n)*s)),1,(0,0,0),-1)
print(len(pts),c2.most_common(12))
for e in range(-42200,-41550,100): cv2.line(img,(int((e-E0)*s),0),(int((e-E0)*s),H),(200,230,200),1)
for n in range(60100,61050,100): cv2.line(img,(0,int((N0-n)*s)),(W,int((N0-n)*s)),(200,230,200),1); cv2.putText(img,str(n),(2,int((N0-n)*s)-2),cv2.FONT_HERSHEY_SIMPLEX,0.35,(0,120,0),1)
cv2.imwrite(sys.argv[2]+'/bnd2.png',img); json.dump(pts,open(sys.argv[2]+'/bndpts.json','w'))
