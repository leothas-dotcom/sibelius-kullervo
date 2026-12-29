"""52 arvoa suoraan kasvojen pisteiden siirtymistä (lineaarinen: hidas hymy jää hitaaksi), MediaPipen oma verkko vain tukena.
Pohja: ICT-FaceKitin ARKit-muodot (MIT) 468 pisteen kohdalla. Pisteet vapautetaan ensin pään liikkeestä."""
import numpy as np, json, os
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from scipy.optimize import nnls
from pathlib import Path
W=(Path(__file__).resolve().parents[3]/"build/osa2/kasvot2/haku").as_posix()+"/"
NIMET="browDownLeft browDownRight browInnerUp browOuterUpLeft browOuterUpRight cheekPuff cheekSquintLeft cheekSquintRight eyeBlinkLeft eyeBlinkRight eyeLookDownLeft eyeLookDownRight eyeLookInLeft eyeLookInRight eyeLookOutLeft eyeLookOutRight eyeLookUpLeft eyeLookUpRight eyeSquintLeft eyeSquintRight eyeWideLeft eyeWideRight jawForward jawLeft jawOpen jawRight mouthClose mouthDimpleLeft mouthDimpleRight mouthFrownLeft mouthFrownRight mouthFunnel mouthLeft mouthLowerDownLeft mouthLowerDownRight mouthPressLeft mouthPressRight mouthPucker mouthRight mouthRollLower mouthRollUpper mouthShrugLower mouthShrugUpper mouthSmileLeft mouthSmileRight mouthStretchLeft mouthStretchRight mouthUpperUpLeft mouthUpperUpRight noseSneerLeft noseSneerRight tongueOut".split()
MP68=[162,234,93,58,172,136,149,148,152,377,378,365,397,288,323,454,389,71,63,105,66,107,336,296,334,293,301,168,197,5,4,75,97,2,326,305,33,160,158,133,153,144,362,385,387,263,373,380,61,39,37,0,267,269,291,405,314,17,84,181,78,82,13,312,308,317,14,87]
YLAHUULI=[61,185,40,39,37,0,267,269,270,409,291,78,191,80,81,82,13,312,311,310,415,308,76,184,74,73,72,11,302,303,304,408,306,62,183,42,41,38,12,268,271,272,407,292]
ALAHUULI=[146,91,181,84,17,314,405,321,375,95,88,178,87,14,317,402,318,324,77,90,180,85,16,315,404,320,307,96,89,179,86,15,316,403,319,325]
YLALUOMI=[246,161,160,159,158,157,173,466,388,387,386,385,384,398]; ALALUOMI=[7,163,144,145,153,154,155,249,390,373,374,380,381,382]
REUNA=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
JAYKKA=[168,6,197,195,193,417,122,351,196,419,33,133,362,263,226,446,127,356,234,454,143,372,34,264,35,265]      # nenänvarsi, silmäkulmat, ohimot
PARIT=[(13,14),(82,87),(312,317),(81,178),(311,402),(80,88),(310,318)]      # sisähuulet vastakkain: suu kiinni pysyy kiinni
def pohja():
    d=np.load(W+"ict.npz"); V,F,M,D=d["V"],d["F"],d["M"],d["D"]; n=[str(x) for x in d["n"]]; C=np.array([[float(x) for x in r.split()[1:4]] for r in open(W+"ict/canonical_face_model.txt") if r.startswith("v ")]); L=json.load(open(W+"ict/vertex_indices.json"))["idx_to_landmark_verts"]
    Q=RBFInterpolator(C[MP68],V[L],kernel="thin_plate_spline",smoothing=.001)(C); kas=np.unique(F[M==0]); jo=np.linalg.norm(D[n.index("jawOpen")],axis=1); bl=np.linalg.norm(D[n.index("eyeBlink_L")]+D[n.index("eyeBlink_R")],axis=1); idx=np.zeros(468,int)
    for j in range(468):
        k=kas
        if j in YLAHUULI: k=kas[jo[kas]<.5]
        elif j in ALAHUULI: k=kas[jo[kas]>1.0]
        elif j in YLALUOMI: k=kas[bl[kas]>.25]
        elif j in ALALUOMI: k=kas[bl[kas]<.25]
        idx[j]=k[np.argmin(np.linalg.norm(V[k]-Q[j],axis=1))]
    for a,b in zip(MP68,L): idx[a]=b
    B=np.zeros((52,468,3))
    for i,k in enumerate(n):
        g=k.replace("_L","Left").replace("_R","Right"); g={"browInnerUpLeft":"browInnerUp","browInnerUpRight":"browInnerUp","cheekPuffLeft":"cheekPuff","cheekPuffRight":"cheekPuff"}.get(g,g)
        if g in NIMET: B[NIMET.index(g)]+=D[i][idx]
    return V[idx],B
def sovita(X,Y,w):
    """X -> Y yhdenmuotoisuus (s,R,t) painoilla w"""
    w=w/w.sum(); a=(w[:,None]*X).sum(0); b=(w[:,None]*Y).sum(0); H=((X-a)*w[:,None]).T@(Y-b); U,S,Vt=np.linalg.svd(H); d=np.sign(np.linalg.det(Vt.T@U.T)); Q=np.diag([1,1,d]); R=Vt.T@Q@U.T; s=(S*np.diag(Q)).sum()/(w*((X-a)**2).sum(1)).sum(); return s,R,b-s*R@a
class Ratkaisu:
    def __init__(s,lam=.5,l2=.15):
        s.X0,s.B=pohja(); s.p=np.ones(468); s.p[REUNA]=.15; s.p[YLAHUULI+ALAHUULI]=1.6; s.p[YLALUOMI+ALALUOMI]=1.6; s.p[[70,63,105,66,107,55,65,52,53,46,336,296,334,293,300,276,283,282,295,285]]=1.6; s.jp=np.full(468,.12); s.jp[JAYKKA]=1; s.jp[REUNA]=.05
        s.kt=[i for i,n in enumerate(NIMET) if not n.startswith("eyeLook") and n!="tongueOut"]; s.lam=np.array([12 if NIMET[i].startswith("brow") else 5 if NIMET[i].startswith("eye") else 4 if NIMET[i] in("cheekPuff","jawForward","noseSneerLeft","noseSneerRight") else 1.2 if "Roll" in NIMET[i] or "Shrug" in NIMET[i] or NIMET[i]=="mouthClose" else lam for i in s.kt]); s.l2=l2; s.rako=8.; s.zp=np.array([1,1,.35])
    def pisteet(s,P): Q=P[:,:468].astype(float).copy(); Q[...,1:]*=-1; return Q                  # kuva: y alas, z poispäin -> y ylös, z kohti katsojaa
    def lepomuoto(s,P,kierto=3):
        """P (k,478,3) lepokuvat -> henkilön lepokasvot ICT-pään mitoissa ja asennossa"""
        Q=s.pisteet(P); Y=s.X0
        for _ in range(kierto): A=[]; [A.append((lambda z:z[0]*q@z[1].T+z[2])(sovita(q,Y,s.jp))) for q in Q]; Y=np.median(A,0)
        return Y
    def __call__(s,P,lepo,tuki):
        """P (n,478,3), lepo (468,3), tuki (n,52) verkon arvot lepokorjattuina -> arvot (n,52), siirtymät (n,468,3), jäännös"""
        Q=s.pisteet(P); W=np.zeros((len(Q),52)); S=np.zeros((len(Q),468,3)); e=np.zeros(len(Q)); pw=np.sqrt(s.p)[:,None]*s.zp; G=(s.B[s.kt]*pw).reshape(len(s.kt),-1).T; U=np.array(PARIT); g=(np.sqrt(s.rako)*(s.B[s.kt][:,U[:,0]]-s.B[s.kt][:,U[:,1]])[...,:2]).reshape(len(s.kt),-1).T; K=np.vstack([G,g,np.diag(np.sqrt(s.lam)),np.sqrt(s.l2)*np.eye(len(s.kt))]); Kt=K.T@K; Lc=np.linalg.cholesky(Kt+1e-9*np.eye(len(Kt))).T
        for i,q in enumerate(Q):
            if np.isnan(q).any(): W[i]=np.nan; S[i]=np.nan; continue
            w=np.zeros(52); w[s.kt]=tuki[i,s.kt]
            for _ in range(4):
                Y=lepo+np.tensordot(w,s.B,1); a,R,t=sovita(q,Y,s.jp); D=a*q@R.T+t-lepo; y=np.concatenate([(D*pw).ravel(),(np.sqrt(s.rako)*(D[U[:,0]]-D[U[:,1]])[:,:2]).ravel(),np.sqrt(s.lam)*tuki[i,s.kt],np.zeros(len(s.kt))]); v,_=nnls(Lc,np.linalg.solve(Lc.T,K.T@y)); w=np.zeros(52); w[s.kt]=np.minimum(v,1)
            W[i]=w; S[i]=D; e[i]=np.sqrt((((D-np.tensordot(w,s.B,1))[:,:2])**2).mean())
        return W,S,e
def verkko(d):
    ni=list(d["nimet"]); A=np.zeros((len(d["t"]),52)); 
    for j,n in enumerate(NIMET):
        if n in ni: A[:,j]=d["arvot"][:,ni.index(n)]
    return A
def lepokorjaus(A,L):
    B=np.clip((A-L)/(1-np.clip(L,0,.8)),0,1); k=[i for i,n in enumerate(NIMET) if n.startswith("eyeLook")]; B[:,k]=A[:,k]; return B
