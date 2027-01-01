# -*- coding: utf-8 -*-
"""Nopeita luonnoskuvia kuvakäsikirjoitukseen ilman Blenderiä, sekunneissa: valmiin elokuvan ruutu pohjana tai kokonaan piirretty kuva, 1280x640, RGB 0..1. Ei maalauspintaa: se on II osan tyyli.
Ajo juuresta: .venv/Scripts/python.exe elokuva/luonnoskuva.py koe.jpg  (yömetsä, lamppu ja hän eri asennoissa)
hahmo(tallenne, hetki, kulma) = Kullervo oikeana kehona missä tahansa liiketallenteen asennossa, RGBA. Esim. 104_35@3 kävelee, 35_17@.6 juoksee, 23_03@2.6 polvillaan, 144_32@1.16 kädet levällään, 77_06@6.9 kumartunut, 82_05@20 istuu maassa. Luettelo: build/elokuva/liike/cmu_index.txt
ruutu(t) = kuva videosta sekunnilta t; lamppu, keila, hehku = valot; kuusi, metsa, tahdet, halkeama, liuku, kohina = maisema; paalle = liitä hahmo; taso = kuva (ilmoitus, valokuva) neljään nurkkaan."""
import os,subprocess,math,sys
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1280,640; VIDEO='runs/elokuva_v7/Kullervo_4K.mp4'; TMP='build/kuvakasis'; os.makedirs(TMP,exist_ok=True)
FO='C:/Windows/Fonts/'; fo=lambda n,k:ImageFont.truetype(FO+n,k)
def ruutu(t):
    p=f'{TMP}/{float(t):.2f}.jpg'
    if not os.path.exists(p): subprocess.run(['ffmpeg','-v','error','-nostdin','-ss',str(t),'-i',VIDEO,'-frames:v','1','-vf',f'scale={W}:{H}','-q:v','2','-y',p],check=True)
    return cv2.imread(p)[...,::-1].astype(np.float32)/255
def sek(s): m,x=s.split(':'); return int(m)*60+float(x)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def kohina(k,siemen=1,okt=4,h=H,w=W):
    r=np.random.default_rng(siemen); o=np.zeros((h,w),np.float32); a=1.; s=0
    for i in range(okt):
        n=r.random((max(2,int(h/k*2**i)+2),max(2,int(w/k*2**i)+2)),np.float32); o+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); s+=a; a*=.5
    return o/s
def liuku(*v):
    """pystyliuku: (kohta 0..1, (r,g,b)) ..."""
    p=[a for a,_ in v]; c=np.array([b for _,b in v],np.float32)/255; y=np.linspace(0,1,H); return np.repeat(np.stack([np.interp(y,p,c[:,i]) for i in range(3)],-1)[:,None],W,1).astype(np.float32)
def hehku(im,x,y,r,vari,s=1.):
    g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r))[...,None]; return im+g*np.array(vari,np.float32)/255*s
def lamppu(im,x,y,koko=5,vari=(255,214,130),s=1.):
    for r,a in((koko,1.9),(koko*3.2,.55),(koko*11,.22),(koko*30,.08)): im=hehku(im,x,y,r,vari,a*s)
    return im
def keila(im,x,y,kulma,leveys,pituus,vari=(205,220,255),s=.5):
    dx,dy=xx-x,yy-y; r=np.hypot(dx,dy)+1e-3; a=np.angle(np.exp(1j*(np.arctan2(dy,dx)-kulma))); g=np.exp(-(a/leveys)**2)*np.exp(-r/pituus)*np.clip(r/12,0,1); return im+g[...,None]*np.array(vari,np.float32)/255*s
def paalle(im,rgba,x,y,ank='ala',voima=1.,vari=None,sumu=0,tumma=None):
    """liitä RGBA; x = keskikohta, y = alareuna (ank ala) tai keskikohta"""
    q=rgba if isinstance(rgba,np.ndarray) else np.asarray(rgba); h,w=q.shape[:2]; x0=int(x-w/2); y0=int(y-h if ank=='ala' else y-h/2)
    a0,b0=max(0,x0),max(0,y0); a1,b1=min(W,x0+w),min(H,y0+h)
    if a1<=a0 or b1<=b0: return im
    s=q[b0-y0:b1-y0,a0-x0:a1-x0].astype(np.float32)/255; c,a=s[...,:3],s[...,3:]*voima
    if vari is not None: c=np.broadcast_to(np.array(vari,np.float32)/255,c.shape)
    if tumma is not None: c=c*np.array(tumma,np.float32)
    if sumu: pass
    o=im.copy(); o[b0:b1,a0:a1]=o[b0:b1,a0:a1]*(1-a)+c*a; return o
def skaalaa(q,h=None,k=None):
    k=k or h/q.shape[0]; return cv2.resize(q,(max(1,int(q.shape[1]*k)),max(1,int(q.shape[0]*k))),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
def leikkaa(q):
    a=q[...,3]>8; r=np.flatnonzero(a.any(1)); s=np.flatnonzero(a.any(0)); return q[r[0]:r[-1]+1,s[0]:s[-1]+1]
def kuusi(h,siemen=1,vari=(14,20,28),lumi=None,harva=0.):
    """yksi kuusi RGBA: oksakerrokset, halutessa lumi"""
    u=3; HH=int(h*u); WW=int(HH*.52); im=Image.new('RGBA',(WW,HH),(0,0,0,0)); d=ImageDraw.Draw(im); r=np.random.default_rng(siemen); c=WW/2; d.rectangle([c-HH*.008,HH*.3,c+HH*.008,HH],fill=(*[int(v*.8) for v in vari],255))
    n=int(15+h/40); 
    for i in range(n):
        f=(i+.5)/n; y=HH*(.03+.93*f); lv=WW*.49*(f**.86)*r.uniform(.78,1.06)
        for q in(-1,1):
            L=lv*r.uniform(.8,1.08); dr=HH*(.030+.045*f); pts=[(c,y-HH*.035)]; k=7
            for j in range(1,k+1): pts.append((c+q*L*j/k,y+dr*(j/k)**1.3*1.1+r.normal(0,HH*.004)))
            for j in range(k,0,-1): pts.append((c+q*L*(j-.5)/k,y+dr*(j/k)**1.3+HH*(.018+.020*r.random())))
            d.polygon(pts,fill=(*[int(np.clip(v*r.uniform(.8,1.2),0,255)) for v in vari],255))
            if lumi and r.random()>harva:
                e=[(px,py-HH*.004) for px,py in pts[:k+1]]+[(px,py+HH*(.010+.012*r.random())) for px,py in pts[k:0:-1]]; d.polygon(e,fill=(*[int(np.clip(v*r.uniform(.86,1.04),0,255)) for v in lumi],255))
    return np.asarray(im.resize((WW//u,HH//u),Image.LANCZOS))
def metsa(im,y,h,n,vari,siemen=1,lumi=None,hajonta=.35,x0=-40,x1=W+40,usva=None):
    r=np.random.default_rng(siemen); K=[kuusi(h,siemen*10+i,vari,lumi) for i in range(5)]
    for x in np.sort(r.uniform(x0,x1,n)): im=paalle(im,skaalaa(K[r.integers(5)],k=1+hajonta*r.uniform(-1,1)),x,y+r.uniform(-4,6))
    return im
def tahdet(im,n=500,siemen=2,y1=.6,s=1.):
    r=np.random.default_rng(siemen); o=im.copy()
    for _ in range(n):
        x,y,b=int(r.uniform(0,W)),int(r.uniform(0,H*y1)),r.random()**3; o[y,x]+=b*.9*s
        if b>.55: o=hehku(o,x,y,1.3,(210,225,255),b*.5*s)
    return o
def viimeistele(im,rae=.012,vin=.28,siemen=5):
    o=np.clip(im,0,1); o=o+.06*cv2.GaussianBlur(np.clip(o-.55,0,1),(0,0),18); v=1-vin*(((xx/W-.5)*1.9)**2+((yy/H-.5)*1.7)**2)*.5; o=o*v[...,None]
    return np.clip(o+np.random.default_rng(siemen).normal(0,rae,(H,W,1)),0,1)
def tallenna(im,p): cv2.imwrite(p,(np.clip(im,0,1)*255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
def pil(im): return Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8))
def npf(p): return np.asarray(p.convert('RGB')).astype(np.float32)/255
def taso(im,kuva,nurkat,voima=1.,kirkkaus=1.,sumu=0.):
    """kuva (RGB 0..1) neljään nurkkaan: vasen ylä, oikea ylä, oikea ala, vasen ala"""
    h,w=kuva.shape[:2]; M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(nurkat)); q=cv2.warpPerspective(np.clip(kuva,0,1).astype(np.float32),M,(W,H),flags=cv2.INTER_AREA); m=cv2.warpPerspective(np.ones((h,w),np.float32),M,(W,H),flags=cv2.INTER_AREA)
    if sumu: q,m=cv2.GaussianBlur(q,(0,0),sumu),cv2.GaussianBlur(m,(0,0),sumu)
    return im*(1-m[...,None]*voima)+q*np.array(kirkkaus,np.float32)*voima
def halkeama(im,x,y,n=9,pit=260,vari=(190,225,255),siemen=3,s=.8,lev=2):
    r=np.random.default_rng(siemen); m=np.zeros((H,W),np.uint8)
    for i in range(n):
        a=2*math.pi*i/n+r.normal(0,.2); px,py=float(x),float(y)
        for k in range(int(r.uniform(7,16))):
            L=pit/10*r.uniform(.6,1.4); a+=r.normal(0,.28); qx,qy=px+L*math.cos(a),py+L*math.sin(a)*.6; cv2.line(m,(int(px),int(py)),(int(qx),int(qy)),255,max(1,int(lev-(k>6))),cv2.LINE_AA)
            if r.random()<.25: b=a+r.choice([-1,1])*r.uniform(.5,1.1); cv2.line(m,(int(px),int(py)),(int(px+L*1.3*math.cos(b)),int(py+L*.8*math.sin(b))),200,1,cv2.LINE_AA)
            px,py=qx,qy
    g=(m/255.+.5*cv2.GaussianBlur(m,(0,0),5)/255.)[...,None]; return im+g*np.array(vari,np.float32)/255*s
S=None
def _keho():
    """oikea vaatteinen keho: build/elokuva/asennot/keho/keho.pkl (elokuva/sovitus.py)"""
    global S,M,AS,K,C,D,luut
    if S is None:
        sys.path.insert(0,'elokuva'); import sovitus; S=sovitus; S._lataa(); M,AS,K,C,D,luut=S.M,S.AS,S.K,S.C,S.D,S.luut
def esitys(nimi,t,istuin=None):
    import types; _keho()
    tt=np.linspace(t-.2,t+.2,7) if t>.25 else np.linspace(0,.4,7); o=types.SimpleNamespace(t=tt,t0=tt[0],t1=tt[-1])
    if istuin is not None: return AS.istuva(o,S.hahmo,nimi,[(tt[0],tt[0]),(tt[-1],tt[-1])],(0,0),0.0,istuin,0.0,kohta=t),3
    return M.Esitys(luut,nimi,[(tt[0],tt[0]),(tt[-1],tt[-1])],tt,lukitse=False),(3 if t>.25 else 0)
def hahmo(nimi,t,kulma=0.,ylos=.06,h=700,valo=(-.5,-.6,.6),vari=1.0,reuna=None,sumu=(0,0,0),varit=None,hius=True,istuin=None,tuuli=0.,lapsi=False,etaisyys=6.,siemen=1):
    """kulma: 0 = edestä, pi = takaa, pi/2 = sivulta. Palauttaa RGBA (uint8, RGB-järjestys), jalat kuvan alareunassa."""
    e,i=esitys(nimi,t,istuin); R,T=S.matriisit(e); P={k:v[i] for k,v in e.P().items()}
    V=dict(keho=(214,168,138),neule=(38,92,132),housut=(44,44,52),kengat=(140,66,38)); V.update(varit or {})
    c=C@((P["foot.L"]+P["foot.R"])/2)+np.array([0,0,.9]); f=e.G["spine05"][i]@np.array([0,0,1.]); k0=math.atan2(f[0],f[2])
    d=np.array([math.sin(k0+kulma),-math.cos(k0+kulma),ylos]); d/=np.linalg.norm(d); kam=c+etaisyys*d; ff=-d; s=np.cross(ff,[0,0,1.]); s/=np.linalg.norm(s); y=np.cross(s,ff)
    u=3; HH=h*u; mitta=HH/2.25; W=int(HH*1.15); mm=mitta*etaisyys
    kuvaan=lambda q:np.stack([((q-kam)@s)/((q-kam)@ff)*mm+W/2,HH*.475-((q-kam)@y)/((q-kam)@ff)*mm],-1)
    X,A,Z=[],[],[]
    for laji,v,j,w,F in D["verkot"]:
        p=np.einsum("nk,nkab,nb->na",w,R[i][j],v)+np.einsum("nk,nka->na",w,T[i][j])
        ok=(np.linalg.norm(p[F]-p[np.roll(F,1,1)],axis=2).max(1)<.20)&(w.sum(1)>.5)[F].all(1); F=F[ok]
        X.append(p[F]); A.append(np.tile(np.array(V[laji],float),(len(F),1)))
    X,A=np.concatenate(X),np.concatenate(A); n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; n*=np.sign(-(n@ff))[:,None]
    L=valo[0]*s+valo[1]*-ff*-1+valo[2]*y; L/=np.linalg.norm(L); va=.30+.70*np.clip(n@L,0,1); 
    vr=np.clip(A*va[:,None]*vari,0,255)
    if reuna is not None:
        rr=np.clip(1-(n@-ff),0,1)**2.2*np.clip(n@(valo[0]*s+valo[2]*y),0,1); vr=np.clip(vr+rr[:,None]*np.array(reuna,float),0,255)
    im=np.zeros((HH,W,3),np.uint8); m=np.zeros((HH,W),np.uint8); q=kuvaan(X.reshape(-1,3)).reshape(-1,3,2); z=((X-kam)@ff).mean(1)
    for a in np.argsort(-z):
        t_=(q[a]*8).astype(np.int32); cv2.fillConvexPoly(im,t_,vr[a].tolist(),8,3); cv2.fillConvexPoly(m,t_,255,8,3)
    if hius:
        rng=np.random.default_rng(siemen); hp=C@P["head"]; G=e.G["head"][i]; yl=C@(G@np.array([0,1.,0])); et=C@(G@np.array([0,0,1.])); si=np.cross(yl,et); kesk=hp+yl*.115+et*.012; HV=np.array(V.get('hius',(206,164,92)),float)*vari
        suort=[]
        for _ in range(620):
            a=rng.uniform(0,2*math.pi); b=rng.uniform(.0,1.25); o=(math.cos(b)*yl+math.sin(b)*(math.cos(a)*et+math.sin(a)*si)); 
            etu=(o@et)>.52 and b>.55
            if etu: continue
            p0=kesk+o*np.array(.108); pit=rng.uniform(.10,.19)*(1.1 if (o@et)<0 else .85); al=np.array([0,0,-1.]); pts=[p0]; v=o*.55+al*.2+tuuli*s
            for _k in range(7): v=v*.72+al*.42+tuuli*s*.5+rng.normal(0,.05,3); r=pts[-1]+v/np.linalg.norm(v)*pit/7; dd=r-kesk; l=np.linalg.norm(dd); r=kesk+dd/l*max(l,.112); pts.append(r)
            suort.append(((np.mean(pts,0)-kam)@ff,np.array(pts),np.clip(HV*rng.uniform(.55,1.15)*(.55+.45*max(0,o@L)),0,255)))
        zh=((kesk-kam)@ff); kasvot=(et@-ff)>.15
        for zz,pts,cv in sorted(suort,key=lambda r:-r[0]):
            uu=(kuvaan(pts)*8).astype(np.int32)[:,None]; w_=max(2,int(.011*mitta)); cv2.polylines(im,[uu],False,cv.tolist(),w_,8,3); cv2.polylines(m,[uu],False,255,w_,8,3)
    im=cv2.resize(im,(W//u,h),interpolation=cv2.INTER_AREA).astype(float); a=cv2.resize(m,(W//u,h),interpolation=cv2.INTER_AREA).astype(float)/255; im=np.where(a[...,None]>.01,im/np.maximum(a[...,None],.01),0)
    return np.dstack([np.clip(im,0,255),a*255]).astype(np.uint8)
if __name__=='__main__':
    im=liuku((0,(10,16,36)),(.45,(24,40,78)),(.62,(52,78,120)),(.63,(40,58,92)),(1,(16,24,44))); im=tahdet(im,400); im=metsa(im,410,130,40,(20,30,48),3); im=metsa(im,450,230,14,(11,17,28),5)
    sn=(np.array([70,92,140],np.float32)/255)*(.62+.5*kohina(160,4)[...,None]); raja=440+10*(kohina(300,9)-.5); im=np.where((yy>raja)[...,None],sn*(.95-.45*np.clip((yy-430)/210,0,1)[...,None]),im); im=lamppu(im,930,470,4)
    for i,(n,t,k) in enumerate((('104_35',3.,math.pi),('35_17',.6,1.57),('144_32',1.16,0.),('23_03',2.6,1.4))): im=paalle(im,skaalaa(leikkaa(hahmo(n,t,k,h=500,vari=.55)),k=.52),160+i*230,600)
    tallenna(viimeistele(im),sys.argv[1])
