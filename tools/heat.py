# Colour-band overlay + readout grid + preview
import sys, json, numpy as np, cv2
from PIL import Image
W_,OUT,PAGE=sys.argv[1],sys.argv[2],sys.argv[3]; sys.path.insert(0,W_); from geo import *
D=np.load(W_+'/dem.npy'); H,W=D.shape; mask=np.isfinite(D)
STOPS=[(14.0,(44,52,140)),(14.75,(40,110,190)),(15.5,(62,170,196)),(16.0,(140,208,160)),(16.5,(232,230,140)),(17.0,(245,190,96)),(17.75,(222,116,60)),(18.5,(160,52,40)),(19.5,(96,28,30))]
def ramp(z):
    z=np.clip(z,STOPS[0][0],STOPS[-1][0]); out=np.zeros(z.shape+(3,))
    for (a,ca),(b,cb) in zip(STOPS,STOPS[1:]):
        m=(z>=a)&(z<=b); t=((z-a)/(b-a))[m][:,None]; out[m]=np.array(ca)*(1-t)+np.array(cb)*t
    return out
f=2; Df=cv2.resize(np.where(mask,D,0).astype(np.float32),(W*f,H*f),interpolation=cv2.INTER_LINEAR)
Mf=cv2.resize(mask.astype(np.float32),(W*f,H*f),interpolation=cv2.INTER_LINEAR); Df=np.where(Mf>0.01,Df/np.maximum(Mf,1e-6),0); Mb=Mf>0.5
band=np.floor(Df/0.25)*0.25+0.125
rgb=ramp(band)
# contour lines every 0.5 m
lv=np.floor(Df/0.5); edge=np.zeros_like(Mb)
edge[:-1,:]|=lv[:-1,:]!=lv[1:,:]; edge[:,:-1]|=lv[:,:-1]!=lv[:,1:]; edge&=Mb&cv2.erode(Mb.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
rgb[edge]=rgb[edge]*0.55
a=np.where(Mb,255,0).astype(np.uint8)
Image.fromarray(np.dstack([rgb.astype(np.uint8),a]),'RGBA').save(PAGE+'/aras.png',optimize=True)
# readout grid: R = (z-13)/0.03, G = mask
enc=np.clip(np.round((np.where(mask,D,13)-13)/0.03),0,255).astype(np.uint8)
Image.fromarray(np.dstack([enc,np.where(mask,255,0).astype(np.uint8),np.zeros_like(enc)]),'RGB').save(PAGE+'/aras-grid.png',optimize=True)
# legend swatches
print('legend',[(z,'#%02x%02x%02x'%tuple(int(v) for v in ramp(np.array([z+0.125]))[0])) for z in np.arange(14.0,19.5,0.25)])
# preview
base=cv2.imread(OUT+'/base_small.png'); bh,bw=base.shape[:2]
ov=cv2.resize(cv2.cvtColor(rgb.astype(np.uint8),cv2.COLOR_RGB2BGR),(bw,bh)); am=cv2.resize(a,(bw,bh))[:,:,None]/255*0.7
pv=(base*(1-am)+ (base/255*ov)*am).astype(np.uint8)
lab=np.load(W_+'/lab.npy'); dj=json.load(open(W_+'/dem.json'))
for r in dj['dep']:
    m=(lab==r['id']).astype(np.uint8); m=cv2.resize(m,(bw,bh),interpolation=cv2.INTER_NEAREST)
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(pv,cs,-1,(0,0,255),2)
    cv2.putText(pv,str(r['id']),(int((r['E']-E0)/(E1-E0)*bw),int((N0-r['N'])/(N0-N1)*bh)),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,0,255),2)
cv2.imwrite(W_+'/heat_prev.png',pv); print(pv.shape)
import os; print(os.path.getsize(PAGE+'/aras.png'),os.path.getsize(PAGE+'/aras-grid.png'))
