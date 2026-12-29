"""Valitut tallenteet valmiiksi liikkeeksi: ../liike/<nimi>.npz. Tasoitetaan vain mittausväri (nollavaiheinen suodin), ilmettä ei muuteta eikä venytetä.
Lepokorjaus: jokaisen ihmisen oma lepoilme vähennetään, muuten luomet ja kulmat jäävät puolitiehen kiinni ("äreä")."""
import sys,json,numpy as np; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))      # ajetaan kansiossa build/osa2/kasvot2/haku
from scipy.signal import butter,filtfilt,medfilt
from tarkka import lataa; import ratkaise as Z
N=Z.NIMET; IX={n:i for i,n in enumerate(N)}; HYMY=[i for i,n in enumerate(N) if any(k in n for k in("Smile","UpperUp","Dimple","jawOpen","LowerDown","mouthPress"))]; YLEIS=dict(browInnerUp=.08,browOuterUpLeft=.12,browOuterUpRight=.12,browDownLeft=.04,browDownRight=.04,mouthShrugLower=.06,mouthPressLeft=.03,mouthPressRight=.03); KATSE=[i for i,n in enumerate(N) if n.startswith("eyeLook")]
def alip(X,f,fps):
    b,a=butter(2,min(f/(fps/2),.95)); return filtfilt(b,a,X,axis=0,padlen=min(len(X)-1,int(fps)))
def taydenna(X):
    X=X.reshape(len(X),-1).copy(); ok=np.isfinite(X[:,0]); i=np.arange(len(X)); 
    for j in range(X.shape[1]): X[~ok,j]=np.interp(i[~ok],i[ok],X[ok,j])
    return X,ok
def iiris(Y):
    """Katseen kulma silmäkuopassa asteina iiriksen paikasta: [n,(vasen,oikea),(sivu + = hänen vasempaansa, pysty + = ylös)]"""
    r=[]
    for ulko,sisa,ii in((263,362,473),(33,133,468)):
        a,b=Y[:,ulko],Y[:,sisa]; w=np.linalg.norm((a-b)[:,:2],axis=1); u=(Y[:,263]-Y[:,33]); u[:,2]=0; u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.stack([-u[:,1],u[:,0],0*u[:,0]],1); d=Y[:,ii]-(a+b)/2; r.append(np.degrees(np.stack([np.arcsin(np.clip((d*u).sum(1)/(.37*w),-1,1)),np.arcsin(np.clip((d*v).sum(1)/(.37*w),-1,1))],1)))
    return np.stack(r,1)
def aukko(Y):
    r=[]
    for a,b in(([(159,145),(158,153),(160,144)],(33,133)),([(386,374),(385,380),(387,373)],(263,362))): r.append(np.mean([np.linalg.norm((Y[:,p]-Y[:,q])[:,:2],axis=1) for p,q in a],0)/np.linalg.norm((Y[:,b[0]]-Y[:,b[1]])[:,:2],axis=1))
    return np.mean(r,0)
def kulma(Y): w=np.linalg.norm((Y[:,33]-Y[:,263])[:,:2],axis=1); f=lambda q,e:(Y[:,q,1].mean(1)-Y[:,e,1].mean(1))/w; return (f([52,65,66,107,55],[133,33])+f([282,295,296,336,285],[362,263]))/2
def omaan(P,W,X,s):
    Q=P.astype(float).copy(); Q[...,1:]*=-1; Y=np.zeros_like(Q)
    for i in range(len(Q)): c,R,t=Z.sovita(Q[i,:468],X+np.tensordot(W[i],s.B,1),s.jp); Y[i]=c*Q[i]@R.T+t
    return Y
def tee(nimi,id,a,b,lepo,kamera=None,geo=0.,nolla=None,katsekerroin=1.,silmalepo=None,yleislepo=(),perus=None,katse_alas=0.,nollaa=(),**meta):
    d=lataa(id); fps=float(d["fps"]); m=(d["t"]>=a-1e-6)&(d["t"]<=b+1e-6); t=d["t"][m]-d["t"][m][0]; raaka=Z.verkko(d)[m]; raaka,ok=taydenna(raaka)
    li,la,lb=lepo; l=lataa(li or id); lm=(l["t"]>=la)&(l["t"]<=lb)&l["loytyi"]; L=np.median(Z.verkko(l)[lm],0)
    if meta.pop("hymylepo",False): L[HYMY]=0                                   # lepokohdassa on jo hymyä: hymyn lihaksia ei vähennetä
    sl,sa,sb=silmalepo or lepo; sd=lataa(sl or li or id) if not silmalepo else lataa(sl or id); sm_=(sd["t"]>=sa)&(sd["t"]<=sb)&sd["loytyi"]
    if silmalepo: e_=[i for i,n in enumerate(N) if n.startswith(("eye","brow"))]; L[e_]=np.median(Z.verkko(sd)[sm_],0)[e_]      # silmien ja kulmien lepo eri hetkestä kuin suun
    for i,n in enumerate(N):                                                   # surullisella pätkällä ei ole omaa lepoa: näissä lihaksissa vähennetään kirjaston lasten keskimääräinen lepotaso, muuten suru häviää
        if n.startswith(tuple(yleislepo)): L[i]=min(L[i],YLEIS.get(n,0))
    A=Z.lepokorjaus(raaka,L); s=Z.Ratkaisu(); X=s.lepomuoto(l["pisteet"][lm][::max(1,lm.sum()//15)]); P,_=taydenna(d["pisteet"][m]); P=P.reshape(len(t),478,3); G,S,e=s(P,X,A)
    if geo:                                                                    # hymyn ajoitus pisteistä: verkon oma arvo hyppää, huulen todellinen liike ei
        for k in(("mouthSmileLeft","mouthSmileRight"),):
            j=[IX[q] for q in k]; g=G[:,j]; q=np.percentile(A[:,j].mean(1),95)/max(np.percentile(g.mean(1),95),.05); A[:,j]=(1-geo)*A[:,j]+geo*np.clip(g*q,0,1)
    Y=omaan(P,G,X,s); YL=omaan(sd["pisteet"][sm_],np.zeros((sm_.sum(),52)),X,s)          # pisteet pään omaan asentoon
    # kulmat: verkko liioittelee kulmien painumista naurussa; rajataan siihen, minkä verran kulma oikeasti laskee pisteistä mitattuna
    I=[IX["browDownLeft"],IX["browDownRight"]]; taysi=kulma(s.X0[None]+s.B[I].sum(0)[None])[0]-kulma(s.X0[None])[0]; mit=np.clip((kulma(Y)-np.median(kulma(YL)))/taysi,0,1); A[:,I]=np.minimum(A[:,I],mit[:,None]+.03)
    # luomet: silmäaukko mitataan pisteistä (1 = oma lepo, 0.12 = kiinni) ja luomi asetetaan niin, että saman pään silmäaukko on siristyksen kanssa yhtä suuri
    J=[IX["eyeBlinkLeft"],IX["eyeBlinkRight"]]; SI=[IX["eyeSquintLeft"],IX["eyeSquintRight"]]; E=aukko(Y)/np.median(aukko(YL)); mitta=lambda w:aukko((s.X0+np.tensordot(w,s.B,1))[None])[0]; w0=np.zeros(52); m0=mitta(w0); kii=.12
    for i in range(len(E)):
        tavoite=np.clip((E[i]-kii)/(1-kii),0,1); w=np.zeros(52); w[SI]=A[i,SI]; a0=mitta(w)/m0; w[J]=1; a1=mitta(w)/m0; m_=np.clip((a0-max(tavoite,a1))/max(a0-a1,1e-3),0,1); v_=np.clip((m_-.45)/.3,0,1); v_=v_*v_*(3-2*v_); A[i,J]=A[i,J]*(1-v_)+m_*v_   # räpäys mitatusta aukosta, hidas kavennus (hymy) verkon arvosta: muuten silmät jäävät raolleen
    M,_=taydenna(d["matriisi"][m]); M=M.reshape(-1,4,4)[:,:3,:3]; M=M/np.linalg.norm(M,axis=1,keepdims=True); K=iiris(Y); K=np.stack([medfilt(K[:,i,j],3) for i in(0,1) for j in(0,1)],1).reshape(-1,2,2)
    if kamera is not None:                                                     # hetki, jolloin hän katsoo suoraan kameraan: siitä nollakohta
        km=(t+a>=kamera[0])&(t+a<=kamera[1])&(A[:,[IX["eyeBlinkLeft"],IX["eyeBlinkRight"]]].mean(1)<.25); c=np.einsum("nij,i->nj",M[km],np.array([0,0,1.])); suunta=np.degrees(np.stack([np.arctan2(c[:,0],c[:,2]),np.arcsin(c[:,1])],1)); nolla=np.median(K[km]-suunta[:,None],0)
    elif nolla is None: nolla=np.median(K,0)
    K=np.clip((K-np.array(nolla))*katsekerroin,-42,42); bl=A[:,[IX["eyeBlinkLeft"],IX["eyeBlinkRight"]]].mean(1); kiinni=bl>.55
    if kiinni.any() and (~kiinni).sum()>5:                                     # luomi kiinni: iiristä ei näy, katse jatkuu edellisestä seuraavaan
        i=np.arange(len(t)); K=K.reshape(-1,4); [K.__setitem__((kiinni,j),np.interp(i[kiinni],i[~kiinni],K[~kiinni,j])) for j in range(4)]; K=K.reshape(-1,2,2)
    if katse_alas:                                                             # pitkään (yli 0,5 s) alas laskeutunut luomi on alas katsomista eikä räpäys: iiris jää luomen alle, joten katseen kulma saadaan luomesta (luomi seuraa silmää). Räpäykset jäävät räpäyksiksi
        w_=2*int(.27*fps)+1; m_=medfilt(np.pad(A[:,J].mean(1),w_,mode="edge"),w_)[w_:-w_]; m_=np.clip((m_-.05)/.95,0,1); K[...,1]-=katse_alas*m_[:,None]; A[:,J]=np.clip(A[:,J]-.85*m_[:,None],0,1)
    # suodatus: vain mittausväri
    nopeat=[i for i,n in enumerate(N) if "Blink" in n or n.startswith("jaw") or "Wide" in n]; hitaat=[i for i in range(52) if i not in nopeat]; F=A.copy(); F[:,nopeat]=alip(A[:,nopeat],10,fps); F[:,hitaat]=alip(A[:,hitaat],5,fps); K=alip(K.reshape(-1,4),8,fps).reshape(-1,2,2); k=K.mean(1)
    y=np.degrees(np.stack([np.unwrap(np.arctan2(M[:,0,2],M[:,2,2])),np.arcsin(np.clip(M[:,1,2],-1,1)),np.unwrap(np.arctan2(M[:,1,0],M[:,1,1]))],1)); y=alip(y,3.5,fps)
    g=lambda x:np.clip(x,0,1); F[:,KATSE]=0
    for e_,(ulos,sisa) in enumerate((("eyeLookOutLeft","eyeLookInLeft"),("eyeLookInRight","eyeLookOutRight"))):
        q="Left" if e_==0 else "Right"; F[:,IX[ulos]]=g(K[:,e_,0]/35); F[:,IX[sisa]]=g(-K[:,e_,0]/35); F[:,IX["eyeLookUp"+q]]=g(k[:,1]/30); F[:,IX["eyeLookDown"+q]]=g(-k[:,1]/35)
    f=lambda q:F[:,IX[q]]
    for q in("Left","Right"): F[:,IX["cheekSquint"+q]]=.232*f("mouthSmile"+q)+.078*f("eyeSquint"+q)+.218*f("mouthUpperUp"+q)+.482*f("mouthSmile"+q)*f("eyeSquint"+q)
    F=np.clip(F,0,1); S=alip(S.reshape(len(t),-1),5,fps).reshape(-1,468,3); u=f"../liike/{nimi}.npz"; kk=(t+a>=kamera[0])&(t+a<=kamera[1]) if kamera is not None else np.ones(len(t),bool)
    if perus is not None: kk=(t+a>=perus[0])&(t+a<=perus[1])                       # pään ja katseen perusasento tästä hetkestä
    F[:,[IX[n] for n in nollaa]]=0                                             # mitattu vakiovirhe (paksut huulet luetaan suipistukseksi), ei liikettä
    vari=np.sqrt(np.mean(np.diff(A[:,hitaat],2,axis=0)**2)); np.savez_compressed(u,aika=t.astype(np.float32),nimet=np.array(N),arvot=F.astype(np.float32),arvot_raaka=raaka.astype(np.float32),lepo=L.astype(np.float32),paa_kulmat=y.astype(np.float32),paa_nimet=np.array(["kaanto + = hanen vasempaansa","nyokkays + = ylos","kallistus + = paalaki hanen oikealle"]),paa_R=M.astype(np.float32),katse=k.astype(np.float32),katse_silmat=K.astype(np.float32),katse_nimet=np.array(["sivu + = hanen vasempaansa","pysty + = ylos"]),pisteliike=S.astype(np.float32),fps=fps,mitattu=ok,paa_perus=np.median(y[kk],0).astype(np.float32),katse_perus=np.median(k[kk],0).astype(np.float32),luomi_kiinni=kii,katsekerroin=katsekerroin,**{k_:np.array(v) for k_,v in dict(lahde_id=id,vali=[a,b],lepokohta=[str(x) for x in lepo],geo=geo,**meta).items()})
    sm=(F[:,IX["mouthSmileLeft"]]+F[:,IX["mouthSmileRight"]])/2; print(f"{nimi:24s} {t[-1]:5.1f}s {fps:.0f}/s mitattu {ok.mean():.2f} hymy {sm[0]:.2f}..{sm.max():.2f}..{sm[-1]:.2f} kulma alas max {F[:,:2].mean(1).max():.2f} siristys med {np.median(F[:,[IX['eyeSquintLeft'],IX['eyeSquintRight']]]):.2f} luomi med {np.median(bl):.2f} pää {np.ptp(y,0).round(0)} katse {k.min(0).round(0)}..{k.max(0).round(0)} jäännös {np.mean(e) if not np.isscalar(e) else 0:.2f} väri {vari:.4f}")
if __name__=="__main__":
    V=json.load(open("valinta.json",encoding="utf-8"))
    for n,v in V.items():
        if len(sys.argv)<2 or n in sys.argv[1:]: tee(n,**v)
