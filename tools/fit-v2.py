# fit PDF page -> grid by voting on long segments shared with the DWG
import pickle,math,numpy as np,collections,sys
I=pickle.load(open('dwgjs/site.pkl','rb'))
def segD():
    o=[]
    for e,P,c in I:
        for a,b in zip(P,P[1:]):
            l=math.dist(a,b)/4.4
            if l>14: o.append((l,a[0]/4.4,a[1]/4.4,b[0]/4.4,b[1]/4.4))
    return np.array(o)
D=segD()
for pg in map(int,sys.argv[1:]):
    dr=pickle.load(open(f'nd{pg}.pkl','rb')); Q=[]
    for g in dr:
        for it in g['items']:
            if it[0]=='l':
                a,b=it[1],it[2]; l=math.dist(a,b)
                if l>40: Q.append((l,a.x,a.y,b.x,b.y))
    Q=np.array(sorted(set(Q),reverse=True)[:3500]); best=None
    for K in np.arange(2.76,2.86,0.002):
        votes=collections.Counter()
        for q in Q[::3]:
            m=D[np.abs(D[:,0]*K-q[0])<0.25]
            for d in m:
                for (x0,y0,x1,y1) in ((d[1],d[2],d[3],d[4]),(d[3],d[4],d[1],d[2])):
                    ox,oy=q[1]-x0*K,q[2]-y0*K
                    if abs(q[3]-x1*K-ox)<.5 and abs(q[4]-y1*K-oy)<.5: votes[(round(ox),round(oy))]+=1
        if votes:
            k,n=votes.most_common(1)[0]
            if best is None or n>best[0]: best=(n,K,k)
    n,K,(ox,oy)=best; A=[];B=[]
    for q in Q:
        m=D[np.abs(D[:,0]*K-q[0])<0.4]
        for d in m:
            for (x0,y0,x1,y1) in ((d[1],d[2],d[3],d[4]),(d[3],d[4],d[1],d[2])):
                if abs(q[1]-x0*K-ox)<1.5 and abs(q[2]-y0*K-oy)<1.5 and abs(q[3]-x1*K-ox)<1.5 and abs(q[4]-y1*K-oy)<1.5:
                    A+=[(x0,1,0),(y0,0,1),(x1,1,0),(y1,0,1)]; B+=[q[1],q[2],q[3],q[4]]
    s,res,*_=np.linalg.lstsq(np.array(A),np.array(B),rcond=None); r=np.abs(np.array(A)@s-B)
    print(pg,'votes',n,'K,ox,oy',[round(v,4) for v in s],'pairs',len(B)//4,'median err m',round(np.median(r)/s[0],3),'max',round(r.max()/s[0],3))
