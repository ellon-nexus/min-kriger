import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=33.2;N=int(SR*D);r=np.random.RandomState(2);m=np.zeros((N,2),np.float32);rv=np.zeros((N,2),np.float32)
def le(f): 
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/home/claude/min-kriger/snd/'+f+'.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2);return a.copy()
def F(a,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),a,axis=0)
def poe(a,t,g=1,rev=.25):
    i=int(t*SR);n=min(len(a),N-i);m[i:i+n]+=a[:n]*g;rv[i:i+n]+=a[:n]*g*rev
def fade(a,i=.01,o=.3):
    a=a.copy();n=int(i*SR);a[:n]*=np.linspace(0,1,n)[:,None];n=int(o*SR);a[-n:]*=np.linspace(1,0,n)[:,None]**1.5;return a
t=np.arange(N)/SR
# vento e fundo grave
w=F(r.randn(N,2),120,900,1);w*=(.5+.3*np.sin(t*.9)+.2*np.sin(t*2.3+1))[:,None];env=np.interp(t,[0,1.2,7.3,7.9,17.3,17.9,19.3,19.6,24.7,25.3,28.4,32.6,33.2],[0,.05,.07,.035,.035,.075,.075,.035,.035,.075,.07,.05,0]);m+=(w*env[:,None]).astype(np.float32)
dr=sum(np.sin(2*np.pi*f*t+p)*g for f,g,p in((36.7,1,0),(55,.55,1),(73.6,.35,2),(36.95,.7,.5)));m+=(dr*np.interp(t,[0,2,7.4,7.9,17.4,17.8,19.5,19.7,24.8,25.1,28.7,32.4,33.2],[0,.05,.085,.05,.05,.08,.09,.05,.06,.045,.05,.03,0]))[:,None].astype(np.float32)
def boom(f0=78,f1=34,d=1.3,g=.7):
    n=int(d*SR);x=np.arange(n)/SR;ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-x*14))/SR;a=np.sin(ph)*np.exp(-x*4.2)*g+F(r.randn(n,1),60,400,1)[:,0]*np.exp(-x*22)*.35;return np.repeat(np.tanh(a*1.4)[:,None],2,1)
v,b,p,c,d=[le(f) for f in('vitoria','batalha','partida','critico','derrota')]
poe(fade(p,.3,1.2),.25,.55,.6)
for x,g in((.95,.5),(3.35,.55),(5.7,.75)): poe(boom(g=.6),x,g,.35)
# subida antes da trompa
n=int(1.5*SR);x=np.linspace(0,1,n);ri=F(r.randn(n,2),300,5000,1)*(x**3)[:,None]*.22;poe(ri,6.15,1,.3)
poe(fade(v,.005,.35),7.9,1.05,.3);poe(boom(),7.9,.8,.3)
for x in(9.7,10.66,11.5,12.26,12.96): poe(boom(g=.5),x,.55,.2)
poe(fade(b[:int(3.9*SR)],.005,.5),13.8,1.2,.25);poe(fade(b,.005,.2),19.42,1.3,.28)
for x in(13.98,14.46,14.94,15.52,16.02,16.7): poe(boom(70,36,.7,.6),x,.6,.15)
for x in(19.6,20.08,20.56,21.14,21.64,22.32,23.04,23.6): poe(boom(70,34,.8,.65),x,.65,.18)
def rugido(d,f0,f1,g=1,asp=.5,seed=1):
    q=np.random.RandomState(seed);n=int(d*SR);u=np.linspace(0,1,n);f=f0+(f1-f0)*np.sin(np.pi*np.clip(u*1.15,0,1))**.7;j=np.interp(np.arange(n),np.arange(0,n+900,900),q.randn(len(np.arange(0,n+900,900))))*.07
    ph=np.cumsum(f*(1+j))/SR;a=sum(((ph*k+.13*i)%1*2-1)*w for i,(k,w) in enumerate(((1,1),(1.008,.8),(.5,.9))))
    a=a*(1+.6*np.sign(np.sin(2*np.pi*np.cumsum(27+9*q.rand()+6*np.sin(u*9))/SR)))*.5+q.randn(n)*asp
    o=sum(F(a[:,None],lo,hi,1)[:,0]*w for lo,hi,w in((70,260,1.1),(330,720,1.),(900,1500,.45),(2200,3600,.14)))
    e=np.minimum(1,u/.12)*np.clip((1-u)/.45,0,1)**1.2;o=np.tanh(o*e*2.2)*g;k=int(.006*SR);return np.stack([o,np.roll(o,k)],1)
def trovao(d=2.2,g=1,seed=3):
    q=np.random.RandomState(seed);n=int(d*SR);x=np.arange(n)/SR;c=F(q.randn(n,2),800,7000,1)*np.exp(-x*16)[:,None]*.8;r_=F(q.randn(n,2),35,260,2)*(np.exp(-x*1.7)*(1+.7*np.sin(x*23+np.sin(x*7)*3)))[:,None]*1.9;return np.tanh((c+r_)*1.5)*g
# rugidos acertados com as bocas
for d,a_,z_,x,g,sd in((1.6,48,62,1.25,.42,1),(1.3,120,235,3.75,.16,2),(1.5,55,92,6.3,.5,3),(.45,95,150,10.8,.4,4),(.5,50,70,11.65,.45,5),(1.0,130,310,13.25,.2,6),(.8,85,130,14.15,.35,7),(1.2,40,58,16.5,.5,8),(1.0,95,150,20.05,.38,9),(1.25,46,84,21.4,.62,10),(1.2,34,48,22.5,.55,11),(1.2,60,105,23.95,.5,12)): poe(rugido(d,a_,z_,1,.5,sd),x,g,.45)
n2=int(.8*SR);ss=F(r.randn(n2,2),3000,9000,1)*(np.sin(np.linspace(0,np.pi,n2))**.6)[:,None]
poe(ss,15.25,.3,.3);poe(ss,23.8,.3,.3);poe(ss,12.3,.15,.3)
for x,g,sd in((17.55,.35,1),(18.65,.4,2),(20.15,.85,3),(22.8,.5,4),(24.1,.5,5)): poe(trovao(2.2,1,sd),x,g,.3)
for x in(17.95,18.25): poe(rugido(.22,420,560,1,1.2,int(x*10)),x,.16,.7)
for f,x,g in(('g_mordida',10.9,.5),('g_mordida',11.92,.8),('g_garras',12.4,.5),('g_moca',14.55,.55),('g_mordida',15.4,.55),('g_espada',16.7,.55),('g_mordida',21.62,.4),('g_mordida',24.1,.5)): poe(le(f),x,g,.3)
# coração
for x in(25.35,26.35,27.35,28.15):
    poe(boom(62,40,.32,.75),x,.75,.1);poe(boom(56,38,.3,.6),x+.24,.5,.1)
ri=F(r.randn(n,2),300,6000,1)*(x0:=np.linspace(0,1,n)**3)[:,None]*.2;poe(ri,27.2,1,.3);poe(ri,17.95,.8,.3)
poe(boom(84,32,2.,.9),28.7,1,.4);poe(fade(v[:int(4.4*SR)],.005,1.8),28.7,.95,.4)
# uivo
n3=int(3.*SR);u=np.linspace(0,1,n3);f=np.interp(u,[0,.16,.3,.75,1],[250,400,425,405,300])*(1+.006*np.sin(u*3*2*np.pi*5.2));ph=2*np.pi*np.cumsum(f)/SR;h=(np.sin(ph)+.38*np.sin(2*ph)+.14*np.sin(3*ph))*np.interp(u,[0,.14,.6,1],[0,1,.8,0]);poe(np.repeat(h[:,None],2,1),29.2,.15,.9)
n=int(2.2*SR);ir=r.randn(n,2)*np.exp(-np.arange(n)/SR*2.6)[:,None];ir=F(ir,150,5000,1);ir/=np.sqrt((ir**2).sum(0))
m+=np.stack([fftconvolve(rv[:,k],ir[:,k])[:N] for k in(0,1)],1)*.9
m*=np.interp(t,[0,.1,32.4,33.2],[0,1,1,0])[:,None];m=np.tanh(m*1.15);m/=abs(m).max()/.95
m.astype(np.float32).tofile('som2.f32')
