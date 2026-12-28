import json, math, sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0,sys.argv[1]); from geo import *
OUT,PAGE=sys.argv[2],sys.argv[3]; s=4.4
X=lambda e:round((e-E0)*s,1); Y=lambda n:round((N0-n)*s,1)
bc=json.load(open(OUT+'/blue_cl.json')); segs=bc['segs']; cl=bc['cl']
def sep(e): return 60960-0.14*(e+42050)
groups={'pond':[], 'cutoff':[], 'outlet':[], 'rail':[], 'transfer':[]}
def mid(sg): return ((sg[0][0]+sg[1][0])/2,(sg[0][1]+sg[1][1])/2)
for i in cl['748']:
    e,n=mid(segs[i]); groups['pond' if (n>sep(e) and e>-42053) else 'cutoff'].append(i)
for i in cl['1613']:
    e,n=mid(segs[i]); groups['outlet' if (n>61014 and e>-42077) else 'rail'].append(i)
groups['transfer']=cl['819']
def path(ids):
    # chain segments greedily into polylines to shrink output
    out=[]; 
    for i in ids:
        a,b=segs[i][0],segs[i][1]
        out.append(f"M{X(a[0])} {Y(a[1])}L{X(b[0])} {Y(b[1])}")
    return ''.join(out)
paths={k:path(v) for k,v in groups.items()}
for k,v in groups.items():
    L=sum(math.dist(segs[i][0],segs[i][1]) for i in v); print(k,len(v),'len',round(L))
# road polygon from stipple
v=json.load(open(OUT+'/vec.json'))['stip']; r=2.5
W=int((E1-E0)*r); H=int((N0-N1)*r); m=np.zeros((H,W),np.uint8)
for o in v:
    for sg in o['segs']:
        for (e,n) in sg: cv2.circle(m,(int((e-E0)*r),int((N0-n)*r)),2,255,-1)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
cs,hier=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
road=''; road_area=0
for c,h in zip(cs,hier[0]):
    a=cv2.contourArea(c); hole=h[3]>=0
    if a<(250 if hole else 400): continue
    road_area+=(-a if hole else a)/r/r
    c=cv2.approxPolyDP(c,1.6,True)[:,0,:]
    road+='M'+'L'.join(f"{round(x/r*s,1)} {round(y/r*s,1)}" for x,y in c)+'Z'
print('road area m2 (holes removed)',round(road_area))
def poly(pts,close=True): return 'M'+'L'.join(f"{X(e)} {Y(n)}" for e,n in pts)+('Z' if close else '')
shapes={
 'pond':paths['pond'],'cutoff':paths['cutoff'],'outlet':paths['outlet'],'rail':paths['rail'],'transfer':paths['transfer'],
 'road':road,
 'store1':poly([(-42046.5,60956),(-41962,60945),(-41979,60853),(-42062.5,60868)]),
 'store2':poly([(-42062,60836.5),(-41978,60823),(-41982.2,60794.5),(-42066.6,60807.5)]),
 'pcw':poly([(-42047.5,60955),(-42063,60868)],False)+poly([(-41962,60945),(-41979,60852),(-41972,60829),(-41914,60818),(-41920.5,60781)],False),
 'exwall':poly([(-42066,60806),(-41921,60779)],False),
 'exdrainW':poly([(-42052,60950),(-42060,60905),(-42066,60872)],False),
 'exdrainE':poly([(-41963,60942),(-41979,60852)],False),
}
A=lambda e,n:[X(e),Y(n)]
anchors={'pond':A(-42000,61013),'cutoff':A(-41945,60812),'outlet':A(-42040,61021),'rail':A(-42120,60800),'transfer':A(-41905,60645),
 'road':A(-42010,60966),'store1':A(-42012,60905),'store2':A(-42022,60815),'pcw':A(-42056,60910),'exwall':A(-41990,60791),
 'exdrainW':A(-42057,60930),'exdrainE':A(-41971,60900),
 'baffleA':A(-42040,60989),'baffleB':A(-41953,60954),'culvert':A(-42052,60975),'wash':A(-42058.4,60922),'toilet':A(-42072.5,60997),
 'turn':A(-42046,61001),'stock':A(-41988,60984),'sumpup':A(-41962,60938),
 'checkdam':A(-41933.4,60720.5),'deslA':A(-41945.4,60707.7),'gravA':A(-41944.4,60700.5),'deslB':A(-41803,60669),
 'deslC':A(-41765,60538),'gravB':A(-41668,60545),'join':A(-42184,60466),'outfall':A(-42079.4,61019),
 'lvHi':A(-41957,61011),'lvWs':A(-41888,60664),'lvLo':A(-42180,60100)}
zj=json.load(open(sys.argv[1]+'/zones.json')); lot=np.array(json.load(open(sys.argv[1]+'/lot.json')))
gw,gh=int(E1-E0),int(N0-N1); lotm=np.zeros((gh,gw),np.uint8); cv2.fillPoly(lotm,[np.c_[lot[:,0]-E0,N0-lot[:,1]].astype(np.int32)],1)
zones=[]
for k,z in zj.items():
    zm=np.zeros((gh,gw),np.uint8); cv2.fillPoly(zm,[np.array([(e-E0,N0-n) for e,n in z['poly']],np.int32)],1); zm&=lotm
    cc,_=cv2.findContours(zm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); c=max(cc,key=cv2.contourArea); M=cv2.moments(c)
    c2=cv2.approxPolyDP(c,1.5,True)[:,0,:]
    shapes['z_'+k]='M'+'L'.join(f"{round(x*s,1)} {round(y*s,1)}" for x,y in c2)+'Z'
    anchors['z_'+k]=[round(M['m10']/M['m00']*s,1),round(M['m01']/M['m00']*s,1)]
    zones.append(dict(id='z_'+k,n=z['n'],min=round(z['min'],2),p10=round(z['p10'],2),med=round(z['med'],2),p90=round(z['p90'],2),max=round(z['max'],2)))
shapes['lot']='M'+'L'.join(f"{X(e)} {Y(n)}" for e,n in lot[::2])+'Z'
anchors['lvHi']=A(-41961.6,61001.2); anchors['lvLo']=A(-42194.7,60115.7)
json.dump({'w':int(round((E1-E0)*s)),'h':int(round((N0-N1)*s)),'ppm':s,'shapes':shapes,'anchors':anchors,'zones':zones,'grid':{'w':gw,'h':gh,'z0':13,'dz':0.03}},open(PAGE+'/plan-data.json','w'),separators=(',',':'))
# images
for n in ['base','prop']:
    im=Image.open(f'{OUT}/{n}.png')
    im.save(f'{PAGE}/{n}.webp','WEBP',quality=78,method=6)
