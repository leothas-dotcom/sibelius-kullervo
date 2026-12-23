# Blender-alun kuviin musiikin mukaan elävät valot: syaanit suonet = jouset, kultaiset käyrät = jouset/basso
from s import *
def eloon(im,t,gold=False):
    x=im.astype(np.float32);r,g,b=x[...,0],x[...,1],x[...,2];k=taso(t);a=lyonti(t);J_=aani('jouset',t)
    m=np.minimum(g,b)-r;m=np.clip((m-5)/30,0,1)*np.clip((np.maximum(g,b)-60)/60,0,1)*np.clip((g-.80*b)/(.12*b+1),0,1)
    m=cv2.GaussianBlur(m,(0,0),1.0)
    s=.05+1.35*J_*(.25+1.1*k)+2.2*a*min(1,J_+.2)
    if gold: 
        mg=np.clip((r-b-25)/50,0,1)*np.clip((r-50)/60,0,1);m=np.maximum(m,cv2.GaussianBlur(mg,(0,0),1.))
        s=.22+1.15*k+1.7*a+.7*aani('puu',t)
    if gold: y=x*(1-m[...,None])+x*m[...,None]*np.clip(s,.2,2.3)
    else:
        q=lambda z:cv2.resize(cv2.GaussianBlur(cv2.resize(z,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),5),(x.shape[1],x.shape[0]))
        md=np.clip(cv2.dilate(m,np.ones((5,5)))*1.2,0,1);bg=q(x*(1-md)[...,None])/(q(1-md)[...,None]+.02);y=(bg+(x-bg)*np.clip(s,0,2.2))*md[...,None]+x*(1-md[...,None])
        y*=(.70+.44*k+.24*a)
    gl=cv2.resize(cv2.GaussianBlur(cv2.resize(x*m[...,None],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),6),(x.shape[1],x.shape[0]));y=y+gl*max(0,s-.35)*(2.6 if not gold else 1.6)
    z=1+.016*a+.02*k;h,w=y.shape[:2];y=np.where(y>200,200+55*(1-np.exp(-(y-200)/55)),y)
    y=cv2.warpAffine(y.astype(np.float32),np.float32([[z,0,w/2*(1-z)],[0,z,h/2*(1-z)]]),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return np.clip(y,0,255).astype(np.uint8)
if __name__=='__main__':
    R=[]
    for n,t,g in (('6',4.6,1),('6',7.25,1),('26',30.2,0),('26',30.62,0),('40',43.2,0),('40',47.3,0)):
        im=cv2.imread(f'v{n}.png')[:,:,::-1];o=eloon(im,t,bool(g))[:,:,::-1].copy();cv2.putText(o,str(t),(8,24),0,.8,(255,255,255),1);R.append(o)
    cv2.imwrite('p.jpg',np.vstack([np.hstack(R[i:i+2]) for i in (0,2,4)]))
