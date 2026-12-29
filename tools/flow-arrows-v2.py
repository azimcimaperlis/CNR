import json,math,sys
N='/tmp/claude-0/s/250605901632/scratchpad/new/'; D=json.load(open(N+'page/plan-data.json'))
P=lambda k:[[tuple(map(float,t.split())) for t in s.replace('Z','').split('L')] for s in D['shapes'][k].split('M')[1:]]
c=P('cutoff'); t=P('transfer')[0]
# every line in the direction the water runs (invert levels on the drawings)
F=[('cutoff',c[0]),('cutoff',c[1]),('cutoff',c[2][::-1]),*[('feed',l) for l in P('feed')],*[('links',l) for l in P('links')],*[('outlet',l) for l in P('outlet')],('transfer',[(1450,1754)]+t[2::-1]),('transfer',[(1450,1754)]+t[3:])]
out=[]
for a in D['newflow']:
    best=None
    for k,l in F:
        for p,q in zip(l,l[1:]):
            d=(q[0]-p[0],q[1]-p[1]);n=math.hypot(*d); u=max(0,min(1,((a[0]-p[0])*d[0]+(a[1]-p[1])*d[1])/n**2)); z=(p[0]+u*d[0],p[1]+u*d[1]); m=math.dist(a[:2],z)
            if (d[0]*a[2]+d[1]*a[3])/n>.85 and (best is None or m<best[0]): best=(m,k,z,(d[0]/n,d[1]/n))
    if best and best[0]<20:
        if best[0]>1: print('pindah ke',best[1],[round(v) for v in a[:2]],'->',[round(v) for v in best[2]],round(best[0]/4.4,1),'m')
        out.append([round(best[2][0],3),round(best[2][1],3),round(best[3][0],3),round(best[3][1],3)])
    else: print('kekal (kolam)',[round(v,2) for v in a],best and round(best[0])); out.append(a)
W={'d':['cutoff','feed','links','scupper'],'c':['outlet','transfer']}
def dist(p,k): return min(math.dist(p,(a[0]+(c[0]-a[0])*t/20,a[1]+(c[1]-a[1])*t/20)) for l in P(k) if len(l[0])==2 for a,c in zip(l,l[1:]) if len(a)==len(c)==2 for t in range(21))
D['dirty']=[1 if best_pond else int(min(dist(a[:2],k) for k in W['d'])<min(dist(a[:2],k) for k in W['c'])) for a in out for best_pond in [a[1]<310 and 880<a[0]<1290]]
print('dirty',D['dirty']); D['newflow']=out; json.dump(D,open(N+'page/plan-data.json','w'),separators=(',',':'))
