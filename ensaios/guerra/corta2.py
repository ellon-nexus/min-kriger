import numpy as np,cv2
from PIL import Image
im=np.array(Image.open('poses.webp').convert('RGB')).astype(np.float32);H,W=im.shape[:2]
r,g,b=im[...,0],im[...,1],im[...,2]
m=np.minimum(r,b)-g                      # quanto magenta
a=1-np.clip((m-40)/150,0,1)
sp=np.clip(m,0,None);o=im.copy()         # tira o magenta das bordas
edge=cv2.dilate((a<.98).astype(np.uint8),np.ones((5,5)))>0
o[...,0]=np.where(edge,r-sp*.95,r);o[...,2]=np.where(edge,b-sp*.95,b);o=np.clip(o,0,255)
al=(a*255).astype(np.uint8)
n,lab,st,ce=cv2.connectedComponentsWithStats((al>60).astype(np.uint8))
fig=sorted([i for i in range(1,n) if st[i,4]>20000],key=lambda i:(ce[i,1]>H/2,ce[i,0]));print(len(fig))
for k,i in enumerate(fig):
    x,y,w,h=st[i,:4];mask=cv2.dilate((lab==i).astype(np.uint8),np.ones((3,3)))
    rgb=o[y:y+h,x:x+w].astype(np.uint8);aa=(al*mask)[y:y+h,x:x+w]
    Image.fromarray(np.dstack([rgb,aa])).save(f'pr{k}.png')
    hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV);hh=hsv[...,0].astype(int);red=((hh<6)|(hh>170))&(hsv[...,1]>120)&(hsv[...,2]>45)
    yy=np.arange(h)[:,None]/h
    red&=np.broadcast_to(yy>.0,(h,w))   # nem cara nem barba
    red=cv2.GaussianBlur(red.astype(np.float32),(0,0),1.0)[...,None]
    hb=hsv.copy();hb[...,0]=108;hb[...,1]=np.clip(hsv[...,1]*.8,0,255);hb[...,2]=np.clip(hsv[...,2]*.95,0,255)
    bl=cv2.cvtColor(hb,cv2.COLOR_HSV2RGB);mix=(rgb*(1-red)+bl*red).astype(np.uint8)
    Image.fromarray(np.dstack([mix,aa])).save(f'pb{k}.png');print(k,w,h)
C=Image.new('RGB',(1700,520),(60,58,52))
for k in range(len(fig)):
    for t,yo in (('pr',0),('pb',260)):
        q=Image.open(f'{t}{k}.png');q.thumbnail((210,250));C.paste(q,(k*212,yo),q)
C.save('folha2.png')
