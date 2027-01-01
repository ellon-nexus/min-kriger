import cv2,numpy as np,sys,os,subprocess,math
from bonecos import B,mascara,U,Agua,X
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W,H,FPS=1080,1920,30
# n, início, fim, (cx,cy,zoom) -> (cx,cy,zoom), paralaxe (dx,dy,mergulho), ambiente, textos[(t,dur,txt,tam,y)], impacto, brilho
S=[
 dict(n=504,t=(0,3.0),a=(840,830,1.75),b=(810,900,1.22),p=(50,0,.05),fx='nev',tx=[(.95,1.85,'Eles já te viram.',104,1500)],imp=0,fi=.3),
 dict(n=300,t=(3.0,5.4),a=(1230,900,1.07),b=(1380,800,1.2),p=(60,0,.04),fx='nev',tx=[(.35,1.85,'Nove mundos.',124,1480)],imp=0,fi=.3),
 dict(n=548,t=(5.4,7.9),a=(560,960,1.06),b=(520,900,1.16),p=(40,0,.1),fx='nev',tx=[(.3,1.85,'999 inimigos.',124,1480)],imp=0,fi=.25,fo=.2),
 dict(n=490,t=(7.9,9.7),a=(760,900,1.06),b=(700,820,1.2),p=(-50,0,.08),fx='neve',tx=[],imp=1),
 dict(n=272,t=(9.7,10.66),a=(640,960,1.06),b=(620,900,1.12),p=(50,0,.07),fx='folhas',tx=[],imp=1),
 dict(n=447,t=(10.66,11.5),a=(640,980,1.1),b=(560,1000,1.25),p=(90,0,.08),fx='nevao',tx=[],imp=1),
 dict(n=334,t=(11.5,12.26),a=(1340,920,1.07),b=(1370,880,1.16),p=(-60,0,.08),fx='chuva',tx=[],imp=1),
 dict(n=193,t=(12.26,12.96),a=(1120,900,1.07),b=(1120,840,1.3),p=(0,20,.12),fx='nev',tx=[],imp=1),
 dict(n=475,t=(12.96,13.98),a=(560,960,1.07),b=(560,930,1.2),p=(80,0,.1),fx='nevao',tx=[],imp=1),
 dict(n=456,t=(13.98,14.94),a=(1000,960,1.14),b=(1000,900,1.24),p=(0,10,.08),fx='neve',tx=[],imp=2),
 dict(n=279,t=(14.94,16.02),a=(600,1000,1.08),b=(560,1030,1.24),p=(60,0,.1),fx='chuva',tx=[],imp=2),
 dict(n=777,t=(16.02,17.42),a=(960,980,1.06),b=(1000,1060,1.16),p=(0,30,.09),fx='brasas',tx=[],imp=2,fo=.3),
 dict(n='g15',t=(17.42,19.6),a=(960,960,1.06),b=(1030,640,1.5),p=(40,0,.07),fx='brasas',tx=[(.35,1.6,'E os deuses.',124,1500)],imp=0,fi=.5),
 dict(n='g12',t=(19.6,21.14),a=(790,960,1.04),b=(830,900,1.1),p=(-40,0,.1),fx='chuva',tx=[],imp=2),
 dict(n='g13',t=(21.14,22.32),a=(620,960,1.05),b=(600,850,1.2),p=(60,0,.08),fx='brasas',tx=[],imp=2),
 dict(n='g2',t=(22.32,23.6),a=(900,960,1.04),b=(900,900,1.18),p=(50,0,.1),fx='chuva',tx=[],imp=2),
 dict(n='g14',t=(23.6,24.9),a=(620,960,1.05),b=(600,880,1.2),p=(60,0,.09),fx='chuva',tx=[],imp=2,fo=.12),
 dict(n=214,t=(24.9,28.7),a=(990,930,1.08),b=(960,760,1.42),p=(30,0,.07),fx='brasas',tx=[(.55,1.5,'E um só kriger.',112,1290),(2.35,1.35,'Tu.',190,1290)],imp=0,fi=.5),
 dict(n=553,t=(28.7,33.2),a=(700,960,1.06),b=(680,960,1.14),p=(50,0,.07),fx='neve',tx=[],imp=3,fim=1,fo=.6),
]
rs=np.random.RandomState(4)
def suave(x): x=min(1,max(0,x));return x*x*(3-2*x)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
vin=1-.62*np.clip((((xx-W/2)/(W*.72))**2+((yy-H*.47)/(H*.66))**2),0,1)**1.35
vin=cv2.merge([(vin*255).astype(np.uint8)]*3)
GR=[np.repeat(cv2.GaussianBlur(rs.normal(0,11,(H+64,W+64)).astype(np.float32),(0,0),.7)[...,None]*1.5,3,2) for _ in range(4)]
GP=[np.clip(g,0,255).astype(np.uint8) for g in GR];GN=[np.clip(-g,0,255).astype(np.uint8) for g in GR];del GR
def nuvem():
    a=np.zeros((512,1024),np.float32)
    for o in (4,8,16,32,64):
        r=rs.rand(o//2 if o>4 else 2,o).astype(np.float32);r=np.hstack([r,r[:,:1]]);r=np.vstack([r,r[:1]])
        a+=cv2.resize(r,(1024+1024//o,512+512//(o//2)),interpolation=cv2.INTER_CUBIC)[:512,:1024]/o**.75
    a=(a-a.min())/(a.max()-a.min());return np.clip((a-.35)*1.9,0,1)
NV=nuvem()
x=np.arange(256)/255.;cv=x+.16*np.sin((x-.5)*2*np.pi)*-.0;s=1/(1+np.exp(-6.2*(x-.47)));s=(s-s[0])/(s[-1]-s[0]);c=.45*x+.55*s
LUT=np.dstack([np.clip((c*.985+.012+.018*(1-x)**3)*255,0,255),np.clip((c*.975+.004)*255,0,255),np.clip((c*1.0+.012*x)*255,0,255)]).astype(np.uint8)
class Part:
    def __init__(s,fx,seed):
        r=np.random.RandomState(sum(map(ord,str(seed))));N={'neve':260,'nevao':520,'chuva':420,'brasas':110,'folhas':46,'nev':36}[fx];s.fx=fx;s.x=r.rand(N);s.y=r.rand(N);s.z=r.rand(N)**1.6;s.f=r.rand(N)*6.28;s.v=.7+r.rand(N)*.6
    def des(s,t):
        L=np.zeros((H//2,W//2,3),np.uint8);fx=s.fx
        V={'neve':(.05,.16),'nevao':(-.55,.42),'chuva':(-.12,1.7),'brasas':(.05,-.2),'folhas':(-.35,.3),'nev':(.03,-.012)}[fx]
        for x,y,z,f,v in zip(s.x,s.y,s.z,s.f,s.v):
            k=(.45+z*1.5)*v;px=((x+V[0]*k*t+.015*math.sin(f+t*2))%1.1-.05)*W/2;py=((y+V[1]*k*t)%1.1-.05)*H/2
            if fx in('neve','nevao'):
                g=.8+z*(4.2 if fx=='neve' else 5);b=int(90+120*(1-z*.55));dx=V[0]*k*W/2/FPS*.7;dy=V[1]*k*H/2/FPS*.7
                cv2.line(L,(int(px*16),int(py*16)),(int((px-dx)*16),int((py-dy)*16)),(b,b,int(b*.95)),max(1,int(g)),cv2.LINE_AA,4)
            elif fx=='chuva':
                l=(18+46*z);b=int(40+60*z);cv2.line(L,(int(px),int(py)),(int(px+l*.07),int(py-l)),(b,b,int(b*.92)),1+(z>.8),cv2.LINE_AA)
            elif fx=='brasas':
                b=.55+.45*math.sin(f*3+t*9);g=1+z*2.2;cv2.circle(L,(int(px*16),int(py*16)),int(g*16),(int(30*b),int(120*b),int(255*b)),-1,cv2.LINE_AA,4)
            elif fx=='folhas':
                a=f+t*5;cv2.ellipse(L,(int(px),int(py)),(int(4+7*z),max(1,int((2+4*z)*abs(math.cos(a))))),math.degrees(a),0,360,(20,48,84),-1,cv2.LINE_AA)
            else: cv2.circle(L,(int(px),int(py)),1,(70,72,70),-1,cv2.LINE_AA)
        if fx=='brasas': L=cv2.add(L,cv2.GaussianBlur(L,(0,0),5))
        elif fx!='chuva': L=cv2.GaussianBlur(L,(0,0),.9 if fx!='nevao' else 1.3)
        return cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR)
def texto(txt,tam,cor=(200,224,236)):
    f=ImageFont.truetype('g700.ttf',tam);e=int(tam*.02);w=sum(f.getlength(c)+e for c in txt)-e;im=Image.new('L',(W,int(tam*1.9)),0);d=ImageDraw.Draw(im);x=(W-w)/2
    for i,c in enumerate(txt): d.text((x,tam*.3),c,font=f,fill=255);x+=f.getlength(txt[i:i+2])-f.getlength(txt[i+1:i+2])+e if i+1<len(txt) else 0
    a=np.array(im);return a,cor
def poe(fr,a,cor,y,al,esc=1.,bl=0.):
    h,w=a.shape;M=np.float32([[esc,0,w/2*(1-esc)],[0,esc,h/2*(1-esc)]]);a=cv2.warpAffine(a,M,(w,h))
    if bl>.3:a=cv2.GaussianBlur(a,(0,0),bl)
    y0=int(y-h/2);R=fr[y0:y0+h].astype(np.float32);sh=cv2.GaussianBlur(a,(0,0),20).astype(np.float32)/255*al*.85;R*=(1-np.clip(sh*2.3,0,.86))[...,None];m=(a.astype(np.float32)/255*al)[...,None];gr=np.linspace(1.06,.8,h,dtype=np.float32)[:,None,None];R=R*(1-m)+np.float32(cor)*gr*m;fr[y0:y0+h]=np.clip(R,0,255).astype(np.uint8)
def logo():
    l=cv2.imread('logo4.png',cv2.IMREAD_UNCHANGED);w=860;return cv2.resize(l,(w,int(l.shape[0]*w/l.shape[1])),interpolation=cv2.INTER_AREA)
def cena(i,so=None):
    c=S[i];im=cv2.imread(f'im/{c["n"]}.png');d=np.load(f'im/{c["n"]}.npy');m=14;d=cv2.copyMakeBorder(d[m:-m,m:-m],m,m,m,m,cv2.BORDER_REPLICATE);d=cv2.resize(d,(480,480),interpolation=cv2.INTER_LINEAR);FI=cv2.imread(f'im/{c["n"]}_f.png',-1);BI=cv2.GaussianBlur(cv2.imread(f'im/{c["n"]}_b.png'),(0,0),1.5);A4=cv2.resize(FI[...,3],(480,480),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    nc=lambda w_,s_:cv2.GaussianBlur(d*w_,(0,0),s_)/(cv2.GaussianBlur(w_,(0,0),s_)+1e-4);w1=(A4>.6)*1.+1e-5;w0=(cv2.dilate(A4,np.ones((9,9)))<.05)*1.+1e-5;w1=w1.astype(np.float32);w0=w0.astype(np.float32);dF=np.where(w1>.5,nc(w1,5),nc(w1,40)).astype(np.float32);dF=cv2.GaussianBlur(dF,(0,0),5);dB=np.minimum(cv2.GaussianBlur(nc(w0,30),(0,0),8),.9).astype(np.float32)
    FI[...,:3]=FI[...,:3];PM=FI.astype(np.float32);PM[...,:3]*=PM[...,3:]/255;PM=PM.round().astype(np.uint8)
    ex=X[c['n']];lum=cv2.resize(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(480,480),interpolation=cv2.INTER_AREA).astype(np.float32)/255;hh=dF*26+cv2.GaussianBlur(lum,(0,0),1.2)*3.2+cv2.GaussianBlur(A4,(0,0),7)*16
    nx_=-cv2.Sobel(hh,cv2.CV_32F,1,0,ksize=3)/4;ny_=-cv2.Sobel(hh,cv2.CV_32F,0,1,ksize=3)/4;nl=np.sqrt(nx_**2+ny_**2+1);NM=np.dstack([nx_/nl,ny_/nl,1/nl]).astype(np.float32)
    sal=[]
    for ts,p0,tp,n_,fo_ in ex.get('sal',[]):
        R_=np.random.RandomState(int(ts*100)+n_);an=R_.uniform(-math.pi*.97,-math.pi*.03,n_) if tp not in('raio','faisca') else R_.uniform(-math.pi,math.pi,n_);ve=fo_*(R_.rand(n_)**1.4*1500+180);sal.append((ts,p0,tp,ve*np.cos(an),ve*np.sin(an)*1.05,R_.rand(n_),R_.normal(0,95,n_)+1j*R_.normal(0,22,n_)))
    hsv=cv2.cvtColor(cv2.resize(im,(480,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2HSV);fogo=((hsv[...,0]<22)&(hsv[...,1]>130)&(hsv[...,2]>150)).astype(np.float32);fogo=cv2.GaussianBlur(fogo,(0,0),14)
    t0,t1=c['t'];n0,n1=round(t0*FPS),round(t1*FPS);N=n1-n0;P=Part(c['fx'],c['n']);T=[(a,b)+texto(x,z)+(y,) for a,b,x,z,y in c['tx']]
    if c.get('fim'): LG=logo();T1=texto('Joga já no browser',62);T2=texto('minkriger.com',104,(96,176,232))
    bo=B[c['n']];fl=[(mascara(P_,1.4),v) for P_,v in bo.get('f',[])]
    if 'fogo' in bo:
        hs=cv2.cvtColor(cv2.resize(im,(480,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2HSV);ff=((hs[...,0]<24)&(hs[...,1]>140)&(hs[...,2]>125)).astype(np.float32);fl.append((np.clip(cv2.GaussianBlur(ff,(0,0),5)*1.3,0,1)**1.5,(0,-bo['fogo'])));flF=[fl[-1]]
    else: flF=[]
    q=4;gx,gy=np.meshgrid((np.arange(W//q+1)*q).astype(np.float32),(np.arange(H//q+1)*q).astype(np.float32));nuv=c['fx'] in('nev','chuva','neve','nevao')
    SS=int(os.environ.get('SS',0)) or (8 if c['imp'] in(1,2) else 3)
    for k in (range(N) if so is None else so):
        ACC=np.zeros((H,W,3),np.float32)
        for ss_ in range(SS):
            t=(k+ss_*.5/SS)/FPS;u=min(1,(k+ss_*.5/SS)/max(1,N-1));e=u if c['imp'] in(1,2) else suave(u)*.6+u*.4
            cx,cy,z=[c['a'][j]+(c['b'][j]-c['a'][j])*e for j in range(3)]
            if c['imp']: z*=1+.10*math.exp(-t*13)
            sh=0
            for tt in bo.get('tr',[]):
                if t>=tt: A=20*math.exp(-(t-tt)*9);cx+=A*math.sin(t*67);cy+=A*math.cos(t*79)
            if c['imp']: A={1:16,2:24,3:14}[c['imp']]*math.exp(-t*9);cx+=A*math.sin(t*71);cy+=A*math.cos(t*83)
            cx+=3*math.sin(t*1.7+i);cy+=3*math.cos(t*1.3+i)
            hw,hh=W/2/z,H/2/z;cx=min(max(cx,hw),1920-hw);cy=min(max(cy,hh),1920-hh)
            sx=cx+(gx-W/2)/z;sy=cy+(gy-H/2)/z;px,py,mg=c['p'];a=e-.5
            def plx(dm,ks):
                qx,qy=sx,sy
                for _ in range(2):
                    dd=cv2.remap(dm,qx/4,qy/4,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-.55
                    qx=sx-dd*ks*(px*a+(sx-cx)*mg*e);qy=sy-dd*ks*(py*a+(sy-cy)*mg*e)
                return qx,qy,dd
            am=lambda z_:cv2.resize(z_.astype(np.float32),((W//q+1)*q,(H//q+1)*q),interpolation=cv2.INTER_LINEAR)[:H,:W]
            def tira(img,x_,y_,fl,bm):
                X,Y=am(x_),am(y_)
                if not fl: return cv2.remap(img,X,Y,cv2.INTER_LINEAR,borderMode=bm)
                x4,y4=x_.astype(np.float32)/4,y_.astype(np.float32)/4;TF=.9;f1=(t/TF)%1;f2=(f1+.5)%1;wx=am(sum(cv2.remap(m_,x4,y4,cv2.INTER_LINEAR)*v[0] for m_,v in fl)*U*TF);wy=am(sum(cv2.remap(m_,x4,y4,cv2.INTER_LINEAR)*v[1] for m_,v in fl)*U*TF)
                fa=cv2.remap(img,X-wx*(f1-.5),Y-wy*(f1-.5),cv2.INTER_LINEAR,borderMode=bm);fb=cv2.remap(img,X-wx*(f2-.5),Y-wy*(f2-.5),cv2.INTER_LINEAR,borderMode=bm);wa=1-abs(2*f1-1);return cv2.addWeighted(fa,wa,fb,1-wa,0)
            # cenário: só câmara, água, fogo, nevoeiro e relâmpagos
            wx0,wy0,ddb=plx(dB,1.);bx_,by_=wx0,wy0
            for pa in bo['p']:
                if isinstance(pa,Agua): bx_,by_=pa.inv(bx_,by_,t)
            fr=tira(BI,bx_,by_,fl,cv2.BORDER_REFLECT);cl=0
            for j_,tr_ in enumerate(bo.get('raio',[])):
                v=t-tr_
                if 0<=v<.34:
                    fo_=math.exp(-v*9)*(1 if int(v*30)%4!=2 else .45);r_=np.random.RandomState(j_*7+len(c['n'])*3+int(v*15)//2);Lr=np.zeros((480,270),np.uint8)
                    for rm in range(3):
                        x_=r_.rand()*270;y_=-5.;k_=3 if rm==0 else 1
                        while y_<300: nx_=x_+r_.normal(0,11);ny_=y_+4+r_.rand()*14;cv2.line(Lr,(int(x_*8),int(y_*8)),(int(nx_*8),int(ny_*8)),255,k_,cv2.LINE_AA,3);x_,y_=nx_,ny_
                    at=np.linspace(1.1,.35,480,dtype=np.float32)[:,None]*(np.clip((np.arange(270,dtype=np.float32)-150)/50,0,1)[None,:] if c['n']=='g2' else 1);Lf=Lr.astype(np.float32);Lf=(Lf*1.1+cv2.GaussianBlur(Lf,(0,0),4)*1.6+cv2.GaussianBlur(Lf,(0,0),14)*2.2)*at*fo_;Lf=cv2.resize(Lf,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
                    cl=max(cl,fo_);fr=cv2.add(cv2.convertScaleAbs(fr,alpha=1+.35*fo_),np.clip(Lf*np.float32([1,.86,.68]),0,255).astype(np.uint8))
            if nuv:
                o=int((t+i*3)*34)%1024;n=np.roll(NV,-o,1)[:480,:270];n2=np.roll(NV[::-1],int(t*50),1)[:480,300:570];dp=cv2.resize(ddb+.55,(270,480)).clip(0,1);F0=(n*.5+n2*.5)*(1-dp)**1.1*.6;F1=np.linspace(0,.3,480,dtype=np.float32)[:,None]*n2*.8
                def nev(fr,F): F=cv2.resize(np.clip(F,0,.6),(W,H),interpolation=cv2.INTER_LINEAR);F=(F*255).astype(np.uint8);cn=np.full_like(fr,(122,116,108));F3=cv2.merge([F]*3);return cv2.add(cv2.multiply(fr,255-F3,scale=1/255),cv2.multiply(cn,F3,scale=1/255))
                fr=nev(fr,F0+F1*.5)
            # personagem: a marioneta mexe-se sozinha por cima do cenário
            qx,qy,dd=plx(dF,1.);zf=ex['ap'](t);qx=cx+(qx-cx)/zf;qy=cy+(qy-cy)/zf
            for pa in reversed(bo['p']):
                if not isinstance(pa,Agua): qx,qy=pa.inv(qx,qy,t)
            qx=qx.astype(np.float32);qy=qy.astype(np.float32);pf=tira(PM,qx,qy,flF,cv2.BORDER_REFLECT);ia=cv2.merge([255-pf[...,3]]*3);pc=pf[...,:3]
            nn=cv2.remap(NM,qx/4,qy/4,cv2.INTER_LINEAR);ga=np.zeros(qx.shape+(3,),np.float32)
            for (lx,ly,lz),lc,lf in ex['luz']+[((.1,-.95,.25),(1.4,1.1,.8),lambda t:cl*2.)]:
                fo=lf(t)
                if fo>.01: g_=np.clip(nn[...,0]*lx+nn[...,1]*ly+nn[...,2]*lz*.35,0,1)**1.25;ga+=(g_*fo*1.5)[...,None]*np.float32(lc)
            ga=cv2.resize(ga,((W//q+1)*q,(H//q+1)*q),interpolation=cv2.INTER_LINEAR)[:H,:W];aq=cv2.resize(pf[...,3],(W//4,H//4),interpolation=cv2.INTER_AREA);bo_=cv2.GaussianBlur(255-aq,(0,0),5);wr=cv2.GaussianBlur(cv2.resize(fr,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),9).astype(np.float32)*(bo_.astype(np.float32)/255*aq/255*.55)[...,None];wr=cv2.resize(wr,(W,H),interpolation=cv2.INTER_LINEAR)
            pc=np.clip(pc*(.86+ga*.62)+ga*pf[...,3:]*.022+wr,0,255).astype(np.uint8)
            fr=cv2.add(cv2.multiply(fr,ia,scale=1/255),pc)
            if nuv: fr=nev(fr,F1)
            for br in bo.get('g',[]):
                v=max(0,br.f(t))
                if v>0: g=np.exp(-(((qx if c['n']!='g2' else wx0)-br.c[0]*U)**2+((qy if c['n']!='g2' else wy0)-br.c[1]*U)**2)/(br.r*U)**2);fr=cv2.add(fr,np.clip(cv2.resize(g,(W,H))[...,None]*br.cor*v,0,255).astype(np.uint8))
            if 'lamina' in bo:
                (x0,y0),(x1,y1),t_=bo['lamina'];v=(t-t_)/.55
                if 0<v<1: cyl=(y0+(y1-y0)*v)*U;cxl=x0*U+(qy/U-y0)/(y1-y0)*(x1-x0)*U;g=.8*np.exp(-((qy-cyl+(qx-cxl)*.6)/55)**2)*np.clip(1-np.abs(qx-cxl)/66,0,1)**.7;fr=cv2.add(fr,np.clip(cv2.resize(g.astype(np.float32),(W,H))[...,None]*np.float32([235,230,215]),0,255).astype(np.uint8))
            for j_,((bx,by),(vx_,vy_),tb) in enumerate(bo.get('bafo',[])):
                v=t-tb
                if 0<v<1.5:
                    P_=np.array([bx,by])+np.array([vx_,vy_])*1.5*(1-math.exp(-v*1.5));r_=.35+1.5*v**.7;g=np.exp(-((sx-P_[0]*U)**2+(sy-P_[1]*U)**2)/(r_*U)**2);h_,w_=g.shape;nz=np.roll(NV,(int(v*-40)+j_*90,int(-v*60)+j_*200),(0,1))[:h_,:w_];g=g*(.25+nz)*.42*suave(v/.18)*(1-v/1.5)**1.3
                    fr=cv2.add(fr,np.clip(cv2.resize(g.astype(np.float32),(W,H))[...,None]*np.float32([190,184,176]),0,255).astype(np.uint8))
            if fogo.max()>.05:
                g=cv2.remap(fogo,qx/4,qy/4,cv2.INTER_LINEAR);fk=.55+.25*math.sin(t*23)+.2*math.sin(t*37+1);g=cv2.resize(cv2.GaussianBlur(g,(0,0),9),(W,H));fr=cv2.add(fr,np.clip(g[...,None]*np.float32([18,70,135])*fk,0,255).astype(np.uint8))
            cv2.accumulate(fr,ACC)
        fr=(ACC/SS+.5).astype(np.uint8);t=k/FPS
        for ts,p0,tp,vx,vy,rn,dx0 in sal:
            v=t-ts
            if not 0<=v<1.1: continue
            LS=np.zeros((H//2,W//2,3),np.uint8);X0=(p0[0]*U-cx)*z*zf+W/2;Y0=(p0[1]*U-cy)*z*zf+H/2;dr=1.1 if tp in('agua','folha') else 2.4;gv={'agua':2100,'neve':700,'po':260,'faisca':500,'raio':0,'folha':900}[tp]
            pos=lambda v_:(X0+dx0.real+vx*(1-np.exp(-dr*v_))/dr,Y0+dx0.imag+vy*(1-np.exp(-dr*v_))/dr+gv*v_*v_/2)
            vq=np.maximum(0,v-rn[::-1]*.13);x1,y1=pos(vq);x0,y0=pos(np.maximum(0,vq-.014));vida=np.clip(1-vq/(.35+.7*rn),0,1)*np.clip(vq/.03,0,1)*(.35+.65*rn[::-1])
            for A_,B_,C_,D_,li,rr in zip(x0/2,y0/2,x1/2,y1/2,vida,rn):
                if li<=0 or not(-50<C_<W/2+50 and -50<D_<H/2+50): continue
                co={'agua':(215,210,200),'neve':(235,230,225),'po':(120,116,112),'faisca':(40,140,255),'raio':(255,225,160),'folha':(30,62,100)}[tp];co=tuple(int(q_*li**.6) for q_ in co);gr={'agua':1+rr*1.3,'neve':1+rr*3,'po':9+rr*20,'faisca':1+rr*1.6,'raio':1+rr*1.6,'folha':2+rr*4}[tp]
                cv2.line(LS,(int(A_*16),int(B_*16)),(int(C_*16),int(D_*16)),co,max(1,int(gr)),cv2.LINE_AA,4)
            if tp=='po': LS=cv2.convertScaleAbs(cv2.GaussianBlur(LS,(0,0),13),alpha=.5)
            elif tp in('faisca','raio'): LS=cv2.add(LS,cv2.convertScaleAbs(cv2.GaussianBlur(LS,(0,0),6),alpha=1.5))
            elif tp!='folha': LS=cv2.add(cv2.GaussianBlur(LS,(0,0),.9),cv2.convertScaleAbs(cv2.GaussianBlur(LS,(0,0),11),alpha=1.1))
            LS=cv2.resize(LS,(W,H),interpolation=cv2.INTER_LINEAR)
            if tp=='folha': ml=(LS.max(2,keepdims=True)>12).astype(np.uint8);fr=fr*(1-ml)+LS*ml
            else: fr=cv2.add(fr,LS)
        fr=cv2.LUT(fr,LUT);fr=cv2.add(fr,P.des(t+2));hb=cv2.subtract(cv2.resize(fr,(W//4,H//4),interpolation=cv2.INTER_AREA),(172,172,172,0));hb=cv2.addWeighted(cv2.GaussianBlur(hb,(0,0),5),.5,cv2.GaussianBlur(hb,(0,0),20),.75,0);fr=cv2.add(fr,cv2.resize(hb,(W,H),interpolation=cv2.INTER_LINEAR));fr=cv2.multiply(fr,vin,scale=1/255)
        if c.get('fim'):
            es=suave((t-.55)/.9);fr=cv2.convertScaleAbs(fr,alpha=1-.5*es)
            al=suave((t-.75)/.6)
            if al>0:
                lh,lw=LG.shape[:2];esc=1.12-.12*(1-(1-min(1,(t-.75)/1.1))**3)+.012*max(0,t-1.85);w2=int(lw*esc);L=cv2.resize(LG,(w2,int(lh*esc)),interpolation=cv2.INTER_LINEAR);x0=(W-L.shape[1])//2;y0=int(770-L.shape[0]/2);R=fr[y0:y0+L.shape[0],x0:x0+L.shape[1]].astype(np.float32);al2=L[...,3:].astype(np.float32)/255*al;br=1+.5*math.exp(-max(0,t-.8)*3);fr[y0:y0+L.shape[0],x0:x0+L.shape[1]]=np.clip(R*(1-al2)+L[...,:3]*br*al2,0,255).astype(np.uint8)
            b=suave((t-1.55)/.5)
            if b>0: poe(fr,*T1,1235,b)
            b=suave((t-1.85)/.5)
            if b>0: poe(fr,*T2,1350,b,1.04-.04*b)
        for a0,du,ta,co,y in T:
            v=t-a0
            if 0<=v<du: al=suave(v/.35)*suave((du-v)/.3);poe(fr,ta,co,y,al,.96+.05*v/du,5*(1-suave(v/.35)))
        if c['imp'] and k<3: f=(.42,.2,.08)[k]*(1 if c['imp']>1 else .6);fr=cv2.addWeighted(fr,1,np.full_like(fr,(225,232,240)),f,0)
        j=(k*7+i)%4;ox,oy=(k*37)%64,(k*53)%64;fr=cv2.subtract(cv2.add(fr,GP[j][oy:oy+H,ox:ox+W]),GN[j][oy:oy+H,ox:ox+W])
        al=1
        if 'fi' in c: al*=suave((t+.001)/c['fi'])
        if 'fo' in c: al*=suave((N-1-k)/FPS/c['fo'])
        if al<1: fr=cv2.convertScaleAbs(fr,alpha=al)
        yield k,fr
def grava(i):
    o=f'f{i:02d}.mp4';p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','19','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',o+'.tmp.mp4'],stdin=subprocess.PIPE)
    for _,f in cena(i): p.stdin.write(f.tobytes())
    p.stdin.close();assert p.wait()==0;os.rename(o+'.tmp.mp4',o);print(o,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='tira':
        LN=[]
        for i in map(int,sys.argv[2:]):
            N=round(S[i]['t'][1]*FPS)-round(S[i]['t'][0]*FPS);LN.append(np.hstack([cv2.resize(f,(243,432),interpolation=cv2.INTER_AREA) for _,f in cena(i,[int(x) for x in np.linspace(3,N-4,8)])]))
        cv2.imwrite('t4_%s.jpg'%sys.argv[2],np.vstack(LN),[1,88])
    elif sys.argv[1]=='ver':
        V=[]
        for i,c in enumerate(S):
            N=round(c['t'][1]*FPS)-round(c['t'][0]*FPS);ks={0:[50],1:[30],2:[30],16:[40,90],17:[75]}.get(i,[N//2])
            for k,f in cena(i,ks): V.append(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA));last=f
            if i in(0,16): cv2.imwrite(f'g{i}.jpg',f,[1,88])
        while len(V)%7:V.append(np.zeros_like(V[0]))
        cv2.imwrite('ver.jpg',np.vstack([np.hstack(V[j:j+7]) for j in range(0,len(V),7)]),[1,86])
    else:
        for i in map(int,sys.argv[1:]): grava(i)
