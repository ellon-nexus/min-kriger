# Recorta armas/escudos do fundo escuro (GrabCut) para as animações das lutas. Uso: python3 cutout.py <ficheiros...>
import cv2,numpy as np,sys,os
OUT='/home/claude/min-kriger/img/fx/cut/'
for f in sys.argv[1:]:
    im=cv2.imread(f,cv2.IMREAD_COLOR);h,w=im.shape[:2]
    m=np.zeros((h,w),np.uint8);m[:]=cv2.GC_PR_BGD
    b=max(3,int(min(w,h)*.03));m[b:h-b,b:w-b]=cv2.GC_PR_FGD
    # cantos e bordas = fundo certo; pixels muito claros/coloridos = primeiro plano provável
    m[:b,:]=m[-b:,:]=cv2.GC_BGD;m[:,:b]=m[:,-b:]=cv2.GC_BGD
    # fundo ligado à borda e parecido com a cor da borda = fundo certo
    brd=np.concatenate([im[:b].reshape(-1,3),im[-b:].reshape(-1,3),im[:,:b].reshape(-1,3),im[:,-b:].reshape(-1,3)]).astype(np.int32)
    med=np.median(brd,0);d=np.sqrt(((im.astype(np.int32)-med)**2).sum(2));tol=max(18,np.percentile(np.sqrt(((brd-med)**2).sum(1)),95)*1.3)
    near=(d<tol).astype(np.uint8);nl,lb=cv2.connectedComponents(near);edge=set(np.unique(np.concatenate([lb[0],lb[-1],lb[:,0],lb[:,-1]])))-{0}
    if med.max()<16 or os.environ.get("FLOOD"): m[np.isin(lb,list(edge))]=cv2.GC_BGD  # só para fundos pretos (os castanhos davam cabo dos cabos de madeira)
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);bright=hsv[...,2]>110
    m[(bright)&(m==cv2.GC_PR_FGD)]=cv2.GC_FGD
    bg=np.zeros((1,65),np.float64);fg=np.zeros((1,65),np.float64)
    cv2.grabCut(im,m,None,bg,fg,6,cv2.GC_INIT_WITH_MASK)
    a=np.where((m==cv2.GC_FGD)|(m==cv2.GC_PR_FGD),255,0).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(a)
    if n>1:
        k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]);keep=st[:,cv2.CC_STAT_AREA]>st[k,cv2.CC_STAT_AREA]*.04;keep[0]=False;a=np.where(keep[lab],255,0).astype(np.uint8)
    a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    a=cv2.GaussianBlur(a,(5,5),0)
    rgba=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA);rgba[...,3]=a
    ys,xs=np.where(a>20);rgba=rgba[max(0,ys.min()-2):ys.max()+3,max(0,xs.min()-2):xs.max()+3]
    o=OUT+os.path.basename(f);cv2.imwrite(o,rgba,[cv2.IMWRITE_WEBP_QUALITY,90]);print(o,rgba.shape)
