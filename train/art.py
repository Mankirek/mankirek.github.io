"""Paints salon drawings on a nail inside a training crop, so the networks learn that a drawing is not an edge."""
import numpy as np,cv2
def art(x,y,rng):
    N=x.shape[0];b=y>.5
    if b.sum()<40:return x
    ys,xs=np.where(b);s=4;P=np.stack([xs,ys],1).astype('f');c=P.mean(0);w_,v=np.linalg.eigh(np.cov((P-c).T)+1e-6*np.eye(2));u=v[:,1];u=u*(1 if u[1]<0 else -1);q=np.array([-u[1],u[0]]);al,ac=(P-c)@u,(P-c)@q;h=np.ptp(al)+1;w=np.ptp(ac)+1;c=c+u*(al.max()+al.min())/2+q*(ac.max()+ac.min())/2
    at=lambda p,t:tuple(int(round(k)) for k in ((c+q*p*w/2+u*t*h/2)*s+s/2))   # p across -1..1, t along -1 (cuticle) .. 1 (tip)
    G=np.zeros((N*s,N*s),'f');W=w*s;R=lambda a,b:rng.uniform(a,b);A=cv2.LINE_AA;ang=np.degrees(np.arctan2(u[1],u[0]));k=rng.integers(0,11)
    if k in(0,1):                                  # a branch with leaves
        p0,p1,n=R(-.4,.4),R(-.5,.5),rng.integers(4,9);th=max(1,int(W*R(.015,.05)));cv2.line(G,at(p0,-1),at(p1,1),1.,th,A);l,t,g=W*R(.18,.36),W*R(.045,.11),R(28,62)
        for i in range(n):
            z=-1+2*(i+.5)/n;m=p0+(p1-p0)*(z+1)/2
            for d in(-1,1):a=ang+d*g;e=np.array(at(m,z))+np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])*l;cv2.ellipse(G,tuple(int(v) for v in e),(int(l),max(1,int(t))),a,0,360,1.,-1,A)
    elif k==2:
        for _ in range(rng.integers(2,16)):cv2.circle(G,at(R(-.9,.9),R(-.9,.9)),max(1,int(W*R(.03,.17))),1.,-1,A)
    elif k==3:
        for _ in range(rng.integers(1,7)):cv2.line(G,at(R(-1.2,1.2),R(-1.2,1.2)),at(R(-1.2,1.2),R(-1.2,1.2)),1.,max(1,int(W*R(.02,.16))),A)
    elif k in(4,5):                                # french tip, straight, smiling or slanted
        t0,cu,sl=R(-.1,.75),R(-.1,.45),R(-.5,.5)*(rng.random()<.4);pts=[at(p,t0-cu*p*p+sl*p) for p in np.linspace(-1.3,1.3,15)]+[at(1.4,1.6),at(-1.4,1.6)];cv2.fillPoly(G,[np.array(pts,'int32')],1.,A)
    elif k==6:
        z=cv2.GaussianBlur(rng.normal(0,1,(N*s,N*s)).astype('f'),(0,0),W*R(.05,.18));G=(z>np.quantile(z,R(.35,.8))).astype('f')
    elif k==7:
        z=cv2.resize(rng.random((N,N)).astype('f'),(N*s,N*s),interpolation=cv2.INTER_NEAREST);G=z*(z>R(.2,.8))
    elif k==8:
        for _ in range(rng.integers(1,5)):
            m=np.array(at(R(-.7,.7),R(-.8,.8)));r=W*R(.05,.16);o=R(0,72)
            for j in range(5):cv2.circle(G,tuple(int(v) for v in m+1.25*r*np.array([np.cos(np.radians(o+72*j)),np.sin(np.radians(o+72*j))])),max(1,int(r)),1.,-1,A)
            cv2.circle(G,tuple(int(v) for v in m),max(1,int(r*.6)),R(0,.6),-1,A)
    elif k==9:
        for _ in range(rng.integers(5,22)):cv2.ellipse(G,at(R(-1,1),R(-1,1)),(max(2,int(W*R(.05,.13))),max(2,int(W*R(.05,.13)))),R(0,180),0,int(R(200,360)),1.,max(1,int(W*R(.02,.06))),A)
    else:
        g=np.stack(np.meshgrid(np.arange(N*s),np.arange(N*s)),2).astype('f')/s;G=np.clip(((g-c)@u)/(h/2)*R(.6,1.6)+R(-.5,.5),0,1).astype('f')
    G=cv2.resize(G,(N,N),interpolation=cv2.INTER_AREA)[...,None];yy=y.astype('f')[...,None];l=x.mean(2,keepdims=True);l=np.clip(l/(l[b].mean()+.05),.3,1.8);skin=np.clip(np.median(x[~b],0) if (~b).any() else np.array([.8,.6,.5]),.05,1)
    r=rng.random();base=None if r<.3 else np.clip(skin*R(.85,1.3)*rng.uniform(.93,1.07,3),0,1) if r<.65 else np.array([1,.97,.94])*R(.8,1) if r<.75 else rng.uniform(0,1,3)**1.4
    ink=rng.uniform(0,1,3)**1.6 if rng.random()<.8 else np.ones(3)*R(.85,1)
    if base is not None:a=yy*R(.7,1);x=x*(1-a)+np.clip(base*(.4+.6*l),0,1)*a
    a=yy*G*R(.75,1);x=x*(1-a)+np.clip(ink*(.5+.5*l),0,1)*a
    if rng.random()<.6:                            # clear coat on top
        g=np.zeros((N,N),'f')
        for _ in range(rng.integers(1,4)):cv2.line(g,tuple(int(v) for v in rng.integers(8,56,2)),tuple(int(v) for v in rng.integers(8,56,2)),float(R(.2,.9)),int(rng.integers(1,5)))
        x=np.clip(x+cv2.GaussianBlur(g,(0,0),R(.6,2))[...,None]*R(.2,.8)*yy,0,1)
    return x
