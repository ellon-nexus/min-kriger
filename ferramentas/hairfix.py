#!/usr/bin/env python3
"""hairfix.py <id> <codigo> <bx> x1,y1 x2,y2 ...
Tapa com o fundo o cabelo que fica de fora do elmo na camada img/av/<id>_H<codigo>.webp.
O fundo de cada linha vem do retrato <id>_00 na coluna bx. Os pontos são o polígono a tapar (coordenadas 300×300).
Original guardado em /home/claude/mk/art/fixhair/<id>_H<codigo>.orig.webp (usa sempre o original)."""
import sys, cv2, numpy as np
from PIL import Image
AV='/home/claude/min-kriger/img/av/'
kid,code,bx=sys.argv[1],sys.argv[2],int(sys.argv[3]);pts=np.array([[int(v) for v in p.split(',')] for p in sys.argv[4:]],np.int32)
H=np.array(Image.open('/home/claude/mk/art/fixhair/%s_H%s.orig.webp'%(kid,code)).convert('RGBA')).astype(np.float32)
B=np.array(Image.open(AV+kid+'_00.webp').convert('RGB')).astype(np.float32)
m=np.zeros((300,300),np.uint8);cv2.fillPoly(m,[pts],255);m=cv2.GaussianBlur(m,(5,5),0).astype(np.float32)/255
bg=np.repeat(B[:,bx:bx+1,:],300,axis=1);bg=cv2.GaussianBlur(bg,(1,9),0)
k=m[...,None]
H[...,:3]=H[...,:3]*(1-k)+bg*k;H[...,3]=np.maximum(H[...,3],m*255)
Image.fromarray(H.clip(0,255).astype(np.uint8),'RGBA').save(AV+kid+'_H'+code+'.webp','WEBP',quality=88)
print(kid,code,'ok')
