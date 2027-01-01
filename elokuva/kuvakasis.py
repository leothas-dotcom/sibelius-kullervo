"""Kuvakäsikirjoitus puhelimelle ennen yhtään renderöintiä: valmiin elokuvan ruudut ja uuden tarinan lauseet, UUTTA-merkki siihen, mitä ei vielä ole.
Ajo juuresta: .venv/Scripts/python.exe elokuva/kuvakasis.py -> runs/elokuva_v8/Tule_kotiin_kuvakasikirjoitus.pdf. Tarina: docs/kasikirjoitus.md. Lista K = (aika, ruudun sekunti videossa, lause, mitä uutta)."""
import os,shutil,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
W,H=1080,1920; F='C:/Windows/Fonts/'
f=lambda n,k: ImageFont.truetype(F+n,k)
T,TB,G,GB=f('segoeui.ttf',31),f('seguisb.ttf',31),f('georgia.ttf',44),f('georgiab.ttf',92)
TAUSTA,KULTA,VALKO,HARMAA=(13,16,22),(226,178,92),(236,236,232),(150,156,168)
VIDEO,TMP='runs/elokuva_v7/Kullervo_4K.mp4','build/kuvakasis'
os.makedirs(TMP,exist_ok=True)
def ruutu(t):
    p=f'{TMP}/{t}.jpg'
    if not os.path.exists(p): subprocess.run(['ffmpeg','-v','error','-nostdin','-ss',str(t),'-i',VIDEO,'-frames:v','1','-vf','scale=1280:-2','-q:v','3','-y',p],check=True)
    return Image.open(p).convert('RGB')
def rivita(d,s,fo,lev):
    r=[];n=''
    for w in s.split():
        if d.textlength((n+' '+w).strip(),font=fo)<=lev: n=(n+' '+w).strip()
        else: r.append(n); n=w
    return r+[n]
def poika(k):
    """Luonnos: pieni poika kädet levällään vanhaan valokuvaan, k = korkeus px. Valo vasemmalta, pehmeä varjostus, ei piirrosviivoja."""
    u=8; h=k*u; w=int(h*1.02); cx=w//2; y=lambda a:int(a*h); iho,paita,housu,sukka,tukka=(214,166,132),(206,203,192),(58,60,70),(44,84,160),(214,176,84)
    def osa(piirra,vari,vahva=.62,sumu=.010):
        m=Image.new('L',(w,h),0); piirra(ImageDraw.Draw(m)); m=m.filter(ImageFilter.GaussianBlur(h*.0025)); a=np.asarray(m).astype(float)/255
        g=np.asarray(m.filter(ImageFilter.GaussianBlur(h*sumu*2.4))).astype(float)/255; g=g-np.roll(g,int(h*.022),1); v=np.clip(.80+vahva*2.2*g,.34,1.22)
        return a,np.array(vari)[None,None,:]*v[...,None]
    L=[]
    for q in(-1,1):
        L.append(osa(lambda d:d.line([(cx+q*y(.050),y(.56)),(cx+q*y(.060),y(.75))],fill=255,width=y(.058)),iho))
        L.append(osa(lambda d:(d.line([(cx+q*y(.058),y(.73)),(cx+q*y(.062),y(.955))],fill=255,width=y(.050)),d.ellipse([cx+q*y(.075)-y(.042),y(.935),cx+q*y(.075)+y(.046),y(.982)],fill=255)),sukka))
        L.append(osa(lambda d:(d.line([(cx+q*y(.22),y(.262)),(cx+q*y(.365),y(.222)),(cx+q*y(.40),y(.208))],fill=255,width=y(.032),joint='curve'),d.ellipse([cx+q*y(.415)-y(.026),y(.182),cx+q*y(.415)+y(.026),y(.226)],fill=255)),iho))
        L.append(osa(lambda d:d.line([(cx+q*y(.075),y(.268)),(cx+q*y(.16),y(.278)),(cx+q*y(.25),y(.254))],fill=255,width=y(.060),joint='curve'),paita))
    L.append(osa(lambda d:d.polygon([(cx-y(.092),y(.44)),(cx+y(.092),y(.44)),(cx+y(.108),y(.60)),(cx+y(.012),y(.60)),(cx,y(.53)),(cx-y(.012),y(.60)),(cx-y(.108),y(.60))],fill=255),housu))
    L.append(osa(lambda d:(d.polygon([(cx-y(.050),y(.222)),(cx+y(.050),y(.222)),(cx+y(.108),y(.255)),(cx+y(.094),y(.47)),(cx-y(.098),y(.47)),(cx-y(.108),y(.255))],fill=255)),paita,.8))
    L.append(osa(lambda d:d.rectangle([cx-y(.026),y(.18),cx+y(.026),y(.235)],fill=255),(178,132,104)))
    L.append(osa(lambda d:d.ellipse([cx-y(.053),y(.045),cx+y(.053),y(.192)],fill=255),(186,136,106),1.1)); L.append(osa(lambda d:d.ellipse([cx-y(.046),y(.108),cx+y(.046),y(.150)],fill=120),(120,80,60),.1,.02))
    L.append(osa(lambda d:(d.pieslice([cx-y(.068),y(.018),cx+y(.066),y(.165)],176,364,fill=255),d.polygon([(cx-y(.066),y(.090)),(cx-y(.050),y(.145)),(cx-y(.040),y(.098))],fill=255),d.polygon([(cx+y(.064),y(.090)),(cx+y(.052),y(.150)),(cx+y(.040),y(.098))],fill=255),d.polygon([(cx-y(.050),y(.085)),(cx-y(.010),y(.108)),(cx+y(.046),y(.082))],fill=255)),tukka,.9))
    C=np.zeros((h,w,3)); A=np.zeros((h,w))
    for a,c in L: C=C*(1-a[...,None])+c*a[...,None]; A=A*(1-a)+a
    C=np.where(A[...,None]>1e-3,C/np.maximum(A[...,None],1e-3),0)
    im=Image.fromarray(np.dstack([np.clip(C,0,255),A*255]).astype(np.uint8),'RGBA'); return im.resize((w//u,k),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))
def rakeinen(im,m,siemen=1):
    a=np.asarray(im).astype(float); return Image.fromarray(np.clip(a+np.random.default_rng(siemen).normal(0,m,a.shape[:2])[...,None],0,255).astype(np.uint8))
def valokuva(w,h):
    k=ruutu('700').crop((600,40,1232,578)); k=ImageOps.fit(k,(w,h)).convert('RGBA'); p=poika(int(h*.60)); x0,y0=int(w*.415)-p.width//2,int(h*.965)-p.height
    va=Image.new('RGBA',k.size,(0,0,0,0)); a=p.split()[3]; ma=Image.new('RGBA',p.size,(18,10,4,150)); ma.putalpha(a.point(lambda q:int(q*.55))); lit=ma.resize((p.width,int(p.height*.16))); va.alpha_composite(lit,(x0+int(w*.03),int(h*.965)-int(lit.height*.55))); k.alpha_composite(va.filter(ImageFilter.GaussianBlur(3)))
    k.alpha_composite(p,(x0,y0)); u=6; sa=Image.new('RGBA',(60*u,60*u),(0,0,0,0)); d=ImageDraw.Draw(sa)
    for i,c in((0,(128,22,20)),(1,(168,34,30))):
        q=(8+i*17)*u; d.rounded_rectangle([q,8*u,q+13*u,48*u],4*u,fill=c); d.rounded_rectangle([q,40*u,q+22*u,50*u],5*u,fill=c); d.rectangle([q+3*u,12*u,q+5*u,38*u],fill=tuple(min(255,int(z*1.35)) for z in c))
    t=int(h*.15); k.alpha_composite(sa.resize((t,t),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8)),(int(w*.61),int(h*.80)))
    a=np.asarray(k.convert('RGB').filter(ImageFilter.GaussianBlur(.5))).astype(float); g=a.mean(2,keepdims=True); a=g+(a-g)*.80; a=a*.84+np.array([40,31,16]); return rakeinen(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),6)
def ovikamera(w,h,teksti=True):
    L=ImageOps.grayscale(ruutu('628')); a=np.asarray(ImageOps.autocontrast(L,cutoff=.6)).astype(float); H0,W0=a.shape
    yy,xx=np.mgrid[0:540,0:1080]; nx,ny=(xx-540)/540,(yy-270)/270; r2=(nx*.9)**2+(ny*.62)**2; k=(1+.20*r2)/1.10                     # kuva pullistuu niin kuin ovikamerassa
    X=np.clip(W0*.5+nx*k*W0*.5+W0*.06,0,W0-1).astype(int); Y=np.clip(H0*.5+ny*k*H0*.5,0,H0-1).astype(int); a=a[Y,X]*np.clip(1.22-.55*r2*1.4,.05,1.2); a[::3]*=.88
    im=rakeinen(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGB'),9); d=ImageDraw.Draw(im); kx,ky0,ky1=.535,.10,.70
    if not teksti: q=int(540*w/h); c=int(1080*kx); return im.crop((c-q//2,0,c-q//2+q,540)).resize((w,h),Image.LANCZOS)
    d.text((28,20),'OVI   22.03.2027  21:14:07',font=f('consola.ttf',24),fill=(215,222,218)); x0,x1,y0,y1=int(1080*(kx-.12)),int(1080*(kx+.12)),int(540*ky0),int(540*ky1); d.rectangle([x0,y0,x1,y1],outline=(232,60,48),width=4); d.rectangle([x0,y1,x1,y1+46],fill=(232,60,48)); d.text(((x0+x1)/2,y1+23),'TUNTEMATON',font=f('seguisb.ttf',32),fill=(255,255,255),anchor='mm')
    return im.resize((w,h),Image.LANCZOS)
def paperi(kuva,nimi,rivit,w=560,h=780,siemen=3):
    p=Image.new('RGB',(w,h),(246,246,242)); d=ImageDraw.Draw(p); m=f('arialbd.ttf',78); d.text((w/2,58),'KADONNUT',font=m,fill=(20,20,22),anchor='mm'); p.paste(kuva,((w-kuva.width)//2,112))
    y=112+kuva.height+44; d.text((w/2,y),nimi,font=f('arialbd.ttf',46),fill=(20,20,22),anchor='mm'); y+=62
    for s,k in rivit: d.text((w/2,y),s,font=f('arialbd.ttf',k),fill=(20,20,22),anchor='mm'); y+=int(k*1.28)
    return rakeinen(p,3,siemen)
def lasissa(p,lkm,lev=1080,kor=900):
    t=ImageOps.fit(ruutu('74'),(lev,kor)).filter(ImageFilter.GaussianBlur(16)); t=Image.fromarray((np.asarray(t)*.62).astype(np.uint8)).convert('RGBA'); r=np.random.default_rng(8)
    for i in range(lkm,0,-1):
        u=i/lkm; v=Image.new('RGBA',p.size,(int(238-42*u),int(232-62*u),int(212-92*u),255)); q=v.rotate(float(r.normal(0,3.2)),expand=True,resample=Image.BICUBIC); t.alpha_composite(q,(int((lev-q.width)/2+r.normal(0,30)),int((kor-q.height)/2+r.normal(0,16)+6)))
    va=Image.new('RGBA',(lev,kor),(0,0,0,0)); ImageDraw.Draw(va).rectangle([(lev-p.width)//2+10,(kor-p.height)//2+12,(lev+p.width)//2+12,(kor+p.height)//2+14],fill=(0,0,0,130)); t.alpha_composite(va.filter(ImageFilter.GaussianBlur(10)))
    q=p.convert('RGBA').rotate(-.8,expand=True,resample=Image.BICUBIC); t.alpha_composite(q,((lev-q.width)//2,(kor-q.height)//2)); return t.convert('RGB')
def kortti(s):
    a=np.linspace(0,1,540)[:,None,None]; im=Image.fromarray(np.broadcast_to((np.array([24,34,54])*(1-a)+np.array([12,15,22])*a),(540,W,3)).astype(np.uint8).copy()); d=ImageDraw.Draw(im); r=rivita(d,s,G,860); y=270-len(r)*31
    for x in r: d.text((W/2,y+30),x,font=G,fill=VALKO,anchor='mm'); y+=62
    return im
P1=paperi(valokuva(470,400),'KULLERVO, 8 v.',[('TULE KOTIIN.',50),('ISÄ JA ÄITI',50),('ODOTTAVAT.',50)]); P2=paperi(ovikamera(470,400,False),'KULLERVO, 20 v.',[('TULE TAKAISIN.',50),('ÄITI ODOTTAA.',50)],siemen=5)
K=[("0:39","45","Paperin tuoja on bussissa, jonka perävalot vielä näkyvät. Hän ei jää odottamaan aamua vaan polkee perään.",0),
("1:12","74","Jää halkeilee hänen takanaan. Tie kiertää tunturin. Hän ei malta kiertää.",0),
("1:24","96","Punainen piste kiertää, kultainen oikaisee. Sitten ketju katkeaa umpihangessa.",0),
("1:48","112","Torvi laulaa yksin. Porolauma, ja pieni vasa emänsä kyljessä.","vasa"),
("2:04","133.5","Vasa tulee neljä askelta häntä kohti. Väliä on metri. Pitäisi vain odottaa.","vasa"),
("2:14","136","Hän harppaa. Lumi romahtaa, lauma pakenee, ja vasa jää yksin. Niin kuin hän itse.","vasa"),
("2:45","182","Hän luovuttaa, kääntää selkänsä ja kävelee. Silloin vasa lähtee kulkemaan hänen jäljissään.","vasa"),
("3:05","203","Nyt hän istuu ja odottaa, ja emä hakee vasan. Lauma laukkaa.","vasa"),
("3:54","252","Hän on pysäkillä ennen bussia: ÄIJÖLÄ 12 MIN. Hän piirtää kuvan talon ja koputtaa sen oveen, ensin liian kovaa, sitten aivan hiljaa.",0),
("4:20","262","Paperi rapisee tuulessa. Pöllön pää kääntyy joka rapinalla: hiiri?",0),
("5:01","325","Pöllö vie paperin, ja hän juoksee perään. Hänellä on kolme minuuttia aikaa.","paperi"),
("5:33","341","Sillä välin paperin kirjoittaja seisoo pysäkillä, piirretyn talon edessä. Bussi lähtee.","varjo"),
("5:51","375","Hän lähtee kävelemään yöllä järven yli.",0),
("6:33","399.5","Nainen on vastarannan pysäkillä. Hän huutaa: täällä! Lumi peittää kaiken.","vastaranta"),
("6:55","428","Hän ei enää liiku. Neljä sointua, ja lamput sammuvat hänen ympäriltään.",0),
("7:14","441","Aurinko. Tolpassa on sama paperi: tule kotiin. Hän levittää kätensä niin kuin poika kuvassa.","paperi"),
("7:35","485","Hän istuu ja odottaa. Joutsenet tulevat, ja bussi pysähtyy itsestään.",0),
("8:13","512","Joka pysäkillä on valkoinen paperi. Hän harjoittelee ikkunaan pojan hymyä.","paperit"),
("9:16","568","Sama mökki kuin kuvassa. Torven laulu palaa kaikilla jousilla, lämpimänä.",0),
("9:27",None,"Portaalla isot saappaat ja pienet punaiset. Lumi on lakaistu niiden ympäriltä.","koko kuva"),
("9:52","592","Hän koputtaa varovasti ja odottaa. Joku tulee oven taakse ja pysähtyy.",0),
("10:24","OVI","Hän levittää kätensä niin kuin poika kuvassa: minä se olen. Sisällä ruudulla näkyy tämä.","koko kuva, luonnos"),
("10:43","646","Ikkunat pimenevät yksi kerrallaan. Hän hakkaa ovea.",0),
("11:10","700","Pojan kuva alkaa elää: kesä, ja isän varjo ovella.",0),
("11:59","712","Hänen takanaan lukko vaihtuu vihreäksi, ja kahva alkaa painua alas. Kymmenen sekuntia vielä.","valo ja kahva"),
("12:10","744","Hän lyö. Kahva ponnahtaa takaisin. Ovi halkeaa, ja pienet saappaat ovat lumessa.",0),
("12:49","774","Ovi aukeaa hänen takanaan. Miehen varjo tulee hänen viereensä, samanlainen kuin kuvassa.",0),
("12:55","780","Hän kääntyy ja syöksyy syliin, niin kuin vasan luo. Ovi lyödään kiinni.","syöksy"),
("13:29","788","Hän nostaa pienet saappaat pystyyn ja lähtee. Kukaan ei näe sitä.","saappaat"),
("13:43","829","Ikkunaan syttyy valo. Hän ei käänny.",0)]
def lohko(s,y,ai,ku,te,uusi):
    im=kortti('Hänen kenkänsä on yhtä iso kuin isän.') if ku is None else ovikamera(W,540) if ku=='OVI' else ruutu(ku).resize((W,540),Image.LANCZOS); s.paste(im,(0,y)); d=ImageDraw.Draw(s); yy=y+548; x=36; d.text((x,yy),ai,font=TB,fill=KULTA); x+=int(d.textlength(ai,font=TB))+18
    sanat=te.split(); r1=''; 
    while sanat and d.textlength((r1+' '+sanat[0]).strip(),font=T)<=W-36-x: r1=(r1+' '+sanat.pop(0)).strip()
    d.text((x,yy),r1,font=T,fill=VALKO)
    if sanat: d.text((36,yy+40),' '.join(sanat),font=T,fill=VALKO)
    if uusi:
        t='UUTTA: '+uusi; l=d.textlength(t,font=f('seguisb.ttf',24)); d.rounded_rectangle([W-l-50,y+18,W-18,y+58],10,fill=(13,16,22)); d.text((W-34-l,y+22),t,font=f('seguisb.ttf',24),fill=KULTA)
S=[]
s=Image.new('RGB',(W,H),TAUSTA); d=ImageDraw.Draw(s); s.paste(lasissa(P1,7),(0,0)); d.text((60,940),'Tule kotiin',font=GB,fill=VALKO); d.text((62,1056),'Kullervo, I osa. Uusi tarina, ehdotus 2.1.2027',font=T,fill=HARMAA); y=1124
for t,c in (("Kullervolle on sanottu, ettei kukaan enää etsi häntä. Eräänä iltana hän näkee bussipysäkin lasissa katoamisilmoituksen itsestään, kahdeksanvuotiaana. Paperi on teipattu siihen juuri äsken. Hän lähtee sen tuojan perään, ja koko yön kaksi ihmistä etsii toisiaan ja menee toistensa ohi.",VALKO),("Häntä on odotettu kaksitoista vuotta. Hän ei malta odottaa kymmentä sekuntia.",KULTA),("Kuvat ovat nykyisestä elokuvasta. Kultainen merkki kertoo, mitä uutta kohtaukseen tulisi. Ilmoitukset ja ovikamera ovat luonnoksia.",HARMAA)):
    fo=f('segoeui.ttf',39) if c!=HARMAA else f('segoeui.ttf',33)
    for r in rivita(d,t,fo,W-120): d.text((60,y),r,font=fo,fill=c); y+=55 if c!=HARMAA else 45
    y+=34
S.append(s)
for i in range(0,len(K),3):
    s=Image.new('RGB',(W,H),TAUSTA)
    for j,k in enumerate(K[i:i+3]): lohko(s,j*640,*k)
    S.append(s)
s=Image.new('RGB',(W,H),TAUSTA); d=ImageDraw.Draw(s); s.paste(lasissa(P2,8),(0,0)); d.text((60,950),'13:47',font=f('seguisb.ttf',40),fill=KULTA); y=1014
for t,c in (("Yksi lyhyt sointu. Sama lasi kuin alussa, ja siinä uusi paperi. Kuva on ovikamerasta.",VALKO),("Äiti tunsi hänet. Hän ei tiedä sitä. Ja isää ei enää mainita.",VALKO),("Toinen osa vastaa: mies ovella ei ollut isä.",KULTA)):
    fo=f('segoeui.ttf',46)
    for r in rivita(d,t,fo,W-120): d.text((60,y),r,font=fo,fill=c); y+=66
    y+=44
S.append(s)
S[0].save('runs/elokuva_v8/Tule_kotiin_kuvakasikirjoitus.pdf',save_all=True,append_images=S[1:],quality=84,resolution=150)
shutil.rmtree(TMP); print(len(S),'sivua',round(os.path.getsize('runs/elokuva_v8/Tule_kotiin_kuvakasikirjoitus.pdf')/1e6,1),'Mt')
