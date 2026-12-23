from s import *
from f1 import HU,PH,juoksu,raivo,KYL,PUN
from f2 import J,kopio,kopiokuva,LENTO,KYLMA,tanssi,virta
KUU=suunta(L_+.35,.36)
TAHTI=P(TALVI,snow=.25,sunc=[.34,.44,.62],sun=suunta(L_+.9,.55),moon=KUU,moonr=.021,mooni=1.,halo=1.,zen=[.010,.022,.055],hrz=[.035,.065,.125])
def h2(E,i,h,pos,hd): h.aseta(E,i,pos,hd);o=np.array([h.P2[0][0]-pos[0],0,h.P2[0][2]-pos[2]]);h.aseta(E,i,np.array(pos)-o,hd)
# 27 --- E-duuri: valot ovat kuolleet, tähdet syttyvät
@otos(388.07,405.9)
def _(T):
    pohjat([]);valmis(TAHTI);E=esitys("113_08",[(388,5.6),(396,6.8),(405.9,8.4)],T,lukitse=False);j=np.argsort(RU[:len(STAR),3])
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);h2(E,i,H1,J,.6+1.5);s=sm(388.1,392,t);pz=env(PIZ,t,.3);p=P(TAHTI,halo=1.*sm(390.5,396,t),mooni=sm(388.4,391.5,t))
        c=J+[1.2-.5*u,.5+.5*u,3.4+2.*u]
        return tarina(p,t,c,J+[-2.5,.35+2.6*sm(0,.8,u),-3],f=640,hahmot=[(H1,0.,1.)],expo=1.25+.2*pz,bloom=.34,tahdet=(1.5+1.6*pz)*s,lumi=.55*sm(394,402,t),rim=1.8,fade=1-sm(388.0,389.0,t),lights=[(J[0]+2,3,J[2]+2,.10,.13,.20,3.)])
    return f
@otos(405.9,415.1)
def _(T):
    pohjat([]);valmis(TAHTI);E=esitys("139_17",[(405.9,1.6),(411.5,4.4),(415.1,5.6)],T,lukitse=False)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);h2(E,i,H1,J,.9);hd=H1.P2[H1.ix['head']];c=J+[2.6-.5*u,.5+.45*u,3.3-.6*u]
        return tarina(TAHTI,t,c,[J[0],.35+.75*sm(.1,.9,u),J[2]],f=900,hahmot=[(H1,0.,1.)],expo=1.3,bloom=.3,tahdet=1.6,lumi=.8,rim=2.2,lights=[(J[0]+2,3,J[2]+2,.14,.18,.27,3.)])
    return f
# 29 --- joutsenet kuun editse
@otos(415.1,427.1)
def _(T):
    pohjat([]);valmis(TAHTI);n=esitys("77_02",[(414,.5),(428,7)],T);n.katso(np.tile([-3.,6.,-8.],(n.n,1))@LK.Ry(np.array(0.)),.0)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(n,i,J,L_+.3);c=J+[1.4-.4*u,1.05+.2*u,5.6-.4*u];k=KUU*150
        def en():
            for q in range(7):
                a=(q+1)//2*(1 if q%2 else -1);s=(t-421.2)*7.5-abs(a)*5.2;x=c+k+np.array([-s*np.cos(.35),-3+.5*np.sin(t*1.1+q)+a*1.2+s*.05,0+s*np.sin(.35)]);
                for m in(0,1): lib.bird(cf(x[0]),cf(x[1]),cf(x[2]),cf(-.94),cf(.34),cf(8.),cf(t*5.2-abs(a)*.7),fp(f32([.30,.34,.42])),cf(1.),m)
        return tarina(TAHTI,t,c,J+[-3.3,2.7+.4*u,-8],f=760,hahmot=[(H1,0.,1.)],ennen=en,expo=1.3,bloom=.32,tahdet=1.6,lumi=.5,rim=2.)
    return f
# 30 --- väärä alku: yksi valo syttyy uudelleen
@otos(427.1,437.8)
def _(T):
    pohjat([]);valmis(TAHTI);E=esitys("77_02",[(427,1),(438,7)],T);E.katso(np.tile([.15,1.62,3.],(E.n,1)),1.);E.katse(np.tile([.1,1.55,3.],(E.n,1)))
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);fl=sm(427.3,428.2,t)*(1. if t>433.5 else .35+.65*(np.sin(t*19)+np.sin(t*31.7)>-.2));H1.aseta(E,i,J,.35,ilme={'eyebrows-*-inner-up':.7*(1-u)+.1,'eyebrows-*-down':.7*u,'eye-left-closure':.9*np.exp(-((t-430.6)/.07)**2),'eye-right-closure':.9*np.exp(-((t-430.6)/.07)**2)});hd=H1.P2[H1.ix['head']]
        q=LENTO(t,hd+[.36,.02-.02*u,.47],.035);v=np.array([[*q,*q,*(KYL*7*fl),.007],[*q,*q,*(KYL*.6*fl),.04]])
        return tarina(P(TAHTI,amb=[.018,.028,.052]),t,hd+[.68-.14*u,.05,1.02-.16*u],hd+[.09,.04,.06],f=1200,hahmot=[(H1,0.,1.)],valo=[(v,0,False)],lights=[(*q,.95*fl,1.2*fl,1.6*fl,.42)],expo=1.35,bloom=.35,tahdet=1.4,lumi=.8,rim=1.6)
    return f
# 31 --- kertaus: sama lento, talvi, parvi toisena taivaana
@otos(437.8,453.)
def _(T):
    pohjat([]);p=P(SINI,mistd=.003,autumn=0);valmis(p);n=30000;S=Parvi(n,11)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);cc=lambda s:np.array([-380+260*(s-437.8)/15.2,165+.5*(s-438),900-900*(s-437.8)/15.2-620.]);S.askel(murm(n,t,cc,190,ax=(2.6,.55,1.2),w=1.1),k=10,noise=22,ns=.01,t=t)
        c=(-520+260*u,5+26*u**1.6,900-900*u);co=varit(n,KYL,PUN,(RU[:n,2]<.12))*(aalto(n,t)*(.55+.7*env(AK,t,.4)))[:,None]*sm(0,2.5,t-437.8)
        return tarina(p,t,c,(40,150,-2000),f=950,valo=[(S.kuva(co*1.7,.42),.9,True)],expo=.95,bloom=.34,tahdet=.5,lumi=.4)
    return f
@otos(453.,467.45)
def _(T):
    pohjat([]);valmis(SINI);E=askelin("08_01",T,kumara=.13);n=22000;S=Parvi(n,12);u4=RU[:n]
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,J,0.);hx=H1.P2[0];l=u4[:,0]**1.5*95;sp=(1.2+l*.5);an=(u4[:,1]-.5)*2.6+.35*np.sin(l*.09-t*1.7)
        g=np.c_[hx[0]+np.sin(an)*sp*1.5,.5+hx[1]*.6+l*.28+2.4*np.sin(l*.13-t*2.2+an*2)*np.minimum(l/20,1)+u4[:,2]*sp*.35,hx[2]-1.2-l*np.cos(an*.4)];S.askel(g,k=16,noise=5,ns=.08,t=t)
        e=env(AK,t,.3);co=varit(n,KYL,PUN,(u4[:,3]<.10))*(.30+.75*e+.5*aalto(n,t,1.5))[:,None];c=np.array([hx[0]+2.1-2.6*u,1.0+.5*u,hx[2]+4.4+3*u])
        return tarina(SINI,t,c,[hx[0],1.25+.8*u,hx[2]-1],f=800,hahmot=[(H1,0.,1.)],valo=[(S.kuva(co,.013+.0016*l),.8,True)],lights=[(hx[0]-1.5,2.4,hx[2]-2,.5+.4*e,.7+.4*e,1.1+.5*e,2.)],expo=1.0,bloom=.38,lumi=.9,rim=2.2)
    return f
# 33 --- symbaali, laajennus: juoksu lumessa valojen kanssa
@otos(467.45,488.3)
def _(T):
    pd,E,y=juoksu("16_35",T);pohjat(pd);p=P(SINI,sunc=[.95,.55,.45],glow=[.7,.30,.16]);valmis(p);n=20000;S=Parvi(n,13);b=BALL[:n]
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,(-340,y[i],-1900),np.pi/2);hx=H1.P2[0];cc=lambda s:np.array([hx[0]+22+(s-t)*3.4,hx[1]+15+5*np.sin(s*.6),-1900-30+8*np.sin(s*.43)])
        S.askel(murm(n,t,cc,17,w=1.7)+b*60*sm(0,.2,t-467.45)*np.exp(-(t-467.45)/1.2),k=22,noise=9,ns=.05,t=t);e=env(AK,t,.3);co=varit(n,KYL,KUL,(RU[:n,2]<.3))*(aalto(n,t,1.6)*(.35+.8*e))[:,None]
        c=hx+[4.6-7.2*u,.2+2.0*u,4.4+1.8*u];c[1]=max(c[1],canopy(c[0],c[2])+.4)
        return tarina(P(p,wet=75),t,c,hx+[.8+1.6*u,.6+1.2*u,-2.],f=800,hahmot=[(H1,y[i],1.)],valo=[(S.kuva(co,.045),.9,False)],lights=[(hx[0]+10,hx[1]+9,-1912,.35,.42,.6,9.)],expo=.95,bloom=.36,lumi=.8,rim=2.2)
    return f
# 34 --- laulu: hän tanssii valon kanssa
LAMMIN=P(TALVI,moon=KUU,moonr=.021,mooni=1.,halo=.6,sunc=[.36,.42,.56],sun=suunta(L_+.9,.5),cloud=0)
@otos(488.3,493.4)
def _(T):
    pohjat([]);valmis(LAMMIN);E=askelin("08_01",T);n=5000;S=Parvi(n,14)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,J+[0,0,-5],0.);q=J+[.3,0,2.2];p,b=kopio(E,0,(0,0,0),0,n,(0,1,9),HK);c=J+[3.8-1.*u,1.0,-1.4+.2*u];HK.aseta(E,0,q,L_);p=HK.pisteet(n);nn=(HK.outn[HK.pt[:n]]*HK.pb[:n,:,None]).sum(1);b=reuna(p,nn/np.linalg.norm(nn,axis=1,keepdims=True),c)
        g=p+BALL[:n]*np.array([7,3,7])*(1-sm(488.3,492.6,t))+[0,2.5*(1-sm(488.3,492.6,t)),0];S.askel(g,k=20,noise=2*(1-u),ns=.4,t=t)
        return tarina(LAMMIN,t,c,J+[.1,1.0,-.9+.9*u],f=760,hahmot=[(H1,0.,1.)],valo=[(S.kuva(KUL*.8*(b[:,None]*u+.5*(1-u)),.010),.6,True)],lights=[(q[0],1.4,q[2],.7*u,.42*u,.18*u,1.8)],expo=1.25,bloom=.36,tahdet=1.3,lumi=.6,rim=2.)
    return f
def duetto(t0,t1,clip,k0,k1,cam,lisa=0,vali=1.5):
    @otos(t0,t1)
    def _(T):
        pohjat([]);valmis(LAMMIN);E=tanssi(T,clip,k0,k1);r=np.random.default_rng(3);PA=sorted([(np.sin(a)*R,np.cos(a)*R,a) for R,m in ((5.5,7),(9,11),(13,16)) for a in np.linspace(0,2*np.pi,m,endpoint=False)+R],key=lambda q:np.hypot(q[0],q[1]))[:lisa]
        def f(i,t):
            u=(t-T[0])/(T[-1]-T[0]);w=(t-488)*.33;e=env(AK,t,.3);c=J+cam(u);V=[];o=np.array([np.sin(w),0,np.cos(w)])*vali/2;h2(E,i,H1,J+o,w+np.pi)
            p,_=kopio(E,i,(0,0,0),w,9000,c);ro=np.array([HK.P2[0][0],0,HK.P2[0][2]]);p=p-ro+J-o;nn=(HK.outn[HK.pt[:9000]]*HK.pb[:9000,:,None]).sum(1);b=reuna(p,nn/np.linalg.norm(nn,axis=1,keepdims=True),c)
            V.append((kopiokuva(p,b*(1.0+.5*e),KUL*.95),0,True));LG=[(*(J-o+[0,1.3,0]),.75,.45,.19,1.5)]
            for k,(x,z,a) in enumerate(PA):
                s=sm(0,1.2,t-t0-k*(t1-t0)*.7/max(1,lisa))
                if s<=0: continue
                HK.aseta(E,(i+k*17)%E.n,(0,0,0),a+w);q=HK.pisteet(1500)-[HK.P2[0][0],0,HK.P2[0][2]];q=q+J+[x*np.cos(w*.12)+z*np.sin(w*.12),(1-s)*-1.5,z*np.cos(w*.12)-x*np.sin(w*.12)];V.append((kopiokuva(q,np.full(len(q),.42*s*(1+.5*e)),lerp(KUL,KYL,.25*(k%3)),.013),0,True))
            return tarina(LAMMIN,t,c,J+[0,1.05+.25*u,0],f=820,hahmot=[(H1,0.,1.)],valo=V,lights=LG,expo=1.25,bloom=.4,tahdet=1.3,lumi=.8,rim=2.)
        return f
duetto(493.4,508.3,"05_04",4.4,9.6,lambda u:np.array([np.sin(.9-1.5*u)*(4.6),1.05+.25*u,np.cos(.9-1.5*u)*4.6]))
duetto(508.3,521.5,"05_17",4.3,8.4,lambda u:np.array([np.sin(-.6+1.2*u)*(5+3*u),.7+1.4*u,np.cos(-.6+1.2*u)*(5+3*u)]),16)
duetto(521.5,534.2,"05_19",1.5,6.4,lambda u:np.array([np.sin(.6+1.1*u)*(8+6*u),2.1+7*u,np.cos(.6+1.1*u)*(8+6*u)]),34)
# 36 --- patarumpukutsu ja neljä kaarta
KAARET=[537.4,549.2,562.4,575.3]
TKA=P(TALVI,hrz=[.055,.055,.10],zen=[.010,.014,.036],cloud=.35,cloudc=[.03,.035,.055])
@otos(534.2,549.2)
def _(T):
    pohjat([]);valmis(TKA);E=esitys("49_09",[(534.1,.4),(537.2,1.6),(541,3.6),(549.3,7)],T)
    kaarikuva(0);S=Parvi(26000,15)
    def f(i,t): return kaari(S,E,i,t,T,J+[1.6,.55,4.6],J+[-1.4,.8,7.5],760,1)
    return f
def kaarikuva(k): pass
def kaari(S,E,i,t,T,c0,c1,fo,tyyppi):
    n=S.n;u4=RU[:n];X=(u4[:,0]*4).astype(int);g=np.empty((n,3));vis=np.zeros(n)
    for k,t0 in enumerate(KAARET):
        m=X==k;w=np.clip((t-t0)/6.,0,1.);w=w**.8;s=u4[m,1]*w;R=170+75*k;a=np.pi*s;r=R*(1+.05*(u4[m,2]-.5)*(1+k*.6));si=(-1)**k
        g[m]=np.c_[20-si*np.cos(a)*r,np.sin(a)*r*.80-4+10*np.sin(a*3+t+k)*(u4[m,3]-.5),-1180-55*k+14*(u4[m,3]-.5)*3];vis[m]=sm(0,.6,t-t0)*(1+1.8*np.exp(-np.abs(s-w)*22))
    S.askel(g,k=30,noise=26,ns=.02,t=t);e=env(AK,t,.3);u=(t-T[0])/(T[-1]-T[0]);H1.aseta(E,i,J,L_ if tyyppi==1 else 0.,ilme=None)
    co=varit(n,KYL,PUN,(u4[:,3]<.10+.6*sm(562,590,t)))*(vis*(.6+1.0*e))[:,None];q=sum(sm(0,3,t-k) for k in KAARET)/4
    return tarina(TKA,t,lerp(c0,c1,sm(0,1,u)),(20,58+42*q,-1180) if tyyppi==1 else J+[0,1.4,0],f=fo,hahmot=[(H1,0.,1.)],valo=[(S.kuva(co,.42),.8,True)],lights=[(20,130,-1100,.3+1.6*q*(.4+e),.4+1.5*q*(.4+e),.6+2*q*(.4+e),150.)],expo=1.15,bloom=.4,tahdet=.8,lumi=.9,shake=.35*e*q,rim=2.)
for a,b,c0,c1,fo in ((549.2,562.4,[-3.5,.7,6.],[3.5,1.6,9.],640),(562.4,575.3,[2.,.4,3.6],[1.,2.5,14.],560),(575.3,584.2,[0.,1.3,9.],[0.,9,34.],520)):
    def tee(a=a,b=b,c0=c0,c1=c1,fo=fo):
        @otos(a,b)
        def _(T):
            pohjat([]);valmis(TKA);E=esitys("49_22",[(a-.1,.6),(553.2,2.6),(557,4.),(b+.1,8.)],T) if a<562 else esitys("49_12",[(a-.1,1.),(b+.1,3.2)],T) if a<575 else esitys("49_09",[(a-.1,1.),(b,3.6)],T);S=Parvi(26000,15)
            return lambda i,t:kaari(S,E,i,t,T,J+c0,J+c1,fo,1)
    tee()
# 38 --- läpimurto: lento parven sisässä vuoren yli
virta(584.2,600.,(-1100,-1500),(700,-1980),30,82,60,P(TALVI,hrz=[.10,.07,.12],glow=[.25,.10,.08],sun=suunta(-.4,.1),sunc=[.5,.36,.42],cloud=.4,cloudc=[.07,.06,.10],starfade=1))
@otos(600.,614.8)
def _(T):
    pohjat(PH);p=P(TKA,hrz=[.09,.06,.10]);valmis(p);E=esitys("05_10",[(600,.4),(604.67,2.35),(610,3.4),(614.8,4.75)],T);n=30000;S=Parvi(n,16);b=BALL[:n]
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);h2(E,i,H1,HU,.3);e=env(AK,t,.25);x=t-604.67;w=sm(600,604.6,t);R=lerp(60,13,w);K_=np.array([15-np.sin(1.3)*75,282.,-1965-np.cos(1.3)*75])
        a=t*1.5+RU[:n,0]*6.28;g=K_+b*[R,R,R]*1.4;
        if x>0: g=K_+b*(20+360*(1-np.exp(-x/2.2)))+[0,-6*x,0]
        S.askel(g,k=26,noise=40,ns=.02,t=t,vmax=900);fl=np.exp(-max(0,x)/.8)*(x>=0);co=varit(n,KYL,KUL,(RU[:n,2]<.5))*(.4+.7*e+1.8*fl+.7*w*(x<0))
        a=.9+.8*u;r=9-3*w+3.5*sm(604.7,614,t);c=np.array(HU)+[np.sin(a)*r,.7+.8*u,np.cos(a)*r];I=.7+2.4*w*(x<0)+5*fl
        return tarina(p,t,c,(15,254.0+1.6*w,-1965),f=560,hahmot=[(H1,HU[1],1.)],valo=[(S.kuva(co,.15),.8,False)],lights=[(K_[0]*.5,275,K_[2]+20,I*.5,I*.42,I*.40,24.)],expo=1.0,bloom=.42,tahdet=.7,lumi=.8,shake=1.2*fl+.3*e,rim=2.2)
    return f
# 40 --- syke: yksi valo sydämenä
MUSTA=P(TALVI,zen=[.003,.005,.013],hrz=[.008,.012,.024],amb=[.010,.015,.028],sunc=[.05,.065,.10],snow=.35)
def syke(t0,t1,tee,wk=None):
    @otos(t0,t1)
    def _(T):
        pohjat([]);valmis(MUSTA);E,kam=tee(T)
        def f(i,t):
            u=(t-T[0])/(T[-1]-T[0]);b=BE[BE<=t+.02];d=t-b[-1] if len(b) else 9;s=(.22+1.1*np.exp(-d/.20)+.5*np.exp(-((d-.24)/.07)**2))*sm(615.6,618.5,t)*(1-sm(668.8,672.4,t))
            H1.aseta(E,i,J+[0,0,-8] if wk else J,.4 if not wk else wk,ilme={'eyebrows-*-inner-up':.5});ch=H1.P2[H1.ix['spine02']]+H1.R2[H1.ix['spine02']]@np.array([.03,.02,.30]);q=LENTO(t,ch,.02);c,l,fo=kam(u,t,ch)
            v=np.array([[*q,*q,*(lerp(KYL,PUN,.35)*7*s),.012],[*q,*q,*(lerp(KYL,PUN,.35)*.9*s),.085]])
            return tarina(MUSTA,t,c,l,f=fo,hahmot=[(H1,0.,1.)],valo=[(v,0,True)],lights=[(*q,1.1*s,.8*s,.95*s,.9)],expo=1.75,bloom=.42,tahdet=.7*sm(620,640,t),lumi=.7,rim=1.6,fade=1-sm(615.,617.6,t))
        return f
syke(614.8,632.,lambda T:(askelin("08_01",T,kumara=.20),lambda u,t,ch:(ch+[2.6-3.4*u,.05,4.6-.6*u],ch+[0,-.08,0],900)),.12)
syke(632.,648.,lambda T:(esitys("111_06",[(631.9,6.6),(637,8.2),(643,9.6),(648.5,11.4)],T,lukitse=False),lambda u,t,ch:(ch*[1,0,1]+[np.sin(.2+.9*u)*3.0,.8+.4*u,np.cos(.2+.9*u)*3.0],ch+[0,.05,0],900)))
syke(648.,672.8,lambda T:(askelin("08_01",T,kumara=.24),lambda u,t,ch:(ch+[1.0-1.2*u,.15+1.8*u**2,2.5+10*u**2],ch+[0,.08+.6*u*u,0],880)),.30)
# ---- KOODA: jättiläinen valosta
JP=np.array([20.,-1.5,-1180.]);NG=38000
def jatti(E,i,cam,sc=118.,hd=0.,pos=JP):
    p,nn=keho_pisteet(E,i,(0,0,0),hd,sc,NG,HK);o=np.array([HK.P2[0][0],0,HK.P2[0][2]]);p=p-o+pos;return p,reuna(p,nn,cam)
def jkuva(S,b,c,koko=.52): return S.kuva(np.asarray(c)*b[:,None],koko)
@otos(672.8,689.4)
def _(T):
    pohjat([]);valmis(PUNA);E=esitys("77_02",[(672,.5),(690,7.)],T);G=esitys("111_11",[(672.8,.4),(676.4,.9),(683,2.4),(689.5,4.4)],T);S=Parvi(NG,17)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);c=J+[1.6-1.2*u,.7+.5*u,5.2+3.8*u];p,b=jatti(G,i,c);w=sm(672.8,674.4,t+1.2*(1-RU[:NG,1]));g=p.copy();g[:,1]=p[:,1]*w-3*(1-w);g[:,[0,2]]+=BALL[:NG][:,[0,2]]*(1-w)[:,None]*260
        S.askel(g,k=26,noise=16,ns=.02,t=t,vmax=900);e=env(AK,t,.3);H1.aseta(E,i,J,L_);b=b*(.9+.8*e)
        return tarina(PUNA,t,c,(20,78+20*u,-1180),f=700,hahmot=[(H1,0.,1.)],valo=[(jkuva(S,b,PUN),.4,True)],lights=[(20,110,-1120,1.0+.8*e,.13,.08,150.)],expo=1.15,bloom=.42,tahdet=.6,lumi=.8,shake=.6*e*np.exp(-(t-672.8)/4),rim=2.,fade=0)
    return f
@otos(689.4,696.5)
def _(T):
    pohjat([]);valmis(PUNA);E=tanssi(T,"49_12",.6,3.4);S=Parvi(NG,18)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);c=J+[-2.2+1.*u,.45,3.6];p,b=jatti(E,i-9,c,hd=0.);S.askel(p,k=60,noise=12,ns=.02,t=t,vmax=900);e=env(AK,t,.3);H1.aseta(E,i,J,L_)
        return tarina(PUNA,t,c,(20,92,-1180),f=600,hahmot=[(H1,0.,1.)],valo=[(jkuva(S,b*(.9+.7*e),PUN),.5,True)],lights=[(20,110,-1120,1.1,.15,.09,150.)],expo=1.15,bloom=.42,tahdet=.6,lumi=.8,rim=2.)
    return f
@otos(696.5,709.4)
def _(T):
    pohjat([]);valmis(PUNA);b_=BE[(BE>690)&(BE<716)];G=LK.Kavely(H1.luut,"08_01",b_[::3],T);S=Parvi(NG,19);E=askelin("08_01",T,kumara=.05)
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);c=J+[3.2-2.*u,.6+.3*u,5.2+.6*u];HK.aseta(G,i,(0,0,0),0.,118.);z=HK.P2[0].copy();p,nn=keho_pisteet(G,i,(5,-1.5,-1800),.12,118.,NG,HK);b=reuna(p,nn,c)
        S.askel(p,k=70,noise=12,ns=.02,t=t,vmax=1500);e=env(AK,t,.3);H1.aseta(E,i,J+[0,0,7],L_);m=p.mean(0);c=H1.P2[0]*[1,0,1]+[2.8-1.4*u,.75,4.6]
        return tarina(PUNA,t,c,(m[0]+0*u,95,m[2]),f=620,hahmot=[(H1,0.,1.)],valo=[(jkuva(S,b*(.9+.8*e),PUN),.5,True)],lights=[(m[0],120,m[2]+70,1.1+.8*e,.16,.09,170.)],expo=1.15,bloom=.42,tahdet=.6,lumi=.6,shake=.6*e)
    return f
VIHR=P(PUNA,zen=[.006,.018,.030],hrz=[.020,.060,.070],amb=[.022,.050,.055],sunc=[.09,.20,.18])
@otos(709.4,720.3)
def _(T):
    pohjat([]);valmis(VIHR);E=esitys("49_09",[(709.4,1.2),(713,3.),(720.4,6)],T);S=Parvi(NG,20);b3=BALL[:NG]
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);x=t-719.1;c=J+[2.4-2.2*u,.55,4.3+1.6*u];p,b=jatti(E,i-7,c)
        w=sm(709.4,711.2,t);p=mixp(PUNA,VIHR,w);p=P(p,aur=.50*sm(710,714,t)*(1-.85*sm(0,.5,x)),aurt=t*.10)
        g=HKP=None;q,b=jatti(E,i-7,c)
        if x>0: S.v[:]=S.v if f.r else b3*[420,260,420]+[0,60,0];f.r=True;g=S.x-[0,18,0];S.askel(g,k=1.2,noise=20,ns=.02,t=t,vmax=600,damp=1.1)
        else: S.askel(q,k=60,noise=12,ns=.02,t=t,vmax=900)
        e=env(AK,t,.3);H1.aseta(E,i,J,L_);fl=np.exp(-max(x,0)/.35)*(x>0);co=lerp(PUN,VIH,w)
        return tarina(p,t,c,(20,88+14*u,-1180),f=600,hahmot=[(H1,0.,1.)],valo=[(jkuva(S,(b if x<=0 else 1.)*(np.ones(NG)*1.0+.7*e+2*fl),co),.6,True)],lights=[(20,110,-1120,*(co*(.55+2.2*fl)*[1.2,1.,1.1]),150.)],expo=1.1,bloom=.42,tahdet=.9,lumi=.6,shake=2*fl,rim=2.)
    f.r=False;return f
# 44 --- valot satavat lumelle ja sammuvat
HILJ=P(TALVI,snow=.7,sunc=[.15,.19,.29],amb=[.020,.032,.062],zen=[.006,.014,.040],hrz=[.028,.048,.090],mistd=.0012,moon=KUU,moonr=.021,mooni=.8,halo=.5)
SO=[725.0,735.6,745.8]
def sade(n,seed):
    r=np.random.default_rng(seed);a=r.random(n)*6.283;R=1.2+60*r.random(n)**1.3;return np.c_[J[0]+np.sin(a)*R,np.zeros(n),J[2]+np.cos(a)*R],r.random(n)
def loppu(t0,t1,clip,keys,kam,fo,walk=False,hd=.5):
    @otos(t0,t1)
    def _(T):
        pohjat([]);valmis(HILJ);n=9000;X,q=sade(n,5);tl=720.5+q*8.5;E=askelin(clip,T) if walk else esitys(clip,keys,T,lukitse=False)
        def f(i,t):
            u=(t-T[0])/(T[-1]-T[0]);d=np.clip(tl-t,0,99);p=X.copy();p[:,1]=.03+d*3.2;p[:,0]+=.4*np.sin(d*1.5+q*40)*np.minimum(d,1);p0=p.copy();p0[:,1]+=(d>0)*.13
            k=RU[:n,3];l=np.ones(n);l*=np.where(k<.45,1-sm(0,2.5,t-SO[0]-3*k),1);l*=np.where((k>=.45)&(k<.80),1-sm(0,2.5,t-SO[1]-3*(k-.45)),1);l*=np.where(k>=.80,1-sm(0,2.,t-SO[2]-3*(k-.8)),1)
            two=np.zeros(n,bool)
            jd=np.hypot(X[:,0]-J[0]-.9,X[:,2]-J[2]-1.0).argsort()[:2];l[jd]=[1-sm(757.0,757.25,t),1-sm(760.85,761.1,t)]
            fl=sum(np.exp(-(t-s)/.8) for s in SO if t>=s);a=np.empty((n,10));a[:,:3]=p;a[:,3:6]=p0;a[:,6:9]=varit(n,VIH*.8,KYL,q<.5)*(l*(.8+.9*fl)*(.75+.25*np.sin(t*2+q*50)))[:,None];a[:,9]=.018;a[jd,6:9]*=2.2;a[jd,9]=.022
            H1.aseta(E,i,J+([0,0,0]),hd);c,lk=kam(u,H1.P2[0]);lm=l.mean()*(1+.8*fl)
            return tarina(HILJ,t,c,lk,f=fo,hahmot=[(H1,0.,1.)] ,valo=[(a,1.,True)],lights=[(J[0],2.5,J[2],.06+.10*lm,.08+.20*lm,.12+.18*lm,6.)],expo=1.3,bloom=.4,tahdet=1.3,lumi=.6,rim=1.8,fade=0)
        return f
loppu(720.3,735.6,"113_08",[(720,.3),(723.5,1.3),(728,2.1),(735.7,2.6)],lambda u,h:(J+[3.4-1.2*u,1.0-.2*u,4.4-1.2*u],J+[0,.95-.4*u,0],),820)
loppu(735.6,745.8,"111_06",[(735,8.9),(740,9.6),(746,10.6)],lambda u,h:(J+[2.6-.5*u,.55,2.7],[h[0],.55+.25*u,h[2]]),900)
loppu(745.8,757.,"08_01",None,lambda u,h:(J+[1.4,.75+.35*u,-3.6+0*u],[h[0],1.0,h[2]+1]),760,walk=True,hd=0.)
@otos(757.,764.3)
def _(T):
    pohjat([]);valmis(HILJ);v0=[J+[-.24,.03,0],J+[.26,.03,.12]]
    def f(i,t):
        u=(t-T[0])/(T[-1]-T[0]);s=[1-sm(757.05,757.5,t),1-sm(760.9,761.5,t)];c=J+[.1,.30+.04*u,1.7-.15*u];V=[]
        for q,k in zip(v0,s): V+=[[*q,*q,*(KYL*5*k),.010],[*q,*q,*(KYL*.6*k),.07]]
        return tarina(HILJ,t,c,J+[0,.13,0],f=1200,valo=[(np.array(V),0,True)],lights=[(*(q+[0,.12,0]),.45*k,.6*k,.85*k,.22) for q,k in zip(v0,s)],expo=1.2,bloom=.42,tahdet=1.2,lumi=.5)
    return f
@otos(764.3,774.25)
def _(T):
    pohjat([]);p=P(YOAAMU,snow=.7,ice=1,autumn=0,sun=suunta(-.15,.04),mistd=.003);valmis(p);E=askelin("08_01",T)
    def f(i,t):
        u=(t-764.3)/9.9;H1.aseta(E,i,(40.,0.,-900.),-.15);c=np.array([36.5,1.3+1.0*u,-906.])
        def en(): linnut(t,lambda s:np.array([70+5*(s-764),22+3.*(s-764),-900+150.]),60,20,1.8,0,np.array([.03,.03,.045]))
        ti=(("Jean Sibelius",330,34,3,FT),("Kullervo op. 7, I  Johdanto",372,22,2,FT))
        return tarina(p,t,c,(38+6*u,2.6+1.2*u,-880),f=900,hahmot=[(H1,0.,1.)],ennen=en,expo=.55+.55*u,bloom=.34,fade=max(1-sm(0,1.6,t-764.3),sm(771.6,774.0,t)),tahdet=.6*(1-u))
    return f
from f1 import FT
