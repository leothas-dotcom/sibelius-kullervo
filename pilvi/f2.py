from s import *
from f1 import kehykset,HU,PH,juoksu,raivo,KYL,PUN
J=np.array([20.,0.,-860.])
JAA=P(YO,cloud=.0)
KYLMA=P(YO,mistd=.0015)
def kopio(E,i,pos,head,n,cam,h=None,sc=1.):   # valosta tehty tanssija
    p,nn=keho_pisteet(E,i,pos,head,sc,n,h);return p,reuna(p,nn,cam)
def kopiokuva(p,b,c,koko=.0085):
    a=np.empty((len(p),10));a[:,:3]=p;a[:,3:6]=p;a[:,6:9]=np.asarray(c)*b[:,None];a[:,9]=koko;return a
LENTO=lambda t,c,r=.5:c+np.array([np.sin(t*1.1)*r,.18*np.sin(t*1.9),np.cos(t*.83)*r])
# 17 --- yö: yksi valo ja hän
@otos(190.6,209.9)
def _(T):
    pohjat([]);valmis(KYLMA);E=esitys("113_08",[(188,2.05),(196,2.3),(204,2.5),(210,2.75)],T,lukitse=False)
    E.L[:,1]+=0
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,J,.5);hd=H1.P2[H1.ix['head']]
        fl=1. if t<204.3 else (.25+.75*(np.sin(t*37)+np.sin(t*23.3)>-.3));s=sm(191,193.5,t)*fl
        q=LENTO(t,hd+[.75,lerp(3.2,.25,sm(190.6,199,t)),.75],.22);v=np.array([[*q,*q,*(KYL*9*s),.022],[*q,*q,*(KYL*.55*s),.13]])
        a=.95-.55*u;r=4.6-1.9*u;c=J+[np.sin(a)*r,.55+.25*u,np.cos(a)*r]
        return tarina(KYLMA,t,c,hd+[.25,.05,.2],f=1000,hahmot=[(H1,0.,1.)],valo=[(v,0,True)],lights=[(*q,1.*s,1.3*s,1.8*s,.75)],expo=1.35,bloom=.4,tahdet=1.1,rim=2.,fade=1-sm(190.6,192.6,t))
    return f
# 18 --- muisto: kultainen aamu
@otos(209.9,219.95)
def _(T):
    pohjat([]);p=P(KESA,mistd=.007);valmis(p)
    def f(i,t):
        s=t-209.9;cc=lambda q:np.array([-250+13*(q-209.9),7+1.6*np.sin((q-209)*.6),-760-3*(q-209.9)]);c=cc(t)+[-15,1.2-.2*s*.1,17-1.0*s]
        def en(): linnut(t,lambda q:cc(q)+[3,0,0],9,6.,2.3,0,np.array([.80,.62,.48]),flap=6.5,seed=5)
        return tarina(p,t,c,cc(t+.7)+[8,2.4,-3],f=900,ennen=en,expo=.72,bloom=.36,fade=max(1-sm(0,1.,s),sm(219.75,219.95,t)),fcol=(.9,.75,.55) if s<5 else (0,0,0))
    return f
@otos(219.95,233.4)
def _(T):
    pohjat([]);valmis(KYLMA);E=esitys("113_08",[(219.9,12.0),(224,13.3),(227,14.2),(233.4,14.9)],T,lukitse=False);n=esitys("77_02",[(219,1),(234,6)],T)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,J,.5,ilme={'eyebrows-*-inner-up':.6});hd=H1.P2[H1.ix['head']]
        q=LENTO(t,hd+[.55-.25*u,.12,.75-.1*u],.12);v=np.array([[*q,*q,*(KYL*8),.02],[*q,*q,*(KYL*.5),.12]])
        a=.55+.75*u;r=3.4-1.9*sm(.2,1,u);c=hd+[np.sin(a)*r,.05,np.cos(a)*r]
        return tarina(KYLMA,t,c,hd+[.1,-.12*(1-u)+.0,.12],f=1050,hahmot=[(H1,0.,1.)],valo=[(v,0,True)],lights=[(*q,1.,1.3,1.8,.7)],expo=1.35,bloom=.38,tahdet=1.1,rim=2.,fade=1-sm(219.95,220.6,t))
    return f
# 19 --- kaanon: valo oppii hänen liikkeensä
KAA=[(233.4,0.,0),(236.6,3.2,1),(239.9,6.5,2),(243.1,9.7,3)]
def tanssi(T,clip,k0,k1): return esitys(clip,[(T[0]-.01,k0),(T[-1]+.05,k1)],T)
@otos(233.4,246.2)
def _(T):
    pohjat([]);valmis(KYLMA);E=tanssi(T,"55_01",1.2,14.0);PA=[(1.9,-1.2),(-2.0,-1.6),(.2,-3.4)]
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);a=.5-.9*u;r=6.4+1.6*u;c=J+[np.sin(a)*r,.9+.7*u,np.cos(a)*r];V=[];L=[]
        for k,(x,z) in enumerate(PA):
            t0=KAA[k+1][0]
            if t<t0-.4: continue
            s=sm(t0-.4,t0+.5,t);d=(k+1)*.62;p,b=kopio(E,i-int(d*24),J+[x,0,z],.1,7000,c);sc=(1-s)*2.5;p=p+BALL[:7000]*sc;V.append((kopiokuva(p,b*s*(1.1+.7*env(AK,t-d,.2)),KYL),0,True));L.append((J[0]+x,1.3,J[2]+z,.55*s,.75*s,1.1*s,1.5))
        H1.aseta(E,i,J,.1);return tarina(KYLMA,t,c,J+[0,1.05,-.8],f=960,hahmot=[(H1,0.,1.)],valo=V,lights=L+[(J[0]+1,2.4,J[2]+2,.45,.55,.8,1.6)],expo=1.35,bloom=.42,tahdet=1.,rim=2.)
    return f
# 20 --- rivit astuvat
@otos(246.2,253.9)
def _(T):
    pohjat([]);valmis(KYLMA);E=askelin("08_01",T,1);PA=[(x,z) for z in (-1.7,-3.6,-5.8,-8.4) for x in np.arange(-3,4)*1.5*(1+.05*abs(z))]
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,J,0.);z0=H1.P2[0][2];c=np.array([J[0]+1.7-1.2*u,.75+.6*u,z0+5.4+.6*u]);V=[]
        for k,(x,z) in enumerate(PA):
            s=sm(0,.35,t-246.2-k*.17)
            if s<=0: continue
            p,b=kopio(E,i-(2+k%7),J+[x,0,z],0.,2600,c);V.append((kopiokuva(p,b*s*(1.2+.9*env(AK,t,.2)),KYL,.011),0,True))
        return tarina(KYLMA,t,c,[J[0],1.1,z0-1.5],f=900,hahmot=[(H1,0.,1.)],valo=V,lights=[(J[0],1.8,z0-2.4,.8*u,1.*u,1.5*u,2.6),(J[0]+1.5,2.4,z0+2.5,.4,.5,.75,1.8)],expo=1.35,bloom=.42,tahdet=1.,rim=2.2)
    return f
# 21 --- hakkaus: valo lyö takaisin
def vastus(t0,t1,k0,wide):
    @otos(t0,t1)
    def _(T):
        pohjat([]);valmis(MYRSKYJ);E=raivo(T,k0);F=raivo(T,k0-8.3)
        def f(i,t):
            u=(t-T[0])/(T[-1]-T[0]);e=env(AK,t,.16);a=np.pi/2+(.35-.7*u if not wide else -.5+1.1*u);r=(4.7-.7*u) if not wide else 6.2+4*u;c=J+[np.sin(a)*r,1.15+(1.8*u if wide else 0),np.cos(a)*r+.9];V=[];m=PUN*.8+KYL*.25
            H1.aseta(E,i,J,0.,ilme={'eyebrows-*-down':1.,'mouth-open':.5});off=J-np.array([H1.P2[0][0],0,H1.P2[0][2]]);H1.aseta(E,i,J+off,0.)
            RR=[(0.,2.1)] if not wide else [(q,2.6+.9*(k%2)) for k,q in enumerate(np.linspace(0,2*np.pi,14,endpoint=False))]
            for k,(q,R) in enumerate(RR):
                s=1. if k==0 else sm(0,.3,t-t0-k*.32)
                if s<=0: continue
                HK.aseta(F,min(i+(k*5)%17,F.n-1),(0,0,0),q+np.pi);o=HK.P2[0];p,b=kopio(F,i+(k*5)%17,J+[np.sin(q)*R-o[0],0,np.cos(q)*R-o[2]],q+np.pi,9000 if not wide else 3500,c);V.append((kopiokuva(p,b*s*(.9+1.5*e),m,.0085 if not wide else .011),0,True))
            return tarina(MYRSKYJ,t,c,J+[0,1.12,1.0 if not wide else 0],f=900,hahmot=[(H1,0.,1.)],valo=V,lights=[(J[0]+np.sin(q)*R*.8,1.5,J[2]+np.cos(q)*R*.8,(1.0+2*e)/len(RR)**.6,(.42+.8*e)/len(RR)**.6,(.40+.8*e)/len(RR)**.6,1.6) for q,R in RR[::2]],expo=1.3,bloom=.42,tahdet=.8,rim=2.,shake=.35*e)
        return f
MYRSKYJ=P(KYLMA,hrz=[.075,.035,.05],zen=[.012,.010,.026])
vastus(253.9,265.5,2.,False);vastus(265.5,270.7,9.4,True)
# 22 --- triangeli: kuvio ylhäältä
@otos(270.7,287.2)
def _(T):
    pohjat([]);valmis(KYLMA);E=tanssi(T,"05_05",.6,7.3);n=9000;S=Parvi(n,5);u4=RU[:n]
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);w=t-270.7;tr=env(TRI,t,.3);e=env(AK,t,.25);an=.4+.35*w*.4;c=J+[np.sin(an)*(5.5+3*u),4.2+5.5*u,np.cos(an)*(5.5+3*u)]
        H1.aseta(E,i,J,0.);o=J-np.array([H1.P2[0][0],0,H1.P2[0][2]]);H1.aseta(E,i,J+o*.8,0.);V=[]
        for k in range(8):
            q=k*np.pi/4;s=sm(0,.6,w-k*.35)
            if s<=0: continue
            R=3.2;p,b=kopio(E,i-(k%4)*9,J+[np.sin(q)*R,0,np.cos(q)*R],q,2800,c);V.append((kopiokuva(p,b*s*(1.2+.8*e),KYL,.012),0,True))
        th=u4[:,0]*6.283+w*.25*np.where(u4[:,1]>.5,1,-1);rr=(4.6+.9*np.sin(th*8+w*1.2)+5*u4[:,2]**2*u+1.2*u4[:,3]);g=np.c_[J[0]+np.sin(th)*rr,.1+.5*u4[:,1]**2+1.6*tr*u4[:,3]**3,J[2]+np.cos(th)*rr];S.askel(g,k=18,noise=1.5,ns=.3,t=t)
        V.append((S.kuva(varit(n,KYL,KUL,(u4[:,3]>.7)*1.)*(.22+2.8*tr*(u4[:,2]>.8)+.3*e)[:,None]*sm(0,2,w),.013),.6,True))
        return tarina(KYLMA,t,c,J+[0,.75,0],f=860,hahmot=[(H1,0.,1.)],valo=V,lights=[(J[0]+np.sin(q)*3,1.2,J[2]+np.cos(q)*3,.5,.65,1.,1.8) for q in (0,2.1,4.2)],expo=1.3,bloom=.42,tahdet=1.,rim=2.)
    return f
# 23 --- kaanonin huippu: kenttä
@otos(287.2,301.8)
def _(T):
    pohjat([]);valmis(KYLMA);E=tanssi(T,"05_19",1.3,6.6);PA=[(x*2.4+(z%2)*1.2,-z*2.6-2.) for z in range(9) for x in range(-5,5)];PA.sort(key=lambda a:np.hypot(*a))
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);e=env(AK,t,.2);c=J+[3.5-6*u,1.1+5.2*u**1.5,6.3+2.5*u];H1.aseta(E,i,J,0.);V=[];C={}
        for k,(x,z) in enumerate(PA):
            s=sm(0,.3,t-287.2-k*.07)
            if s<=0: continue
            d=int(abs(z)*1.3)
            if d not in C:
                p,b=kopio(E,i-d,(0,0,0),0.,2200,c-J-[0,0,z]);C[d]=(p,b)
            p,b=C[d];V.append(kopiokuva(p+J+[x,0,z],b*s*(1.1+1.0*e),lerp(KYL,PUN,.75*sm(.5,1,u)),.013))
        return tarina(KYLMA,t,c,J+[0,1.0+.3*u,-3.5],f=880,hahmot=[(H1,0.,1.)],valo=[(np.concatenate(V),0,True)] if V else [],lights=[(J[0],2.,J[2]-3,1.+.6*u,1.2-.5*u,1.7-1.*u,3.),(J[0]+2,2.4,J[2]+2.5,.45,.5,.7,1.8)],expo=1.25,bloom=.42,tahdet=1.,rim=2.2,shake=.25*e)
    return f
# 24 --- parvi virtaa metsän läpi ja jahtaa
def virta(t0,t1,a,b,hc,vauhti,kier,pp=None):
    @otos(t0,t1)
    def _(T):
        p=pp or P(MYRSKY);pohjat([]);valmis(p);n=24000;S=Parvi(n,6);u4=RU[:n];a_,b_=np.array(a,float),np.array(b,float);dd=(b_-a_)/np.linalg.norm(b_-a_);sv=np.array([dd[1],-dd[0]])
        s0=np.linspace(0,1,120);hh=LK.gauss(np.array([ground(*(a_+(b_-a_)*q)) for q in s0]),6);Lg=np.linalg.norm(b_-a_)
        po=lambda s:np.stack([a_[0]+dd[0]*s+sv[0]*kier*np.sin(s*.006),np.interp(s/Lg,s0,hh),a_[1]+dd[1]*s+sv[1]*kier*np.sin(s*.006)],-1)
        def f(i,t):
            w=t-t0;e=env(AK,t,.25);s=vauhti*w+40-u4[:,0]*420+200;q=po(s);r=(10+22*u4[:,1])*(1+.35*np.sin(s*.02-t*3));an=u4[:,2]*6.283+s*.012+t
            g=q+np.c_[sv[0]*np.cos(an)*r,hc+10+np.sin(an)*r*.55,sv[1]*np.cos(an)*r];S.askel(g,k=60,noise=60,ns=.03,t=t,vmax=900)
            c=po(np.array([vauhti*w-150.]))[0]+[0,hc+9+5*np.sin(w*.4),0];l=po(np.array([vauhti*w+60.]))[0]+[0,hc-1,0];c[1]=max(c[1],canopy(c[0],c[2])+4)
            col=varit(n,KYL,PUN,(u4[:,3]<.35))*(.5+.9*e+.5*aalto(n,t,2))[:,None];m=po(np.array([vauhti*w+60.,vauhti*w+190]))
            return tarina(p,t,c,l,f=700,valo=[(S.kuva(col,.16),1.4,True)],lights=[(m[0][0],m[0][1]+hc+12,m[0][2],1.4+1.6*e,.9+e,1.1+e,40.),(m[1][0],m[1][1]+hc+16,m[1][2],1.2,1.,1.4,50.)],expo=1.05+.2*e,bloom=.42,shake=.35*e)
        return f
virta(301.8,315.6,(-900,-1500),(500,-1750),24,62,70);
@otos(315.6,329.3)
def _(T):
    p=P(MYRSKY);pd,E,y=juoksu("09_01",T);pohjat(pd);valmis(p);n=18000;S=Parvi(n,7);u4=RU[:n]
    def f(i,t):
        w=(t-T[0])/(T[-1]-T[0]);e=env(AK,t,.22);H1.aseta(E,i,(-340,y[i],-1900),np.pi/2,ilme={'eyebrows-*-inner-up':1.,'mouth-open':.4});hx=H1.P2[0];l=u4[:,0]**1.4*150;r=2.8+l*.32
        g=np.c_[hx[0]-6+5*w-l,np.maximum(hx[1]-.6+l*.04,hx[1]+1.+l*.10+np.sin(u4[:,1]*6.28+t*2.4+l*.06)*r*.7*u4[:,2]**.5),hx[2]+np.cos(u4[:,1]*6.28+t*2.4+l*.06)*r*u4[:,2]**.5];S.askel(g,k=35,noise=45,ns=.05,t=t)
        c=hx+[3.6-1.*w,.4+.5*w,-5.+8.6*w];c[1]=max(c[1],canopy(c[0],c[2])+.3);col=varit(n,KYL,PUN,(u4[:,3]<.5))*(.4+1.0*e+.4*aalto(n,t,2))[:,None]/(1+l/35)[:,None]
        return tarina(P(p,wet=60),t,c,hx+[-2.6,.6,0],f=720,hahmot=[(H1,y[i],1.)],valo=[(S.kuva(col,.024+.0011*l),1.,False)],lights=[(hx[0]-3.2+2*w,hx[1]+1.8,hx[2]-.5,1.8+2*e,1.3+e,1.6+e,1.9),(hx[0]-25,hx[1]+8,hx[2],2.4,1.6,1.9,14.)],expo=.95,bloom=.42,shake=.35+.4*e,rim=2.)
    return f
# 25 --- purkaukset: valo räjähtää taivaalla
def purkaus(t0,t1,PU,cam0,cam1,k0,pal):
    @otos(t0,t1)
    def _(T):
        pohjat(PH if cam0 is None else []);valmis(pal);n=26000;S=Parvi(n,8);u4=RU[:n];E=raivo(T,k0);b=BALL[:n];K0=np.array([20.,330.,-1750.])
        def f(i,t):
            u=(t-T[0])/(T[-1]-T[0]);g=murm(n,t,lambda s:K0+[60*np.sin(s*.5),20*np.sin(s*.8),0],85,ax=(1.9,.6,1.),w=1.6);q=0;last=0
            for a in PU:
                d=t-a
                if d>=0: q=np.exp(-d/1.1);last=d;g=g+b*(520*q*sm(0,.2,d));
            fl=sum(np.exp(-max(0,t-a)/.35) for a in PU if t>=a);S.askel(g,k=22,noise=70,ns=.02,t=t,vmax=1500);e=env(AK,t,.25)
            H1.aseta(E,i,J,2.6,ilme=None);c=lerp(cam0,cam1,u)
            col=varit(n,lerp(KYL,PUN,.55),PUN,(u4[:,3]<.6))*(.55+2.4*min(fl,1.3)+.5*aalto(n,t,2)+.5*e)[:,None];I=.5+7*min(fl,1.3)
            return tarina(pal,t,c,lerp((J[0],2.7,J[2]),(J[0],2.6,J[2]),u) if np.linalg.norm(c-J)<40 else (20,450,-1965),f=560,hahmot=[(H1,0.,1.)],valo=[(S.kuva(col,.55),1.2,True)],lights=[(K0[0],K0[1]+60,K0[2]+200,I*.7,I*.24,I*.22,420.)],expo=1.05,bloom=.45,tahdet=.6,shake=1.3*min(fl,1),rim=2.)
        return f
purkaus(329.3,345.,[329.4,332.6,335.7,340.5],J+[-1.5,.45,5.2],J+[2.2,.6,7.5],14.,MYRSKYJ)
virta(345.,351.4,(-700,-1950),(900,-2000),30,85,30)
purkaus(351.4,358.7,[351.5,353.1,354.8,356.5],J+[1.3,.45,3.8],J+[-.7,.4,4.6],25.,MYRSKYJ)
purkaus(358.7,373.4,[358.8,360.5,362.2,363.8,366.5,369.,371.2],J+[-5,1.2,9.],J+[-14,16.,44.],30.,MYRSKYJ)
# 26 --- neljä sointua: valot sammuvat, hän kaatuu
SOI=[374.7,378.4,382.,385.6]
@otos(373.4,388.07)
def _(T):
    pohjat([]);valmis(MYRSKYJ);n=20000;S=Parvi(n,9);u4=RU[:n];E=esitys("113_08",[(373.4,.2),(374.7,.5),(378.4,1.4),(382.,2.3),(385.6,3.6),(388.1,4.4)],T,lukitse=False)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,J,.6);hx=H1.P2[0];g=murm(n,t,lambda s:J+[0,34-9*u,-14],24,w=1.3)
        k=sum(sm(0,.35,t-a) for a in SOI)/4;on=(u4[:,3]>k*1.02);S.askel(g-np.c_[0*g[:,0],(~on)*30,0*g[:,0]],k=9,noise=25,ns=.05,t=t);fl=max([np.exp(-(t-a)/.3) for a in SOI if t>=a]+[np.exp(-(t-373.4)/.8)*1.3])
        col=varit(n,KYL,PUN,(u4[:,2]<.6))*(on*(.45+1.8*fl))[:,None];I=(1-k)*1.4+1.3*fl
        c=J+[np.sin(.6+.5*u)*(5.2-1.2*u),.7-.25*u,np.cos(.6+.5*u)*(5.2-1.2*u)]
        return tarina(MYRSKYJ,t,c,[hx[0],lerp(1.5,.45,sm(.2,.9,u)),hx[2]],f=820,hahmot=[(H1,0.,1.)],valo=[(S.kuva(col,.05),.8,True)],lights=[(J[0],9,J[2]-3,I*1.2,I*.65,I*.7,6.)],expo=1.15,bloom=.42,tahdet=.5,shake=.8*fl,rim=2.,fade=sm(387.2,388.05,t))
    return f
