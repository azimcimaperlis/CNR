# Existing building heights for the 3D page: median of Google Open Buildings 2.5D Temporal
# (2019, 2021, 2022, 2023) inside each CNR footprint. Round tanks and silos come from CNR's DWG circles.
# The tallest structures are then replaced by heights measured from shadow length and roof offset in the
# 0.34 m satellite image of 25 Feb 2026 (sun elevation 64.9 deg, azimuth 128.3 deg, fitted on 8 silos; about +-5 m).
import pickle,re,json,math,numpy as np
from rasterio.warp import transform
from rasterio.features import rasterize,shapes
from affine import Affine
from shapely.geometry import Polygon,Point,shape
from PIL import Image,ImageDraw,ImageFont
hs=[]
for f in('g2019.pkl','g2021.pkl','g2022.pkl','g.pkl'):
    k,crs,_,a,tr=pickle.load(open(f,'rb'))[0];hs.append(np.nan_to_num(a[1]))
tr=Affine(*tr[:6]);H=np.median(hs,axis=0)
t=open('../v3/site/index.html',encoding='utf-8').read();B=json.loads(re.search(r'id="d-model">(.*?)</script>',t,re.S).group(1))['bld']
M=[0.0029925124884195384,-2.258936122819088e-06,2.2439583996086707e-06,0.0030123556616994977,408150.22264730046,252633.08079576315];n=2**19;P=4.4
def utm(p):
    X=[M[0]*x+M[2]*y+M[4] for x,y in p];Y=[M[1]*x+M[3]*y+M[5] for x,y in p]
    return list(zip(*transform('EPSG:4326',crs,[v/n*360-180 for v in X],[math.degrees(math.atan(math.sinh(math.pi*(1-2*v/n)))) for v in Y])))
# linear map px -> utm for the inverse
A=np.array([[0,0,1],[2948,0,1],[0,4224,1],[2948,4224,1]],float);U=np.array(utm([a[:2] for a in A]));C=np.linalg.lstsq(A,U,rcond=None)[0].T;px=~Affine(*C.ravel())
def msk(pg):
    if pg.is_empty: return np.zeros(H.shape,bool)
    return rasterize([(pg,1)],H.shape,transform=tr)==1
G=[Polygon(utm(p)).buffer(0) for p in B]
O=pickle.load(open('../au/z.pkl','rb'));cs={(round(o[2],1),round(o[3],1),round(o[5],1)) for o in O if o[1]=='CIRCLE' and -39400<o[2]<-38300 and o[5]>4}
CI=[]
for x,y,r in sorted(cs):
    c=((x-3105+42235)*P,(61045-y)*P);poly=[[round(c[0]+r*P*math.cos(i*math.pi/12)),round(c[1]+r*P*math.sin(i*math.pi/12))] for i in range(24)];CI.append((poly,Polygon(utm(poly)),c,r))
r5=lambda v:round(float(v)*2)/2
silo=[];sg=[]
for poly,g,c,r in CI:
    same=[i for i,q in enumerate(G) if q.intersection(g).area/q.union(g).area>.6];ins=[i for i,q in enumerate(G) if q.intersection(g).area/g.area>.5]
    m=msk(g.buffer(-1.5));h=r5(np.median(H[m]));yr=[float(np.median(q[m])) for q in hs];print('circle',[round(v) for v in c],r,'h',h,yr,'same',same,'inside',ins)
    if not same: silo.append([poly,h,ins]);sg.append(g)
bh=[];tw=[]
from shapely.ops import unary_union
S=unary_union(sg)
for i,g in enumerate(G):
    ar=g.area;q=g.difference(S.buffer(2));e=q.buffer(-1.5) if ar>300 else q;v=H[msk(e if e.area>20 else g)]
    b=np.median(v) if len(v) else 0;h=r5(b)
    if h<2.5: bh.append(None);continue
    bh.append(h)
    if ar>600:
        m=msk(e)&(H>max(1.4*b,b+6))
        for s,val in shapes(m.astype('uint8'),mask=m,transform=tr):
            s=shape(s).buffer(-1.5).buffer(1.5).simplify(1.6)
            for z in getattr(s,'geoms',[s]):
                if z.area>70:
                    th=r5(np.percentile(H[msk(z)],75));tw.append([[[round(c) for c in px*pt] for pt in list(z.exterior.coords)[:-1]],th,i])
def rect(c,e,n,w,d,a=.19): # centre offset east/north of the silo centre, size east-west and north-south, in metres on the plant grid
    f=lambda u,v:[round(c[0]+(u*math.cos(a)+v*math.sin(a))*P,1),round(c[1]+(u*math.sin(a)-v*math.cos(a))*P,1)]
    return [f(e-w/2,n-d/2),f(e+w/2,n-d/2),f(e+w/2,n+d/2),f(e-w/2,n+d/2)]
# map px centre of each measured silo -> height (m)
# the first two and the last but two come from CIMA's 1986 as-built elevations (FL+58 200 and FL+52 300 marks)
MEAS={(610,1599):55,(726,1620):55,(612,1856):34,(596,1949):34,(1720,2371):38,(1809,2387):34,(2209,2170):35,(1188,1983):34,(1071,2129):45,(1647,1998):57,(1705,2008):57}
hit=set()
def meas(p):
    x=sum(a[0] for a in p)/len(p);y=sum(a[1] for a in p)/len(p)
    for c,h in MEAS.items():
        if math.hypot(x-c[0],y-c[1])<18: hit.add(c);return h
silo=[[p,meas(p) or h,ins] for p,h,ins in silo]
bh=[(meas(p) if G[i].area<460 else None) or h for i,(p,h) in enumerate(zip(B,bh))]
bh[61]=12.0  # eastern coal store: built after the 2023 data, seen in the 2026 image; roof edge about 12 m
inv=np.linalg.inv(np.array([[M[0],M[2]],[M[1],M[3]]]))
def box(x0,y0,x1,y1,k): # tile px at zoom 19 (origin 408149,252633) -> map px, k = slant
    return [[round(float(c)) for c in inv@np.array([x/256+408149-M[4],y/256+252633-M[5]])] for x,y in((x0+k,y0),(x1+k,y0+6),(x1,y1+6),(x0,y1))]
tw=[[p,45.0 if i==20 else h,i] for p,h,i in tw]+[[rect((1635,2110),0,0,10.5,10.5),57.8,20],[box(1660,1711,1700,1773,8),78.0,-1]]
keep=[]
for p,h,ins in silo:
    if ins and h<bh[ins[0]]+3 if ins and bh[ins[0]] else False: continue
    keep.append([p,max(h,2.5),ins])
assert hit==set(MEAS),set(MEAS)-hit
def ring(c,rad): return [[round(c[0]+rad*P*math.cos(i*math.pi/12),1),round(c[1]+rad*P*math.sin(i*math.pi/12),1)] for i in range(24)]
k=(1071,2129);cap=[ # rings of [outline, height]: silo 3 cone and top house, top houses of silos 1 (east) and 2 (west)
 [[ring(k,14.7),45],[ring(k,4.9),52.3]],[[rect(k,0,4,8,11.6),52.3],[rect(k,0,4,8,11.6),61.5]],
 [[rect((726,1620),0,0,11,5.8),55],[rect((726,1620),0,0,11,5.8),61.5]],[[rect((610,1599),3,-1.7,7.9,9.2),55],[rect((610,1599),3,-1.7,7.9,9.2),63.5]],
 # pre-heater: steel frame to FL+57 800, upper frame to FL+65 800 (as-built); cyclones above it to about 78 m (shadow)
 [[rect((1635,2110),1.2,0,7.5,9),57.8],[rect((1635,2110),1.2,0,7.5,9),65.8]],[[rect((1635,2110),0,0,5,5),65.8],[rect((1635,2110),0,0,5,5),78]]]
pt=-1-next(i for i,(p,h,_) in enumerate(tw) if h==57.8)
json.dump(dict(caps=cap,source='Google Open Buildings 2.5D Temporal v1 (CC BY 4.0), median of 2019, 2021, 2022, 2023; tallest structures and the eastern coal store measured from the 25 Feb 2026 satellite image (Esri, Vantor); silos west of the packing plant the largest silo and the pre-heater frame from the 1986 as-built elevations',bh=bh,parts=[[p,h,i] for p,h,i in tw],round=[[p,h,ins[0] if ins else -1] for p,h,ins in keep],capon=[16,16,40,44,pt,pt]),open('heights.json','w'),separators=(',',':'))
print('bh',[(i,round(G[i].area),h) for i,h in enumerate(bh)]);print('parts',[(i,h,len(p),round(Polygon(p).area/P/P)) for p,h,i in tw]);print('round',len(keep))
im=Image.new('RGB',(2948,4224),'white');d=ImageDraw.Draw(im);f=ImageFont.load_default(30)
cl=lambda h:(255,max(0,230-int(h*3.4)),max(0,200-int(h*4)))
for p,h in list(zip(B,bh))+[(p,h) for p,h,_ in tw]+[(p,h) for p,h,_ in keep]:
    d.polygon([tuple(a) for a in p],fill=cl(h) if h else '#ccd',outline='black')
for p,h in list(zip(B,bh))+[(p,h) for p,h,_ in tw]+[(p,h) for p,h,_ in keep]:
    d.text((sum(a[0] for a in p)/len(p)-20,sum(a[1] for a in p)/len(p)-14),str(h),fill='blue',font=f)
im.crop((300,150,2900,3100)).resize((1300,1475)).save('hp.png')
