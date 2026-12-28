import sys, json, pickle, math
WD,PG=sys.argv[1],sys.argv[2]
sys.path.insert(0,WD); from geo import *
EXA=[]; sm=(N0-SEAM)*4.4
for pn,Nf,north in ((36,N_north,True),(37,N_south,False)):
    for g in pickle.load(open(f'{WD}/dr{pn}.pkl','rb')):
        if g['type']!='fs' or not g.get('fill') or tuple(round(x,2) for x in g['fill'])!=(0.0,0.5,1.0) or len(g['items'])!=3: continue
        P=[]
        for it in g['items']:
            if it[0]!='l': P=[]; break
            for q in (it[1],it[2]):
                w=((E_of(q.x)-E0)*4.4,(N0-Nf(q.y))*4.4)
                if not any(abs(w[0]-a)+abs(w[1]-b)<0.6 for a,b in P): P.append(w)
        if len(P)!=3: continue
        d=lambda a,b: math.hypot(a[0]-b[0],a[1]-b[1])
        i=min(range(3),key=lambda i: d(P[(i+1)%3],P[(i+2)%3])); tip=P[i]; b0,b1=P[(i+1)%3],P[(i+2)%3]
        mx,my=(b0[0]+b1[0])/2,(b0[1]+b1[1])/2; L=d(tip,(mx,my))
        if L<6 or L>30: continue
        cy=(tip[1]+my)/2
        if (cy<sm)!=north: continue
        EXA.append([round((tip[0]+mx)/2,1),round(cy,1),round((tip[0]-mx)/L,3),round((tip[1]-my)/L,3)])
D=json.load(open(f'{PG}/plan-data.json')); D['exflow']=EXA
json.dump(D,open(f'{PG}/plan-data.json','w'),separators=(',',':')); print('exflow',len(EXA))
