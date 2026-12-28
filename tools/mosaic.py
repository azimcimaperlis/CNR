import pymupdf, sys, numpy as np
from PIL import Image
sys.path.insert(0,sys.argv[3]); from geo import *
F,OUT=sys.argv[1],sys.argv[2]; s=4.4
W=int(round((E1-E0)*s)); H=int(round((N0-N1)*s))
d=pymupdf.open(F)
def sheet(pn, Nf, white):
    p=d[pn-1]; k=s/K
    pm=p.get_pixmap(matrix=pymupdf.Matrix(k,k),clip=pymupdf.Rect(60,51,1973,1635),alpha=False)
    im=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,3).copy()
    for (a,b,c,e) in white:
        x0=int((a*1.2-60)*k); y0=int((b*1.2-51)*k); x1=int((c*1.2-60)*k); y1=int((e*1.2-51)*k)
        im[max(y0,0):max(y1,0), max(x0,0):max(x1,0)]=255
    return im, int(round((E_of(60)-E0)*s)), int(round((N0-Nf(51))*s))
def mosaic(pnN,pnS,whN,whS,name):
    M=np.full((H,W,3),255,np.uint8); sm=int((N0-SEAM)*s)
    for (pn,Nf,wh,top) in [(pnS,N_south,whS,False),(pnN,N_north,whN,True)]:
        im,ox,oy=sheet(pn,Nf,wh); h,w=im.shape[:2]
        y0=max(oy,0); y1=min(oy+h,H); x0=max(ox,0); x1=min(ox+w,W)
        if top: y1=min(y1,sm)
        else: y0=max(y0,sm)
        M[y0:y1,x0:x1]=im[y0-oy:y1-oy,x0-ox:x1-ox]
    Image.fromarray(M).save(f'{OUT}/{name}.png'); print(name,M.shape)
cN=[(40,1338,170,1364),(1535,1338,1650,1364)]; cS=[(40,40,170,64),(1535,40,1650,64)]
whN=[(1095,250,1640,432),(1125,432,1640,600)]+cN
mosaic(36,37,whN,[(1118,688,1374,778),(1283,775,1640,868),(1035,850,1375,968)]+cS,'base')
mosaic(38,39,whN+[(1425,840,1565,875)],[(1376,893,1634,1050),(905,900,1335,1035)]+cS,'prop')
