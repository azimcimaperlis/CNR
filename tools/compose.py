import sys, json, re, numpy as np, cv2
from PIL import Image, ImageDraw
WD,OUT=sys.argv[1],sys.argv[2]
A=np.load(f'{WD}/layers.npz'); H,W=A['bld'].shape
D=json.load(open(f'{OUT}/plan-data.json'))
pts=[tuple(map(float,m)) for m in re.findall(r'(-?[\d.]+)[ ,](-?[\d.]+)',D['shapes']['lot'])]
lot=Image.new('L',(W,H),0); ImageDraw.Draw(lot).polygon(pts,fill=255); lot=np.array(lot)
def hexc(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
img=np.empty((H,W,3),np.float32); img[:]=hexc('#e9ece7')
m=(cv2.GaussianBlur(lot,(0,0),1.2)/255.0)[...,None]; img=img*(1-m)+hexc('#fbfaf6')*m
def over(alpha,col,op=1.0):
    global img
    a=(alpha.astype(np.float32)/255.0*op)[...,None]; img=img*(1-a)+hexc(col)*a
el=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
A={k:A[k].copy() for k in A.files}
for k in A: A[k][3550:3700,1990:2310]=0
A['other'][cv2.dilate(lot,el(121))==0]=0
rv=((A['veg']>60)&(lot==0)).astype(np.uint8)*255
river=cv2.morphologyEx(cv2.morphologyEx(rv,cv2.MORPH_CLOSE,el(75)),cv2.MORPH_OPEN,el(31))
river_s=cv2.GaussianBlur(river,(0,0),1.0)
vegR=A['veg'].copy(); vegR[cv2.dilate(river,el(9))==0]=0; vegL=cv2.subtract(A['veg'],vegR)
lotline=Image.new('L',(W,H),0); ImageDraw.Draw(lotline).line(pts+[pts[0]],fill=255,width=3,joint='curve'); lotline=cv2.GaussianBlur(np.array(lotline),(0,0),0.7)
def areas(hatch,kc=27,ko=7):
    h=(hatch>60).astype(np.uint8)*255
    a=cv2.morphologyEx(cv2.morphologyEx(h,cv2.MORPH_CLOSE,el(kc)),cv2.MORPH_OPEN,el(ko))
    a=cv2.erode(a,el(3))
    e=cv2.GaussianBlur(cv2.subtract(cv2.dilate(a,el(3)),cv2.erode(a,el(3))),(0,0),0.6)
    return cv2.GaussianBlur(a,(0,0),0.8),e
def regions(walls,hatch,kc=27):
    h=(hatch>60).astype(np.uint8)*255
    hc=cv2.morphologyEx(h,cv2.MORPH_CLOSE,el(kc))
    free=((walls<=60)).astype(np.uint8)
    free=cv2.erode(free,el(3))
    n,lab,st,_=cv2.connectedComponentsWithStats(free,connectivity=4)
    cov=np.bincount(lab.ravel(),weights=(hc.ravel()>0).astype(np.float64),minlength=n)
    ok=np.zeros(n,bool)
    for i in range(1,n):
        ar=st[i,cv2.CC_STAT_AREA]
        if 40<ar<600000 and cov[i]/ar>0.55: ok[i]=True
    fill=(ok[lab]).astype(np.uint8)*255
    fill=cv2.dilate(fill,el(5))
    # fallback for hatch not enclosed by a closed outline
    rest=cv2.morphologyEx(hc,cv2.MORPH_OPEN,el(9)); rest[cv2.dilate(fill,el(31))>0]=0
    rest=cv2.morphologyEx(rest,cv2.MORPH_OPEN,el(15))
    a=cv2.morphologyEx(cv2.max(fill,rest),cv2.MORPH_CLOSE,el(15))
    e=cv2.GaussianBlur(cv2.subtract(cv2.dilate(a,el(3)),cv2.erode(a,el(3))),(0,0),0.6)
    print('filled comps',int(ok.sum()),'fallback px',int((rest>0).sum()))
    return cv2.GaussianBlur(a,(0,0),0.7),e
walls=cv2.max(A['bld'],cv2.morphologyEx((A['dots']>50).astype(np.uint8)*255,cv2.MORPH_CLOSE,el(11)))
ba,be=regions(walls,A['hatch']); wa,we=regions(A['water'],A['whatch'])
over(A['cad'],'#c9cec8',0.9)
over(river_s,'#d4e6f4',1.0); over(vegR,'#9cc4e4',0.9)
over(lotline,'#a3aaa4',0.9)
over(vegL,'#b3ab9b',0.9)
over(A['other'],'#c8c2b6',0.8)
over(A['road'],'#b3aea4',0.9)
over(wa,'#cfe3f3',1.0); over(we,'#6aa5d6',0.9)
over(ba,'#d9d3c5',1.0); over(be,'#8f887a',0.8)
over(A['bld'],'#8f887a',0.9)
over(A['rail'],'#7a7f7d',0.9)
over(cv2.dilate(A['water'],el(5)),'#ffffff',0.75); over(cv2.dilate(A['water'],el(3)),'#4a9fe6',1.0); over(A['water'],'#1f6fc0',0.5)
out=Image.fromarray(np.clip(img,0,255).astype(np.uint8))
out.save(f'{WD}/clean.png'); out.save(f'{OUT}/base-clean.webp',quality=86,method=6)
out.resize((W//3,H//3),Image.LANCZOS).save(f'{WD}/clean_small.png')
out.crop((560,60,1560,1260)).save(f'{WD}/clean_cropN.png')
import os; print(os.path.getsize(f'{OUT}/base-clean.webp'))
