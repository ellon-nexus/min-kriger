#!/usr/bin/env python3
"""olho_odin.py original.jpg saida.webp — clarão no olho do Odin e foco de luz até à moeda (aviso «O olho que tudo vê»)."""
import sys, numpy as np
from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)/255
H,W=im.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(float)
ex,ey,cx,cy=831,104,441,462
def g(x,y,sx,sy=None):return np.exp(-((X-x)**2/(2*sx**2)+(Y-y)**2/(2*(sy or sx)**2)))
L=np.hypot(cx-ex,cy-ey);ux,uy=(cx-ex)/L,(cy-ey)/L
t=((X-ex)*ux+(Y-ey)*uy)/L;d=np.abs(-(X-ex)*uy+(Y-ey)*ux)
w=3+34*np.clip(t,0,1.2)
beam=np.exp(-(d/w)**2*1.6)*np.clip(t*14,0,1)*np.clip((1.12-t)/.16,0,1)*(.42-.15*np.clip(t,0,1))
core=np.exp(-(d/(w*.35))**2)*np.clip(t*14,0,1)*np.clip((1.04-t)/.12,0,1)*(.17-.08*np.clip(t,0,1))
star=.55*g(ex,ey,62,1.5)+.35*g(ex,ey,1.5,34)
gold=np.array([1,.72,.22]);hot=np.array([1,.93,.66])
add=((.95*g(ex,ey,13)+.42*g(ex,ey,42)+.16*g(ex,ey,95)+beam+.30*g(cx,cy,26))[...,None]*gold
     +(1.0*g(ex,ey,5.5,4)+star+core+.45*g(cx,cy,9))[...,None]*hot)
out=1-(1-im)*(1-np.clip(add,0,1))
Image.fromarray((out*255).round().clip(0,255).astype('uint8')).save(sys.argv[2],quality=84,method=6)
