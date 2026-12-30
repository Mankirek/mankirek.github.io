import cv2,numpy as np,sys,glob
fs=sorted(glob.glob('/home/claude/t/imgs/*'));k=sys.argv[1];im=cv2.imread('/home/claude/manakir/src/hand.jpg' if k=='h' else fs[int(k)]);H,W=im.shape[:2];w,h=720,960;s=max(w/W,h/H)
out=open(sys.argv[2],'wb')
for i in range(120):
    t=i/120*2*np.pi;a=np.deg2rad(11*np.sin(t));z=s*(1.02+.1*np.sin(2*t+1));c,q=np.cos(a)*z,np.sin(a)*z;cx,cy=W/2+W*.07*np.sin(t+.5),H/2+H*.06*np.cos(t)
    M=np.array([[c,-q,w/2-c*cx+q*cy],[q,c,h/2-q*cx-c*cy]]);f=cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);out.write(cv2.imencode('.jpg',f,[cv2.IMWRITE_JPEG_QUALITY,92])[1].tobytes())
