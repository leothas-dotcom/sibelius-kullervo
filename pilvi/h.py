import sys, ctypes as ct, numpy as np
sys.path.insert(0,'/home/claude/k/elokuva')
import keho as K, liike as LK
from pathlib import Path
V=K.JUURI/"build/elokuva/vaate"; S=V/"makehuman_system_assets_cc0"
lib=ct.CDLL('/home/claude/e/m.so')
fp=lambda a:a.ctypes.data_as(ct.c_void_p)
f32=lambda a:np.ascontiguousarray(a,np.float32)
i32=lambda a:np.ascontiguousarray(a,np.int32)
def tri(F):
    o=[]
    for f in F:
        f=[a for a in f if a>=0]
        for i in range(1,len(f)-1): o.append((f[0],f[i],f[i+1]))
    return np.array(o)
def norm(v,T):
    n=np.zeros_like(v);c=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]])
    for k in range(3): np.add.at(n,T[:,k],c)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def sub(v,j,w,T,n=1):
    for _ in range(n):   # tasoitettu jako: kaari reunan normaaleista (PN)
        N=norm(v,T);e={};V2=[v];J=[j];W=[w];nx=len(v);nT=[];vv=[];jj=[];ww=[]
        def m(a,b):
            nonlocal nx
            k=(a,b) if a<b else (b,a)
            if k not in e:
                e[k]=nx;nx+=1;p=(v[a]+v[b])/2;d=v[b]-v[a]
                p=p+(N[a]*np.dot(N[a],-d)*-1+N[b]*np.dot(N[b],d)*-1)*-.125
                vv.append(p);q={}
                for s in (a,b):
                    for jx,wx in zip(j[s],w[s]): q[jx]=q.get(jx,0)+wx/2
                q=sorted(q.items(),key=lambda x:-x[1])[:5];q+=[(0,0)]*(5-len(q));sm=sum(x[1] for x in q)
                jj.append([x[0] for x in q]);ww.append([x[1]/sm for x in q])
            return e[k]
        for a,b,c in T:
            x,y,z=m(a,b),m(b,c),m(c,a);nT+=[(a,x,z),(x,b,y),(z,y,c),(x,y,z)]
        v=np.vstack([v,vv]);j=np.vstack([j,jj]);w=np.vstack([w,ww]);T=np.array(nT)
    return v,j,w,T
ILM={}
class Hahmo:
    def __init__(s,hair=1.0):
        k=K.lue_keho("aikuinen");s.v0=v=k["v"].astype(float);s.luut,s.pain=K.lue_luusto(v);nimet=s.nimet=list(s.luut);ix={n:i for i,n in enumerate(nimet)}
        ko=v[:K.VARTALO_N,1].max()/1.747;L=s.luut
        # kehon painot
        M=np.zeros((len(v),len(nimet)),np.float32)
        for n,w in s.pain.items():
            if n in ix and w:
                a=np.array(w);M[a[:,0].astype(int),ix[n]]=a[:,1]
        # piilo
        vb=v[:K.VARTALO_N];luu=np.array(nimet)[M[:K.VARTALO_N].argmax(1)];nis=L["neck01"]["paa"]
        out=np.zeros(len(vb),bool)
        out|=np.array([l.startswith(("upperleg","pelvis","root","spine05")) for l in luu])
        out|=np.array([l.startswith(("foot","toe")) for l in luu])&(vb[:,1]<.075*ko)
        kasi=np.array([l.startswith(("upperarm","lowerarm")) for l in luu]);ran=np.minimum(*[np.linalg.norm(vb-L[f"wrist.{p}"]["paa"],axis=1) for p in "LR"])
        out|=kasi&(ran>.055*ko)
        vart=np.array([l.startswith(("spine0","breast","clavicle","shoulder")) for l in luu])
        out|=(vart|(np.abs(vb[:,0])<.2*ko))&(vb[:,1]<nis[1]-.03*ko)&(vb[:,1]>.5*ko)
        out|=(vb[:,1]>.30*ko)&(vb[:,1]<.9*ko)&~kasi&(np.abs(vb[:,0])<.25*ko)
        F=k["tahot"][k["ryhma"]=="body"];P=np.r_[out,np.zeros(len(v)-len(out)+1,bool)]
        ok=~np.array([all(P[a] for a in f if a>=0) for f in F]);F=F[ok];T=tri(F);kay=np.unique(T);u=-np.ones(len(v),int);u[kay]=np.arange(len(kay));T=u[T]
        j=np.argsort(-M[kay],1)[:,:5];w=np.take_along_axis(M[kay],j,1);w/=w.sum(1,keepdims=True)
        s.kay=kay;V0=v[kay];
        vari=np.tile(np.array([.62,.40,.30]),(len(kay),1));
        yy=V0[:,1]/ko;paa=V0[:,1]>nis[1]-.05
        # posket, huulet, nena punertavat
        hd=v[:K.VARTALO_N];nn=hd[(np.abs(hd[:,0])<.02)&(hd[:,1]>.86*hd[:,1].max())];nn=nn[np.argmax(nn[:,2])];s.nena=nn
        for sx in(-1,1):
            q=np.exp(-((V0-(nn+np.array([sx*.045,.006,-.025])*ko))**2).sum(1)/(.024*ko)**2)[:,None];vari=vari*(1-q*.35)+np.array([.66,.27,.22])*q*.35
        q=np.exp(-(((V0-(nn+np.array([0,-.040,-.012])*ko))/np.array([.022,.0085,.02]))**2).sum(1)/ko**2)[:,None];vari=vari*(1-.6*q)+np.array([.50,.20,.18])*.6*q
        for sx in(-1,1):
            q=np.exp(-(((V0-(nn+np.array([sx*.034,.0475,-.018])*ko))/np.array([.021,.0055,.03]))**2).sum(1)/ko**2)[:,None];vari=vari*(1-.6*q)+np.array([.20,.11,.05])*.6*q
        # sukka: sininen
        jal=(yy<.36)&(np.abs(V0[:,0])<.4)&(yy>.0)
        vari[jal]=[.020,.075,.26]
        ty=np.ones(len(kay));ty[jal]=2
        osat=[(V0,j,w,T,vari,ty)]
        def vaate(kansio,vari,ty,kasittele,jako=1):
            q=K.lue_vaate(kansio,v,s.pain);kasittele(q)
            T=tri(q["F"]);jmap=np.array([ix.get(n,0) for n in q["nimet"]]);kk=np.unique(T);u=-np.ones(len(q["v"]),int);u[kk]=np.arange(len(kk))
            a,b,c,d=sub(q["v"][kk],jmap[q["j"][kk]],q["w"][kk],u[T],jako)
            osat.append((a,b,c,d,np.tile(np.array(vari,float),(len(a),1)),np.full(len(a),ty,float)))
        def nor(q): return norm(q["v"],tri(q["F"]))
        def housut(q):
            y=.165;okk=[i for i,f in enumerate(q["F"]) if q["v"][f,1].max()>y];q["F"]=[q["F"][i] for i in okk];q["v"][:,1]=np.maximum(q["v"][:,1],y)
            q["F"]=[f for f in q["F"] if q["v"][f].mean(0)[1]<L["spine05"]["paa"][1]+.045*ko]
            yy=q["v"][:,1]/ko;x=np.clip((yy-.885)/.07,0,1);q["v"]=q["v"]-nor(q)*(.022*ko*x*x*(3-2*x))[:,None]
        def neule(q):
            yy=q["v"][:,1]/ko;y0=yy.min();q["v"][:,1]-=.055*ko*np.clip((y0+.16-yy)/.16,0,1)*(np.abs(q["v"][:,0])<.30*ko);yy=q["v"][:,1]/ko
            q["v"]=q["v"]+nor(q)*ko*(np.interp(yy,[.84,1.05,1.25,1.42,1.5],[.040,.033,.019,.011,.007])-.004*np.clip((np.abs(q["v"][:,0])/ko-.22)/.06,0,1)-.010*np.clip((np.abs(q["v"][:,0])/ko-.50)/.08,0,1))[:,None]
        vaate(V/"pants01_cc0/clothes/cortu_cargo_pants",[.030,.032,.042],0,housut)
        vaate(V/"shirts02_ccby/clothes/mindfront_knitted_sweater_01",[.024,.060,.105],2,neule)
        vaate(S/"clothes/shoes01",[.095,.050,.026],0,lambda q:None,0)
        n0=len(osat);vaate(S/"eyes/high-poly",[.75,.74,.72],3,lambda q:None,0)
        e=osat[n0];   # iiris etupinnan sateen mukaan
        for sx in(-1,1):
            m=np.sign(e[0][:,0])==sx;c=e[0][m].mean(0);r=np.hypot(e[0][:,0]-c[0],e[0][:,1]-c[1]);fr=e[0][:,2]>c[2]
            mx=np.linalg.norm(e[0][m]-c,axis=1).max()
            e[4][m&fr&(r<.0062)]=[.10,.22,.36];e[4][m&fr&(r<.0028)]=[.005,.005,.006]
        o=0;s.r=[];A=[[],[],[],[],[],[]]
        for a,b,c,d,vc,t in osat:
            for x,y in zip(A,(a,b,c,d+o,vc,t)):x.append(y)
            s.r.append((o,o+len(a)));o+=len(a)
        s.V=f32(np.vstack(A[0]));s.J=i32(np.vstack(A[1]));s.Wt=f32(np.vstack(A[2]));s.T=i32(np.vstack(A[3]))
        s.alb=f32(np.c_[np.vstack(A[4]),np.concatenate(A[5])]);s.N=f32(np.vstack([norm(a,d) for a,_,_,d,_,_ in osat]))
        s.nv=len(s.V);s.nt=len(s.T);s.out=np.zeros_like(s.V);s.outn=np.zeros_like(s.V)
        h=np.load(K.KEHO/"hius_aikuinen.npz");s.H0=h["S"].astype(float).copy();s.H0=s.H0[:,:1]+(s.H0-s.H0[:,:1])*np.linspace(1,.55,s.H0.shape[1])[None,:,None];s.H0[:,:,1]-=.018*np.linspace(0,1,s.H0.shape[1])[None]**2;s.hc=f32(h["sav"]);s.hc=f32(.75+.5*(s.hc-s.hc.min())/(s.hc.max()-s.hc.min()+1e-9));s.npt=s.H0.shape[1]
        if s.H0[0,0,1]<s.H0[0,0,2]: s.H0=np.stack([s.H0[...,0],s.H0[...,2],-s.H0[...,1]],-1)
        s.par=np.array([ix[L[n]["vanh"]] if L[n]["vanh"] else -1 for n in nimet]);s.paa=np.array([L[n]["paa"] for n in nimet]);s.ix=ix
        for f in K.KEHO.glob("ilme_*.target"):
            d=np.zeros_like(v)
            for r in open(f):
                if r[0]!="#" and r.strip(): a=r.split();d[int(a[0])]=[float(x)*.1 for x in a[1:4]]
            ILM[f.stem[5:]]=f32(d[kay])
        # jattilaisen valopisteet: pinnalta tasaisesti, vaatteet ja iho
        rn=np.random.default_rng(5);A_=s.V[s.T];ar=np.linalg.norm(np.cross(A_[:,1]-A_[:,0],A_[:,2]-A_[:,0]),axis=1);ar*=np.where(A_[:,:,1].mean(1)>nis[1]-.02,2.2,1)
        ti=rn.choice(len(s.T),60000,p=ar/ar.sum());b=rn.random((60000,2));b=np.where(b.sum(1,keepdims=True)>1,1-b,b);s.pt=s.T[ti];s.pb=f32(np.c_[1-b.sum(1),b]);s.py=(A_[ti]*s.pb[:,:,None]).sum(1)[:,1]
    def aseta(s,E,i,pos,head,scale=1.0,ilme=None,kay=None):
        """Esitys E, ruutu i -> maailman karjet. pos: piste, jossa kehon akselien origo on, head: suunta."""
        T={};n=len(s.nimet);R=np.empty((n,3,3));Pp=np.empty((n,3))
        for k,l in enumerate(s.nimet):
            q=s.par[k];R[k]=E.G[l][i] if l in E.G else (R[q] if q>=0 else np.eye(3))
            Pp[k]=E.L[i] if q<0 else Pp[q]+R[q]@(s.paa[k]-s.paa[q])
        S=LK.Ry(np.array(float(head)))*scale;R2=S@R;P2=Pp@S.T+np.asarray(pos)
        t=P2-np.einsum('nij,nj->ni',R2,s.paa)
        V=s.V
        if ilme:
            V=s.V.copy()
            for a,b in ilme.items():
                for y in ([a] if a in ILM else [a.replace('*','left'),a.replace('*','right')]): V[:len(s.kay)]+=ILM[y]*b
        V=f32(V);R3=f32(R2.reshape(n,9));t3=f32(t)
        lib.skin(fp(V),s.nv,fp(s.J),fp(s.Wt),5,fp(R3),fp(t3),fp(s.out),fp(s.N),fp(s.outn))
        s.P2,s.R2,s.t=P2,R2,t;return s.out
    def hius(s,frac):
        k=s.ix["head"];n=int(len(s.H0)*frac);return f32((s.H0[:n].reshape(-1,3)@s.R2[k].T+s.t[k])),n
    def pisteet(s,n):
        return (s.out[s.pt[:n]]*s.pb[:n,:,None]).sum(1)
if __name__=="__main__":
    import time;t=time.time();h=Hahmo();print(time.time()-t,h.nv,h.nt,h.H0.reshape(-1,3).min(0),h.H0.reshape(-1,3).max(0),h.V.min(0),h.V.max(0),s:=h.luut['head'])
    import pickle;pickle.dump((h.__dict__,ILM),open('h.pkl','wb'))
