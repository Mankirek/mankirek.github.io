from art import art
import json,cv2,numpy as np,os,jax,jax.numpy as J,optax,time,sys
L=json.load(open('lm.json'));rng=np.random.default_rng(0)
F=[(2,3,4),(6,7,8),(10,11,12),(14,15,16),(18,19,20)]
I=[];S=[]  # samples: img idx, center, axis, D
for n,f in enumerate(L):
    im=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB);m=cv2.imread('dsx/labels/'+os.path.basename(f),0)
    if m.shape!=im.shape[:2]: m=cv2.resize(m,(im.shape[1],im.shape[0]))
    m=(m>127).astype('uint8')*255;H,W=m.shape;I.append((im,m))
    used={};k,lab,st,c=cv2.connectedComponentsWithStats(m)
    for l in L[f]['l']:
        p=np.array(l)[:,:2]*[W,H]
        for a,d,t in F:
            u=p[t]-p[d];D=np.linalg.norm(u);u/=D
            if D<12: continue
            S.append((n,p[t]-.06*D*u,u,D,1))
            es=[(np.linalg.norm(c[i]-p[t]),i) for i in range(1,k) if st[i,4]>60]
            if es and min(es)[0]<.6*D: used[min(es)[1]]=1
    for i in range(1,k):
        if st[i,4]<150: continue
        ys,xs=np.where(lab==i);P=np.stack([xs,ys],1).astype('float32');P0=P-P.mean(0)
        w,v=np.linalg.eigh(np.cov(P0.T));u=v[:,1];ln=np.ptp(P0@u)
        for s in(1,-1):S.append((n,c[i],u*s,ln/.68,0))
val=set(range(3,52,6));tr=[s for s in S if s[0] not in val];va=[s for s in S if s[0] in val and s[4]]
print(len(tr),len(va));N=64
def crop(s,aug,wear=0):
    n,c,u,D,_=s;im,m=I[n];h=.95*D;a=0;c=np.array(c,float)
    if aug and rng.random()<.16: c=c+rng.uniform(-2.6,2.6,2)*D;c=np.clip(c,[4,4],[im.shape[1]-5,im.shape[0]-5]);a0=rng.uniform(0,6.28);u=np.array([np.cos(a0),np.sin(a0)])
    if aug:
        h*=np.exp(rng.uniform(-.35,.35));a=rng.normal(0,.22);c=c+rng.uniform(-.28,.28,2)*D
    ca,sa=np.cos(a),np.sin(a);u=np.array([u[0]*ca-u[1]*sa,u[0]*sa+u[1]*ca]);q=np.array([-u[1],u[0]])*(-1 if aug and rng.random()<.5 else 1)
    k=2*h/N;M=np.array([[q[0]*k,-u[0]*k,c[0]-q[0]*h+u[0]*h],[q[1]*k,-u[1]*k,c[1]-q[1]*h+u[1]*h]])
    fl=cv2.WARP_INVERSE_MAP
    if k>1.6:
        z=1/k;im=cv2.GaussianBlur(im[max(0,int(c[1]-2*h)):int(c[1]+2*h)+1,max(0,int(c[0]-2*h)):int(c[0]+2*h)+1],(0,0),k*.42);o=np.array([max(0,int(c[0]-2*h)),max(0,int(c[1]-2*h))]);M2=M.copy();M2[:,2]-=o
        x=cv2.warpAffine(im,M2,(N,N),flags=cv2.INTER_LINEAR|fl)
    else:x=cv2.warpAffine(im,M,(N,N),flags=cv2.INTER_LINEAR|fl)
    y=cv2.warpAffine(m,M,(N,N),flags=cv2.INTER_LINEAR|fl)/255.
    x=x/255.
    pk=rng.random()
    if wear==2 or (aug and pk<.38):x=art(x,y,rng)
    elif (aug and pk<.68) or wear:   # she may already be wearing polish: any colour, with a shine on it
        col=rng.uniform(0,1,3)**1.4;yy=cv2.GaussianBlur(y.astype('f'),(0,0),.6)[...,None];al=rng.uniform(.75,1)*yy;l=x.mean(2,keepdims=True);l=l/(l[y>.5].mean()+.05) if (y>.5).any() else l
        g=np.zeros((N,N),'f');k=rng.integers(1,4)
        for _ in range(k):cv2.line(g,tuple(int(v) for v in rng.integers(8,56,2)),tuple(int(v) for v in rng.integers(8,56,2)),float(rng.uniform(.2,.9)),int(rng.integers(1,6)))
        g=cv2.GaussianBlur(g,(0,0),rng.uniform(.6,2.2))[...,None]
        x=x*(1-al)+np.clip(col*(.45+.55*l)+g*rng.uniform(.2,.9),0,1)*al
    if aug:
        x=x*rng.uniform(.8,1.2,3)*rng.uniform(.6,1.4)+rng.uniform(-.08,.08);x=np.clip(x,0,1)**rng.uniform(.7,1.4)
        if rng.random()<.3:x=cv2.GaussianBlur(x,(0,0),rng.uniform(.5,1.5))
        x=x+rng.normal(0,.015,x.shape)
    x=x-x.mean((0,1));x=x/(x.std()+.05)
    return x.astype('f'),y.astype('f')
C=[(3,12),(12,16),(16,24),(24,32),(32,40),(40,40),(40+32,32),(32+16,20),(20+12,12)]
ks=jax.random.split(jax.random.PRNGKey(1),20)
P0=[(jax.random.normal(ks[i],(3,3,a,b))*np.sqrt(2/(9*a)),J.zeros(b)) for i,(a,b) in enumerate(C)]+[(jax.random.normal(ks[19],(1,1,12,1))*.1,J.zeros(1)-2)]
z0=np.load('net2.npz');P=[(J.array(z0[f'w{i}']),J.array(z0[f'b{i}'])) for i in range(10)]
cv=lambda x,p:jax.lax.conv_general_dilated(x,p[0],(1,1),'SAME',dimension_numbers=('NHWC','HWIO','NHWC'))+p[1]
pool=lambda x:jax.lax.reduce_window(x,-J.inf,jax.lax.max,(1,2,2,1),(1,2,2,1),'SAME')
up=lambda x:x.repeat(2,1).repeat(2,2)
R=lambda x:J.maximum(x,.1*x)
def net(P,x):
    a=R(cv(R(cv(x,P[0])),(P[8][0][:,:,20:,:],P[8][1]))) if 0 else R(cv(x,P[0]))          #64 12
    b=R(cv(pool(a),P[1]))         #32 16
    c=R(cv(R(cv(pool(b),P[2])),P[3])) #16 32
    d=R(cv(R(cv(pool(c),P[4])),P[5])) #8 40
    e=R(cv(J.concatenate([up(d),c],3),P[6]))
    f=R(cv(J.concatenate([up(e),b],3),P[7]))
    g=R(cv(J.concatenate([up(f),a],3),P[8]))
    return cv(g,P[9])[...,0]
def loss(P,x,y):
    z=net(P,x);b=optax.sigmoid_binary_cross_entropy(z,y).mean();s=jax.nn.sigmoid(z);i=(s*y).sum((1,2));return b+.5*(1-(2*i+1)/(s.sum((1,2))+y.sum((1,2))+1)).mean()
T=int(sys.argv[1]);print("start",flush=True);op=optax.adamw(optax.cosine_onecycle_schedule(T,1.6e-3),weight_decay=1e-3);o=op.init(P)
@jax.jit
def step(P,o,x,y):
    l,g=jax.value_and_grad(loss)(P,x,y);u,o=op.update(g,o,P);return optax.apply_updates(P,u),o,l
vx,vy=map(np.stack,zip(*[crop(s,0) for s in va]));wx,wy=map(np.stack,zip(*[crop(s,0,1) for s in va]));rng=np.random.default_rng(9);qx,qy=map(np.stack,zip(*[crop(s,0,2) for s in va for _ in range(3)]));rng=np.random.default_rng(5)
f=jax.jit(net);t0=time.time();e=0
def ev(P,X,Y):
    z=np.concatenate([np.array(f(P,X[i:i+64])) for i in range(0,len(X),64)])>0;y=Y>.5;ok=y.sum((1,2))>20;v=((z&y).sum((1,2))/((z|y).sum((1,2))+1))[ok];return f"{v.mean():.3f}/{np.median(v):.3f}/{np.percentile(v,20):.3f}"
print('before: natural',ev(P,vx,vy),'polished',ev(P,wx,wy),'art',ev(P,qx,qy),flush=True)
def save():np.savez('net3.npz',**{f'{k}{i}':np.array(v) for i,p in enumerate(P) for k,v in zip('wb',p)})
for t in range(T):
    x,y=map(np.stack,zip(*[crop(tr[i],1) for i in rng.integers(0,len(tr),32)]));P,o,l=step(P,o,x,y);e=.98*e+.02*float(l)
    if t%200==199:print(t,round(e,3),'natural',ev(P,vx,vy),'polished',ev(P,wx,wy),'art',ev(P,qx,qy),int(time.time()-t0),flush=True);save()
save();np.savez('val3.npz',x=qx,y=qy,z=np.array(f(P,qx[:60])));vx=qx
rows=[]
for i in range(min(len(vx),30)):
    a=vx[i];a=(a-a.min())/np.ptp(a);b=a.copy();b[np.array(f(P,vx[i:i+1]))[0]>0]=[1,0,0];rows.append(np.concatenate([a,b],0))
g=np.concatenate([np.concatenate(rows[j:j+10],1) for j in range(0,len(rows)//10*10,10)],0);cv2.imwrite('val3.png',cv2.resize((g[...,::-1]*255).astype('uint8'),None,fx=2,fy=2))
