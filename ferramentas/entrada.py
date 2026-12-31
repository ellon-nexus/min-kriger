import numpy as np
from PIL import Image, ImageFilter
a=np.asarray(Image.open('entrada.webp').convert('RGB')).astype(float)
R,G,B=a[...,0],a[...,1],a[...,2]
key=np.median(a[5:40,5:200].reshape(-1,3),0);print('fundo',key)
mg=np.minimum(R,B)-G                      # quão magenta é
al=1-np.clip((mg-30)/(min(key[0],key[2])-key[1]-70),0,1)
# só conta como fundo o que está ligado à borda (não furar tons roxos lá dentro)
from collections import deque
import scipy.ndimage as nd
lab,n=nd.label(al<.95);ed=set(lab[0])|set(lab[-1])|set(lab[:,0])|set(lab[:,-1]);ed.discard(0)
bg=np.isin(lab,list(ed));big=[i for i in range(1,n+1) if i not in ed and (lab==i).sum()>60];print('ilhas',[(i,int((lab==i).sum())) for i in big])
bg|=np.isin(lab,big);al=np.where(bg,al,1.)
# tirar o magenta das margens
sp=np.clip(np.minimum(R,B)-G,0,None)*(nd.binary_dilation(bg,iterations=3));R=R-sp;B=B-sp
im=Image.fromarray(np.dstack([R,G,B,al*255]).clip(0,255).astype('uint8'),'RGBA')
bb=im.getchannel('A').point(lambda v:255 if v>40 else 0).getbbox();im=im.crop(bb);print(im.size)
W=520;im=im.resize((W,round(im.height*W/im.width)),Image.LANCZOS)
x=np.asarray(im).astype(float);rgb,A=x[...,:3],x[...,3:]
hsv=np.asarray(Image.fromarray(rgb.astype('uint8')).convert('HSV')).astype(float);H,S,V=hsv[...,0]*360/255,hsv[...,1]/255,hsv[...,2]/255
cy=((H>165)&(H<200)&(S>.35)&(V>.45));og=((H>12)&(H<52)&(S>.6)&(V>.75))
yy=np.arange(rgb.shape[0])[:,None]/rgb.shape[0];xx=np.arange(W)[None]/W
og&=(yy>.6)&(yy<.9)&(((xx>.27)&(xx<.4))|((xx>.6)&(xx<.74)))
em=nd.gaussian_filter((cy|og).astype(float),1.2)[...,None].clip(0,1)
halo_c=nd.gaussian_filter(cy.astype(float),14)[...,None];halo_o=nd.gaussian_filter(og.astype(float),16)[...,None]
def luz(mul,add,gl):
    o=rgb*np.array(mul)+np.array(add);o=o*(1-em)+np.minimum(255,rgb*1.08)*em
    o=o+halo_c*np.array([10,150,150])*gl+halo_o*np.array([255,130,30])*gl
    return Image.fromarray(np.dstack([o.clip(0,255),A]).astype('uint8'),'RGBA')
V_={'dia':luz([1,1,1],[0,0,0],.25),'tarde':luz([.86,.68,.62],[22,6,0],.6),'noite':luz([.30,.38,.55],[2,6,16],1.0)}
for k,i in V_.items(): i.save(f'/home/claude/min-kriger/img/ui/entrada_{k}.webp',quality=88,method=6)
P={'dia':'porto_dia','tarde':'porto','noite':'porto_noite'}
import sys
w,cx,base=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
O=Image.new('RGB',(1500,1000))
for n,(k,f) in enumerate(P.items()):
    s=Image.open('/home/claude/min-kriger/img/bg/'+f+'.webp').convert('RGBA');e=V_[k].resize((w,round(V_[k].height*w/W)),Image.LANCZOS)
    s.alpha_composite(e,(cx-w//2,base-e.height));O.paste(s.convert('RGB').crop((150,120,1250,853)).resize((750,500)),((n%2)*750,(n//2)*500))
O.save('entrada_cena.jpg',quality=90)
