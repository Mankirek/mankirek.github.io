from art import art
import json,cv2,numpy as np,os,jax,jax.numpy as J,optax,time,sys
# second look: the nail fills the crop, so its outline comes out sharp
L=json.load(open('lm.json'));rng=np.random.default_rng(1);I=[];S=[]
for n,f in enumerate(L):
    im=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB);m=cv2.imread('dsx/labels/'+os.path.basename(f),0)
    if m.shape!=im.shape[:2]: m=cv2.resize(m,(im.shape[1],im.shape[0]))
    m=(m>127).astype('uint8')*255;I.append((im,m));H,W=m.shape
    k,lab,st,c=cv2.connectedComponentsWithStats(m)
    for i in range(1,k):
        if st[i,4]<220: continue
        x,y,w,h=st[i,:4]
        if x<2 or y<2 or x+w>W-2 or y+h>H-2: continue
        ys,xs=np.where(lab==i);P=np.stack([xs,ys],1).astype('float32');P0=P-P.mean(0)
        w_,v=np.linalg.eigh(np.cov(P0.T));u=v[:,1];ln=np.ptp(P0@u);wd=np.ptp(P0@v[:,0])
        if wd/ln<.35: continue
        for s in(1,-1):S.append((n,c[i],u*s,max(ln,wd*1.15),i,(lab==i)))
val=set(range(3,52,6));tr=[s for s in S if s[0] not in val];va=[s for s in S if s[0] in val]
print(len(tr),len(va),flush=True);N=64
def crop(s,aug,wear=0):
    n,c,u,ln,i,mk=s;im,_=I[n];h=.72*ln;a=0;c=np.array(c,float)
    if aug: h*=np.exp(rng.uniform(-.16,.2));a=rng.normal(0,.13);c=c+rng.normal(0,.07,2)*ln
    ca,sa=np.cos(a),np.sin(a);u=np.array([u[0]*ca-u[1]*sa,u[0]*sa+u[1]*ca]);q=np.array([-u[1],u[0]])*(-1 if aug and rng.random()<.5 else 1)
    k=2*h/N;M=np.array([[q[0]*k,-u[0]*k,c[0]-q[0]*h+u[0]*h],[q[1]*k,-u[1]*k,c[1]-q[1]*h+u[1]*h]]);fl=cv2.WARP_INVERSE_MAP
    x0,y0=max(0,int(c[0]-2*h)),max(0,int(c[1]-2*h));R=im[y0:int(c[1]+2*h)+1,x0:int(c[0]+2*h)+1];Q=mk[y0:int(c[1]+2*h)+1,x0:int(c[0]+2*h)+1].astype('f')
    M2=M.copy();M2[:,2]-=[x0,y0]
    if k>1.4:R=cv2.GaussianBlur(R,(0,0),k*.42);Q=cv2.GaussianBlur(Q,(0,0),k*.42)
    x=cv2.warpAffine(R,M2,(N,N),flags=cv2.INTER_LINEAR|fl,borderMode=cv2.BORDER_REPLICATE)/255.;y=cv2.warpAffine(Q,M2,(N,N),flags=cv2.INTER_LINEAR|fl)
    if aug:
        x=x*rng.uniform(.82,1.2,3)*rng.uniform(.6,1.4)+rng.uniform(-.07,.07);x=np.clip(x,0,1)**rng.uniform(.7,1.4)
        pk=rng.random()
        if pk<.38:x=art(np.clip(x,0,1),y,rng)
        elif pk<.62:   # pretend she already wears polish
            col=rng.uniform(0,1,3)**1.3;al=rng.uniform(.5,1)*y[...,None];lum=x.mean(2,keepdims=True)/(x[y>.5].mean()+.05 if (y>.5).any() else 1);x=x*(1-al)+np.clip(col*(.4+.6*lum),0,1)*al
        if rng.random()<.35:x=cv2.GaussianBlur(x,(0,0),rng.uniform(.5,1.4))
        x=x+rng.normal(0,rng.uniform(0,.03),x.shape)
    if wear==2:x=art(x,y,rng)
    x=x-x.mean((0,1));x=x/(x.std()+.05);return x.astype('f'),y.astype('f')
C=[(3,12),(12,16),(16,24),(24,32),(32,40),(40,40),(72,32),(48,20),(32,12)]
ks=jax.random.split(jax.random.PRNGKey(3),20);he=lambda k,a,b:jax.random.normal(k,(3,3,a,b))*np.sqrt(2/(9*a))
z=np.load('edge.npz');P=[(J.array(z[f'w{i}']),J.array(z[f'b{i}'])) for i in range(10)]  # start from the finder
cv=lambda x,p:jax.lax.conv_general_dilated(x,p[0],(1,1),'SAME',dimension_numbers=('NHWC','HWIO','NHWC'))+p[1]
pool=lambda x:jax.lax.reduce_window(x,-J.inf,jax.lax.max,(1,2,2,1),(1,2,2,1),'SAME');up=lambda x:x.repeat(2,1).repeat(2,2);R=lambda x:J.maximum(x,.1*x)
def net(P,x):
    a=R(cv(x,P[0]));b=R(cv(pool(a),P[1]));c=R(cv(R(cv(pool(b),P[2])),P[3]));d=R(cv(R(cv(pool(c),P[4])),P[5]))
    e=R(cv(J.concatenate([up(d),c],3),P[6]));f=R(cv(J.concatenate([up(e),b],3),P[7]));g=R(cv(J.concatenate([up(f),a],3),P[8]));return cv(g,P[9])[...,0]
def loss(P,x,y):
    z=net(P,x);b=optax.sigmoid_binary_cross_entropy(z,y).mean();s=jax.nn.sigmoid(z);i=(s*y).sum((1,2));return b+.5*(1-(2*i+1)/(s.sum((1,2))+y.sum((1,2))+1)).mean()
T=int(sys.argv[1]);op=optax.adamw(optax.cosine_onecycle_schedule(T,1.6e-3),weight_decay=2e-3);o=op.init(P)
@jax.jit
def step(P,o,x,y):
    l,g=jax.value_and_grad(loss)(P,x,y);u,o=op.update(g,o,P);return optax.apply_updates(P,u),o,l
vx,vy=map(np.stack,zip(*[crop(s,0) for s in va]));rng=np.random.default_rng(9);qx,qy=map(np.stack,zip(*[crop(s,0,2) for s in va for _ in range(3)]));rng=np.random.default_rng(5);f=jax.jit(net);t0=time.time();e=0
def ev(P,X,Y):
    z=np.concatenate([np.array(f(P,X[i:i+64])) for i in range(0,len(X),64)])>0;y=Y>.5;v=(z&y).sum((1,2))/((z|y).sum((1,2))+1);return f"{v.mean():.3f}/{np.median(v):.3f}/{np.percentile(v,20):.3f}"
print('before: natural',ev(P,vx,vy),'art',ev(P,qx,qy),flush=True)
for t in range(T):
    x,y=map(np.stack,zip(*[crop(tr[i],1) for i in rng.integers(0,len(tr),32)]));P,o,l=step(P,o,x,y);e=.98*e+.02*float(l)
    if t%200==199:
        print(t,round(e,3),'natural',ev(P,vx,vy),'art',ev(P,qx,qy),int(time.time()-t0),flush=True);np.savez('edge3.npz',**{f'{k}{i}':np.array(v) for i,p in enumerate(P) for k,v in zip('wb',p)})
