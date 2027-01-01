import cv2,numpy as np,sys,os,subprocess,math
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W,H,FPS=1080,1920,30
# n, início, fim, (cx,cy,zoom) -> (cx,cy,zoom), paralaxe (dx,dy,mergulho), ambiente, textos[(t,dur,txt,tam,y)], impacto, brilho
S=[
 dict(n=504,t=(0,3.0),a=(900,700,2.1),b=(850,760,1.42),p=(50,0,.05),fx='nev',tx=[(.95,1.85,'Eles já te viram.',104,1440)],imp=0,fi=1.0),
 dict(n=300,t=(3.0,5.4),a=(1160,960,1.07),b=(1390,930,1.1),p=(70,0,.04),fx='nev',tx=[(.35,1.85,'Nove mundos.',124,1440)],imp=0,fi=.35),
 dict(n=548,t=(5.4,7.9),a=(620,960,1.06),b=(520,930,1.18),p=(40,0,.12),fx='nev',tx=[(.3,1.85,'999 inimigos.',124,1440)],imp=0,fi=.3,fo=.25),
 dict(n=490,t=(7.9,9.7),a=(800,900,1.08),b=(740,860,1.25),p=(-60,0,.08),fx='neve',tx=[],imp=1),
 dict(n=272,t=(9.7,10.66),a=(880,960,1.07),b=(820,900,1.2),p=(80,0,.08),fx='folhas',tx=[],imp=1),
 dict(n=447,t=(10.66,11.5),a=(760,950,1.07),b=(560,980,1.2),p=(90,0,.1),fx='nevao',tx=[],imp=1),
 dict(n=334,t=(11.5,12.26),a=(1240,960,1.07),b=(1380,900,1.2),p=(-70,0,.1),fx='chuva',tx=[],imp=1),
 dict(n=333,t=(12.26,12.96),a=(860,820,1.1),b=(840,720,1.38),p=(50,0,.1),fx='nev',tx=[],imp=1),
 dict(n=475,t=(12.96,13.98),a=(690,960,1.07),b=(660,930,1.24),p=(80,0,.12),fx='nevao',tx=[],imp=1),
 dict(n=456,t=(13.98,14.46),a=(1010,820,1.06),b=(1010,800,1.2),p=(0,50,.1),fx='neve',tx=[],imp=2),
 dict(n=478,t=(14.46,14.94),a=(1000,760,1.15),b=(1050,720,1.28),p=(60,0,.08),fx='brasas',tx=[],imp=2),
 dict(n=438,t=(14.94,15.52),a=(640,900,1.07),b=(470,800,1.25),p=(70,0,.1),fx='chuva',tx=[],imp=2),
 dict(n=520,t=(15.52,16.02),a=(1000,900,1.06),b=(1230,760,1.12),p=(-60,0,.1),fx='nev',tx=[],imp=2),
 dict(n=279,t=(16.02,16.7),a=(720,1050,1.1),b=(640,1060,1.3),p=(60,0,.12),fx='chuva',tx=[],imp=2),
 dict(n=546,t=(16.7,17.42),a=(1300,900,1.07),b=(1440,760,1.2),p=(-60,0,.12),fx='neve',tx=[],imp=2),
 dict(n=554,t=(17.42,18.5),a=(1000,900,1.08),b=(960,760,1.3),p=(0,30,.1),fx='brasas',tx=[],imp=2,fo=.12),
 dict(n=214,t=(18.5,22.3),a=(990,930,1.08),b=(985,720,1.52),p=(30,0,.08),fx='brasas',tx=[(.55,1.5,'E um só kriger.',112,1480),(2.35,1.35,'Tu.',190,1480)],imp=0,fi=.5),
 dict(n=553,t=(22.3,26.8),a=(720,960,1.06),b=(690,960,1.14),p=(50,0,.07),fx='neve',tx=[],imp=3,fim=1,fo=.6),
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
        r=np.random.RandomState(seed);N={'neve':260,'nevao':520,'chuva':420,'brasas':110,'folhas':46,'nev':36}[fx];s.fx=fx;s.x=r.rand(N);s.y=r.rand(N);s.z=r.rand(N)**1.6;s.f=r.rand(N)*6.28;s.v=.7+r.rand(N)*.6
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
    c=S[i];im=cv2.imread(f'im/{c["n"]}.png');d=np.load(f'im/{c["n"]}.npy');m=14;d=cv2.copyMakeBorder(d[m:-m,m:-m],m,m,m,m,cv2.BORDER_REPLICATE);d=cv2.GaussianBlur(cv2.dilate(cv2.resize(d,(480,480),interpolation=cv2.INTER_LINEAR),np.ones((5,5))),(0,0),3.2)
    hsv=cv2.cvtColor(cv2.resize(im,(480,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2HSV);fogo=((hsv[...,0]<22)&(hsv[...,1]>130)&(hsv[...,2]>150)).astype(np.float32);fogo=cv2.GaussianBlur(fogo,(0,0),14)
    t0,t1=c['t'];n0,n1=round(t0*FPS),round(t1*FPS);N=n1-n0;P=Part(c['fx'],c['n']);T=[(a,b)+texto(x,z)+(y,) for a,b,x,z,y in c['tx']]
    if c.get('fim'): LG=logo();T1=texto('Joga já no browser',62);T2=texto('minkriger.com',104,(96,176,232))
    q=4;gx,gy=np.meshgrid((np.arange(W//q+1)*q).astype(np.float32),(np.arange(H//q+1)*q).astype(np.float32));nuv=c['fx'] in('nev','chuva','neve','nevao')
    for k in (range(N) if so is None else so):
        t=k/FPS;u=k/max(1,N-1);e=u if c['imp'] in(1,2) else suave(u)*.6+u*.4
        cx,cy,z=[c['a'][j]+(c['b'][j]-c['a'][j])*e for j in range(3)]
        if c['imp']: z*=1+.10*math.exp(-t*13)
        sh=0
        if c['imp']: A={1:16,2:24,3:14}[c['imp']]*math.exp(-t*9);cx+=A*math.sin(t*71);cy+=A*math.cos(t*83)
        cx+=3*math.sin(t*1.7+i);cy+=3*math.cos(t*1.3+i)
        hw,hh=W/2/z,H/2/z;cx=min(max(cx,hw),1920-hw);cy=min(max(cy,hh),1920-hh)
        sx=cx+(gx-W/2)/z;sy=cy+(gy-H/2)/z;px,py,mg=c['p'];a=e-.5;qx,qy=sx,sy
        for _ in range(2):
            dd=cv2.remap(d,qx/4,qy/4,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-.55
            qx=sx-dd*(px*a+(sx-cx)*mg*e);qy=sy-dd*(py*a+(sy-cy)*mg*e)
        mx=cv2.resize(qx,((W//q+1)*q,(H//q+1)*q),interpolation=cv2.INTER_LINEAR)[:H,:W];my=cv2.resize(qy,((W//q+1)*q,(H//q+1)*q),interpolation=cv2.INTER_LINEAR)[:H,:W]
        fr=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        # nevoeiro atrás do primeiro plano
        if nuv:
            o=int((t+i*3)*34)%1024;n=np.roll(NV,-o,1)[:480,:270];n2=np.roll(NV[::-1],int(t*50),1)[:480,300:570];dp=cv2.resize(dd+.55,(270,480));F=(n*.5+n2*.5)*(1-dp)**1.2*.5+np.linspace(0,.28,480,dtype=np.float32)[:,None]**1.0*n2*.8
            F=cv2.resize(np.clip(F,0,.6),(W,H),interpolation=cv2.INTER_LINEAR);F=(F*255).astype(np.uint8);cn=np.full_like(fr,(122,116,108));F3=cv2.merge([F]*3);fr=cv2.add(cv2.multiply(fr,255-F3,scale=1/255),cv2.multiply(cn,F3,scale=1/255))
        if fogo.max()>.05:
            g=cv2.remap(fogo,qx/4,qy/4,cv2.INTER_LINEAR);fl=.55+.25*math.sin(t*23)+.2*math.sin(t*37+1);g=cv2.resize(cv2.GaussianBlur(g,(0,0),9),(W,H));fr=cv2.add(fr,np.clip(g[...,None]*np.float32([18,70,135])*fl,0,255).astype(np.uint8))
        fr=cv2.LUT(fr,LUT);fr=cv2.add(fr,P.des(t+2));fr=cv2.multiply(fr,vin,scale=1/255)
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
    o=f'c{i:02d}.mp4';p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','19','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',o+'.tmp.mp4'],stdin=subprocess.PIPE)
    for _,f in cena(i): p.stdin.write(f.tobytes())
    p.stdin.close();assert p.wait()==0;os.rename(o+'.tmp.mp4',o);print(o,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='ver':
        V=[]
        for i,c in enumerate(S):
            N=round(c['t'][1]*FPS)-round(c['t'][0]*FPS);ks={0:[50],1:[30],2:[30],16:[40,90],17:[75]}.get(i,[N//2])
            for k,f in cena(i,ks): V.append(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA));last=f
            if i in(0,16): cv2.imwrite(f'g{i}.jpg',f,[1,88])
        while len(V)%7:V.append(np.zeros_like(V[0]))
        cv2.imwrite('ver.jpg',np.vstack([np.hstack(V[j:j+7]) for j in range(0,len(V),7)]),[1,86])
    else:
        for i in map(int,sys.argv[1:]): grava(i)
