import pymupdf, sys, json, numpy as np, cv2
sys.path.insert(0,sys.argv[3]); from geo import *
F,OUT=sys.argv[1],sys.argv[2]
d=pymupdf.open(F)
def near(c,t): return c is not None and all(abs(a-b)<0.03 for a,b in zip(c,t))
res={'blue':[], 'stip':[]}
for pn,Nf,lim in [(38,N_north,lambda n:n>SEAM-1),(39,N_south,lambda n:n<=SEAM+1)]:
    p=d[pn-1]
    for x in p.get_drawings():
        col,fl=x.get('color'),x.get('fill')
        key='blue' if (near(col,(0,0.5,1)) or near(fl,(0,0.5,1))) else 'stip' if (near(fl,(1,0.25,0)) or near(col,(1,0.25,0))) else None
        if not key: continue
        r=x['rect']
        if r.x0>1973 or r.x1<60: continue   # title block
        pts=[]
        for it in x['items']:
            if it[0]=='l': seg=[it[1],it[2]]
            elif it[0]=='c': seg=[it[1],it[4]]
            elif it[0]=='re': q=it[1]; seg=[q.tl,q.tr,q.br,q.bl,q.tl]
            elif it[0]=='qu': q=it[1]; seg=[q.ul,q.ur,q.lr,q.ll,q.ul]
            else: continue
            w=[(round(E_of(a.x),2),round(Nf(a.y),2)) for a in seg]
            if not all(lim(n) for _,n in w): continue
            pts.append(w)
        if pts: res[key].append({'pn':pn,'fill':fl is not None,'w':x.get('width') or 0,'segs':pts})
print({k:len(v) for k,v in res.items()})
json.dump(res,open(OUT+'/vec.json','w'))
# debug plot
s=2.6; W=int((E1-E0)*s); H=int((N0-N1)*s)
base=cv2.imread(OUT+'/prop.png'); im=cv2.resize(base,(W,H),interpolation=cv2.INTER_AREA); im=(im*0.35+255*0.65).astype(np.uint8)
P=lambda e,n:(int((e-E0)*s),int((N0-n)*s))
for o in res['stip']:
    for sg in o['segs']: cv2.polylines(im,[np.array([P(*q) for q in sg])],False,(0,140,255),1)
for o in res['blue']:
    for sg in o['segs']: cv2.polylines(im,[np.array([P(*q) for q in sg])],False,(255,60,0),2)
for e in range(-42200,-41550,50):
    cv2.line(im,P(e,N0),P(e,N1),(0,160,0),1); cv2.putText(im,str(e),(P(e,N0)[0]+2,12),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,120,0),1)
for n in range(60100,61050,50):
    cv2.line(im,P(E0,n),P(E1,n),(0,160,0),1); cv2.putText(im,str(n),(2,P(E0,n)[1]-2),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,120,0),1)
cv2.imwrite(OUT+'/dbg.png',im)
cv2.imwrite(OUT+'/dbg_n.png',im[0:int(520*s), 0:int(460*s)])
cv2.imwrite(OUT+'/dbg_s.png',im[int(480*s):, :])
