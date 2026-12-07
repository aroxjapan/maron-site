import cv2,numpy as np,os,sys
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models','yunet.onnx')
def light(img,b,st=1.0):
    H,W=img.shape[:2];x,y,w,h=b;cx,cy=x+w/2,y+h/2;w*=1.45;h*=1.5
    x0,y0,x1,y1=int(max(0,cx-w/2)),int(max(0,cy-h/2)),int(min(W,cx+w/2)),int(min(H,cy+h/2));w=x1-x0;h=y1-y0
    if w<4 or h<4: return
    r=img[y0:y1,x0:x1].astype(np.float32)
    k=max(3,(int(w*st)//14)|1);bl=cv2.GaussianBlur(r,(k,k),0)
    s=max(2,int(w*st)//26);bl=cv2.resize(cv2.resize(bl,(max(1,w//s),max(1,h//s)),interpolation=cv2.INTER_AREA),(w,h),interpolation=cv2.INTER_LINEAR)
    m=np.zeros((h,w),np.float32);cv2.ellipse(m,(w//2,h//2),(int(w*0.48),int(h*0.48)),0,0,360,1,-1)
    m=cv2.GaussianBlur(m,(0,0),max(2,w/20))[...,None]
    img[y0:y1,x0:x1]=(bl*m+r*(1-m)).astype(np.uint8)
_det={}
_hc=None
def faces(img,th=0.6,extra=False):
    global _hc
    h,w=img.shape[:2]
    out=[]
    if extra:
        if _hc is None:
            D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models')+'/';_hc=[cv2.CascadeClassifier(D+'haarcascade_profileface.xml')]
        g=cv2.equalizeHist(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY));gf=cv2.flip(g,1)
        for b in _hc[0].detectMultiScale(g,1.1,5,minSize=(50,50)): out.append(list(b))
        for (x,y,ww,hh) in _hc[0].detectMultiScale(gf,1.1,5,minSize=(50,50)): out.append([w-x-ww,y,ww,hh])
    if (w,h) not in _det: _det[(w,h)]=cv2.FaceDetectorYN.create(M,"",(w,h),th,0.3,5000)
    _,f=_det[(w,h)].detect(img);return out+([] if f is None else [r[:4] for r in f])
def blur(img,extra=()):
    for b in list(faces(img))+list(extra): light(img,b)
    return img
