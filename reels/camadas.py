# Separa personagem e cenário: ISNet + ajudas à mão -> GrabCut -> PyMatting; LaMa pinta o cenário por trás.
import cv2,numpy as np,sys,time,torch
from pymatting import estimate_alpha_cf,estimate_foreground_ml
torch.set_num_threads(2)
L=lambda s:np.array([tuple(map(float,p.split(','))) for p in s.split()])
FG={'490':['8.5,8 19.5,7 20,20 7.4,20 8.5,14'],'272':['2.5,3.1 4,2.3 10,-.2 10.5,.1 5,2.9','9,14 15,14 15,17 11,16'],'548':['1,16 1.7,15.4 3.2,14.7 4.2,13.5 5.2,12.4 6.5,11.3 8.7,9.5 12,8 12.3,9.8 9,11.7 6,14 5,15.8 3.5,16.6 1.2,16.6','7,2 15,2 18,5 14,9 8,8'],
'334':['10,7.5 15,6.9 14.6,8.5 17,11.2 13,10.5 10.3,9.5'],'193':['7.4,3.6 9.5,2.4 12.5,2.3 14.4,4.4 14.4,5 7.6,5','.3,4 1.5,3.4 2.6,4.2 4.8,3.1 6.2,4.6 6.8,7 5,6.6 3,7.5 2.5,9 .3,10.5'],'777':['6,2.3 10,1.4 13.3,4 14.8,8 16.3,17.5 10,14.5 7,10 6.5,7 4.8,8 4.8,10 2.8,9.5 2.8,6 4.3,4.2','10.2,.5 12,.4 12.9,4 10.5,2.5','5.3,11.3 7,11.7 17.2,19.3 14.8,19.6 5.3,13','4.8,17 7,13.3 9,15.5 6,18.2'],'475':['9,3 18,4 19.5,8 16,9 16,14 10,14.5 8,9'],
'g15':['2.5,.3 3.3,4 3.7,20 2.9,20 2.3,4.3 1.4,4','8.3,4.5 10.5,2.3 11.7,2.4 13.2,5.3 14.5,7.8 18.5,9 19.6,12 20,20 0,20 0,9.5 2,7.6 6.5,6.6','5,3 7,1.3 8.3,1.3 7,3.5 5,5.8 4.2,5.6','14.2,7 14.3,5.5 15.5,4.4 16.5,4.5 16,5.5 15,7.2'],
'g12':['4.6,1 6.5,.1 9.3,1.7 8.3,3.1 5.2,1.9','.5,7 2.6,4 5,3.1 5.5,2.4 6.2,3 4.8,4.8 4.7,7 5,8 2.4,7.6 1,7.7','2.5,7.5 4.8,7.5 6,8.5 4,10 2.7,9','7.5,4.3 10,3 12,2.7 13.2,4.5 13.6,5.8 18,6.1 20,7.2 20,20 0,20 0,15 3.5,12 5.5,9 7.2,7.5'],
'g13':['2.2,2.3 5.2,2 7,1 10,.8 18,1.4 20,3 20,20 5,20 5,17 9,14.7 9.6,12 9,9 6.5,9 4.5,8.9 4.3,8.2 6.6,6.4 6.8,4 5,4.1 2.6,3.4','5,5 6.8,4.8 6.5,6.8 5,7.4','2.7,8.6 3.8,8.1 2.5,10 2.3,12 4.6,12.8 4.7,14.3 3.8,14.4 2,12.8 1.7,10'],
'g2':['0,5.9 4,5.3 7,7.3 8.3,10 8,11 6.8,10.4 5.5,8.2 2.5,7.5 0,8.4','10.5,8 11.7,6.3 18,1.2 20,.2 20,5.4 13,7.9','4.6,13.4 6.5,11.1 9.5,11.3 12.4,13.8 13.3,17 12,18.2 11.1,15.5 8.5,13.2 6,13.2','9.3,9.6 11.5,8.9 12.8,12.8 10.6,11.4','13,13 17,11 17,7.6 18,7.1 18.5,10 18.1,13.5 13.5,13.9'],
'g14':['2.4,1.4 5,.9 11,.5 15.5,2 18.4,5.5 18.8,8 18,9.4 14,9.4 13.4,7 12,5.6 10,5.2 7.5,5.4 5.6,7.3 4.6,7.4 6.9,4 7,2.6 4,2.2','0,11 4,10.3 8,11.9 12,15.6 12.6,16.8 9,16.6 6,14.8 4,13.9 1.5,14.8 0,15.3','3,7.4 4.6,6.3 5.4,5.4 4.6,6.7 2.5,7.6 2.4,8.6 2.2,8.4','2.2,8.3 2.5,8.3 2.9,9 3.6,8.9 3.5,9.2 2.7,9.2'],
'214':['12.6,13.5 12.4,3 12.9,.1 13.25,.1 13.6,3 13.5,13.5','1.2,11 4,9 6,4.2 8,2.7 10.4,3.6 11.2,8 11.5,14 16,14 17.8,17 17.8,20 .7,20']}
BG={'548':['-1,16 .5,16 1.3,15.1 2.9,14.3 3.85,13.2 4.85,12 6.2,11 7.4,9.95 6.9,9.6 5,9.7 3.5,11 -1,12'],'272':['3.4,2.2 9.6,-.6 3.4,-.6','5.7,2.8 6.2,2.55 8.2,1.55 10,.65 9.2,1.9 8.3,2.45 6.8,2.75'],'193':['8.9,13.3 14.5,13.3 16.5,16.5 5,16.5 5.5,13','11.2,9 12.4,9 12.6,13 11.1,13'],'456':['0,18.3 20,18 20,20 0,20','18,12 20,12 20,18 17.7,18'],'300':['0,16.9 20,16.9 20,20 0,20'],'279':['0,15.6 20,14.6 20,20 0,20']}
from torch.jit import _serialization
FD={'548':[('x',14.5,18.3,0)],'456':[('y',15.8,18.2,0)],'279':[('x',11,13.4,0)],'g14':[('y',15.2,17.3,0)],'g2':[('y',16.3,18.6,0)]}
lama=_serialization.load('mod/lama.pt',map_location='cpu').eval()
for a in sys.argv[1:]:
    t=time.time();im=cv2.imread(f'im/{a}.png');S=640;K=S/20;sm=cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA);m=cv2.resize(cv2.imread(f'im/{a}_m.png',0),(S,S))
    f=(m>235).astype(np.uint8);P=np.zeros((S,S),np.uint8);N=np.zeros((S,S),np.uint8)
    for s in FG.get(a,[]): cv2.fillPoly(P,[np.int32(L(s)*K)],1)
    for s in BG.get(a,[]): cv2.fillPoly(N,[np.int32(L(s)*K)],1)
    if a in FG or a in BG:
        el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
        g=np.full((S,S),cv2.GC_PR_BGD,np.uint8);g[m>120]=cv2.GC_PR_FGD;U=((f|P)|(m>60)).astype(np.uint8);g[cv2.dilate(U,el(int(K*.8)))==0]=cv2.GC_BGD;g[cv2.erode(f,el(3))>0]=cv2.GC_FGD;g[P>0]=cv2.GC_FGD;g[N>0]=cv2.GC_BGD
        cv2.grabCut(sm,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);b=((g==1)|(g==3)).astype(np.uint8)
        b=cv2.morphologyEx(cv2.morphologyEx(b,cv2.MORPH_OPEN,el(2)),cv2.MORPH_CLOSE,el(3))|P;n_,lb,st,_=cv2.connectedComponentsWithStats(b)
        for q in range(1,n_):
            if st[q,4]<900:b[lb==q]=0
        b[N>0]=0;core=cv2.erode(b,el(4))|cv2.erode(P,el(2));out=cv2.dilate(b,el(7));tri=np.where(core>0,1.,np.where(out==0,0.,.5))
    else: tri=np.where(m>245,1.,np.where(m<6,0.,.5));el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));tri[(cv2.erode((m>245).astype(np.uint8),el(3))==0)&(tri==1)]=.5
    Q=960;rgb=cv2.resize(im,(Q,Q),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float64)/255;tr=cv2.resize(tri,(Q,Q),interpolation=cv2.INTER_NEAREST)
    try: al=estimate_alpha_cf(rgb,tr)
    except Exception as e: print('cf',e);al=cv2.GaussianBlur(tr,(0,0),2)
    al=np.clip((al-.06)/.88,0,1);full=al.copy();gg=(np.arange(Q)+.5)/Q*20
    for ax,u,v_,y0 in FD.get(a,[]):
        r=np.clip((v_-gg)/(v_-u),0,1);r=r*r*(3-2*r);r=r[None,:] if ax=='x' else r[:,None];r=np.broadcast_to(r,(Q,Q)).copy()
        if y0: r[:int(y0/20*Q)]=1
        al=al*r
    if a=='475': yy=gg[:,None];xx=gg[None,:];al=al*np.where(xx<7,1,np.clip((15.6-yy)/2.6,0,1))
    if a=='334': yy=gg[:,None];xx=gg[None,:];r=np.clip((13.6-yy)/2.2,0,1);al=al*np.where(xx<11.5,r,np.where(xx<13.5,r+(1-r)*(xx-11.5)/2,1))
    F=estimate_foreground_ml(rgb,al)
    al2=cv2.resize(al,(1920,1920),interpolation=cv2.INTER_CUBIC).clip(0,1);Fb=cv2.resize(F[:,:,::-1],(1920,1920),interpolation=cv2.INTER_CUBIC).clip(0,1)*255
    w=(np.clip((al2-.9)/.1,0,1))[...,None];fg=im*w+Fb*(1-w);cv2.imwrite(f'im/{a}_f.png',np.dstack([fg,al2*255]).clip(0,255).astype(np.uint8))
    # cenário
    R=768;x=cv2.resize(im,(R,R),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255;mk=cv2.dilate((cv2.resize(full.astype(np.float32),(R,R))>.02).astype(np.uint8),el(13)).astype(np.float32)
    with torch.inference_mode(): y=lama(torch.from_numpy(x.transpose(2,0,1).copy())[None],torch.from_numpy(mk)[None,None])[0].permute(1,2,0).numpy()
    y=cv2.resize(y[:,:,::-1],(1920,1920),interpolation=cv2.INTER_CUBIC).clip(0,1)*255;y=cv2.GaussianBlur(y,(0,0),7);w=cv2.GaussianBlur(cv2.resize(mk,(1920,1920)),(0,0),8)[...,None];cv2.imwrite(f'im/{a}_b.png',(y*w+im*(1-w)).clip(0,255).astype(np.uint8));print(a,round(time.time()-t),flush=True)
