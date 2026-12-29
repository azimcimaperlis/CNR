import sys,pickle,math,re,json,os,numpy as np,cv2,pymupdf
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor
R='/tmp/claude-0/s/250605901632/scratchpad/'
F='/mnt/user-data/uploads/fc5b2522-940c-43e8-bea2-42b32ede70d7/CIMA FINAL REPORT 10-12-2026.pdf'
W,H,s=2948,4224,4.4; SM=int((61045-60553)*s)
T={99:(2.7657,86.8503,281.1704),101:(2.7655,86.9298,281.2709),100:(2.7654,86.9458,-1306.0014),102:(2.7654,86.9455,-1306.0546)}
def sheet(pg):
    K,ox,oy=T[pg]; p=pymupdf.open(F)[pg-1]; k=s/K
    y0,y1=(0,SM/s) if pg in(99,101) else (SM/s,H/s)
    clip=pymupdf.Rect(max(0,ox),max(0,oy+y0*K),ox+W/s*K,min(1684,oy+y1*K))
    pm=p.get_pixmap(matrix=pymupdf.Matrix(k,k),clip=clip,alpha=False); im=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,3)
    M=np.full((H,W,3),255,np.uint8); X=max(0,round((clip.x0-ox)*k)); Y=max(0,round((clip.y0-oy)*k)); h=min(im.shape[0],H-Y); w=min(im.shape[1],W-X); M[Y:Y+h,X:X+w]=im[:h,:w]
    return M
if __name__=='__main__':
    with ProcessPoolExecutor() as e: a,b,c,d=e.map(sheet,[99,100,101,102])
    for n,(u,v) in {'base':(a,b),'prop':(c,d)}.items():
        M=u.copy(); M[SM:]=v[SM:]; Image.fromarray(M).save(f'{R}new/out/{n}.png',compress_level=1); cv2.imwrite(f'{R}new/out/{n}_s.png',cv2.resize(M[:,:,::-1],None,fx=.27,fy=.27,interpolation=cv2.INTER_AREA))
