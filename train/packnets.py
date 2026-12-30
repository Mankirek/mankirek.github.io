import numpy as np,json,base64
def q(w):s=float(np.abs(w).max()/127);return s,base64.b64encode(np.round(w/s).astype('int8').tobytes()).decode()
def pack(f):
    z=np.load(f);o=[]
    for i in range(10):w=z[f'w{i}'];s,d=q(w);o.append(dict(k=w.shape[0],i=w.shape[2],o=w.shape[3],s=s,d=d,b=[round(float(v),5) for v in z[f'b{i}']]))
    return json.dumps(o)
def packup(f):
    z=np.load(f);o=[]
    for i in range(4):w=z[f'w{i}'];s,d=q(w);o.append(dict(k=3,i=w.shape[2],o=w.shape[3],s=s,d=d,b=[round(float(v),5) for v in z[f'b{i}']]))
    s,d=q(z['w4']);o.append(dict(s=s,d=d,b=float(z['b4'][0])));return json.dumps(o)
open('/home/claude/manakir/src/net.js','w').write('/* Three small networks trained on the CC0 nails-segmentation-dataset: NET spots a nail, EDGE traces its outline, UP tells which way it points. All have also seen nails with polish and drawings painted on. */\nconst NET='+pack('net3.npz')+';\nconst EDGE='+pack('edge3.npz')+';\nconst UP='+packup('orient.npz')+';\n')
