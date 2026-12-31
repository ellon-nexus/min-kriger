"""Prepara as miniaturas da guerra de clãs para o jogo. Uso: prepara.py pasta_saida
Folhas do ChatGPT em fundo magenta -> img/gw/<retrato>_{s,a,h,d}.webp (com as zonas a pintar) e _m.png (vermelho = escudo, verde = pano, azul = luz). As elipses dos escudos vão para elipses.json."""
import numpy as np,cv2,sys,json,os
from PIL import Image
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
FOLHAS=[('minis.webp',['m1_s','m2_s','m3_s','m4_s','f1_s','f3_s','f6_s','m8_s']),('minis2.webp',['m5_s','m6_s','m7_s','f2_s','f4_s','f5_s','f7_s',None])]
for f,a,b in (('poses.webp','m4','m1'),('poses2.webp','m2','m3'),('poses3.webp','f1','f3'),('poses4.webp','f6','m8'),('poses5.webp','m5','m6'),('poses6.webp','m7','f2'),('poses7.webp','f4','f5'),('poses8.webp','f7','x')):
    FOLHAS.append((f,[None if q=='x' else q+'_'+p for q in(a,b) for p in 'ahd']))
E={}
def corta(fn):
    im=np.array(Image.open(fn).convert('RGB')).astype(np.float32);H=im.shape[0];r,g,b=im[...,0],im[...,1],im[...,2];m=np.minimum(r,b)-g
    a=1-np.clip((m-40)/150,0,1);sp=np.clip(m,0,None);o=im.copy();ed=cv2.dilate((a<.98).astype(np.uint8),np.ones((5,5)))>0
    o[...,0]=np.where(ed,r-sp*.95,r);o[...,2]=np.where(ed,b-sp*.95,b);o=np.clip(o,0,255);al=(a*255).astype(np.uint8)
    n,l,s,c=cv2.connectedComponentsWithStats((al>60).astype(np.uint8));fig=sorted([i for i in range(1,n) if s[i,4]>20000],key=lambda i:(c[i,1]>H/2,s[i,0]+s[i,2]/2));res=[]
    for i in fig:
        x,y,w,h=s[i,:4];k=cv2.dilate((l==i).astype(np.uint8),np.ones((3,3)));res.append(np.dstack([o[y:y+h,x:x+w].astype(np.uint8),(al*k)[y:y+h,x:x+w]]))
    return res
def prep(a,nome):
    rgb=a[...,:3].astype(np.float32);h=cv2.cvtColor(a[...,:3].copy(),cv2.COLOR_RGB2HSV);H,S,V=[h[...,i].astype(int) for i in range(3)];hh,ww=H.shape;A=a[...,3];pose=nome[-1]
    red=((H<7)|(H>169))&(S>118)&(V>42)&(A>120)
    f=(red&(S>145)&(V>88)).astype(np.uint8);f[:int(hh*.12)]=0;f[:,:int(ww*.42)]=0
    if pose=='s':f[:int(hh*.29)]=0;f[int(hh*.74):]=0
    if pose=='h':f[int(hh*.585):]=0;f[:,:int(ww*.62)]=0
    if nome=='m4_h':f[:68]=0;f[250:]=0;f[:,:283]=0
    if pose=='a':f[:int(hh*.27)]=0;f[int(hh*.70):]=0;f[:,:int(ww*.50)]=0
    if pose=='d':f[:,:int(ww*.62)]=0
    if nome=='f2_a':f[:int(hh*.31)]=0;f[:,:int(ww*.68)]=0
    if nome=='f4_h':f[int(hh*.535):]=0;f[:,:int(ww*.60)]=0;f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((25,25)))
    f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((5,5)));f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((7,7)));n,l,s,c=cv2.connectedComponentsWithStats(f)
    c0=max(range(1,n),key=lambda i:s[i,4]*(.4+c[i,0]/ww));keep=[c0]
    for i in range(1,n):
        if i!=c0 and s[i,4]>.09*s[c0,4] and abs(c[i,0]-c[c0,0])<75 and abs(c[i,1]-c[c0,1])<125 and c[i,0]>ww*.5:keep.append(i)
    m=np.isin(l,keep).astype(np.uint8);hull=cv2.convexHull(cv2.findNonZero(m))
    if pose=='s':
        ys,xs=np.nonzero(m);cx,cy,d1,d2,an=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2,xs.max()-xs.min()+3,ys.max()-ys.min()+3,0
    else:(cx,cy),(d1,d2),an=cv2.fitEllipse(hull)
    if pose!='s' and min(d1,d2)/max(d1,d2)>.68:(cx,cy),(d1,d2),an=cv2.minAreaRect(hull);d1+=4;d2+=4
    if d1>d2:d1,d2,an=d2,d1,an+90
    if an>90:an-=180
    q=np.deg2rad(an);Y,X=np.mgrid[:hh,:ww];ux=((X-cx)*np.cos(q)+(Y-cy)*np.sin(q))/(d1/2);uy=(-(X-cx)*np.sin(q)+(Y-cy)*np.cos(q))/(d2/2);r=np.hypot(ux,uy)
    ins=(r<1.02)&(A>60);boss=np.hypot(ux/.42,uy/.27)<1;metal=(S<75)&(V>96);skin=(H>5)&(H<25)&(V>110)&(S<175)&~red;sh=ins&(~boss|red)&~metal&~skin
    lum=rgb@np.array([.3,.59,.11],np.float32);rs=red&sh;g=np.where(rs,lum/np.median(lum[rs]),lum/max(30,np.median(lum[sh&~rs])));yy=np.arange(hh)[:,None]/hh
    cl=red&~(r<1.1)&(S>140)&(yy<(.80 if pose=='s' else .84))&(yy>(.30 if pose=='s' else .28));id=nome[:2]
    if id in('m2','f2','m7'):cl&=~((yy<.62 if pose!='s' else yy<.47)&(X>ww*.36)&(H>2)&(H<20)&(V>110))   # barbas e tranças ruivas
    if id in('m2','m7','f2') and pose!='s':cl&=~((yy<.64)&(X>ww*(.40 if pose!='h' else .30))&(X<ww*.74))
    if id in('m4','m6','f4'):cl&=~((yy<.52)&(X>ww*.40))
    cl=cv2.morphologyEx(cl.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2)))>0;gc=np.ones_like(lum) if not cl.any() else lum/np.median(lum[cl])
    ga=np.where(ins,np.clip(g,.2,1.45),np.clip(gc,.3,1.6));ws=cv2.GaussianBlur(sh.astype(np.float32),(0,0),.8)*.95;wc=cv2.GaussianBlur(cl.astype(np.float32),(0,0),.8)
    k=.68;W2,H2=round(ww*k),round(hh*k);R=lambda z,i=Image.LANCZOS:Image.fromarray(z).resize((W2,H2),i)
    R(a).save(f'{OUT}/{nome}.webp',quality=84,method=6)
    Mk=np.dstack([(ws*255).astype(np.uint8),(wc*255).astype(np.uint8),np.clip(ga*110,0,255).astype(np.uint8)]);z=(ws+wc)<.02;Mk[z]=0;Image.fromarray(Mk).resize((W2,H2),Image.BILINEAR).quantize(200).save(f'{OUT}/{nome}_m.png',optimize=True)
    E[nome]=[round(cx*k,1),round(cy*k,1),round(d1/2*k,1),round(d2/2*k,1),round(float(q),3)]
    v=a[...,:3].copy();cv2.ellipse(v,((float(cx),float(cy)),(float(d1),float(d2)),float(an)),(0,255,0),2);v[cl]=(0,120,255);return Image.fromarray(np.dstack([v,A]))
P=[]
for fn,nm in FOLHAS:
    if not os.path.exists(fn):continue
    F=corta(fn);assert len(F)==len(nm),(fn,len(F))
    for a,n in zip(F,nm):
        if n:P.append((n,prep(a,n)))
json.dump(E,open(OUT+'/elipses.json','w'))
S=Image.new('RGB',(12*165,170*((len(P)+11)//12)),(70,60,50))
for i,(n,q) in enumerate(P):q.thumbnail((163,168));S.paste(q,((i%12)*165,(i//12)*170),q)
S.save('verif.png');print(len(P),'miniaturas')
