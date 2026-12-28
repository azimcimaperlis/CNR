# Step 1: collect glyphs (one black path each), group into labels, de-rotate, build signatures
import pymupdf, sys, json, math, collections, numpy as np
pdf, outdir = sys.argv[1], sys.argv[2]
d=pymupdf.open(pdf)
def isblack(c): return c is not None and max(c)<0.02
allg={}; allp={}
for pi in (35,36):
    G=[]; P=[]
    for o in d[pi].get_drawings():
        c=o.get('color'); w=o.get('width') or 0; r=o['rect']
        if c is None: continue
        if isblack(c) and abs(w-0.96)<0.05 and r.width<=5.6 and r.height<=5.6 and o['type']=='s':
            pts=[]
            ok=True
            for it in o['items']:
                if it[0]!='l': ok=False;break
                if not pts: pts.append((it[1].x,it[1].y))
                pts.append((it[2].x,it[2].y))
            if ok and pts: G.append(np.array(pts))
        elif abs(c[2]-0.588)<0.02 and c[0]<0.02 and r.width<0.1 and r.height<0.1:
            P.append((r.x0,r.y0))
    allg[pi]=G; allp[pi]=P
    print('page',pi+1,'glyphs',len(G),'points',len(P))
import pickle; pickle.dump((allg,allp),open(outdir+'/glyphs.pkl','wb'))
