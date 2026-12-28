"""Vedon muoto alueittain: pituus ja leveys promilleina kuvan leveydestä (autokorrelaatio vedon suuntaan ja poikki), yhtenäisyys 0-1, voima (L)."""
import cv2,numpy as np
AL=[('heina kaukana (G-K Poika ja varis)','01',(.45,.05,.95,.33)),('heina lahella (G-K Poika ja varis)','01',(.1,.80,.9,1)),('ruohot vedessa (G-K Lehma)','03',(.62,.60,1,.95)),('ruovikko (von Wright?)','10',(.05,.62,.38,.85)),
('vesi kaukana (Edelfelt 84)','04',(.62,.36,.95,.52)),('vesi lahella (Edelfelt 84)','04',(.45,.64,.98,.80)),('vesi tumma (Soldan-B)','08',(.62,.78,1,1)),('vesi (Edelfelt 79)','05',(.02,.72,.42,1)),
('taivas (Edelfelt 84)','04',(.05,.02,.9,.20)),('pilvet (G-K Lehma)','03',(.35,.02,.95,.28)),('runko (Jarnefelt)','09',(.02,.15,.11,.80)),('runko 2 (Jarnefelt)','09',(.49,.45,.58,.85)),
('lehvisto (10)','10',(.50,.08,.95,.60)),('kivi (Halonen)','00',(.15,.72,.85,.98)),('kivi (Edelfelt 84)','04',(.75,.81,.97,.95)),('kallio (Soldan-B)','08',(.12,.52,.60,.80)),('paita (Halonen)','00',(.48,.28,.84,.52)),('paita (Halonen 92)','11',(.15,.62,.55,.80)),('iho (Schjerfbeck)','07',(.28,.45,.72,.80)),('iho selka (Edelfelt 84)','04',(.14,.42,.28,.56))]
def mitta(im,W):
    k=1200/W; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); L=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB)[...,0]; h=L-cv2.GaussianBlur(L,(0,0),14); gx,gy=cv2.Sobel(L,5,1,0),cv2.Sobel(L,5,0,1); J=[cv2.GaussianBlur(x,(0,0),8) for x in (gx*gx,gy*gy,gx*gy)]; th=.5*np.arctan2(2*J[2],J[0]-J[1])+np.pi/2; co=np.sqrt((J[0]-J[1])**2+4*J[2]**2)/(J[0]+J[1]+1e-6)
    r=np.random.default_rng(1); H,W2=L.shape; P=[]; s=32
    if H<2*s+4 or W2<2*s+4: s=min(H,W2)//2-3
    n=300; ys,xs=r.integers(s,H-s,n),r.integers(s,W2-s,n); T=np.arange(0,25); AC=np.zeros((2,25)); 
    Y,X=np.mgrid[-14:15:2,-14:15:2]
    for y,x in zip(ys,xs):
        a=th[y,x]; c,q=np.cos(a),np.sin(a); b=cv2.remap(h,(x+X).astype(np.float32),(y+Y).astype(np.float32),1,borderMode=2)
        for m,(dx,dy) in enumerate(((c,q),(-q,c))):
            for t in T: AC[m,t]+=(b*cv2.remap(h,(x+X+t*dx).astype(np.float32),(y+Y+t*dy).astype(np.float32),1,borderMode=2)).mean()
    AC/=AC[:,:1]; f=lambda v: next((t-1+(v[t-1]-.4)/(v[t-1]-v[t]+1e-6) for t in range(1,25) if v[t]<.4),24); a,b=f(AC[0])*2/1.2,f(AC[1])*2/1.2
    ang=np.degrees(.5*np.angle(np.mean(np.exp(2j*th)*co)))%180; return a,b,float(co.mean()),float(h.std()),ang
if __name__=='__main__':
    A=[]
    for ni,f,(x0,y0,x1,y1) in AL:
        im=cv2.imread(f'build/osa2/viitteet/{f}.jpg'); H,W=im.shape[:2]; c=im[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]; m=mitta(c,W); print(f'{ni:38s} pituus {m[0]:5.1f} leveys {m[1]:4.1f} suhde {m[0]/m[1]:4.1f} yhten {m[2]:.2f} voima {m[3]:4.1f} suunta {m[4]:3.0f}'); k=min(500/c.shape[1],330/c.shape[0],2.6); c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); o=np.full((370,510,3),20,np.uint8); o[34:34+c.shape[0],:c.shape[1]]=c; cv2.putText(o,ni,(4,24),0,.62,(255,255,255),1); A.append(o)
    cv2.imwrite('build/osa2/alueet.jpg',np.vstack([np.hstack(A[i:i+5]) for i in range(0,20,5)]))
    for ni,o,i,(x0,y0,x1,y1) in (('OMA vanha heina','eU',68,(0,.6,.35,.95)),('OMA uusi heina','jO',30,(.55,.55,1,.95)),('OMA vanha vesi','ec',230,(.4,.45,.95,.9)),('OMA uusi vesi','je',40,(.4,.45,.95,.9)),('OMA uusi runko','jB',160,(.10,.1,.18,.8)),('OMA uusi lehdet','jB',160,(.2,.8,.7,1)),('OMA taivas','je',40,(.05,.02,.6,.2))):
        im=cv2.imread(f'build/osa2/{"vk0" if o[0]=="e" else "vk"}/{o}/{i:05d}.jpg')
        if im is None: continue
        H,W=im.shape[:2]; m=mitta(im[int(y0*H):int(y1*H),int(x0*W):int(x1*W)],W); print(f'{ni:38s} pituus {m[0]:5.1f} leveys {m[1]:4.1f} suhde {m[0]/m[1]:4.1f} yhten {m[2]:.2f} voima {m[3]:4.1f} suunta {m[4]:3.0f}')
