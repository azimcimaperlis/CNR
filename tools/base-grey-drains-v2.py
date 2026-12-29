# existing drains: blue lines -> grey, ponds and river stay blue
import numpy as np,cv2
from PIL import Image
N='/tmp/claude-0/s/250605901632/scratchpad/new/'
a=np.asarray(Image.open(N+'wd/clean_blue.png').convert('RGB')).astype(np.float32)
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
pale=((np.abs(a-(207,227,243)).max(2)<9)|(np.abs(a-(212,230,244)).max(2)<9)).astype(np.uint8)
pond=cv2.dilate(cv2.morphologyEx(pale,cv2.MORPH_OPEN,el(9)),el(13))>0
s=a[...,2]-a[...,0]; k=np.clip((s-4)/150,0,1)*(~pond)
line=np.array((53,135,208),np.float32); g=np.array((112,120,124),np.float32)
out=a+(g-line)*k[...,None]
im=Image.fromarray(np.clip(out,0,255).astype(np.uint8)); im.save(N+'wd/clean.png'); im.save(N+'page/base-clean.webp',quality=86,method=6); print('px',int((k>.3).sum()))
