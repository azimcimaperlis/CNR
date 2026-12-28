# Step 2: group glyphs into labels, orient, signatures
import sys, pickle, math, collections, numpy as np
from scipy.spatial import cKDTree
outdir=sys.argv[1]
allg,allp=pickle.load(open(outdir+'/glyphs.pkl','rb'))
labels=[]; stats=collections.Counter()
for pi,G in allg.items():
    bb=np.array([[g[:,0].min(),g[:,1].min(),g[:,0].max(),g[:,1].max()] for g in G])
    cen=np.c_[(bb[:,0]+bb[:,2])/2,(bb[:,1]+bb[:,3])/2]
    size=np.maximum(bb[:,2]-bb[:,0],bb[:,3]-bb[:,1])
    t=cKDTree(cen); par=list(range(len(G)))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for a,b in t.query_pairs(5.4): par[f(a)]=f(b)
    grp=collections.defaultdict(list)
    for i in range(len(G)): grp[f(i)].append(i)
    for ids in grp.values():
        stats[len(ids)]+=1
        labels.append((pi,ids))
    allg[pi]=(G,bb,cen,size)
print(sorted(stats.items()))
pickle.dump((allg,allp,labels),open(outdir+'/labels.pkl','wb'))
