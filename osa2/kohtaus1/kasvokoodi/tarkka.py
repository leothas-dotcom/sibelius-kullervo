"""Tarkka arkki: kuva + sama neutraalilla päällä pelkistä arvoista + käyrät. tarkka.py ulos.jpg id a b n [lepo_id:]la:lb ..."""
import sys,numpy as np,cv2
sys.path.insert(0,"koodi")
from arkki import rivi,kayrat
from ictpaa import Paa
P=None
def lataa(i): 
    import os; f=f"arvot/pexels/{i}.npz"; f=f if os.path.exists(f) else (f"arvot/vanha/{i}.npz" if os.path.exists(f"arvot/vanha/{i}.npz") else f"arvot/mapese/{i}.npz"); return dict(np.load(f))
def lepo(s,oma):
    i,ab=s.split(":",1) if s.count(":")==2 else (oma,s); a,b=[float(x) for x in ab.split(":")]; d=lataa(i); m=(d["t"]>=a)&(d["t"]<=b); return np.nanmedian(d["arvot"][m],0)
def korjaa(A,L,nimet):
    B=np.clip((A-L)/(1-np.clip(L,0,.8)),0,1); k=[i for i,n in enumerate(nimet) if n.startswith("eyeLook")]; B[:,k]=A[:,k]; return B
if __name__=="__main__":
    u,i,a,b,n=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]); K=170; d=lataa(i); L=lepo(sys.argv[6],i) if len(sys.argv)>6 else np.zeros(len(d["nimet"])); d["arvot"]=korjaa(d["arvot"],L,list(d["nimet"])); np.savez(f"tmp/x{i}.npz",**d)
    import os; v=[p for p in (f"video/pexels/{i}.mp4",f"../../kasvohaku/pelit_ja_videot/hd/{i}.mp4",f"video/mapese/{i}.m4v") if os.path.exists(p)][0]
    r=rivi(f"tmp/x{i}.npz",v,n,K,a,b,kayra=False); P=Paa(); q=[]; ni=list(d["nimet"])
    for t in np.linspace(a,b,n):
        j=min(int(t*d["fps"]),len(d["t"])-1); w=d["arvot"][j]
        q.append(np.zeros((K,K,3),np.uint8) if np.isnan(w[0]) else P.kuva(dict(zip(ni,w)),d["matriisi"][j][:3,:3]/np.linalg.norm(d["matriisi"][j][:3,0]),K))
    cv2.imwrite(u,np.vstack([r,np.hstack(q),kayrat(d,a,b,r.shape[1],230)]),[1,85])
