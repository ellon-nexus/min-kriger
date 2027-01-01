#!/usr/bin/env python3
"""fogueira.py fogo.jpg barco.jpg esqueleto.jpg sem_mastros.jpg pasta/ : separa a pintura da fogueira em fogo_b.webp (barco parado, escuro) e fogo_c.webp (só as chamas, para subirem na página).
As quatro imagens têm de ter o barco no mesmo sítio."""
import sys,cv2,numpy as np
from PIL import Image
rd=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
F,B,K,M=[rd(a) for a in sys.argv[1:5]];O=sys.argv[5];h,w=F.shape[:2];yy,xx=np.mgrid[0:h,0:w]
hsv=cv2.cvtColor(F.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32);H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
fl=((V>170)&(S>115)&(H<34)).astype(np.float32);fl=cv2.morphologyEx(fl,cv2.MORPH_OPEN,np.ones((2,2)))
chao=np.clip((612-yy)/34.,0,1)                                  # no chão as brasas ficam paradas
L=cv2.GaussianBlur(B,(0,0),.6)@np.array([.3,.59,.11]);G=np.stack([L/95*c for c in (78,33,12)],-1)
sky=((B[...,2]>B[...,0]+6)|((np.abs(B-K).sum(2)<70)&(yy<400))).astype(np.float32);sky=cv2.GaussianBlur(cv2.medianBlur(sky.astype(np.uint8),5).astype(np.float32),(0,0),1)[...,None]
glow=np.clip(1-abs(yy-330)/300,0,1)[...,None];G=G*(1-sky)+sky*(np.array([12,8,14])+glow*np.array([30,10,2]))
for x0,x1,y0,y1 in ((55,275,425,640),(560,625,470,640),(1015,1085,470,640)):   # andaime e escadas: no fogo já não estão
    z=cv2.GaussianBlur(G,(0,0),16);t=np.zeros((h,w),np.float32);t[y0:y1,x0:x1]=1;t=cv2.GaussianBlur(t,(0,0),5)[...,None];G=G*(1-t)+z*.8*t
# quanto de cada ponto é chama (cor viva de fogo); a chama guarda a cor dela e mistura-se por cima do barco
k=np.clip((V-120)/85,0,1)*np.clip((S-95)/50,0,1)*np.clip((36-H)/6,0,1);k=cv2.morphologyEx(k.astype(np.float32),cv2.MORPH_OPEN,np.ones((2,2)));k=cv2.GaussianBlur(k,(0,0),1)
perto=np.clip(cv2.GaussianBlur(cv2.dilate(fl,np.ones((7,7))),(0,0),2.5)*1.3,0,1);k=k*perto*chao
# mastros, vergas e velas não ondulam: ficam no barco parado
mst=((np.abs(B-M).sum(2)>70)&(yy<300)).astype(np.uint8);mst=cv2.morphologyEx(mst,cv2.MORPH_OPEN,np.ones((7,7)));mst=cv2.GaussianBlur(cv2.dilate(mst,np.ones((3,3))).astype(np.float32),(0,0),1.2);k=k*(1-mst)
m=np.clip(cv2.GaussianBlur(cv2.dilate(k,np.ones((7,7))),(0,0),2.5)*1.35,0,1)[...,None]
base=F*(1-m)+np.minimum(G,F)*m;lay=F*k[...,None]
Image.fromarray(base.astype(np.uint8)).save(O+'fogo_b.webp',quality=82,method=6);Image.fromarray(lay.astype(np.uint8)).save(O+'fogo_c.webp',quality=80,method=6)
Image.fromarray(np.vstack([base,lay]).astype(np.uint8)).resize((900,1200)).save('/tmp/dk/fb.jpg',quality=85)
