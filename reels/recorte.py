import onnxruntime as ort,cv2,numpy as np,sys,time
so=ort.SessionOptions();so.intra_op_num_threads=2
s=ort.InferenceSession('mod/isnet.onnx',so,providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
for a in sys.argv[1:]:
    t=time.time();im=cv2.imread(f'im/{a}.png');x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32);x=((x/x.max()-.5)).transpose(2,0,1)[None]
    m=s.run(None,{n:x})[0].squeeze();m=(m-m.min())/(m.max()-m.min());cv2.imwrite(f'im/{a}_m.png',(m*255).astype(np.uint8));print(a,round(time.time()-t),flush=True)
