import numpy as np,cv2,json,re,subprocess
from PIL import Image
N='/tmp/claude-0/s/250605901632/scratchpad/new/'; S=N+'v3/site/'
z=np.load(N+'../work/dem.npy').astype(np.float32); ok=~np.isnan(z)
# fill gaps smoothly (geometry only; the page marks them as not surveyed)
n=(~ok).astype(np.uint8); _,lab=cv2.distanceTransformWithLabels(n,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
v=np.zeros(lab.max()+1,np.float32); v[lab[ok]]=z[ok]; f=v[lab]
for k in (61,31,15,7):
    g=cv2.GaussianBlur(f,(k,k),0); f=np.where(ok,f,g)
h=np.round(f[::2,::2]*100).astype(int); o=ok[::2,::2].astype(int)
d=np.diff(h,axis=1,prepend=0)
a=np.array(Image.open(N+'page/base-clean.webp')).astype(int); m=(np.abs(a-[217,210,197]).sum(2)<14).astype(np.uint8)*255
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); c=[cv2.approxPolyDP(q,3,True)[:,0].tolist() for q in c if cv2.contourArea(q)>19.36*25]
D=json.load(open(N+'page/plan-data.json'))
hb=json.load(open(N+'v3/heights.json')); assert len(hb['bh'])==len(c)
json.dump(dict(cols=h.shape[1],rows=h.shape[0],dz=d.ravel().tolist(),ok=''.join(map(str,o.ravel())),bld=c,bh=hb['bh'],parts=hb['parts']+hb['round'],caps=hb['caps'],capon=hb['capon'],shapes={k:v for k,v in D['shapes'].items() if k[:2]!='z_'},anchors=D['anchors']),open(S+'model.json','w'),separators=(',',':'))
Image.open(N+'page/base-clean.webp').save(S+'base.webp',quality=80)
im=Image.open(N+'page/aras.png').resize((670,960)); im.save(S+'aras.png')
H=open(N+'v3/2d.html',encoding='utf-8').read()
pick=lambda a,b:H[H.index(a):H.index(b,H.index(a))+len(b)]
js=pick('const ITEMS = [','\n];')+pick('const SHORT = {','};')+pick('const TOUR = [','\n];')
js+=pick('const WHY = {','\n};')+pick('const LABELS = [','\n];')+pick('const GATES = [','\n];')
js+='console.log(JSON.stringify({ITEMS:ITEMS.map(({id,cat,major,t,s,d,p,flag,src},i)=>({id,cat,major,t,s,d,p,flag,src,n:i+1})).filter(i=>SHORT[i.id]),SHORT,TOUR,WHY,LABELS,GATES}))'
T=subprocess.run(['node','-e',js],capture_output=True,text=True,check=True).stdout.strip()
P=N+'v3/package/'
t=open(N+'v3/page.html',encoding='utf-8').read()
t=t.replace('/*THREE*/',open(P+'build/three.min.js').read().replace('</script','<\\/script')).replace('/*ORBIT*/',open(P+'examples/js/controls/OrbitControls.js').read()).replace('/*TEXT*/','const TX='+T.replace('</','<\\/')+';')
also=H[H.index('<h2>What else CNR says</h2>')+len('<h2>What else CNR says</h2>'):]; t=t.replace('/*ALSO*/',also[:also.index('</section>')].strip())
import base64,os
u=lambda f,m:'data:image/%s;base64,'%m+base64.b64encode(open(S+f,'rb').read()).decode()
t=t.replace('/*MODEL*/',open(S+'model.json').read()).replace('/*BASE*/',u('base.webp','webp')).replace('/*ARAS*/',u('aras.png','png'))
for f in ('model.json','base.webp','aras.png'): os.remove(S+f)
open(S+'index.html','w',encoding='utf-8').write(t)
import os; print(h.shape,len(c),{x:os.path.getsize(S+x) for x in os.listdir(S)}, [i['n'] for i in json.loads(T)['ITEMS']])
