from s import *
ZS=-1080.
FT="Cormorant Garamond"
# 3 --- juoksu harjulla
def juoksu(clip,T,z=-1900.,x0=-340.,jako=2,**k):
    xs,h,pd=harju(x0-20,x0+130,z);E=askelin(clip,T,jako,askelia=2,**k);y=np.interp(x0+E.L[:,2],xs,h);y=LK.gauss(y,5);return pd,E,y
# 4 --- parven mukana metsän yllä
# 5 --- huippu: aurinko ja tanssi
HU=(15.,251.5,-1965.)
PH=[(15,-1965,251.5,5,16)]
@otos(57+7/24,72.2)
def _(T):
    pohjat(PH);p=P(AAMU,sun=suunta(-.15,.085),glow=[1.6,.8,.3]);valmis(p);E=esitys("05_10",[(57.3,.5),(61.0,2.35),(63.6,3.2),(66.0,4.75),(72.2,6.6)],T)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,HU,np.pi+.4);hx=H1.P2[0];a=np.pi-.75+1.15*u;r=5.2+3.8*u;c=hx+[np.sin(a)*r,-.35+1.7*u,np.cos(a)*r]
        def en(): linnut(t,lambda s:np.array([15+25*np.sin(s*.33),268+5*np.sin(s*.7),-1965+70+22*np.cos(s*.33)]),220,24,1.5,0,np.array([.03,.02,.02]),refl=False)
        return tarina(p,t,c,hx+[0,.35+.25*u,0],f=900,hahmot=[(H1,HU[1],1.)],ennen=en,expo=.74+.12*mu('taso',t),bloom=.36,rim=2.)
    return f
# 6 --- silta: valo viilenee
@otos(72.2,88.95)
def _(T):
    xs,h,pd=harju(-140,90,-1965.);pohjat(pd);valmis(AAMU);E=askelin("08_01",T);y=LK.gauss(np.interp(-90+E.L[:,2],xs,h),6)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);p=P(mixp(AAMU,PILVI,sm(.05,.95,u)),wet=60);H1.aseta(E,i,(-90,y[i],-1965),np.pi/2);hx=H1.P2[0]
        c=np.array([hx[0]+5.5-7.5*u,hx[1]+.1+.9*u,-1965-6.2-2.2*u]);c[1]=max(c[1],ground(c[0],c[2])+1.)
        def en(): linnut(t,lambda s:np.array([hx[0]+60+9*(s-72),hx[1]+22+2.2*(s-72),-1965+130]),110,26,1.5,0,np.array([.04,.035,.045]),refl=False,al=1-sm(.6,1,u))
        return tarina(p,t,c,hx+[1.6-1.2*u,.75,4],f=900,hahmot=[(H1,y[i],1.)],ennen=en,expo=.8,bloom=.25)
    return f
# 7 --- pysähdys: kasvot
@otos(88.95,93.6)
def _(T):
    pohjat(PH);valmis(PILVI);E=esitys("77_02",[(88.9,1),(94,5.5)],T);E.katso(np.tile([1.,1.75,4.],(E.n,1)),.8);E.katse(np.tile([1.5,1.8,6.],(E.n,1)))
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,HU,0.,ilme={'eyebrows-*-inner-up':.35});hd=H1.P2[H1.ix['head']]
        return tarina(PILVI,t,hd+[.75-.2*u,.03,1.0-.05*u],hd+[.04,.045,0],f=1500,hahmot=[(H1,HU[1],1.)],expo=.95,bloom=.2)
    return f
# 8 --- käyrätorvi: hän kutsuu, ääni lähtee renkaina
TOR=[93.6,96.4,99.2,102.0,104.6,107.0,109.3,111.2,113.0]
def renkaat(t,c,n=2600):
    A=[]
    for k,t0 in enumerate(TOR):
        d=t-t0
        if d<0 or d>9: continue
        r=3+58*d+6*d*d;a=np.linspace(0,2*np.pi,n,endpoint=False)+k;w=1+.012*np.sin(a*9+t*2);x=np.empty((n,10));x[:,0]=c[0]+np.sin(a)*r*w;x[:,2]=c[2]+np.cos(a)*r*w;x[:,1]=c[1]+1.4+np.sin(a*5+k)*r*.012-.05*r;x[:,3:6]=x[:,:3]
        x[:,6:9]=KUL*(5.*np.exp(-d*.42)*sm(0,.25,d))[()];x[:,9]=.022*np.sqrt(r);A.append(x)
    return np.concatenate(A) if A else np.zeros((0,10))
@otos(93.6,104.6)
def _(T):
    pohjat(PH);valmis(PILVI);E=esitys("49_09",[(93.2,1.0),(96.2,3.0),(99,4.2),(104.6,8.)],T);p=mixp(PILVI,YOAAMU,.35)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,HU,0.);c=np.array(HU)+[2.2-1.6*u,1.75+2.6*u,-5.5-7*u]
        return tarina(p,t,c,np.array(HU)+[0,1.0,12],f=820,hahmot=[(H1,HU[1],1.)],valo=[(renkaat(t,HU),0,True)],lights=[(HU[0],HU[1]+2.2,HU[2]+2.5,1.1,.65,.26,1.6)],expo=1.0,bloom=.35)
    return f
# 9 --- vastarannalla syttyy yksi valo ja sammuu
@otos(104.6,119.75)
def _(T):
    pohjat(PH);p0=mixp(PILVI,YOAAMU,.45);p1=P(MYRSKY,sunc=[.1,.05,.05],hrz=[.05,.04,.05],glow=[.05,.02,.02]);valmis(PILVI);E=esitys("49_09",[(104,8),(120,15)],T)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);p=mixp(p0,p1,sm(.35,1,u));H1.aseta(E,i,HU,0.);s=sm(108.9,109.5,t)*(1-sm(114.4,114.9,t))*(.85+.15*np.sin(t*21));q=np.array([-32.,3.2+.5*np.sin(t*.8),-560.])
        v=np.array([[*q,*q,*(KYL*7*s),.16],[*q,*q,*(KYL*.7*s),.9]])
        return tarina(p,t,(-60+10*u,2.6+1.2*u,-520+14*u),(0,118-10*u,-1965),f=1080,hahmot=[(H1,HU[1],1.)],valo=[(renkaat(t,HU),0,True),(v,0,True)],lights=[(*q,2*s,2.6*s,3.6*s,6.)],expo=1.0,bloom=.42)
    return f
# ---- isku: katse kääntyy häneen, vasta kun hän raivoaa
VIISI=[145.1,146.0,146.95,147.9,148.85]
def kehykset(n,t,syty,kesk,seed=0,rmin=2.2,rmax=9.,npt=150,katto=2.6):
    r=np.random.default_rng(seed);A=[]
    for k in range(n):
        a=r.uniform(0,2*np.pi);R=r.uniform(rmin,rmax)*(1+.0*k);y=r.uniform(1.0,katto);t0=syty(k,r.random())
        if t<t0: continue
        d=t-t0;e=sm(0,.07,d)*(1+2.2*np.exp(-d/.16));h=.62*(1+.35*r.random())*(.6+.12*R);w=h*.5;c=np.array(kesk)+[np.sin(a)*R,y+.04*np.sin(t*2+k),np.cos(a)*R]
        q=kehys(c,a,w,h,npt);x=np.empty((npt+1,10));x[:-1,:3]=q;x[:-1,6:9]=KYL*.55*e;x[:-1,9]=.0065*(1+R*.09)
        rc=c+np.array([np.cos(a)*(w/2-.05),h/2-.06,-np.sin(a)*(w/2-.05)]);x[-1]=[*rc,*rc,*(np.array([4.5,.18,.12])*e*(.35+.65*(np.sin(t*5+k)>-.2))),.02*(1+R*.06)];x[:,3:6]=x[:,:3];A.append(x)
    return np.concatenate(A) if A else np.zeros((0,10))
def raivo(T,k0,h=None): return esitys("13_17",[(T[0],k0),(T[-1]+.05,k0+(T[-1]-T[0])*1.0)],T)
@otos(119.75,135.9)
def _(T):
    pohjat(PH);valmis(MYRSKY);E=raivo(T,12.6)
    AI=[119.8]+[a for a,v in AK if 121<a<135.9 and v>.62];AI=AI[::max(1,len(AI)//14)]
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,HU,.2,ilme={'eyebrows-*-down':1.0,'mouth-open':.35+.5*mu('isku',t)});hx=H1.P2[0];e=env(AK,t,.25)
        a=.9-1.7*u;r=3.5-.6*np.sin(u*3);c=np.array([HU[0]+np.sin(a)*r,HU[1]+1.15+.35*u,HU[2]+np.cos(a)*r])
        k=kehykset(1+14,t,lambda k,q:AI[min(k,len(AI)-1)],HU,4,2.0,5.5)
        z=sum(sm(0,.1,t-a) for a in AI)/len(AI)
        return tarina(MYRSKY,t,c,[hx[0],HU[1]+1.12,hx[2]],f=900,hahmot=[(H1,HU[1],1.)],valo=[(k,0,False)],lights=[(HU[0]+2,HU[1]+2.4,HU[2]+2.6,.45*z,.6*z,.85*z,2.2),(HU[0]-2.4,HU[1]+1.6,HU[2]+.5,.25*z,.33*z,.48*z,2.)],expo=1.05+.25*e,bloom=.4,shake=.5*e,rim=2.2)
    return f
@otos(135.9,145.05)
def _(T):
    pohjat(PH);valmis(MYRSKY);E=raivo(T,22.)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,HU,.2);e=env(AK,t,.25);a=2.6+.8*u;r=6+9*u;c=np.array([HU[0]+np.sin(a)*r,HU[1]+1.6+3.4*u,HU[2]+np.cos(a)*r])
        k=kehykset(130,t,lambda k,q:135.9+k/130*8.8 if k>10 else 135.8,HU,9,3.4,13,90,5.)
        return tarina(MYRSKY,t,c,np.array(HU)+[0,1.3,0],f=880,hahmot=[(H1,HU[1],1.)],valo=[(k,0,False)],lights=[(HU[0]+np.sin(q)*4,HU[1]+3,HU[2]+np.cos(q)*4,.22+.4*u,.3+.5*u,.42+.7*u,3.) for q in (0,2.1,4.2)],expo=1.0+.25*e,bloom=.42,shake=.5*e,rim=2.2)
    return f
@otos(145.05,154.4)
def _(T):
    pohjat(PH);valmis(MYRSKY);E=raivo(T,30.)
    KU=[(1.9,.4,1.3,1.35),(-2.3,.7,1.2,1.1),(.6,-2.6,2.4,1.2),(2.9,2.0,.35,1.15),(-1.0,1.5,1.62,1.5)]
    def f(i,t):
        n=int(np.searchsorted(VIISI,t+.03,side='right'))-1;n=max(0,n);H1.aseta(E,i,HU,.2,ilme={'eyebrows-*-down':1.1,'mouth-open':.9});hx=H1.P2[0];d=t-VIISI[min(n,4)];x,z,y,l=KU[min(n,4)];z=0*z+KU[min(n,4)][1];e=np.exp(-max(d,0)/.22)
        q=1+(.10*d if n<4 else .42*d);c=np.array([HU[0]+x*q,HU[1]+y+(.55*d if n>=4 else 0),HU[2]+z*q])
        k=kehykset(60+70*n,t,lambda k,q:0 if k<60 else VIISI[min((k-60)//70,4)],HU,9,4.,15,80,6.)
        return tarina(MYRSKY,t,c,[hx[0],HU[1]+l,hx[2]],f=820,hahmot=[(H1,HU[1],1.)],valo=[(k,0,False)],lights=[(HU[0]+np.sin(q)*3,HU[1]+2.6,HU[2]+np.cos(q)*3,.35+e*1.1,.45+e*1.3,.6+e*1.6,2.6) for q in (0.5,2.6,4.4)],expo=.95+.5*e,bloom=.42,shake=1.2*e,rim=2.4)
    return f
# 13 --- metsästä nousee tuhansia
@otos(154.4,165.5)
def _(T):
    pohjat(PH);valmis(MYRSKY);S=Parvi(20000,1);r=np.random.default_rng(4);X=np.c_[r.uniform(-900,900,20000),np.zeros(20000),r.uniform(-1950,-1150,20000)];X[:,1]=[canopy(a,b) for a,_,b in X];t0=154.4+9*r.random(20000)**.8
    def f(i,t):
        d=np.clip(t-t0,0,99);g=X.copy();g[:,1]+=1.2*d**2.0+2*d;g[:,0]+=14*np.sin(d*.6+S.u[:,0]*6)*np.minimum(d/3,1);S.askel(g,k=20,noise=25,ns=.02,t=t)
        e=env(AK,t,.3);c=varit(20000,KYL,PUN,(S.u[:,2]<.25))*((t>t0)*(1+2.5*np.exp(-d/.3))*(.8+.8*e))[:,None]
        u=(t-154.4)/11.1;cm=(-420+260*u,60+130*u,-820-40*u);b=1.4*u
        return tarina(MYRSKY,t,cm,(0,185+70*u,-1965),f=900,valo=[(S.kuva(c*2.4,.5),.8,True)],lights=[(-250,300,-1500,.8*b,1.*b,1.5*b,260.),(300,300,-1500,.9*b,.8*b,1.1*b,260.)],expo=1.0+.2*e,bloom=.42,shake=.25*e)
    return f
@otos(165.5,180.5)
def _(T):
    pohjat(PH);valmis(MYRSKY);n=26000;S=Parvi(n,2);E=raivo(T,20.);b=BALL[:n];u4=RU[:n]
    def f(i,t):
        w=sm(165.5,173.4,t);a=u4[:,0]*6.283+t*(.40-.24*u4[:,1])+2.5*u4[:,1];R=lerp(230,62+150*u4[:,1]**1.6,w)*(.85+.3*u4[:,2]);y=250+(u4[:,1]*230-25)*(.5+.5*w)
        g=np.c_[15+np.sin(a)*R,y,-1965+np.cos(a)*R];x=sm(0,.25,t-173.6)*np.exp(-max(0,t-173.6)/2.8);g+=b*x*330;e=env(AK,t,.25)
        S.askel(g,k=14,noise=60,ns=.02,t=t,vmax=600);H1.aseta(E,i,HU,.2)
        c=varit(n,KYL,PUN,.35+.65*sm(173.4,175.2,t)*(u4[:,3]>.25))*(.55+1.1*e+aalto(n,t,1.4)*.6)[:,None]
        v=(t-165.5)/15;an=2.4+.9*v;r=30-22*sm(0,.52,v)+34*sm(.54,1,v);cm=(15+np.sin(an)*r,252.4+3*v+20*sm(.54,1,v),-1965+np.cos(an)*r);q=.55+.9*e
        return tarina(MYRSKY,t,cm,(15,254+10*sm(.5,1,v),-1965),f=760,hahmot=[(H1,HU[1],1.)],valo=[(S.kuva(c*.8,.24),.6,False)],lights=[(15+np.sin(k)*14,264,-1965+np.cos(k)*14,q*1.2,q*.6,q*.55,12.) for k in (0,2.1,4.2)],expo=.95+.25*e,bloom=.42,shake=.7*e,rim=2.2)
    return f
@otos(180.5,188.92)
def _(T):
    pd,E,y=juoksu("16_35",T);pohjat(pd);valmis(MYRSKY);n=16000;S=Parvi(n,3);u4=RU[:n];b=BALL[:n]
    def f(i,t):
        H1.aseta(E,i,(-340,y[i],-1900),np.pi/2);hx=H1.P2[0];l=u4[:,0]**1.7*170;rr=2.6+l*.30;a=u4[:,1]*6.283+t*3+l*.05
        g=np.c_[hx[0]-3-l+2,np.maximum(hx[1]-.6+l*.04,hx[1]+.8+l*.10+np.sin(a)*rr*.6*u4[:,2]**.5),hx[2]+np.cos(a)*rr*u4[:,2]**.5];S.askel(g,k=40,noise=30,ns=.05,t=t);tr=env(TRI,t,.22)
        c=varit(n,KYL,KUL,.0+.5*(u4[:,3]<.4))*(.45+3.2*tr*(u4[:,3]>.86)+.4*aalto(n,t,2))[:,None]/(1+l/35)[:,None];w=(t-180.5)/8.4
        cm=hx+[4.6-2.2*w,.5+1.1*w,5.2-10.*w];cm[1]=max(cm[1],canopy(cm[0],cm[2])+.4)
        return tarina(P(MYRSKY,wet=60),t,cm,hx+[-3.4,.6,0],f=700,hahmot=[(H1,y[i],1.)],valo=[(S.kuva(c,.024+.0011*l),.9,False)],lights=[(hx[0]-2.5,hx[1]+1.6,hx[2]+.6,1.,1.2,1.6,2.),(hx[0]-22,hx[1]+6,hx[2],.8,.95,1.2,14.)],expo=.95,bloom=.42,rim=2.,shake=.2)
    return f
@otos(188.92,190.6)
def _(T): return lambda i,t:tarina(YO,t,(0,5,0),(0,5,-10),maa=False,expo=0,fade=1)
