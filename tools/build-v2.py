import json,pickle,math,re,sys,numpy as np,cv2
from PIL import Image,ImageDraw
R='/tmp/claude-0/s/250605901632/scratchpad/'; PG=R+'new/page/'
D=json.load(open(R+'page/plan-data.json')); I=pickle.load(open(R+'new/dwgjs/site.pkl','rb'))
def line(*ps): return ''.join('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in p) for p in ps)
def poly(*ps): return ''.join('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in p)+'Z' for p in ps)
z=lambda t:[(float(a)/1.6+380,float(b)/1.6+80) for a,b in re.findall(r'([\d.]+) ([\d.]+)',t)]
def off(p,d):
    o=[]
    for i,(x,y) in enumerate(p):
        v=[]
        for a,b in ((p[i-1] if i else None,(x,y)),((x,y),p[i+1] if i+1<len(p) else None)):
            if a and b: L=math.dist(a,b); v.append((-(b[1]-a[1])/L,(b[0]-a[0])/L))
        nx=sum(q[0] for q in v)/len(v); ny=sum(q[1] for q in v)/len(v); n=nx*nx+ny*ny; o.append((x+d*nx/n,y+d*ny/n))
    return o
sh=D['shapes']
for k in ('rail','cutoff','outlet','transfer'): sh.pop(k,None)
IN=[(885,305),(917,158),(942,143),(1028,140),(1086,145),(1146,154),(1290,204),(1302,215),(1261,382),(1228,424)]
OUT=[(1240,438),(1282,382),(1318,230),(1321,216),(1312,200),(1301,187),(1289,182),(1209,150),(1128,131),(1062,123),(981,118),(931,122),(909,134),(895,158),(887,193),(866,301)]
sh['pond']=poly(IN+OUT)
east=[(1203,445),(1128,852),(1160,948),(1414,998),(1385,1161)]
# drawn a few pixels apart so the two parallel drains can be told apart
ce=off(east,5)
sh['cutoff']=line([(732,1056),(761,853),(747,764),(787,545)],[(732,1056),(990,1098),(1101,1116),ce[-1]],ce)
sh['scupper']=line([(751,780),(1125,850)],[(817,395),(893,363),(1159,413)])
de=off([(1207,452),(1134,851),(1164,945),(1424,993),(1389,1166),(2138,1308)],-9)
sh['outlet']=line([(1162,127),(1171,131),(1212,142),(1306,182),(1327,213),(1290,386),(1249,446)]+de+[(2193,1404),(2026,1682)])
sh['feed']=line([(735,1166),(820,1143),(836,1143),(980,1165),(1100,1186),(1160,1203),(1222,1226),(1319,1247),(1343,1264),(1348,1288)],
 [(742,1457),(890,1482),(1031,1507),(1068,1531),(1240,1558),(1250,1503),(1255,1474),(1275,1476),(1302,1467),(1314,1459),(1329,1402),(1347,1292)])
sh['links']=line([(982,1163),(991,1100)],[(1351,1288),(1380,1163)])
sh['culvert']=line([(788,541),(842,250)],[(1236,430),(1207,441)])
sh['transfer']=line([(1315,1574),(1241,1707),(1279,1719),(1679,1802),(1691,1723),(1698,1717),(1710,1645)])
sh['road']=poly(z('640 145 808 178 790 262 772 300 768 360 815 372 870 130 905 105 1040 103 1160 122 1450 200 1470 220 1400 470 1358 520 1312 572 1250 550 1253 528 800 448 740 455 690 490 660 560 655 660 610 850 575 1010 568 1100 583 1215 580 1330 540 1562 452 1553 520 1300 523 1200 512 1110 515 1010 670 213 628 207'),
 z('910 140 895 155 862 290 862 330 880 375 910 403 955 415 1262 473 1268 455 1310 460 1360 445 1400 400 1415 350 1415 300 1395 250 1350 215 1180 155 1030 133 930 135'))
sh['store1']=poly([(831,390),(1195,458),(1125,836),(761,769)]); sh['store2']=poly([(762,918),(1131,978),(1110,1108),(741,1046)])
sh['pcw']=line([(834,391),(764,769)],[(1187,456),(1115,843),(1149,956),(1405,1006),(1376,1152)],[(742,1046),(780,1053)],[(1057,1098),(1110,1106)])
sh['exwall']=line([(780,1053),(1057,1098)],[(1110,1106),(1374,1150)])
sh['exdrainW']=line([(805,418),(770,616),(744,761)],[(748,957),(737,1078),(924,1108)]); sh.pop('exdrainE',None)
sh['pond2']=poly([(2294,1937),(2427,1945),(2424,1981),(2292,1973)])
sh['pond2io']=line([(2266,1923),(2264,1941),(2294,1944)],[(2427,1950),(2441,1951)])
sh['dry']=poly([(957,171),(949,169),(943,195),(952,197)],[(1260,260),(1251,258),(1246,284),(1255,286)])
# desludged drains: colour-40 lines of the DWG, split in three
g={'deslA':[],'deslB':[],'deslC':[]}
for e,P,c in I:
    if e['layer'] in('0 EX DRAIN','0-SUMP') and e.get('colorIndex')==40:
        x=sum(p[0] for p in P)/len(P); y=sum(p[1] for p in P)/len(P)
        ln=1610+(x-1310)*.187
        k='deslC' if x>2400 and y>1735 else 'deslB' if y>1770 else 'deslA'
        if P not in g[k]: g[k].append(P)
for k in g: sh[k]=line(*g[k]); print(k,len(g[k]))
A=D['anchors']
for k in ('rail','join','outfall','checkdam','sumpup','exdrainE'): A.pop(k,None)
A.update(pond=[1100,136],cutoff=[1290,970],outlet=[1700,1225],transfer=[1452,1756],road=[757,440],store1=[978,640],store2=[936,1012],pcw=[800,575],exwall=[1240,1128],exdrainW=[793,486],
 baffleA=[858,247],baffleB=[1192,440],culvert=[815,395],wash=[771,546],toilet=[714,205],turn=[836,199],stock=[1090,270],exdrainE=[1150,735],scupper=[960,819],feed=[1100,1186],links=[986,1132],plug=[1279,1520],
 checkdam=[1247,1517],gravA=[1281,1540],deslA=[1906,1675],deslB=[1430,1822],deslC=[2476,2110],gravB=[2648,2222],pond2=[2360,1959],orifice=[2030,1690],dry=[1253,272])
ar=[]
for pg in (101,102,99,100):
    for x,y,dx,dy,c in pickle.load(open(R+f'new/out/ar{pg}.pkl','rb')):
        if any(math.hypot(x-a[0],y-a[1])<45 for a in ar): continue
        if c!=(0.2,0.4,1.0): continue
        ar.append([x,y,dx,dy,pg])
NEW=[k for k in ('cutoff','outlet','feed','transfer','pond')]
pts=[]
for k in ('cutoff','outlet','feed','transfer','links'):
    for sub in sh[k].split('M')[1:]:
        q=[tuple(map(float,t.split())) for t in sub.split('L')]
        for a,b in zip(q,q[1:]):
            n=max(1,int(math.dist(a,b)/8)); pts+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,(b[0]-a[0])/math.dist(a,b),(b[1]-a[1])/math.dist(a,b)) for i in range(n+1)]
ex=[];nw=[]
for x,y,dx,dy,pg in ar:
    if y<430 and 830<x<1330: continue          # road scupper arrows round the pond
    if x>2700 and y<1200: continue
    near=[p for p in pts if math.dist((x,y),p[:2])<17 and abs(p[2]*dx+p[3]*dy)>.9]
    if near:
        p=min(near,key=lambda p:math.dist((x,y),p[:2])); s=1 if p[2]*dx+p[3]*dy>0 else -1; nw.append([p[0],p[1],p[2]*s,p[3]*s])
    else: ex.append([x,y,dx,dy])
nw+=[[893,190,.22,-.975],[1281,300,.23,-.973],[1325,250,-.23,.973],[1158,730,-.18,.984],[1800,1235,.983,.184],[1287,1625,.484,-.875],[1375,1739,-.98,-.2],[1590,1784,.98,.2],[1702,1690,.21,-.978]]
D['exflow']=[[round(v,3) for v in a] for a in ex]; D['newflow']=[[round(v,3) for v in a] for a in nw]; print('ex',len(ex),'new',len(nw))
json.dump(D,open(PG+'plan-data.json','w'),separators=(',',':'))
# water layer: old survey drains + drains of the new DWG
L=dict(np.load(R+'work/layers.npz')); H,W=L['water'].shape; w=L['water']
w[1595:1665,1520:1690]=0
w[220:320,1960:2130]=0
m=np.zeros((H,W),np.uint8)
for e,P,c in I:
    if e['layer'] in('0 EX DRAIN','0-SUMP','0-CULVERT'):
        cv2.polylines(m,[np.array([[round(x*16),round(y*16)] for x,y in P],np.int32)],bool(c),255,2,cv2.LINE_AA,4)
L['water']=cv2.max(w,m); L['water'][220:320,1960:2130]=0; np.savez_compressed(R+'new/out/layers.npz',**L)
