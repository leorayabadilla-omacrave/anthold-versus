"""the handful of cv2 calls the rig scripts use, on scipy and PIL (nothing to download).
Python finds it here first; delete this file to use a real OpenCV."""
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
MORPH_ELLIPSE=2;MORPH_CLOSE=3;MORPH_OPEN=2;INTER_LINEAR=1;INTER_CUBIC=2;INTER_AREA=3;LINE_AA=16;DIST_L2=2;RETR_EXTERNAL=0;CHAIN_APPROX_NONE=1;COLOR_RGB2HSV=41;COLOR_HSV2RGB=55
def getStructuringElement(_,s):
    w,h=s;r=h//2;c=w//2;o=np.zeros((h,w),np.uint8)
    for i in range(h):
        dy=i-r
        if abs(dy)<=r: dx=int(round(c*np.sqrt((r*r-dy*dy)/(r*r)))) if r else 0; o[i,max(c-dx,0):min(c+dx+1,w)]=1
    return o
def _m(a,k,f,cv):
    if a.ndim==3: return np.dstack([_m(a[...,i],k,f,cv) for i in range(a.shape[2])])
    return f(a.astype(np.float32),footprint=k>0,mode="constant",cval=cv).astype(a.dtype)
dilate=lambda a,k:_m(a,k,nd.maximum_filter,-1e9)
erode=lambda a,k:_m(a,k,nd.minimum_filter,1e9)
def morphologyEx(a,op,k): return erode(dilate(a,k),k) if op==MORPH_CLOSE else dilate(erode(a,k),k)
def GaussianBlur(a,_,s): return nd.gaussian_filter(np.asarray(a,np.float32),(s,s)+(0,)*(a.ndim-2),mode="mirror")
def connectedComponentsWithStats(a,connectivity=8):
    l,n=nd.label(a>0,np.ones((3,3)) if connectivity==8 else None);c=np.bincount(l.ravel(),minlength=n+1);st=np.zeros((n+1,5),int);st[:,4]=c
    for i,s in enumerate(nd.find_objects(l)): st[i+1,:4]=s[1].start,s[0].start,s[1].stop-s[1].start,s[0].stop-s[0].start
    return n+1,l,st,None
def _aa(m,col,draw,box,k=8):
    x0,y0,x1,y1=[int(v) for v in box];x0=max(0,x0-2);y0=max(0,y0-2);x1=min(m.shape[1],x1+3);y1=min(m.shape[0],y1+3)
    if x1<=x0 or y1<=y0: return m
    im=Image.new("L",((x1-x0)*k,(y1-y0)*k));draw(ImageDraw.Draw(im),lambda p:((p[0]-x0+.5)*k,(p[1]-y0+.5)*k),k);c=np.asarray(im,np.float32).reshape(y1-y0,k,x1-x0,k).mean((1,3))/255
    q=m[y0:y1,x0:x1];q[...]=(q*(1-c)+col*c).round().astype(m.dtype);return m
def fillPoly(m,ps,col,lt=8,shift=0):
    for p in ps:
        p=np.float64(p)/(1<<shift)
        if lt==LINE_AA: _aa(m,col,lambda d,t,k:d.polygon([t(q) for q in p],fill=255),(*p.min(0),*p.max(0)))
        else: im=Image.new("L",m.shape[::-1]);ImageDraw.Draw(im).polygon([tuple(q) for q in p],fill=1,outline=1);m[np.asarray(im)>0]=col
    return m
def line(m,a,b,col,w=1,lt=8):
    a=np.float64(a);b=np.float64(b);r=w/2;v=b-a;n=np.hypot(*v) or 1;u=np.array([-v[1],v[0]])/n*r
    def d(D,t,k):
        D.polygon([t(a+u),t(b+u),t(b-u),t(a-u)],fill=255)
        for p in(a,b): x,y=t(p);D.ellipse((x-r*k,y-r*k,x+r*k,y+r*k),fill=255)
    return _aa(m,col,d,(*(np.minimum(a,b)-r),*(np.maximum(a,b)+r)))
def circle(m,c,r,col,_,lt,shift=0):
    f=1<<shift;c=np.float64(c)/f;r=r/f
    def d(D,t,k): x,y=t(c);D.ellipse((x-r*k,y-r*k,x+r*k,y+r*k),fill=255)
    return _aa(m,col,d,(*(c-r),*(c+r)))
def _map(a,yy,xx,o):
    f=lambda c:nd.map_coordinates(np.asarray(c,np.float32),[yy,xx],order=o,mode="constant",cval=0)
    return f(a) if a.ndim==2 else np.dstack([f(a[...,i]) for i in range(a.shape[2])])
def warpAffine(a,M,s,flags=1):
    A=np.linalg.inv(np.vstack([M,[0,0,1]]));o=3 if flags==INTER_CUBIC else 1;W,H=s
    h,w=a.shape[:2];q=(np.float64(M)@np.array([[0,w,0,w],[0,0,h,h],[1,1,1,1.]]));x0,y0=np.maximum(0,q.min(1).astype(int)-2);x1,y1=min(W,int(q[0].max())+3),min(H,int(q[1].max())+3)
    out=np.zeros((H,W)+a.shape[2:],np.float32)
    if x1>x0 and y1>y0: yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float64);out[y0:y1,x0:x1]=_map(a,A[1,0]*xx+A[1,1]*yy+A[1,2],A[0,0]*xx+A[0,1]*yy+A[0,2],o)
    return out
def remap(a,mx,my,_): return _map(a,my,mx,1)
def resize(a,s,interpolation=2): return np.dstack([np.asarray(Image.fromarray(np.asarray(a[...,i],np.float32),"F").resize(s,Image.BICUBIC)) for i in range(a.shape[2])])
def distanceTransform(a,*_): return nd.distance_transform_edt(a).astype(np.float32)
def findContours(m,*_): return [m],None
def drawContours(o,c,*_): o[nd.binary_fill_holes(c[0]>0)]=1
def cvtColor(a,k):
    if k==COLOR_RGB2HSV:
        r,g,b=(a[...,i] for i in range(3));v=a.max(2);d=v-a.min(2);z=np.maximum(d,1e-9);h=np.where(v==r,(g-b)/z,np.where(v==g,2+(b-r)/z,4+(r-g)/z))*60%360
        return np.dstack([np.where(d>0,h,0),np.where(v>0,d/np.maximum(v,1e-9),0),v]).astype(np.float32)
    h,s,v=(a[...,i] for i in range(3));f=lambda n:v-v*s*np.clip(np.minimum((n+h/60)%6,4-(n+h/60)%6),0,1);return np.dstack([f(5),f(3),f(1)]).astype(np.float32)
