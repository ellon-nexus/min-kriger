"""anel.py original.webp : círculo das masmorras na Aldeia (original do ChatGPT em fundo magenta; correr na raiz do repositório).
Faz img/ui/anel_{dia,tarde,noite}.webp (anel e nuvens, com o meio aberto) e img/ui/anel_v.webp (o remoinho, que roda por trás)."""
import sys, numpy as np, scipy.ndimage as nd
from PIL import Image
def corta(f,W):
    a=np.asarray(Image.open(f).convert('RGB')).astype(float);R,G,B=[a[...,i] for i in range(3)]
    key=np.median(a[5:40,5:200].reshape(-1,3),0)
    al=1-np.clip((np.minimum(R,B)-G-30)/(min(key[0],key[2])-key[1]-70),0,1)
    lab,n=nd.label(al<.95);ed=set(lab[0])|set(lab[-1])|set(lab[:,0])|set(lab[:,-1]);ed.discard(0)
    sz=np.bincount(lab.ravel());bg=np.isin(lab,[i for i in range(1,n+1) if i in ed or sz[i]>60]);al=np.where(bg,al,1.)
    sp=np.clip(np.minimum(R,B)-G,0,None)*nd.binary_dilation(bg,iterations=4)
    im=Image.fromarray(np.dstack([R-sp,G,B-sp,al*255]).clip(0,255).astype('uint8'),'RGBA')
    im=im.crop(im.getchannel('A').point(lambda v:255 if v>40 else 0).getbbox());return im.resize((W,round(im.height*W/im.width)),Image.LANCZOS)
def luz(im,mul,add,gl,haze=0,hc=(0,0,0)):
    x=np.asarray(im).astype(float);rgb,A=x[...,:3],x[...,3:]
    h=np.asarray(im.convert('RGB').convert('HSV')).astype(float);H,S,V=h[...,0]*360/255,h[...,1]/255,h[...,2]/255
    e=((H>160)&(H<200)&(S>.35)&(V>.5)).astype(float);em=nd.gaussian_filter(e,1.2)[...,None]*gl
    o=(rgb*np.array(mul)+np.array(add))*(1-haze)+np.array(hc)*haze
    o=o*(1-em)+np.minimum(255,rgb*1.05)*em+nd.gaussian_filter(e,14)[...,None]*np.array([10,120,120])*gl*.6
    return Image.fromarray(np.dstack([o.clip(0,255),A]).astype('uint8'),'RGBA')
L={'dia':([1,1,1],[0,0,0],.6,(120,170,205)),'tarde':([.86,.66,.6],[22,6,0],.85,(150,110,110)),'noite':([.32,.42,.62],[4,10,24],1,(18,40,80))}

r=corta(sys.argv[1],900);a=np.asarray(r).astype(float);h=np.asarray(r.convert('RGB').convert('HSV')).astype(float)
H,S,V=h[...,0]*360/255,h[...,1]/255,h[...,2]/255;yy,xx=np.mgrid[:a.shape[0],:a.shape[1]];CX,CY,R=451,340,254
d=np.hypot(xx-CX,yy-CY);teal=(H>148)&(H<190)&(S>.32)|(d<205)&(xx>232)&(xx<622)
lab,n=nd.label(teal&(d<R));dentro=nd.binary_fill_holes(lab==np.bincount(lab.ravel())[1:].argmax()+1)
buraco=nd.binary_opening(dentro,iterations=2)
# remoinho: onde havia nuvem ou musgo, usa o mesmo ponto rodado 180 graus
v=a[CY-R:CY+R,CX-R:CX+R,:3].copy();b=nd.binary_erosion(buraco,iterations=3)[CY-R:CY+R,CX-R:CX+R];v2=np.where(b[...,None],v,v[::-1,::-1])
b2=b|b[::-1,::-1];i=nd.distance_transform_edt(~b2,return_distances=False,return_indices=True);v2=v2[i[0],i[1]]
y,x=np.mgrid[:2*R,:2*R];al=np.clip(R-1-np.hypot(x-R+.5,y-R+.5),0,1)*255
Image.fromarray(np.dstack([v2,al]).astype('uint8'),'RGBA').resize((300,300),Image.LANCZOS).save('img/ui/anel_v.webp',quality=88,method=6)
m=nd.gaussian_filter(buraco.astype(float),1.1);a[...,3]*=1-m;anel=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA').resize((520,round(520*a.shape[0]/900)),Image.LANCZOS)
for k,(mul,add,gl,hc) in L.items():
    if k=='noite': mul,add=[.5,.62,.88],[8,16,34]
    luz(anel,mul,add,gl,0,hc).save('img/ui/anel_%s.webp'%k,quality=88,method=6)
print(anel.size,'remoinho: centro %.2f%% %.2f%%, largura %.2f%%'%(CX/9,CY/a.shape[0]*100,2*R/9))
