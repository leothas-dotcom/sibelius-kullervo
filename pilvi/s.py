from w import *
import json, zlib, cairocffi as cairo
FPS=24
D=json.load(open('/home/claude/k/annotations/tapahtumat_kullervo1.json'))
BE=np.array(D['iskut']);TRI=np.array([(a['t'],a['voima01']) for a in D['triangeli']]);PIZ=np.array([(a['t'],a['voima01']) for a in D['pizz_vuoro']])
AK=np.array([(a['t'],a['voima01']) for a in D['aksentit'] if a['voima01']>.45 and not a['laulu']])
U='/mnt/user-data/uploads/Sibelius-Kullervo/build/kullervo1/'
OH=np.fromfile(U+'ohjaus.f32',np.float32).reshape(-1,40);ON=[k['nimi'] for k in json.load(open(U+'ohjaus.json'))['kanavat']]
def mu(n,t):
    x=t*30;i=int(np.clip(x,0,len(OH)-2));c=ON.index(n);return float(OH[i,c]+(OH[i+1,c]-OH[i,c])*(x-i))
def env(A,t,tau=.35,at=.03):   # iskujen verhokäyrä
    m=(A[:,0]<=t+at)&(A[:,0]>t-6*tau);d=t-A[m,0];return float(min(1.6,(A[m,1]*np.where(d<0,1+d/at,np.exp(-np.clip(d,0,9)/tau))).sum()))
def sm(a,b,x): x=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return x*x*(3-2*x)
def lerp(a,b,t): return np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
def P(a,**k): d=dict(a);d.update(k);return d
def mixp(a,b,t): return {k:(np.asarray(a[k],float)*(1-t)+np.asarray(b[k],float)*t) for k in a}
E_=0.;N_=np.pi/2;L_=np.pi
# paletit
TAL=dict(autumn=0,snow=.8,ice=1,puulumi=.8)
YOAAMU=P(BASE,sun=suunta(-.15,.03),sunc=[.5,.26,.16],zen=[.020,.045,.12],hrz=[.20,.17,.24],glow=[.55,.22,.10],glowk=7,amb=[.075,.10,.17],fogd=.00016,mistd=.006,mistk=.06,autumn=1,cloud=.42,cloudc=[.12,.11,.17],ripple=.22)
AAMU=P(BASE,sun=suunta(-.15,.10),sunc=[3.0,1.65,.72],zen=[.05,.13,.33],hrz=[.46,.33,.28],glow=[1.25,.56,.18],glowk=11,sund=9,amb=[.22,.25,.35],fogd=.00012,mistd=.0045,mistk=.055,autumn=1,cloud=.45,cloudc=[.36,.29,.34],ripple=.28)
PILVI=P(BASE,sun=suunta(-.3,.35),sunc=[.45,.45,.48],zen=[.13,.17,.23],hrz=[.33,.35,.38],amb=[.26,.30,.36],fogd=.00028,mistd=.003,mistk=.03,autumn=.9,cloud=.72,cloudc=[.22,.24,.28],ripple=.5)
MYRSKY=P(BASE,sun=suunta(L_+.5,.10),sunc=[.55,.12,.06],zen=[.012,.014,.026],hrz=[.040,.026,.036],glow=[.62,.085,.02],glowk=11,amb=[.045,.045,.065],fogd=.00022,mistd=.002,mistk=.03,autumn=.7,cloud=.62,cloudk=.3,cloudc=[.032,.020,.027],ripple=.6)
YO=P(BASE,sun=suunta(1.1,.55),sunc=[.16,.21,.32],zen=[.006,.012,.032],hrz=[.026,.042,.078],amb=[.020,.030,.055],fogd=.00012,mistd=.002,mistk=.06,autumn=.3,ice=1,cloud=0,starfade=1,ripple=.2)
TALVI=P(YO,snow=.75,autumn=0,sunc=[.30,.38,.55],zen=[.010,.022,.060],hrz=[.05,.085,.15],amb=[.035,.055,.10])
SINI=P(BASE,sun=suunta(-.2,.08),sunc=[.55,.38,.42],zen=[.035,.075,.17],hrz=[.27,.27,.38],glow=[.40,.17,.12],glowk=5,amb=[.13,.17,.27],fogd=.00016,mistd=.004,mistk=.05,snow=.8,ice=1,cloud=.35,cloudc=[.16,.15,.22],ripple=.2)
PUNA=P(TALVI,sun=suunta(L_,.35),sunc=[.20,.09,.09],zen=[.012,.007,.016],hrz=[.085,.025,.035],amb=[.045,.028,.045])
KESA=P(AAMU)
YOAAMU=P(YOAAMU,**TAL,suoni=.5);AAMU=P(AAMU,**TAL,suoni=.45);PILVI=P(PILVI,**TAL);MYRSKY=P(MYRSKY,**P(TAL,snow=.5),suoni=.35);YO=P(YO,autumn=0,puulumi=.8,snow=.10)
H1=hae(0);HK=hae(0)
_r=np.random.default_rng(11)
q=_r.standard_normal((40000,3));BALL=q/np.linalg.norm(q,axis=1,keepdims=True)*_r.random((40000,1))**.62
RU=_r.random((40000,4))
q=_r.standard_normal((2600,3));q/=np.linalg.norm(q,axis=1,keepdims=True);q[:,1]=np.abs(q[:,1])
STAR=f32(np.c_[q,np.minimum(.10*(1-_r.random(2600))**-1.1,2.6),_r.random(2600)])
def esitys(clip,keys,t,**k):
    e=LK.Esitys(H1.luut,clip,keys,t,**k)
    if not k.get('lukitse',True):                 # maassa: jalat tai vartalo jaahan, kadet eivat uppoa
        P_=e.P();ala=np.min([e._ilmaa(P_,'L'),e._ilmaa(P_,'R'),P_['root'][:,1]-.13,P_['spine02'][:,1]-.13,P_['lowerleg01.L'][:,1]-.055,P_['lowerleg01.R'][:,1]-.055,P_['head'][:,1]-.09],0)
        e.L=e.L-np.c_[0*ala,LK.gauss(ala,1.5),0*ala]
        for p in 'LR':
            P_=e.P();karki=np.min([P_[f'finger{q}-3.{p}'][:,1] for q in (2,3,4)]+[P_[f'wrist.{p}'][:,1]-.02],0)-.022
            d=np.clip(-karki,0,None);d=np.maximum(d,LK.gauss(d,2))
            e._kaksi(f"upperarm01.{p}",f"lowerarm01.{p}",f"wrist.{p}",[f"upperarm01.{p}",f"upperarm02.{p}"],[f"lowerarm01.{p}",f"lowerarm02.{p}"],[],P_[f"wrist.{p}"]+np.c_[0*d,d,0*d],np.ones(e.n))
    return e
def askelin(clip,t,jako=1,**k):
    b=BE[(BE>t[0]-3)&(BE<t[-1]+3)];b=b if len(b)>4 and b[0]<t[0]+1 and b[-1]>t[-1]-1 else np.arange(t[0]-3,t[-1]+3,.70);m=np.median(np.diff(b));tav=.34 if jako==2 else .66;q=2.**np.round(np.log2(m/tav));x=np.arange(0,len(b)-1+1e-9,1/q);return LK.Kavely(H1.luut,clip,np.interp(x,np.arange(len(b)),b),t,**k)
def harju(x0,x1,z,n=62):    # polku harjulla: tasoitettu korkeus
    pohjat([]);xs=np.linspace(x0,x1,n);h=np.array([ground(x,z) for x in xs]);h=LK.gauss(np.pad(h,8,'edge'),4)[8:-8];return xs,h,[(x,z,y,2.6,9) for x,y in zip(xs,h)]
class Parvi:
    def __init__(s,n,seed=0): s.n=n;s.x=None;s.r=np.random.default_rng(seed);s.v=np.zeros((n,3),np.float32);s.b=BALL[:n];s.u=RU[:n]
    def askel(s,tg,k=6.,noise=6.,ns=.01,t=0,vmax=400.,damp=1.6,dt=1/24,sub=2):
        tg=f32(tg)
        if s.x is None or abs(t-s.lt)>.2: s.x=tg.copy();s.v[:]=0
        s.lt=t
        s.p=s.x.copy();kk=f32(np.broadcast_to(k,(s.n,))*(.7+.6*s.u[:,1]))
        for _ in range(sub): lib.swarm(fp(s.x),fp(s.v),fp(tg),fp(kk),s.n,cf(dt/sub),cf(damp),cf(noise),cf(ns),cf(t),cf(vmax))
    def kuva(s,rgb,koko): 
        a=np.empty((s.n,10),np.float32);a[:,0:3]=s.x;a[:,3:6]=s.p;a[:,6:9]=rgb;a[:,9]=koko;return a
def murm(n,t,c,R,ax=(1.7,.75,1.),w=1.,seed=0.,lag=0.):
    """Kottaraisparven kaltainen pilvi: c(t)->keskus."""
    b=BALL[:n];s=seed
    p=b*np.array(ax)*R;a=t*w
    p[:,1]+=R*.55*np.sin(2.1*b[:,0]+a*1.1+s)*np.cos(1.3*b[:,2]-a*.7);p[:,0]+=R*.45*np.sin(2.4*b[:,2]+a*.8+s*2);p[:,2]+=R*.5*np.sin(1.9*b[:,0]-a*.9+s*3+b[:,1]*1.5)
    an=.6*np.sin(a*.31+s)+a*.17+b[:,1]*.9;ca,sa=np.cos(an),np.sin(an);x=p[:,0]*ca+p[:,2]*sa;z=-p[:,0]*sa+p[:,2]*ca;p=np.c_[x,p[:,1],z]
    if lag:
        g=np.array([c(t-l) for l in np.linspace(0,lag,12)]);l=(b[:,0]*.5+.5)*11;i=np.clip(l.astype(int),0,10);f=(l-i)[:,None];return p+g[i]*(1-f)+g[i+1]*f
    return p+c(t)
def aalto(n,t,w=1.): b=BALL[:n];return .35+1.1*np.clip(np.sin(3.2*b[:,0]+2.4*b[:,1]-t*3.1*w)*.5+.5,0,1)**3
KYL=np.array([.62,.82,1.15]);PUN=np.array([1.5,.16,.07]);KUL=np.array([1.35,.80,.32]);VIH=np.array([.25,1.25,.62]);VAL=np.array([1.,.97,.9])
def varit(n,a,b=None,m=0): 
    c=np.tile(np.asarray(a,float),(n,1))
    if b is not None: c=c*(1-np.reshape(m,(-1,1)))+np.asarray(b)*np.reshape(m,(-1,1))
    return c
def keho_pisteet(E,i,pos,head,sc,n,h=None):
    h=h or HK;h.aseta(E,int(np.clip(i,0,E.n-1)),pos,head,sc);p=h.pisteet(n);nn=(h.outn[h.pt[:n]]*h.pb[:n,:,None]).sum(1);return p,nn/(np.linalg.norm(nn,axis=1,keepdims=True)+1e-9)
def reuna(p,n,cam):
    v=np.asarray(cam)-p;v/=np.linalg.norm(v,axis=1,keepdims=True);d=(v*n).sum(1);return np.where(d>0,.16+1.5*(1-d)**1.6,.07)
def kehys(c,head,w,h,n):   # puhelimen kuva-ala: pystykehys ja punainen pallo
    u=np.linspace(0,1,n,endpoint=False)*2*(w+h);x=np.where(u<w,u-w/2,np.where(u<w+h,w/2,np.where(u<2*w+h,w/2-(u-w-h),-w/2)));y=np.where(u<w,h/2,np.where(u<w+h,h/2-(u-w),np.where(u<2*w+h,-h/2,-h/2+(u-2*w-h))))
    ca,sa=np.cos(head),np.sin(head);return np.c_[c[0]+x*ca,c[1]+y,c[2]-x*sa]
def linnut(t,c,n,R,span,hd,col,al=1.,flap=9.,seed=3,refl=True,lag=2.):
    p=murm(n,t,c,R,seed=seed,lag=lag,w=.8);q=murm(n,t-.05,c,R,seed=seed,lag=lag,w=.8);d=p-q;d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;cc=f32(col)
    for i in range(n):
        for m in ((0,1) if refl else (0,)): lib.bird(*[cf(float(v)) for v in (p[i,0],p[i,1],p[i,2],d[i,0],d[i,2],span,t*flap*(.85+.3*RU[i,0])+RU[i,1]*6)],fp(cc),cf(al),m)
LUMI=np.random.default_rng(2).random((2600,3))
def lumisade(cam,t,maara=1.,c=(.5,.55,.65),yaw=0.):   # hiutaleet kameran ymparilla
    n=int(2600*maara);S=np.array([22.,12.,22.]);v=np.array([.55,-1.15,.35]);f=np.array([np.sin(yaw),0,np.cos(yaw)])*9
    o=np.asarray(cam)+f;w=lambda tt:(LUMI[:n]*S+v*tt+np.c_[np.sin(tt*1.1+LUMI[:n,1]*40),0*LUMI[:n,0],np.cos(tt*.9+LUMI[:n,0]*40)]*.35-o)%S-S/2+o
    a=np.empty((n,10),np.float32);a[:,:3]=w(t);a[:,3:6]=a[:,:3]-v/24;a[:,6:9]=np.array(c);a[:,9]=.011;return a
_T={}
def teksti(img,rivit,al):
    if al<=0.003: return img
    k=str(rivit)
    if k not in _T:
        s=cairo.ImageSurface(cairo.FORMAT_A8,W,H);c=cairo.Context(s);c.set_antialias(cairo.ANTIALIAS_BEST)
        for (tx,y,koko,vali,font) in rivit:
            c.select_font_face(font);c.set_font_size(koko);w=sum(c.text_extents(q)[4]+vali for q in tx)-vali;x=W/2-w/2
            for q in tx: c.move_to(x,y);c.show_text(q);x+=c.text_extents(q)[4]+vali
        s.flush();_T[k]=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,s.get_stride())[:,:W].astype(np.float32)/255
    a=(_T[k]*al)[:,:,None];return (img*(1-a)+np.array([244,238,226])*a).astype(np.uint8)

# ---- ORKESTERI MAISEMASSA: kuka soittaa (kuunteluopas) -> mitä näkyy
import re
ANK={k:v['t'] for k,v in json.load(open('/home/claude/k/annotations/ajat_kullervo1.json'))['ajat'].items() if v.get('t') is not None}
RY={g:[] for g in ('jouset','puu','torvi','vaski','pata','pizz','isku')}
def _ry(s,laji):
    s=s.lower();o=set()
    if 'orkesteri' in s or 'koko kudos' in s: o|={'jouset','puu','vaski','torvi'}
    if re.search('jous|viulu|sello|basso|altto|matalat soittimet',s): o.add('jouset')
    if re.search('puupuh|klarin|oboe|huilu|fagot|puhaltimet|puhallin',s): o.add('puu')
    if 'torv' in s: o.add('torvi')
    if re.search('vask|pasuun|tuuba|trump',s): o.add('vaski')
    if 'pata' in s or laji=='patarumpu': o.add('pata')
    if 'pizz' in s or laji=='pizzicato': o.add('pizz')
    if laji=='isku': o.add('isku')
    return o
for r in open('/home/claude/k/docs/kuunteluopas.md'):
    if r.startswith('| `'):
        q=[x.strip() for x in r.split('|')[1:-1]];n=q[0].strip('` ')
        if len(q)>=5 and n in ANK:
            for g in _ry(q[4],q[2]): RY[g].append(ANK[n])
RY={g:np.array(sorted(v)) for g,v in RY.items()}
_lv=LK.gauss(OH[:,ON.index('taso')].astype(float),9)   # paisutus: hidas taso
def taso(t): return float(np.interp(t*30,np.arange(len(_lv)),_lv))
def aani(g,t):
    """Ryhmän läsnäolo: sisääntulo leimahtaa, sitten jää soimaan ja seuraa voimaa."""
    a=RY[g];a=a[a<=t+.02]
    if not len(a): return 0.
    d=t-a;return float(min(1.5,(np.exp(-d/.9)*1.0+.62*np.exp(-d/9.)).max()))*(.25+1.0*taso(t)**1.5)
_acc=AK[AK[:,1]>.5]
def lyonti(t): return min(1.3,env(_acc,t,.17,.02))
_r2=np.random.default_rng(77);PV=np.c_[_r2.uniform(-1300,1300,2600),np.zeros(2600),-1090-1100*_r2.random(2600)**1.7];_pv=[False]
PV_U=_r2.random((2600,3))
def orkesteri(p,t,kesk,yaw):
    J_,Q,T_,V_,PT=(aani(g,t) for g in ('jouset','puu','torvi','vaski','pata'));a=lyonti(t);k=taso(t)
    kv=float(p.get('ork',1.))
    p['suoni']=kv*(.10+1.25*J_*(.45+.9*k)+1.5*a*min(1,J_+.3));p['kayra']=kv*(.02+.55*J_*(.3+1.1*k)+.8*a*min(1,J_+.2));p['vaski']=kv*(.24*V_*(.35+k)+.14*V_*a);p['vdir']=yaw
    R=[]
    for g,vv,ww,col,kest in (('torvi',26.,.55,np.array([1.5,.85,.28]),5.),('pata',46.,.8,np.array([.6,1.0,1.3]),3.),('isku',75.,1.6,np.array([1.3,.40,.22]),3.)):
        x=RY[g];x=x[(x<=t)&(x>t-kest)]
        for t0 in x[-7:]:
            d=t-t0;R.append((kesk[0],kesk[2],.6+vv*d*(1+.18*d),ww*(1+.9*d),*(kv*col*np.exp(-d*2.6/kest)*(.35+.9*k)*sm(0,.06,d))))
    # vahvat patarumpu- ja tutti-iskut suoraan soitosta
    m=_vah[(_vah<=t)&(_vah>t-2.2)]
    for t0 in m[-8:]:
        d=t-t0;R.append((kesk[0],kesk[2],.5+38*d*(1+.2*d),.5*(1+1.*d),*(kv*np.array([.4,.7,1.])*np.exp(-d*1.7)*(.25+.7*k)*sm(0,.05,d))))
    R=R[:24];rr=f32(R).reshape(-1,7) if R else f32(np.zeros((1,7)));KEEP['R']=rr;lib.rings(fp(rr),len(R))
    V=[]
    if Q>.04:                                      # puupuhaltimet: valot puiden latvoissa ja jaan reunassa
        n=int(2600*min(1,.25+Q*.7));x=np.empty((n,10));x[:,:3]=PV[:n];x[:,1]+=1.5+1.5*np.sin(t*.9+PV_U[:n,0]*9);x[:,3:6]=x[:,:3];h=.5+.5*np.sin(t*(2.2+3*PV_U[:n,1])+PV_U[:n,2]*50);x[:,6:9]=np.array([.75,1.25,.55])*(kv*Q*(1.2*h**3+.10+1.6*a*(PV_U[:n,2]<.4)))[:,None];x[:,9]=.55;V.append((x,0,True))
    pz=PIZ[(PIZ[:,0]<=t)&(PIZ[:,0]>t-1.6)]
    for (t0,v0) in pz:                             # pizzicato: kipina per sävel
        r=np.random.default_rng(int(t0*1000));m_=5;an=yaw+r.uniform(-.5,.5,m_);R_=r.uniform(3.5,22,m_);d=t-t0;x=np.empty((m_*2,10));px=np.c_[kesk[0]+np.sin(an)*R_-np.sin(yaw)*2,kesk[1]+.05+1.1*d-.55*d*d+r.random(m_)*.2,kesk[2]+np.cos(an)*R_-np.cos(yaw)*2]
        for z,(b,s_) in enumerate(((5.,.028),(.7,.16))): x[z*m_:(z+1)*m_,:3]=px;x[z*m_:(z+1)*m_,6:9]=np.array([1.2,1.05,.7])*b*kv*np.exp(-d/.38)*(.5+v0);x[z*m_:(z+1)*m_,9]=s_
        x[:,3:6]=x[:,:3];V.append((x,0,True))
    return V,a,k
_vah=np.array([x['t'] for x in D['aksentit'] if x['kaista']=='matala' and x['voima01']>.72 and x['p_isku']>.6]);_vah=_vah[np.r_[True,np.diff(_vah)>.45]] if len(_vah) else _vah
def tarina(p,t,cam,look,f=1000,hahmot=(),valo=(),hiuk=(),ennen=None,lights=(),expo=.9,bloom=.28,fade=0.,fcol=(0,0,0),rim=1.3,sat=1.,tint=(1,1,1),k=.006,shake=0.,vig=.4,tahdet=0,lumi=0,hair=None,maa=True,tx=None,lumc=None,refl=True,kesk=None):
    p=dict(p);p['time']=t;p['ct']=t*.05;cam=np.array(cam,float);look=np.array(look,float)
    d=np.linalg.norm(look-cam);w=lambda a,b:(np.sin(t*a+b)+.6*np.sin(t*a*2.3+b*2)+.3*np.sin(t*a*5.1+b))*.0016
    look=look+np.array([w(.9,1),w(1.1,4),w(.8,2)])*d
    if shake: r=np.random.default_rng(int(t*24));look=look+r.standard_normal(3)*shake*d*.004
    kesk=np.array(kesk if kesk is not None else hahmot[0][0].P2[0] if hahmot else [20.,0.,-860.],float)
    if hahmot: kesk[1]=hahmot[0][1] if hahmot[0][1] is not None else 0
    if not _pv[0]:
        for q_ in PV: q_[1]=max(canopy(q_[0],q_[2]),.3)
        _pv[0]=True
    a0=lyonti(t);yaw=kamera(cam,look,f=f*(1+.022*a0+.035*(taso(t)-.5)));OV,a0,k0=orkesteri(p,t,kesk,yaw);valo=list(valo)+OV;expo=expo*(.76+.28*k0+.17*a0);lights=[(*l[:3],*(np.array(l[3:6])*(.45 if kesk[1]>200 and float(np.max(p['snow']))>.3 and float(np.max(p['sunc']))<.8 else 1.)),l[6]) for l in lights];bloom=min(.55,bloom*(.85+.35*k0+.25*a0));par(p);valot([tuple(l) for l in lights]);lib.sky()
    if tahdet: lib.stars(fp(STAR),len(STAR),cf(tahdet))
    if maa: lib.terrain(cf(14000.),cf(k));lib.water()
    if ennen: ennen()
    for h,g,o in hahmot:
        dist=np.linalg.norm(h.P2[0]-cam);fr=hair or float(np.clip(6/dist,.06,1));piirra_hahmo(h,p,op=o,rim=rim,refl=refl,shad=g,hair=fr,hw=2 if dist<4 else 1 if dist<14 else 2)
    if lumi: valo=list(valo)+[(lumisade(cam,t,lumi,lumc if lumc is not None else np.array(p['amb'])*3+np.array(p['sunc'])*.4,yaw),1.,False)]
    for a,tail,mir in valo:
        a=f32(a)
        if mir: lib.part(fp(a),len(a),cf(tail),1,cf(.9),cf(.6))
        lib.part(fp(a),len(a),cf(tail),0,cf(.9),cf(.6))
    o=jalki(expo,bloom,sat,tint,vig,.026,fade,fcol)
    if tx: o=teksti(o,tx[0],tx[1])
    return o
SHOTS=[]
def otos(t0,t1):
    def d(fn): SHOTS.append((t0,t1,fn));return fn
    return d
def ajat(t0,t1): a=int(np.ceil(t0*FPS-1e-6));b=int(np.ceil(t1*FPS-1e-6));return np.arange(a,b)/FPS
def valmis(p,varjot=1): par(p);puuvalo(np.asarray(p['sun'],float));lib.baseshade(varjot)
