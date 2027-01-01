import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=26.8;N=int(SR*D);r=np.random.RandomState(2);m=np.zeros((N,2),np.float32);rv=np.zeros((N,2),np.float32)
def le(f): 
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/home/claude/min-kriger/snd/'+f+'.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2);return a.copy()
def F(a,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),a,axis=0)
def poe(a,t,g=1,rev=.25):
    i=int(t*SR);n=min(len(a),N-i);m[i:i+n]+=a[:n]*g;rv[i:i+n]+=a[:n]*g*rev
def fade(a,i=.01,o=.3):
    a=a.copy();n=int(i*SR);a[:n]*=np.linspace(0,1,n)[:,None];n=int(o*SR);a[-n:]*=np.linspace(1,0,n)[:,None]**1.5;return a
t=np.arange(N)/SR
# vento e fundo grave
w=F(r.randn(N,2),120,900,1);w*=(.5+.3*np.sin(t*.9)+.2*np.sin(t*2.3+1))[:,None];env=np.interp(t,[0,1.2,7.3,7.9,18.2,18.9,22,26.2,26.8],[0,.05,.07,.035,.035,.075,.07,.05,0]);m+=(w*env[:,None]).astype(np.float32)
dr=sum(np.sin(2*np.pi*f*t+p)*g for f,g,p in((36.7,1,0),(55,.55,1),(73.6,.35,2),(36.95,.7,.5)));m+=(dr*np.interp(t,[0,2,7.4,7.9,18.3,18.6,22.3,26,26.8],[0,.05,.085,.05,.06,.045,.05,.03,0]))[:,None].astype(np.float32)
def boom(f0=78,f1=34,d=1.3,g=.7):
    n=int(d*SR);x=np.arange(n)/SR;ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-x*14))/SR;a=np.sin(ph)*np.exp(-x*4.2)*g+F(r.randn(n,1),60,400,1)[:,0]*np.exp(-x*22)*.35;return np.repeat(np.tanh(a*1.4)[:,None],2,1)
v,b,p,c,d=[le(f) for f in('vitoria','batalha','partida','critico','derrota')]
poe(fade(p,.3,1.2),.25,.55,.6)
for x,g in((.95,.5),(3.35,.55),(5.7,.75)): poe(boom(g=.6),x,g,.35)
# subida antes da trompa
n=int(1.5*SR);x=np.linspace(0,1,n);ri=F(r.randn(n,2),300,5000,1)*(x**3)[:,None]*.22;poe(ri,6.15,1,.3)
poe(fade(v,.005,.35),7.9,1.05,.3);poe(boom(),7.9,.8,.3)
for x in(9.7,10.66,11.5,12.26,12.96): poe(boom(g=.5),x,.55,.2)
poe(fade(b,.005,.2),13.8,1.25,.25)
for x in(13.98,14.46,14.94,15.52,16.02,16.7,17.42): poe(boom(70,36,.7,.6),x,.6,.15)
for f,x,g in(('g_mordida',10.75,.5),('g_mordida',11.55,.6),('g_flecha',12.5,.6),('g_moca',14.05,.45),('g_mordida',15.0,.5),('g_espada',15.6,.45),('g_mordida',16.12,.5),('g_garras',16.8,.45)): poe(le(f),x,g,.3)
poe(c,17.5,.5,.5)
# coração
for x in(18.95,19.95,20.95,21.75):
    poe(boom(62,40,.32,.75),x,.75,.1);poe(boom(56,38,.3,.6),x+.24,.5,.1)
ri=F(r.randn(n,2),300,6000,1)*(x0:=np.linspace(0,1,n)**3)[:,None]*.2;poe(ri,20.8,1,.3)
poe(boom(84,32,2.,.9),22.3,1,.4);poe(fade(v[:int(4.4*SR)],.005,1.8),22.3,.95,.4)
n=int(2.2*SR);ir=r.randn(n,2)*np.exp(-np.arange(n)/SR*2.6)[:,None];ir=F(ir,150,5000,1);ir/=np.sqrt((ir**2).sum(0))
m+=np.stack([fftconvolve(rv[:,k],ir[:,k])[:N] for k in(0,1)],1)*.9
m*=np.interp(t,[0,.3,26.0,26.8],[0,1,1,0])[:,None];m=np.tanh(m*1.15);m/=abs(m).max()/.95
m.astype(np.float32).tofile('som.f32')
