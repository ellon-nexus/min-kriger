import numpy as np,cv2,sys,json
from PIL import Image
D=dict(ruiva=(150,38,30),pastel=(40,70,124),ocre=(190,140,50),noz=(96,64,40),preto=(36,32,30),cru=(228,216,190),musgo=(84,102,56))
ROI={'pr0':(275,130,400,290),'pr1':(283,68,402,250),'pr2':(296,140,414,365),'pr3':(306,133,412,292),'pr4':(290,72,401,262),'pr5':(294,145,416,370)}
def pad(p,a,b,dx,dy,r,t):
    if p=='metades':return dx<0
    if p=='quartos':return (dx<0)==(dy<0)
    if p=='cruz':return ~((abs(dx)<.22)|(abs(dy)<.22))
    if p=='espiral':return ((t/(2*np.pi)*4+r*1.2)%1)<.5
    return np.ones_like(dx,bool)
def mini(f,L,out):
    a=np.array(Image.open(f+'.png'));rgb=a[...,:3].astype(np.float32);h=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2HSV);H,S,V=[h[...,i].astype(int) for i in range(3)];hh,ww=H.shape
    red=((H<7)|(H>169))&(S>118)&(V>42)&(a[...,3]>120);x0,y0,x1,y1=ROI.get(f,(232,150,ww,355))
    box=np.zeros_like(red);box[y0:y1,x0:x1]=1
    # elipse do escudo: das duas metades vermelhas
    m=(red&box&(S>140)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((4,4)))
    n,l,s,c=cv2.connectedComponentsWithStats(m);keep=[i for i in range(1,n) if s[i,4]>330];m=np.isin(l,keep)
    dark=(V<92)&box&(a[...,3]>200);ys,xs=np.nonzero(m);bb=np.zeros_like(red);bb[ys.min():ys.max()+1,xs.min():xs.max()+1]=1
    u=((m|dark)&bb).astype(np.uint8);u=cv2.morphologyEx(u,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(9,9)))
    pts=cv2.findNonZero((m).astype(np.uint8));hull=cv2.convexHull(pts)
    if f in ROI:(cx,cy),(d1,d2),an=cv2.fitEllipse(hull)
    else:cx,cy,d1,d2,an=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2,xs.max()-xs.min()+3,ys.max()-ys.min()+3,0
    if d1>d2:d1,d2,an=d2,d1,an+90
    if an>90:an-=180
    q=np.deg2rad(an);Y,X=np.mgrid[:hh,:ww];ux=((X-cx)*np.cos(q)+(Y-cy)*np.sin(q))/(d1/2);uy=(-(X-cx)*np.sin(q)+(Y-cy)*np.cos(q))/(d2/2);r=np.hypot(ux,uy);t=np.arctan2(uy,ux)
    ins=(r<1.02)&(a[...,3]>60);boss=np.hypot(ux/.42,uy/.27)<1
    metal=(S<75)&(V>96);skin=(H>5)&(H<25)&(V>110)&(S<175)&~red
    sh=ins&(~boss|red)&~metal&~skin
    A,B=D[L['h1']],D[L['h2']];pat=pad(L['hp'],A,B,ux,uy,r,t);col=np.where(pat[...,None],np.array(A,np.float32),np.array(B,np.float32))
    lum=rgb@np.array([.3,.59,.11],np.float32);rs=red&sh;g=np.where(rs,lum/np.median(lum[rs]),lum/max(30,np.median(lum[sh&~rs])));g=np.clip(g,.2,1.45)[...,None]
    wt=cv2.GaussianBlur(sh.astype(np.float32),(0,0),.7)[...,None]*.95;o=rgb*(1-wt)+np.minimum(255,col*g*1.08+4)*wt
    # pano: a cor viva do clã
    ac=next((k for k in (L['h2'],L['h1'],L['s2'],L['s1']) if k not in('preto','cru')),L['h1']);yy=np.arange(hh)[:,None]/hh
    cl=red&~ins&(S>140)&(yy<.80)&(yy>(.30 if f not in ROI else .28))
    if f in('r1','r7','r3') :cl&=~((X>150)&(X<235)&(yy<.45)) # barbas
    if f in('pr0','pr1','pr2'):cl&=~((yy<.55)&(X>180))
    if cl.any():
        gc=np.clip(lum/np.median(lum[cl]),.3,1.6)[...,None];w=cv2.GaussianBlur(cl.astype(np.float32),(0,0),.8)[...,None];o=o*(1-w)+np.minimum(255,np.array(D[ac],np.float32)*gc*.85)*w
    im=Image.fromarray(np.dstack([np.clip(o,0,255).astype(np.uint8),a[...,3]]));im.save(out,quality=90);return im
def pano(L,w,h):
    Y,X=np.mgrid[:h,:w];u=X/w;v=Y/h;p=L['sp']
    f=(np.floor(u*5)%2==1) if p=='riscas' else ((np.floor(u*4)+np.floor(v*7))%2==1) if p=='xadrez' else ((abs((u*3+v*5)%1-.5)<.08)|(abs((u*3-v*5)%1-.5)<.08)) if p=='losangos' else np.zeros((h,w),bool)
    c=np.where(f[...,None],D[L['s2']],D[L['s1']]).astype(np.float32)
    if L['sy']:
        k=int(w*.82);y=Image.open('jogo/img/cl/sym_%s.png'%L['sy']).convert('RGBA').split()[3].resize((k,k),Image.LANCZOS);al=np.zeros((h,w),np.float32);yo=int(h*.40-k/2);xo=(w-k)//2;al[yo:yo+k,xo:xo+k]=np.array(y)/255;c=c*(1-al[...,None])+np.array(D[L['sc']],np.float32)*al[...,None]
    return c
def campo(La,Lb,out):
    a=np.array(Image.open('campo.png'));o=a.astype(np.float32);h=cv2.cvtColor(a,cv2.COLOR_RGB2HSV);H,S,V=[h[...,i].astype(int) for i in range(3)];lum=o@np.array([.3,.59,.11],np.float32)
    for L,m,bs in((La,((H<7)|(H>172))&(S>110),((250,90,305,222),(32,395,102,578))),(Lb,(H>98)&(H<125)&(S>70),((1304,84,1358,215),(1440,396,1512,575)))):
        for x0,y0,x1,y1 in bs:
            b=np.zeros(m.shape,np.uint8);b[y0:y1,x0:x1]=m[y0:y1,x0:x1];b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((7,7)));b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((3,3)));ys,xs=np.nonzero(b);X0,Y0,X1,Y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1
            c=pano(L,X1-X0,Y1-Y0);sl=(slice(Y0,Y1),slice(X0,X1));B=b[sl]>0;g=np.clip(lum[sl]/np.median(lum[sl][B]),.35,1.5)[...,None];w=cv2.GaussianBlur(B.astype(np.float32),(0,0),.7)[...,None];o[sl]=o[sl]*(1-w)+np.minimum(255,c*g*.92)*w
    Image.fromarray(o.astype(np.uint8)).save(out,quality=90)
def emblema(L,out,n=200):
    Y,X=np.mgrid[:n,:n];dx=(X-n/2)/(n/2);dy=(Y-n/2)/(n/2);r=np.hypot(dx,dy);t=np.arctan2(dy,dx);p=pad(L['hp'],0,0,dx,dy,r,t);c=np.where(p[...,None],D[L['h1']],D[L['h2']]).astype(np.float32)
    c*=(1-.16*((X%20)<2)-.12*r)[...,None]
    if L['sy']:
        k=int(n*.66);y=Image.open('jogo/img/cl/sym_%s.png'%L['sy']).convert('RGBA').split()[3].resize((k,k),Image.LANCZOS);al=np.zeros((n,n),np.float32);q=(n-k)//2;al[q:q+k,q:q+k]=np.array(y)/255;e=np.clip(cv2.GaussianBlur(cv2.dilate(al,np.ones((7,7))),(0,0),2),0,1)[...,None];c=c*(1-e*.6);c=c*(1-al[...,None])+np.array(D[L['sc']],np.float32)*1.12*al[...,None]
    al=(np.clip((1-r)*n/2,0,1)*255).astype(np.uint8);Image.fromarray(np.dstack([np.clip(c,0,255).astype(np.uint8),al])).save(out)
C=dict(rgnk=dict(h1='preto',h2='ruiva',hp='metades',s1='preto',s2='ruiva',sc='ocre',sp='riscas',sy='valknut'),
 lobos=dict(h1='pastel',h2='cru',hp='quartos',s1='pastel',s2='cru',sc='ocre',sp='lisa',sy='lobo'),
 corvos=dict(h1='musgo',h2='ocre',hp='cruz',s1='musgo',s2='ocre',sc='cru',sp='losangos',sy='corvo'),
 javali=dict(h1='ruiva',h2='preto',hp='espiral',s1='ruiva',s2='preto',sc='cru',sp='xadrez',sy='javali'))
if __name__=='__main__':
    F=[f'r{k}' for k in range(8)]+[f'pr{k}' for k in range(6)];S=Image.new('RGB',(14*150,4*190),(62,52,44))
    for j,(n,L) in enumerate(C.items()):
        emblema(L,f'em_{n}.png')
        for i,f in enumerate(F):
            q=mini(f,L,f'c_{n}_{f}.webp').copy();q.thumbnail((148,186));S.paste(q,(i*150,j*190+186-q.height),q)
    S.save('folha3.png')
    for n in('lobos','corvos','javali'):campo(C['rgnk'],C[n],f'campo_{n}.webp')
