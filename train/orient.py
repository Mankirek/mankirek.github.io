"""Which way does a nail point? Scores a crop: is the tip up? The site asks at four turns and takes the best."""
import json,cv2,numpy as np,os,jax,jax.numpy as J,optax,time,sys,pickle
from art import art
L=list(json.load(open('lm.json')));A,B=pickle.load(open('updown.pkl','rb'));rng=np.random.default_rng(0)
dn=[0,1,*range(5,13),*range(14,20),*range(22,27),*range(40,49),51,52,55,56,57,58,59,60,61,63,64,65,66,67,69,70,81,82,83,*range(93,101),*range(106,112),*range(129,137)];up=[31,32,34,35,37,39,*range(77,81),*range(84,92),*range(101,105),*range(112,125),137,138,139]
S=[a[:5] for a in A]+[(b[0],b[1],b[2],-np.array(b[3]),b[4]) for b in(B[i] for i in dn)]+[B[i][:5] for i in up]
I={}
for k in {s[0] for s in S}:
    im=cv2.cvtColor(cv2.imread(L[k]),cv2.COLOR_BGR2RGB);m=cv2.imread('dsx/labels/'+os.path.basename(L[k]),0)
    if m.shape!=im.shape[:2]:m=cv2.resize(m,(im.shape[1],im.shape[0]))
    n,lab,st,c=cv2.connectedComponentsWithStats((m>127).astype('uint8'));I[k]=(im,lab)
val={2,7,12,18,23,29,36,40,45,46,48};tr=[s for s in S if s[0] not in val];va=[s for s in S if s[0] in val];print(len(tr),len(va),flush=True);N=64
def crop(s,turn,aug):
    k,i,c,u,ln=s;im,lab=I[k];h=1.35*ln;a=turn*np.pi/2;c=np.array(c,float)
    if aug:h*=np.exp(rng.uniform(-.2,.2));a+=rng.normal(0,.2);c=c+rng.normal(0,.09,2)*ln
    ca,sa=np.cos(a),np.sin(a);u=np.array([u[0]*ca-u[1]*sa,u[0]*sa+u[1]*ca]);q=np.array([-u[1],u[0]])*(-1 if aug and rng.random()<.5 else 1);z=2*h/N;M=np.array([[q[0]*z,-u[0]*z,c[0]-q[0]*h+u[0]*h],[q[1]*z,-u[1]*z,c[1]-q[1]*h+u[1]*h]])
    x0,y0=max(0,int(c[0]-1.6*h)),max(0,int(c[1]-1.6*h));R=im[y0:int(c[1]+1.6*h)+1,x0:int(c[0]+1.6*h)+1];Q=(lab==i)[y0:int(c[1]+1.6*h)+1,x0:int(c[0]+1.6*h)+1].astype('f');M[:,2]-=[x0,y0]
    if z>1.4:R=cv2.GaussianBlur(R,(0,0),z*.42);Q=cv2.GaussianBlur(Q,(0,0),z*.42)
    x=cv2.warpAffine(R,M,(N,N),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(119,119,119))/255.;y=cv2.warpAffine(Q,M,(N,N),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    if aug:
        p=rng.random()
        if p<.3:x=art(x,y,rng)
        elif p<.6:al=rng.uniform(.6,1)*y[...,None];l=x.mean(2,keepdims=True);l=l/(l[y>.5].mean()+.05) if (y>.5).any() else l;x=x*(1-al)+np.clip(rng.uniform(0,1,3)**1.3*(.4+.6*l),0,1)*al
        x=x*rng.uniform(.82,1.2,3)*rng.uniform(.6,1.4)+rng.uniform(-.07,.07);x=np.clip(x,0,1)**rng.uniform(.7,1.4)
        if rng.random()<.35:x=cv2.GaussianBlur(x,(0,0),rng.uniform(.5,1.4))
        x=x+rng.normal(0,rng.uniform(0,.03),x.shape)
    x=x-x.mean((0,1));return (x/(x.std()+.05)).astype('f')
C=[(3,12),(12,16),(16,24),(24,32)];ks=jax.random.split(jax.random.PRNGKey(4),6)
P=[(jax.random.normal(ks[i],(3,3,a,b))*np.sqrt(2/(9*a)),J.zeros(b)) for i,(a,b) in enumerate(C)]+[(jax.random.normal(ks[5],(4*4*32,1))*.02,J.zeros(1))]
cv=lambda x,p:jax.lax.conv_general_dilated(x,p[0],(1,1),'SAME',dimension_numbers=('NHWC','HWIO','NHWC'))+p[1];pool=lambda x:jax.lax.reduce_window(x,-J.inf,jax.lax.max,(1,2,2,1),(1,2,2,1),'SAME');R=lambda x:J.maximum(x,.1*x)
def net(P,x,key=None):
    for i in range(4):x=pool(R(cv(x,P[i])))
    x=x.reshape(len(x),-1)
    if key is not None:x=x*jax.random.bernoulli(key,.7,x.shape)/.7
    return (x@P[4][0]+P[4][1])[:,0]
loss=lambda P,x,y,k:optax.sigmoid_binary_cross_entropy(net(P,x,k),y).mean()
T=int(sys.argv[1]);op=optax.adamw(optax.cosine_onecycle_schedule(T,3e-3),weight_decay=6e-3);o=op.init(P);f=jax.jit(net)
@jax.jit
def step(P,o,x,y,k):
    l,g=jax.value_and_grad(loss)(P,x,y,k);u,o=op.update(g,o,P);return optax.apply_updates(P,u),o,l
V=np.stack([crop(s,t,0) for s in va for t in range(4)]);rng=np.random.default_rng(7);V2=np.stack([crop(s,t,1) for s in va for r in range(3) for t in range(4)]);rng=np.random.default_rng(1);t0=time.time();e=0
def ev(P,X):z=np.array(f(P,X)).reshape(-1,4);return f'{(z.argmax(1)==0).mean():.3f} up/down {(z[:,0]>z[:,2]).mean():.3f}'
for t in range(T):
    X=[];Y=[]
    for i in rng.integers(0,len(tr),64):r=rng.random();k=0 if r<.5 else 2 if r<.8 else 1 if r<.9 else 3;X.append(crop(tr[i],k,1));Y.append(k==0)
    P,o,l=step(P,o,np.stack(X),np.array(Y,'f'),jax.random.PRNGKey(t));e=.98*e+.02*float(l)
    if t%250==249:print(t,round(e,3),'plain',ev(P,V),'| changed',ev(P,V2),int(time.time()-t0),flush=True);np.savez('orient.npz',**{f'{k}{i}':np.array(v) for i,p in enumerate(P) for k,v in zip('wb',p)})
