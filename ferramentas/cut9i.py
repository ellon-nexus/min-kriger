# Corta uma grelha 3x3 de ícones (fundo preto) em 9 ficheiros com transparência, 128 px. Uso: cut9i.py grelha.png nome1 ... nome9
import cv2,numpy as np,sys
im=cv2.imread(sys.argv[1]);names=sys.argv[2:];h,w=im.shape[:2];out='/home/claude/min-kriger/img/ic/'
import os;os.makedirs(out,exist_ok=True)
for i,n in enumerate(names):
    r,c=divmod(i,3);cell=im[r*h//3:(r+1)*h//3,c*w//3:(c+1)*w//3]
    g=cv2.cvtColor(cell,cv2.COLOR_BGR2GRAY);a=np.clip((g.astype(np.float32)-8)*255/22,0,255).astype(np.uint8)
    # fundo preto ligado à borda = transparente; o resto mantém-se opaco
    m=(g>14).astype(np.uint8);nl,lb,st,_=cv2.connectedComponentsWithStats(m)
    if nl>1:
        H,W=m.shape;big=st[1:,cv2.CC_STAT_AREA].max();edge=(st[:,0]<=1)|(st[:,1]<=1)|(st[:,0]+st[:,2]>=W-1)|(st[:,1]+st[:,3]>=H-1);keep=(st[:,cv2.CC_STAT_AREA]>big*.06)&~(edge&(st[:,cv2.CC_STAT_AREA]<big*.5));keep[0]=False;m=keep[lb].astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));m=cv2.dilate(m,np.ones((3,3),np.uint8))
    inv=(m==0).astype(np.uint8);nl2,lb2=cv2.connectedComponents(inv);bd=set(np.unique(np.concatenate([lb2[0],lb2[-1],lb2[:,0],lb2[:,-1]])));holes=((inv>0)&~np.isin(lb2,list(bd))).astype(np.uint8);m=np.maximum(m,holes)
    alpha=np.where(m>0,np.maximum(a,np.where(cv2.erode(m,np.ones((5,5),np.uint8))>0,255,0)),0).astype(np.uint8)
    alpha=cv2.GaussianBlur(alpha,(3,3),0)
    ys,xs=np.where(alpha>30);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();s=max(y1-y0,x1-x0)+12
    cy,cx=(y0+y1)//2,(x0+x1)//2;rgba=cv2.cvtColor(cell,cv2.COLOR_BGR2BGRA);rgba[...,3]=alpha
    pad=cv2.copyMakeBorder(rgba,s,s,s,s,cv2.BORDER_CONSTANT,value=(0,0,0,0));crop=pad[cy+s-s//2:cy+s+s//2,cx+s-s//2:cx+s+s//2]
    crop=cv2.resize(crop,(128,128),interpolation=cv2.INTER_AREA);cv2.imwrite(out+n+'.webp',crop,[cv2.IMWRITE_WEBP_QUALITY,92]);print(n)
