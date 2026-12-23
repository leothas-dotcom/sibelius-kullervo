import numpy as np, ctypes as ct, pickle, cv2, os
from h import *
import h as HM
W,H=1280,720
lib.pC.restype=lib.pD.restype=lib.pFL.restype=ct.c_void_p
for f in ("ground","canopy"): getattr(lib,f).restype=ct.c_float
cf=ct.c_float
def hae(p,q=True):
    o=Hahmo.__new__(Hahmo);d,I=pickle.load(open('/home/claude/e/h.pkl','rb'));o.__dict__.update(d);HM.ILM.update(I);return o
def kohina(seed,b,n=1024):
    r=np.random.default_rng(seed);f=np.fft.fftfreq(n)*n;k=np.hypot(*np.meshgrid(f,f));k[0,0]=1
    a=np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*k**-b*(k>3)).real;a=(a-a.mean())/a.std()
    rk=a.ravel().argsort().argsort().reshape(n,n)/(n*n);return f32(.5*rk+.5*np.clip(.5+a*.19,0,1))
def alusta():
    c='/home/claude/e/maa.npz'
    if not os.path.exists(c):
        D0=d=np.load(K.JUURI/'build/elokuva/maasto/koli.npz');z=d['z'][::-1,:];z=np.where(z<.3,0,z)   # x nousee pohjoiseen; y laskee lanteen->ita eli Z=-y nousee
        n1=kohina(3,1.35)
        n=1024;S=512.;r=np.random.default_rng(7);h=np.zeros((n,n),np.float32);la=np.zeros((n,n),np.float32);g=n*S/n
        cs=3.9;m=int(S/cs);yy,xx=np.mgrid[-11:12,-11:12]
        for i in range(m):
            for j in range(m):
                x=(i+r.random()*.95)*S/m*n/S;y=(j+r.random()*.95)*S/m*n/S;bi=r.random()<.22+.35*(n1[int(x)%n,int(y)%n]>.62);he=r.uniform(7,17)*(.75+.5*n1[int(x*1.7)%n,int(y*1.7)%n]);
                if r.random()<.10: continue
                xi,yi=int(x),int(y);dx=xx+xi-x;dy=yy+yi-y;d=np.hypot(dx,dy)*.5
                if bi: rad=he*.17+.4;q=he*np.sqrt(np.clip(1-(d/rad)**2,0,1))**.9*(.66+.42*r.random(d.shape))*.95;q[d>rad]=0
                else: rad=he*.155+.5;an=np.arctan2(dy,dx);q=he*np.clip(1-d/rad*(1+.22*np.sin(an*5+i)),0,1)**.92*(.9+.2*r.random(d.shape));
                I=(xx+xi)%n;J=(yy+yi)%n;b=q>h[I,J];h[I[b],J[b]]=q[b];la[I[b],J[b]]=bi*r.uniform(.5,1)
        np.savez(c,z=f32(z),n1=n1,h=h,la=la,x0=D0['x'][-1],z0=-D0['y'][0])
    d=np.load(c);G=[d['z'],d['n1']];nx,nz=G[0].shape
    lib.init(W,H,fp(G[0]),nx,nz,cf(float(d['x0'])),cf(float(d['z0'])),cf(10.),fp(G[1]))
    hh=[d['h']];la=[d['la']]
    for m in range(5):
        a=hh[-1];b=la[-1];q=np.stack([a[::2,::2],a[1::2,::2],a[::2,1::2],a[1::2,1::2]]);w=q+.01;hh.append(f32(.55*q.mean(0)+.45*q.max(0)));q2=np.stack([b[::2,::2],b[1::2,::2],b[::2,1::2],b[1::2,1::2]]);la.append(f32((q2*w).sum(0)/w.sum(0)))
    return dict(G=G,hh=hh,la=la)
M=alusta();KEEP={}
_px=np.ctypeslib.as_array((cf*(W*H*3)).from_address(lib.pC())).reshape(H,W,3);DEP=np.ctypeslib.as_array((cf*(W*H)).from_address(lib.pD())).reshape(H,W);FLA=np.ctypeslib.as_array((ct.c_ubyte*(W*H)).from_address(lib.pFL())).reshape(H,W);PX=_px
ORDER="sun3 sunc3 zen3 hrz3 glow3 amb3 glowk sund fogd mistd mistk misty snow ice autumn ripple cloud cloudk cloudc3 ct moon3 moonr mooni halo aur aurt aurc3 treeh wet time starfade suoni puulumi kayra vaski vdir".split()
def u(*a): a=np.array(a,float);return a/np.linalg.norm(a)
def suunta(az,el): return np.array([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)])   # az samassa kulmassa kuin kameran yaw
BASE=dict(sun=suunta(0,.2),sunc=[1,1,1],zen=[.1,.2,.4],hrz=[.5,.5,.5],glow=[0,0,0],amb=[.2,.25,.3],glowk=6,sund=0,fogd=.0001,mistd=0,mistk=.08,misty=0,snow=0,ice=0,autumn=0,ripple=.35,cloud=0,cloudk=.35,cloudc=[.5,.5,.5],ct=0,moon=suunta(0,.4),moonr=.03,mooni=0,halo=0,aur=0,aurt=0,aurc=[.1,1,.45],treeh=1,wet=0,time=0,starfade=0,suoni=0,puulumi=0,kayra=0,vaski=0,vdir=0)
def par(p):
    v=[]
    for k in ORDER:
        q=p[k[:-1]] if k[-1]=='3' else p[k];v+=list(np.atleast_1d(q))
    lib.params(fp(f32(v)))
def puuvalo(sun):
    hs=np.hypot(sun[0],sun[2])+1e-6;S=[]
    for m,h in enumerate(M['hh']):
        c=.5*2**m;gx=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*c)*.55;gz=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*c)*.55
        n=1/np.sqrt(1+gx**2+gz**2);S.append(f32(np.clip((-gx*sun[0]+sun[1]*.8+.12-gz*sun[2])*n,0,1)**1.2*(.3+.7*np.clip(h/9,0,1))+.02))
    KEEP['S']=S
    for m in range(len(S)): lib.trees(m,S[m].shape[0],fp(M['hh'][m]),fp(S[m]),fp(M['la'][m]))
ground=lambda x,z:lib.ground(cf(x),cf(z))
canopy=lambda x,z:lib.canopy(cf(x),cf(z))
def kamera(pos,look=None,yaw=None,tp=None,f=1100):
    if look is not None:
        d=np.asarray(look,float)-pos;yaw=np.arctan2(d[0],d[2]);tp=d[1]/np.hypot(d[0],d[2])
    lib.cam(cf(pos[0]),cf(pos[1]),cf(pos[2]),cf(yaw),cf(tp),cf(f));return yaw
def piirra_hahmo(h,p,op=1.,rim=1.2,refl=False,shad=None,hair=1.,hw=2):
    hs,n=h.hius(hair);sun=np.asarray(p['sun']);c0=f32(h.P2[h.ix['spine03']]);a=u(*np.cross([0,1,0.01],sun));b=np.cross(sun,a);a,b=f32(a),f32(b)
    if refl: lib.mesh(fp(h.out),fp(h.outn),fp(h.alb),fp(h.V),h.nv,fp(h.T),h.nt,fp(hs),fp(h.hc),n//4,h.npt,None,None,None,cf(rim),1,cf(op),cf(hw))
    if shad is not None:
        lib.gshadow(fp(h.out),h.nv,fp(h.T),h.nt,cf(shad),fp(f32([.02,1,.02])),cf(.42*op),cf(7))
        if sun[1]>.04 and max(p['sunc'])>.1: lib.gshadow(fp(h.out),h.nv,fp(h.T),h.nt,cf(shad),fp(f32(sun)),cf(.55*op),cf(2))
    lib.shadowmap(fp(h.out),h.nv,fp(h.T),h.nt,fp(c0),fp(a),fp(b))
    lib.mesh(fp(h.out),fp(h.outn),fp(h.alb),fp(h.V),h.nv,fp(h.T),h.nt,fp(hs),fp(h.hc),n,h.npt,fp(c0),fp(a),fp(b),cf(rim),0,cf(op),cf(hw))
def valot(L):
    a=f32(L).reshape(-1,7) if len(L) else f32(np.zeros((1,7)));KEEP['L']=a;lib.lights(fp(a),len(L))
def pohjat(P): a=f32(P).reshape(-1,5) if len(P) else f32(np.zeros((1,5)));KEEP['P']=a;lib.pads(fp(a),len(P))
OUT=np.zeros((H,W,3),np.uint8)
def jalki(expo=1.,bloom=.25,sat=1.,tint=(1,1,1),vig=.35,grain=.03,fade=0.,fcol=(0,0,0)):
    lib.post(fp(OUT),cf(expo),cf(bloom),cf(sat),fp(f32(tint)),cf(vig),cf(grain),cf(fade),fp(f32(fcol)));return OUT
