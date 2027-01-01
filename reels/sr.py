import torch,sys,time,os,cv2,numpy as np
import torch.nn as nn,torch.nn.functional as F
torch.set_num_threads(2)
class RDB(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__()
        for i in range(5): setattr(s,f'conv{i+1}',nn.Conv2d(n+i*g,g if i<4 else n,3,1,1))
    def forward(s,x):
        L=[x]
        for i in range(4): L.append(F.leaky_relu(getattr(s,f'conv{i+1}')(torch.cat(L,1)),.2))
        return s.conv5(torch.cat(L,1))*.2+x
class RRDB(nn.Module):
    def __init__(s):
        super().__init__();s.rdb1=RDB();s.rdb2=RDB();s.rdb3=RDB()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class Net(nn.Module):
    def __init__(s):
        super().__init__();c=lambda a,b:nn.Conv2d(a,b,3,1,1)
        s.conv_first=c(3,64);s.body=nn.Sequential(*[RRDB() for _ in range(23)]);s.conv_body=c(64,64);s.conv_up1=c(64,64);s.conv_up2=c(64,64);s.conv_hr=c(64,64);s.conv_last=c(64,3)
    def forward(s,x):
        l=lambda t:F.leaky_relu(t,.2);f=s.conv_first(x);f=f+s.conv_body(s.body(f))
        f=l(s.conv_up1(F.interpolate(f,scale_factor=2)));f=l(s.conv_up2(F.interpolate(f,scale_factor=2)));return s.conv_last(l(s.conv_hr(f)))
net=Net();net.load_state_dict(torch.load('plus.pth',map_location='cpu',weights_only=True)['params_ema']);net.eval()
import onnxruntime as ort
so=ort.SessionOptions();so.intra_op_num_threads=2
mid=ort.InferenceSession('midasL.onnx',so,providers=['CPUExecutionProvider']);inn=mid.get_inputs()[0]
os.makedirs('im',exist_ok=True)
for n in sys.argv[1:]:
    if os.path.exists(f'im/{n}.npy'):continue
    t=time.time();a=cv2.imread(f'/home/claude/min-kriger/img/'+('cl/' if n[0]=='g' else 'ygg/m/')+f'{n}.webp')[3:-3,3:-3]
    with torch.inference_mode():
        x=torch.from_numpy(a[:,:,::-1].copy()).permute(2,0,1)[None].float()/255;y=net(x)[0].clamp(0,1).permute(1,2,0).numpy()
    o=(y[:,:,::-1]*255).round().astype(np.uint8);o=cv2.resize(o,(1920,1920),interpolation=cv2.INTER_CUBIC);cv2.imwrite(f'im/{n}.png',o)
    b=cv2.resize(a,(384,384),interpolation=cv2.INTER_CUBIC)[:,:,::-1].astype(np.float32)/255;b=(b-[.485,.456,.406])/[.229,.224,.225]
    d=mid.run(None,{inn.name:b.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze();lo,hi=np.percentile(d,[1,99]);d=np.clip((d-lo)/(hi-lo),0,1).astype(np.float32)
    np.save(f'im/{n}.npy',d);print(n,round(time.time()-t),'s',flush=True)
