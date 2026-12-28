import sys, json, numpy as np, cv2
W_=sys.argv[1]; sys.path.insert(0,W_); from geo import *
dj=json.load(open(W_+'/dem.json')); G=[o for o in dj['pts'] if not o['pit']]
D=np.load(W_+'/dem.npy'); H,W=D.shape
def R(e0,e1,n0,n1): return [(e0,n1),(e1,n1),(e1,n0),(e0,n0)]
Z={
 'pj':('Pokok Jati',[(-42232,60128),(-42187,60107),(-42178,60160),(-42168,60250),(-42150,60345),(-42200,60350)]),
 'kolam':('Kolam',R(-42140,-41990,60235,60345)),
 'chuping':('Lot 2700',R(-41965,-41840,60225,60320)),
 'siding':('Landasan dalam plant',R(-42100,-41640,60345,60420)),
 'silo_s':('Silo & pond selatan',R(-41990,-41830,60430,60540)),
 'gyp':('Gypsum & sand',R(-42190,-42000,60420,60510)),
 'ws':('Workshop & Ketapang',R(-41960,-41760,60600,60680)),
 'pt124':('PT124',R(-42010,-41925,60680,60760)),
 'pack':('Silo & packing barat',R(-42150,-42020,60590,60700)),
 'gate':('Pintu lori',R(-41760,-41650,60590,60690)),
 'office':('Pejabat',R(-41900,-41720,60760,60880)),
 'coalW':('Tapak stor arang',R(-42075,-41965,60790,60940)),
 'stock':('Stok arang utara',R(-42060,-41930,60940,61025)),
 'westrail':('Jalur barat',R(-42125,-42070,60700,60900)),
}
res={}
for k,(nm,poly) in Z.items():
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array([((e-E0),(N0-n)) for e,n in poly],np.int32)],1)
    zs=np.array([o['z'] for o in G if 0<=int(N0-o['N'])<H and 0<=int(o['E']-E0)<W and m[int(N0-o['N']),int(o['E']-E0)]])
    surf=D[(m>0)&np.isfinite(D)]
    res[k]=dict(name=nm,poly=poly,n=len(zs),min=float(zs.min()),p10=float(np.percentile(zs,10)),med=float(np.median(zs)),p90=float(np.percentile(zs,90)),max=float(zs.max()),smed=float(np.median(surf)))
for k,r in sorted(res.items(),key=lambda kv:kv[1]['med']): print(k.ljust(9),r['name'].ljust(22),'n',str(r['n']).rjust(3),'min %.2f p10 %.2f med %.2f p90 %.2f max %.2f | surf med %.2f'%(r['min'],r['p10'],r['med'],r['p90'],r['max'],r['smed']))
json.dump(res,open(W_+'/zones.json','w'))
# workshop vs surrounding road detail
def pts(e0,e1,n0,n1): return sorted(o['z'] for o in G if e0<=o['E']<=e1 and n0<=o['N']<=n1)
print('workshop bldg perimeter',pts(-41945,-41850,60630,60680))
print('north of workshop (1.2m drain/road)',pts(-41945,-41850,60680,60700))
print('ketapang',pts(-41850,-41760,60610,60680))
# failed dots near stockpile? count IL list near workshop
L=json.load(open(W_+'/levels.json')); print('IL near workshop',[(o['z'],o['E'],o['N']) for o in L if o['il'] and -41970<o['E']<-41750 and 60590<o['N']<60720])
