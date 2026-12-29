from sivellin import *
import sys
K=float(sys.argv[4]) if len(sys.argv)>4 else 1.0; W,H=int(1280*K),int(640*K)
R=np.random.default_rng(7); FPS=12
V=[]  # vedot: x,y,kulma,L,w,kaari,r,g,b,peitto,paksuus,siemen,synty,kesto,ryhmä,h,kerros
def col(cs,n,j=.045):
    c=np.array([hx(c) for c in cs])[R.integers(0,len(cs),n)]; return np.clip(c+R.normal(0,j,(n,1))+R.normal(0,j*.45,(n,3)),0,1)
def lisaa(x,y,an,L,w,cur,cs,synty,kerros,ryhma=0,h=0.,al=.95,imp=.5,kesto=.35,j=.045):
    n=len(x); f=lambda a:np.broadcast_to(np.asarray(a,float),(n,)); c=col(cs,n,j) if isinstance(cs,(list,tuple)) else cs
    V.append(np.c_[x,y,f(an),f(L),f(w),f(cur),c,f(al),f(imp),R.integers(0,9999,n),f(synty),f(kesto),f(ryhma),f(h),f(kerros)])
U=lambda a,b,n:R.uniform(a,b,n); N_=lambda s,n:R.normal(0,s,n)
HOR=300   # rantaviiva takana
# --- ajoitus: pitkä veto, viisi lyhyttä, tauko (johdannon rytmin tapaan)
KUVIO=np.array([0,1.3,1.62,1.94,2.26,2.58]); JAKSO=3.6
def rytmi(t0,n,osuus=None):
    """n vetoa syntyy rytmin kohdissa; ensimmäinen veto pitkä ja hidas, muut lyhyitä"""
    k=R.choice(6,n,p=[.4,.12,.12,.12,.12,.12]); return t0+KUVIO[k]+R.uniform(0,1,n)*np.where(k==0,1.15,.20)
harju=lambda x:HOR-58-34*np.exp(-((x-930)/300)**2)-26*np.exp(-((x-330)/260)**2)-7*np.sin(x/61)-4*np.sin(x/23+1)
# 0 TAIVAS
n=2100; x=U(-20,1300,n); y=U(-10,250,n); t=np.clip(y/230,0,1)
c=(1-t)[:,None]*hx('#2f78bd')+t[:,None]*hx('#a5cbe0')+N_(.03,n)[:,None]+N_(.012,(n,3)) if False else (1-t)[:,None]*hx('#2f78bd')+t[:,None]*hx('#a5cbe0')+R.normal(0,.030,(n,1))+R.normal(0,.014,(n,3))
o=np.argsort(y+U(-60,60,n)); lisaa(x[o],y[o],(-.45+N_(.35,n))[o],U(26,50,n),U(6,10,n),U(-5,5,n),np.clip(c[o],0,1),rytmi(.2,n),0,al=.93,imp=.35)
# 1 KUMPUPILVET: kaaret kasautuvat alhaalta ylös, varjo sinistä ja liilaa, reunassa siniharmaa ääriviiva
pal=[]
for cx,by,s in((250,268,1.0),(420,262,.62),(690,262,1.35),(905,250,.75),(1120,268,1.1)):
    m=int(17*s+8)
    for i in range(m):
        h=(i/m)**.9; r=(44-20*h)*s*R.uniform(.75,1.2); pal.append((cx+R.normal(0,58*s*(1-.62*h)),by-h*118*s,r,h,cx))
pal.sort(key=lambda p:p[1]) ; pal=sorted(pal,key=lambda p:-p[3])
for cx,cy,r,h,keski in pal:
    t0=3.7+h*3.4
    n=int(10+r*.55); a=U(0,2*np.pi,n); q=r*np.sqrt(U(0,.8,n)); varjo=np.sin(a)*q/r
    cc=np.where((varjo>.22)[:,None],col(['#a9b4d6','#b9bfd9','#9aa9cc','#c6c2d6'],n),col(['#fdfaf0','#f6f1e4','#fffdf6','#f3e6d2'],n)); lisaa(cx+np.cos(a)*q,cy+np.sin(a)*q*.85,a+np.pi/2,U(.30,.55,n)*r,U(3.5,6.5,n),U(2,7,n),cc,rytmi(t0,n)*.35+t0*.65,1,1,h,al=.96,imp=.95)
    m=7; a=np.linspace(np.pi*1.02,np.pi*1.98,m)+N_(.05,m); lisaa(cx+np.cos(a)*r,cy+np.sin(a)*r*.85,a+np.pi/2,r*.27,1.7,r*.035,['#5f7fae','#6d86b2','#7f94bd'],t0+.9+U(0,.5,m),1,1,h,al=.8,imp=.3)
    a=np.linspace(np.pi*1.12,np.pi*1.80,5)+N_(.06,5); lisaa(cx+np.cos(a)*r*.80,cy+np.sin(a)*r*.68,a+np.pi/2,r*.27,2.6,r*.03,['#ffffff','#fff8e6'],t0+1.0+U(0,.5,5),1,1,h,al=.95,imp=1.1)
# 2 HARJU: lyhyitä pystyvetoja, tummaa vihreää, sinistä ja violettia; kuivaa maalia
for vaihe,(cs,nn) in enumerate(((['#20342f','#1c2b3a','#2a3a34','#2c2c40'],3600),(['#35523f','#2f4a5c','#44583c','#4a4460'],1100))):
    x=U(-10,1290,nn); d=U(0,1,nn)**1.2; y=harju(x)+d*(HOR-harju(x))-3; lisaa(x,y,np.pi/2+N_(.13,nn),U(6,13,nn),U(2.0,3.6,nn),N_(1,nn),cs,rytmi(1.6+vaihe*.8,nn),2,al=.93,imp=.4)
x=np.arange(0,1290,9.)+N_(2,144); lisaa(x,harju(x)-1,np.gradient(harju(x),x),8,1.6,0,['#17232a','#24303c'],rytmi(2.3,len(x)),2,al=.75,imp=.3)
# 3 JÄRVI: vaakavetoja, voimakas sininen, liilaa päällä, pilvien heijastus
n=2300; x=U(-20,1300,n); y=HOR+3+U(0,1,n)**1.25*205; t=(y-HOR)/205
c=(1-t)[:,None]*hx('#6fa3d2')+t[:,None]*hx('#1d58ab')+R.normal(0,.04,(n,1))+R.normal(0,.015,(n,3)); o=np.argsort(y); lisaa(x[o],y[o],N_(.018,n),(16+44*t+U(0,16,n))[o],(1.7+4.2*t+U(0,1,n))[o],N_(.6,n),np.clip(c[o],0,1),rytmi(.0,n),3,2,al=.95,imp=.35)
for cx,b,s in((250,0,1.),(690,0,1.35),(1120,0,1.1)):
    n=int(46*s); d=U(4,78*s,n); lisaa(cx+N_(38*s,n),HOR+d,N_(.02,n),U(9,26,n)*s,U(1.5,3,n),0,['#cfdcee','#e6e6ea','#b7c6e6','#c8bfe0'],rytmi(6.6,n),3,2,al=.7,imp=.55)
n=200; x=U(-10,1290,n); lisaa(x,HOR+U(-1,3,n),N_(.01,n),U(14,30,n),1.5,0,['#f0dcb0','#e8d9bd','#b8c4c8'],rytmi(2.6,n),3,0,al=.85,imp=.6)
# saari
for cs,nn in((['#1d2f2c','#26382f','#2a2f45'],130),(['#3d5a3e','#5a6238'],50)):
    x=N_(52,nn)+500; e=np.exp(-((x-500)/60)**2); y=HOR+34-U(0,1,nn)*26*e; lisaa(x,y,np.pi/2+N_(.15,nn),U(4,9,nn),U(1.6,2.8,nn),0,cs,rytmi(3.8,nn),3,0,al=.95,imp=.5)
n=40; lisaa(500+N_(46,n),HOR+37+U(0,14,n),N_(.01,n),U(9,20,n),1.8,0,['#16365f','#1c2e4e','#2a3558'],rytmi(3.9,n),3,2,al=.75,imp=.3)
# 4 LINNUT (paikka lasketaan ruudussa): joutsen ryhmät 10-12, silkkiuikku 13
def joutsen(g,s,t0,peili=1):
    v='#fffdf4 #f7f3ea #ffffff'.split(); sh='#aab6d8 #b9bcd8'.split()
    n=26; a=U(0,2*np.pi,n); q=np.sqrt(U(0,1,n)); lisaa(peili*np.cos(a)*q*19*s,-6*s+np.sin(a)*q*6.5*s,-.10*peili+N_(.12,n),U(5,10,n)*s,U(1.6,2.6,n)*s,-1.5*s,np.where((np.sin(a)*q>.25)[:,None],col(sh,n,.02),col(v,n,.02)),t0+U(0,.8,n),4,g,al=.97,imp=1.)
    p=np.array([(17,-9),(22,-15),(22,-22),(19.5,-28),(21,-33),(25.5,-35)])*s
    for (x0,y0),(x1,y1) in zip(p,p[1:]): lisaa(np.array([peili*(x0+x1)/2]),np.array([(y0+y1)/2]),math.atan2(y1-y0,peili*(x1-x0)),math.hypot(x1-x0,y1-y0)*.75,2.1*s,0,v,t0+.8,4,g,al=1,imp=1.)
    lisaa(np.array([peili*29.5*s]),np.array([-33.6*s]),.25*peili,3.2*s,1.2*s,0,['#c9791f'],t0+1,4,g,al=1,imp=.6); lisaa(np.array([peili*27*s]),np.array([-34.6*s]),.2*peili,1.3*s,.9*s,0,['#17171c'],t0+1,4,g,al=1,imp=.4)
    n=16; lisaa(peili*N_(11*s,n),U(2,20,n)*s,N_(.02,n),U(5,12,n)*s,1.3*s,0,['#d9e2f0','#b5c6e6','#eef0f2'],t0+U(.4,1.2,n),4,g,al=.65,imp=.4)
joutsen(10,1.55,9.2); joutsen(11,1.25,9.8); joutsen(12,.62,10.6)
s=1.1; lisaa(np.array([0,-3.,3,0])*s,np.array([-3,-3.4,-3.2,-4.6])*s,.05,np.array([8,6,6,5])*s,1.9*s,0,['#5b3b2a','#6d4a33'],10.4,4,13,al=1,imp=.6)   # silkkiuikku: ruskea selkä, valkoinen kaula, tupsu
lisaa(np.array([6.5,7])*s,np.array([-7,-9.])*s,np.pi/2-.1,4.4*s,1.3*s,0,['#f6f2ea'],10.6,4,13,al=1,imp=.8); lisaa(np.array([7.4,6,8.])*s,np.array([-13.,-14.6,-11.6])*s,np.array([.1,-.7,.6]),np.array([2.4,2.5,2.4])*s,1.3*s,0,['#8e3d1c','#2b1c18'],10.7,4,13,al=1,imp=.6); lisaa(np.array([11.])*s,np.array([-12.8])*s,.1,2.6*s,.7*s,0,['#d99a8a'],10.7,4,13,al=1,imp=.4)
lisaa(N_(7,8),U(2,9,8),0,U(4,9,8),1.,0,['#4a3b4a','#8aa3c6','#e2e6ee'],10.8,4,13,al=.6,imp=.3)
# 5 LÄHIRANTA: kallio liilana ja okrana (Järnefelt), kanerva
ranta=lambda x:HOR+196-46*np.exp(-((x-300)/270)**2)-26*np.exp(-((x-1120)/240)**2)+6*np.sin(x/47)
for cs,nn,imp in((['#4d4038','#5a4a4e','#3f3a40','#5f5138'],1000,.5),(['#8c7a86','#a08c80','#b39f86','#7f7596'],900,.7),(['#d8c6a2','#e3d4b6','#c9b6b8'],260,1.)):
    x=U(-10,1290,nn); d=U(0,1,nn); y=ranta(x)+d*(645-ranta(x)); sl=np.gradient(ranta(x)+0,1) if False else -.12*np.sin((x-300)/200); lisaa(x,y,sl+N_(.16,nn),U(12,30,nn),U(4,9,nn),N_(1.0,nn),cs,rytmi(4.6,nn)+d*.7,5,al=.95,imp=imp)
for cs,nn in((['#7a2f55','#8f4470','#5d2a4a','#a35a86'],420),(['#3c4a26','#56602c','#7c7a34'],520),(['#c9682a','#d98f3a'],130)):
    x=np.where(R.random(nn)<.55,U(480,1290,nn),U(-10,220,nn)); y=ranta(x)+U(10,150,nn); lisaa(x,y,-np.pi/2+N_(.4,nn),U(4,10,nn),U(1.5,2.8,nn),N_(1,nn),cs,rytmi(5.8,nn),5,al=.95,imp=.7)
# 6 POIKA kivellä selin: pellavapaita, keltainen tukka; ryhmä 20 (keinuu)
PX,PY=318,452
def pala(px,py,n,an,L,w,cs,t0,g=20,imp=.7,cur=0,al=.97): lisaa(np.asarray(px,float),np.asarray(py,float),an,L,w,cur,cs,t0+R.uniform(0,.6,len(px)),6,g,0,al,imp)
n=60; a=U(0,2*np.pi,n); q=np.sqrt(U(0,1,n)); pala(PX+np.cos(a)*q*62,PY+30+np.sin(a)*q*17,n,.05,U(9,20,n),5,['#6f6574','#857a80','#5b5260'],8.2,0); n=26; pala(PX+N_(30,n),PY+17+U(-3,4,n),n,.03,U(9,17,n),3.6,['#d6c6ac','#b9a9b0'],8.5,0,1.)
def runko(n,cs,f,imp,t0,w=(2.2,3.8)):  # selkä istuessa: kapea vyötärö, leveät hartiat, pyöreä niska
    v=U(0,1,n); u=U(-1,1,n); lev=np.interp(v,[0,.35,.72,.90,1],[17,16.5,21,17,8]); ok=np.array([f(a) for a in u]); X,v2,u2,l2=(u*lev)[ok],v[ok],u[ok],lev[ok]; m=len(v2); pala(PX+X,PY+14-v2*50,m,np.pi/2-u2*.10,U(5,11,m),U(*w,m),cs,t0,imp=imp,cur=-u2*1.2)
for sg in(-1,1): n=26; v=U(0,1,n); pala(PX+sg*(12+v*20),PY+13+np.abs(v-.5)*5+N_(1.6,n),n,.10*sg,U(6,11,n),U(2.4,4,n),['#39415a','#2e354a','#4b5570'],8.9)
runko(170,['#c4b7a4','#b5adb4','#d2c5ac'],lambda u:True,.6,9.0); runko(80,['#8488aa','#9690a6','#777aa0'],lambda u:u>.25,.6,9.2); runko(95,['#f5ead2','#fff7e4','#ecdcbc'],lambda u:u<.10,1.,9.4)
for sg in(-1,1):
    n=24; v=U(0,1,n); pala(PX+sg*(19+7*np.sin(v*2.4)),PY-26+v*36,n,np.pi/2-sg*(.35-.75*v),U(5,9,n),U(2.2,3.4,n),['#f6ecd6','#e5d7ba'] if sg<0 else ['#9c9bb6','#b8aeb0'],9.5,imp=.9)
    pala(PX+sg*(17+N_(1.5,7)),PY+12+U(-2,3,7),7,.3*sg,4,1.8,['#c98a55','#b97748','#d9a06a'],9.7)
n=14; pala(PX+U(-4,4,n),PY-37-U(0,7,n),n,np.pi/2,4,2,['#c98a55','#a9683d'],9.6)
for q0,cs,imp,nn,ox in((13.,['#7d5a26','#9a7431','#6a4a20'],.6,110,0),(12.,['#c79a43','#dcb055','#b58a3a'],.9,90,-1),(9.5,['#f3d888','#ffe9ac','#e8c566'],1.1,46,-3.5)):
    a=U(0,2*np.pi,nn); q=np.sqrt(U(0,1,nn)); X=np.cos(a)*q*q0; Y=np.sin(a)*q*q0*1.05; pala(PX+ox+X,PY-55+Y,nn,np.pi/2-X/q0*.55*np.where(Y>-3,.5,1.4),U(4,8,nn),U(1.2,2.1,nn),cs,9.9,imp=imp,cur=-X*.16)
n=26; X=np.linspace(-11,11,n); pala(PX+X,PY-44+N_(1.5,n),n,np.pi/2+X*.02,U(4,7,n),1.4,['#8a6528','#c79a43','#e8c566'],10.2,imp=.8)
# 7 IKIHONGAT: oranssi latvaan päin, siniharmaa ja kaarna tyvessä; vedot runkoa pitkin
hongat=[(96,628,-60,27,31),(1010,640,-80,34,32),(1188,632,-40,23,33),(842,560,40,12,34)]
def neulas(cx,cy,r,h,g,t0,n):
    for cs,f,im in((['#12261f','#17302a','#1a2438'],1.,.5),(['#27483a','#2f5247','#24405a'],.75,.6),(['#5f7a3c','#7c8c46','#3f6a58'],.40,.8)):
        m=int(n*f); a=U(0,2*np.pi,m); q=np.sqrt(U(0,1,m)); xx=cx+np.cos(a)*q*r*1.45; yy=cy+np.sin(a)*q*r*.62-(6 if f<.5 else 0); lisaa(xx,yy,np.arctan2(yy-cy-r*.5,(xx-cx)*1.2)+N_(.35,m),U(6,14,m),U(1.8,3.4,m),N_(1.5,m),cs,rytmi(t0,m),7,g,h,al=.95,imp=im)
for tx,ty,top,w,g in hongat:
    Ht=ty-top; ker=7; t0=5.2+(g-31)*.5
    n=int(Ht*w*.055); v=U(0,1,n); u=U(-1,1,n); lev=w*(1-.42*v)
    base=np.where((v>.42)[:,None],col(['#c8552a','#d96a30','#b9482a','#e07d3c'],n),col(['#6e5a52','#7f6a5c','#5a4c55','#8c7462'],n)); sek=np.abs(v-.42)<.13; base[sek]=col(['#c08a50','#a87a52','#b56a3c'],int(sek.sum()))
    sh=u>.35; base[sh]=base[sh]*.45+hx('#3b3560')*.42; hl=(u<-.30)&(u>-.8); base[hl]=np.clip(base[hl]*.62+hx('#ffd58a')*.40,0,1)
    o=np.argsort(R.random(n)+hl*.6); lisaa((tx+u*lev/1)[o],(ty-v*Ht)[o],np.pi/2+N_(.05,n),U(13,30,n)[o],(U(2.2,4.6,n)*w/28)[o],N_(1,n),base[o],(rytmi(t0,n)+v*1.3)[o],ker,g,v[o],al=.96,imp=.8)
    n=int(w*2.4); v=U(0,.40,n); u=U(-.9,.9,n); lisaa(tx+u*w*(1-.42*v),ty-v*Ht,np.where(R.random(n)<.5,.9,-.9)+N_(.3,n),U(4,8,n),1.2,U(-2,2,n),['#2e2430','#3a2c34'],t0+1.6+U(0,1,n),ker,g,v,al=.7,imp=.2)
    for sg in(-1,1): n=int(Ht/11); v=np.linspace(0,1,n); lisaa(tx+sg*w*(1-.42*v)*1.0,ty-v*Ht,np.pi/2,9,1.3,0,['#241a26','#33222a'],t0+1.4+v,ker,g,v,al=.6,imp=.2)
for cx,cy,r,h,g,t0,n in((40,60,52,.86,31,6.4,120),(165,34,58,.9,31,6.6,130),(96,-4,70,1.,31,6.7,120),(150,120,34,.76,31,6.9,60),(930,38,60,.86,32,6.9,130),(1085,20,66,.9,32,7.,140),(1010,-6,70,1,32,7.1,110),(925,118,34,.75,32,7.2,60),(1235,64,52,.86,33,7.3,110),(1160,34,44,.92,33,7.4,90),(815,84,30,.86,34,7.2,80),(868,64,32,.92,34,7.3,80),(842,44,30,1.,34,7.4,70)): neulas(cx,cy,r,h,g,t0,n)
def oksa(p,g,h,w,cs,t0,k=7):
    p=np.array(p,float); 
    for (x0,y0),(x1,y1) in zip(p,p[1:]): lisaa(np.array([(x0+x1)/2]),np.array([(y0+y1)/2]),math.atan2(y1-y0,x1-x0),math.hypot(x1-x0,y1-y0)*.62,w,0,cs,t0,k,g,h,al=.97,imp=.7)
oksa([(98,150),(128,136),(150,122),(168,104)],31,.77,3.4,['#b9512b','#cf6a35'],6.3); oksa([(1008,150),(978,134),(948,124),(925,112)],32,.75,4,['#b9512b','#cf6a35'],6.8); oksa([(96,96),(66,84),(44,66)],31,.85,3,['#b9512b'],6.3); oksa([(1012,84),(1048,66),(1078,40)],32,.85,3.6,['#c25a2e'],6.8)
# keloranka edessä (viitekuvan kaatunut puu): vaaleaa, tumma ääriviiva, vedot oksan suuntaan
def kelo(P,w0,w1,t0):
    P=np.array(P,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; nn=int(L[-1]*w0*.05)+14
    for cs,sp,ww,im,m in((['#3a2c34','#4a3a44'],1.15,3.,.3,nn),(['#a99c98','#8d86a0','#bdb0a0'],.85,3.2,.6,nn),(['#f3ead4','#fbf6e8','#ddd2c4'],.55,2.4,1.1,nn)):
        v=np.sort(U(0,1,m))*L[-1]; xx=np.interp(v,L,P[:,0]);yy=np.interp(v,L,P[:,1]); an=np.arctan2(np.interp(v+4,L,P[:,1])-np.interp(v-4,L,P[:,1]),np.interp(v+4,L,P[:,0])-np.interp(v-4,L,P[:,0])); w=w0+(w1-w0)*v/L[-1]; q=U(-1,1,m)*w*sp-(w*.25 if sp<.6 else 0); lisaa(xx-np.sin(an)*q,yy+np.cos(an)*q,an+N_(.06,m),U(8,18,m),np.minimum(ww,w*.7),N_(1,m),cs,t0+v/L[-1]*1.3,8,al=.96,imp=im)
kelo([(470,640),(560,600),(660,584),(770,592),(880,574)],15,7,7.6); kelo([(660,584),(690,548),(684,516),(708,488)],7,2.5,8.4); kelo([(770,592),(812,556),(850,548),(872,522)],6,2.2,8.6); kelo([(560,600),(556,566),(576,540)],6,2.2,8.3); kelo([(684,516),(664,498),(660,480)],3.4,1.6,8.8)
# --- TALVI: Halosen lumi vedetään kesän päälle vasemmalta oikealle, sama paikka ja sama poika
T0=19.0; aalto=lambda x,y:T0+np.clip(x,0,1280)/1280*4.2+(1-np.clip(y,0,640)/640)*1.6
def lumi(x,y,an,L,w,cur,cs,k,g=0,h=0.,imp=1.1,al=.97,viive=0): n=len(x); t=aalto(x,y)+viive+R.uniform(0,.8,n); lisaa(x,y,an,L,w,cur,cs,t,k,g,h,al,imp,kesto=.6)
n=1700; x=U(-20,1300,n); y=U(-10,262,n); t=np.clip(y/250,0,1); c=(1-t)[:,None]*hx('#8fa3bd')+t[:,None]*hx('#ecd9cc')+R.normal(0,.022,(n,1))+R.normal(0,.012,(n,3)); o=np.argsort(y); lumi(x[o],y[o],(-.25+N_(.25,n))[o],U(28,52,n),U(7,11,n),U(-5,5,n),np.clip(c[o],0,1),1.5,imp=.45)
n=900; x=U(-10,1290,n); d=U(0,1,n); y=harju(x)+d*(HOR-harju(x))-3; lumi(x,y,np.pi/2+N_(.15,n),U(6,12,n),U(2,3.4,n),0,['#5a6a86','#74809c','#4a5874','#8f94ae'],2,imp=.5); n=520; x=U(-10,1290,n); y=harju(x)+U(0,.8,n)*(HOR-harju(x)); lumi(x,y,np.pi/2+N_(.5,n),U(3,8,n),U(1.5,2.6,n),0,['#e9e6ea','#d5d6e4','#f6efe6'],2,imp=.9,viive=.4)
n=1500; x=U(-20,1300,n); y=HOR+2+U(0,1,n)**1.2*212; t=(y-HOR)/210; cs=np.where((R.random(n)<.36)[:,None],col(['#a9b6d6','#b8b6d4','#9fb2cf'],n),col(['#f4efe8','#e9e6ec','#fbf4e9','#dfe2ee'],n)); o=np.argsort(y); lumi(x[o],y[o],N_(.03,n),(18+44*t+U(0,14,n))[o],(2.2+5*t+U(0,1,n))[o],N_(1,n),cs[o],4.5,imp=.8)
n=1500; x=U(-10,1290,n); d=U(0,1,n)**.9; y=ranta(x)+d*(645-ranta(x))-4; cs=np.where((R.random(n)<.34)[:,None],col(['#aab0d2','#b9b2d0','#98a6cc'],n),col(['#fffaf0','#f6f1ee','#fdf1e2','#e8e6f0'],n)); o=np.argsort(y); lumi(x[o],y[o],(-.12*np.sin((x-300)/200)+N_(.22,n))[o],U(16,36,n),U(5,10,n),N_(5,n),cs[o],5.5,imp=1.3)
for cx,cy,r,h,g in((40,60,52,.86,31),(165,34,58,.9,31),(150,120,34,.76,31),(96,6,60,1,31),(930,38,60,.86,32),(1085,20,66,.9,32),(1010,6,60,1,32),(925,118,34,.75,32),(1235,64,52,.86,33),(1160,34,44,.92,33),(815,84,30,.86,34),(868,64,32,.92,34),(842,44,30,1,34)):
    n=int(r*1.15); a=U(0,2*np.pi,n); q=np.sqrt(U(0,1,n)); x=cx+np.cos(a)*q*r*1.4; y=cy+np.sin(a)*q*r*.55-6; s_=np.sign(x-cx); lumi(x,y,s_*.35+N_(.25,n),U(10,22,n),U(2.6,5,n),s_*4,['#fdf9f2','#eceaf2','#ffffff','#c9cce2','#f7ead9'],7,g,h,1.3)
for tx,ty,top,w,g in hongat:
    n=int((ty-top)*.16); v=U(0,1,n); lumi(tx-w*(1-.42*v)*U(.55,1.02,n),ty-v*(ty-top),np.pi/2+N_(.04,n),U(9,22,n),U(1.8,3.4,n),0,['#f6f1ee','#dcdcec','#ffffff'],7,g,v,1.2)
for P,w in(([(470,628),(560,588),(660,574),(770,582),(880,567)],7),([(664,574),(686,544),(680,514)],3.),([(774,582),(812,549),(850,541)],2.8)):
    P=np.array(P,float); m=int(np.hypot(*(P[-1]-P[0]))/3.2); v=np.linspace(0,len(P)-1,m); xx=np.interp(v,range(len(P)),P[:,0]);yy=np.interp(v,range(len(P)),P[:,1]); an=np.arctan2(np.gradient(yy),np.gradient(xx)); lumi(xx,yy+N_(w*.3,m),an,U(9,18,m),w*.62,2,['#ffffff','#f6f0ea','#dfe0ee'],8,0,0,1.4)
n=22; u=U(-1,1,n); lumi(PX+u*17,PY-33+np.abs(u)*5+U(-1.5,1.5,n),u*.45,U(6,10,n),U(2,3.2,n),1.5,['#ffffff','#eceaf4'],6,20,0,1.4,viive=1.6); n=16; u=U(-1,1,n); lumi(PX+u*9,PY-66+np.abs(u)*4,u*.6,U(5,8,n),2.2,1.5,['#ffffff','#f1eef4'],6,20,0,1.4,viive=1.9); n=26; lumi(PX+N_(34,n),PY+19+U(-2,5,n),.02,U(9,18,n),3.6,1,['#ffffff','#e6e4f0'],6,0,0,1.4,viive=1.2)
V=np.vstack(V); V=V[np.lexsort((V[:,12],V[:,16]))] if False else V[np.argsort(V[:,16],kind='stable')]
print('vetoja',len(V))
def paikka(g,t):
    ui=lambda a,b:np.clip((t-a)/(b-a),0,1)
    if g==10: return 560+10.5*(t-9),424+1.6*math.sin(t*1.1)
    if g==11: return 486+10.2*(t-9),404+1.4*math.sin(t*1.1+1)
    if g==12: return 790-3.2*(t-9),336+.6*math.sin(t)
    return 640+2.4*(t-10),352+.7*math.sin(t*1.3+.4)
def ruutu(t):
    im=np.empty((H,W,3),np.float32); im[:]=hx('#6d5040'); kan=ruutu.kan; im*=(.80+.28*kan)[...,None]; hg=np.zeros((H,W),np.float32)
    S=V.copy(); g=S[:,14]; h=S[:,15]
    # vedot liikkuvat asian mukana
    for gg,(tx,ty,top,w,_) in zip((31,32,33,34),[(a[0],a[1],a[2],a[3],0) for a in hongat]):
        m=g==gg; A=(15+3*math.sin(t*.37+gg))*(math.sin(t*.95+gg*1.7)+.35*math.sin(t*1.9+gg)); S[m,0]+=A*h[m]**2; S[m,2]+=.05*A/15*h[m]
        lat=m&(h>.7); S[lat,0]+=1.6*np.sin(t*2.6+S[lat,1]*.05+S[lat,0]*.03); S[lat,1]+=1.3*np.sin(t*2.2+S[lat,0]*.05)
    m=g==1; S[m,1]-=(t-6)*1.15*h[m]*(t>6); S[m,0]+=(t-6)*1.5*(t>6)
    m=g==2; S[m,0]+=(2.+5*(S[m,1]-HOR)/200)*np.sin(t*1.05+S[m,1]*.09)
    m=g==20; k=.050*math.sin(t*1.75); dy=S[m,1]-(PY+16); dx=S[m,0]-PX; S[m,0]=PX+dx-k*dy; S[m,1]=PY+16+dy+k*dx*.25; S[m,2]+=k
    for gg in(10,11,12,13):
        m=g==gg; a,b=paikka(gg,t); S[m,0]+=a; S[m,1]+=b
        if gg==13:   # silkkiuikku sukeltaa ja nousee
            sy=np.clip(1-abs(t-16.4)/.5,0,1) if t<16.4 else (1. if t<18 else 0.); S[m,9]*=(1-sy) if t<16.4 else (0. if t>=16.4 else 1.)
        else: S[m,9]*=np.clip((T0+1.2-t)/1.,0,1) if False else 1.
    p=np.clip((t-S[:,12])/S[:,13],0,1); S[:,12]=p; A=S[:,[0,1,2,3,4,5,6,7,8,9,10,11,12]].astype(np.float32); A[:,[0,1,3,4,5]]*=K; A=A[(p>0)&(A[:,9]>0)]
    maalaa(im,hg,A,B); return viimeistele(im,hg,kan,K)
ruutu.kan=kangas(H,W,K)
if __name__=='__main__':
    ulos=sys.argv[1]; ajat=eval(sys.argv[2])
    import time
    for i,t in enumerate(ajat): a=time.time(); im=ruutu(t); cv2.imwrite(f'{ulos}_{i:04d}.png',im[...,::-1]); 
    print('viimeinen ruutu',round(time.time()-a,2),'s')
