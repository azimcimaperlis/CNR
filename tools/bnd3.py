import sys, json, numpy as np, cv2
sys.path.insert(0,sys.argv[1]); from geo import *
P=[p for p in json.load(open(sys.argv[1]+'/bndpts.json')) if p[2]>=3.2]
P=np.array(P)[:,:2]; print('dashes',len(P))
start=np.argmin(np.hypot(P[:,0]+42187.62,P[:,1]-60107.43))
used=np.zeros(len(P),bool); order=[start]; used[start]=True
while True:
    d=np.hypot(*(P-P[order[-1]]).T); d[used]=1e9; j=d.argmin()
    if d[j]>16: break
    order.append(j); used[j]=True
poly=P[order]; print('chained',len(order),'left',int((~used).sum()),'gap to start',np.hypot(*(poly[-1]-poly[0])).round(1))
x,y=poly[:,0],poly[:,1]; A=abs(np.dot(x,np.roll(y,-1))-np.dot(y,np.roll(x,-1)))/2
print('area ha',round(A/1e4,3))
s=1.6; W=int((E1-E0)*s); H=int((N0-N1)*s); img=np.full((H,W,3),255,np.uint8)
cv2.polylines(img,[np.c_[(x-E0)*s,(N0-y)*s].astype(np.int32)],True,(200,0,0),1)
for p in P[~used]: cv2.circle(img,(int((p[0]-E0)*s),int((N0-p[1])*s)),2,(0,0,255),-1)
cv2.imwrite(sys.argv[1]+'/bnd3.png',img)
json.dump(poly.round(2).tolist(),open(sys.argv[1]+'/lot.json','w'))
