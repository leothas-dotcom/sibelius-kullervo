"""Siveltimenvetomoottori: kuva syntyy vain vedoista. Jokainen veto kuuluu johonkin asiaan ja liikkuu sen mukana, joten maali ei välky."""
import numpy as np, math, numba as nb, cv2
rng=np.random.default_rng(1899)
def harjakset(N=64,M=96):
    b=rng.random((N,M)); k=np.array([.2,.6,.2]); 
    for _ in range(2): b=np.apply_along_axis(lambda a:np.convolve(np.r_[a[-1],a,a[0]],k,'valid'),1,b)
    b=(b-b.min(1,keepdims=True))/(np.ptp(b,axis=1)[:,None]+1e-6); return b.astype(np.float32)
B=harjakset()
@nb.njit(fastmath=True,cache=True)
def maalaa(im,hg,S,B):
    H,W,_=im.shape
    for q in range(S.shape[0]):
        x,y,an,L,w,cur,r,g,b,al,imp,seed,p=S[q]
        if p<=0 or al<=0: continue
        c=math.cos(an);s=math.sin(an); R=L+w+abs(cur)+2; x0=max(0,int(x-R));x1=min(W-1,int(x+R)+1);y0=max(0,int(y-R));y1=min(H-1,int(y+R)+1)
        sd=int(seed); ulim=-1+2.12*min(1.,p)
        for j in range(y0,y1+1):
            for i in range(x0,x1+1):
                dx=i-x;dy=j-y; u=(dx*c+dy*s)/L
                if u<-1.06 or u>1.06 or u>ulim: continue
                v=(-dx*s+dy*c-cur*(u*u-.33))/w
                if v<-1. or v>1.: continue
                h=B[sd%64,int((v+1)*47.4)]; h2=B[(sd*7+3)%64,int((v+1)*47.4)]
                ee=.72+.30*h2                        # rosoinen loppupää
                a=1.
                if u>ee: a=max(0.,1-(u-ee)*7)
                if u<-.90: a=max(0.,1-(-.90-u)*7*(1.2-h))
                av=abs(v)
                if av>.70+.25*h: a*=max(0.,1-(av-.70-.25*h)*5)
                kuiva=max(0.,(u+.2))*(.95-h)*.9     # kuiva sivellin loppua kohti
                a*=max(0.,1-kuiva)*al
                if a<=.01: continue
                t=.87+.25*h
                im[j,i,0]=im[j,i,0]*(1-a)+a*r*t; im[j,i,1]=im[j,i,1]*(1-a)+a*g*t; im[j,i,2]=im[j,i,2]*(1-a)+a*b*t
                hg[j,i]=hg[j,i]*(1-.8*a)+a*imp*(.35+h*(.9-.25*u))
def kangas(H,W,s=1.):
    y,x=np.mgrid[0:H,0:W]/s; k=.5+.25*np.sin(x*2.1+.6*np.sin(y*.9))+.25*np.sin(y*2.1+.6*np.sin(x*.8)); n=cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),1.1*s); return (k*.7+.3*(n-n.min())/np.ptp(n)).astype(np.float32)
def viimeistele(im,hg,kan,s=1.):
    h=hg+.16*kan*np.clip(1.1-hg,.15,1); h=cv2.GaussianBlur(h,(0,0),.7*s); gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)
    l=(gx*.62+gy*.78)*.20; o=im*(1+np.clip(l,-.30,.34))[...,None]+np.clip(l-.13,0,.3)[...,None]*.35
    return (np.clip(o,0,1)*255).astype(np.uint8)
def hx(c): return np.array([int(c[i:i+2],16)/255 for i in(1,3,5)])
