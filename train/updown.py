import json,cv2,numpy as np,os,pickle
L=json.load(open('lm.json'));F=[(2,3,4),(6,7,8),(10,11,12),(14,15,16),(18,19,20)];A=[];B=[]
def crop(im,c,u,h,N):
    q=np.array([-u[1],u[0]]);k=2*h/N;M=np.array([[q[0]*k,-u[0]*k,c[0]-q[0]*h+u[0]*h],[q[1]*k,-u[1]*k,c[1]-q[1]*h+u[1]*h]]);s=max(0,k*.42)
    if k>1.4:im=cv2.GaussianBlur(im,(0,0),s)
    return cv2.warpAffine(im,M,(N,N),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
if __name__=='__main__':
    for k,f in enumerate(L):
        im=cv2.imread(f);m=cv2.imread('dsx/labels/'+os.path.basename(f),0)
        if m.shape!=im.shape[:2]:m=cv2.resize(m,(im.shape[1],im.shape[0]))
        H,W=m.shape;n,lab,st,c=cv2.connectedComponentsWithStats((m>127).astype('uint8'))
        for i in range(1,n):
            if st[i,4]<110:continue
            ys,xs=np.where(lab==i);P=np.stack([xs,ys],1).astype('f');P0=P-P.mean(0);w,v=np.linalg.eigh(np.cov(P0.T));u=v[:,1];ln=np.ptp(P0@u);wd=np.ptp(P0@v[:,0]);hit=None
            for l in L[f]['l']:
                p=np.array(l)[:,:2]*[W,H]
                for a,d,t in F:
                    D=np.linalg.norm(p[t]-p[d])
                    if D>8 and np.linalg.norm(c[i]-p[t])<.6*D:hit=(p[t]-p[d])/D
            if hit is not None:
                if wd/ln>.88:u=hit                        # a round nail has no clear long axis: trust the finger
                elif u@hit<0:u=-u
                if abs(u@hit)<.6:continue
                A.append((k,i,c[i],u,float(max(ln,wd)),1))
            else:
                if u[1]>0:u=-u
                B.append((k,i,c[i],u,float(max(ln,wd)),0))
    pickle.dump((A,B),open('updown.pkl','wb'));print(len(A),len(B));T=96
    for part in range(2):
        q=B[part*70:part*70+70];S=np.full((7*(T+16),10*(T+4),3),255,'uint8')
        for j,(k,i,c,u,ln,_) in enumerate(q):
            im=cv2.imread(list(L)[k]);x=crop(im,np.array(c),u,1.35*ln,T);y0,x0=j//10*(T+16),j%10*(T+4);S[y0+14:y0+14+T,x0:x0+T]=x;cv2.putText(S,str(part*70+j),(x0+2,y0+11),cv2.FONT_HERSHEY_SIMPLEX,.42,(0,0,0),1,cv2.LINE_AA)
        cv2.imwrite(f'updown{part}.png',S)
