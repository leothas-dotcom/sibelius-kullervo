import cv2,numpy as np,sys
im=cv2.imread(sys.argv[1]); print(im.shape)
s=im.shape[1]/1500
R={'pilvet':(790,320,960,405),'taivas':(520,262,720,330),'harju':(560,420,720,500),'honka':(610,330,668,600),'jarvi':(640,650,730,820),'iho_rinta':(760,720,900,980),'iho_kasi':(560,480,640,650),'hius':(880,540,960,680),'keloruko':(560,960,730,1050),'housut':(760,1130,900,1400),'viitta':(480,1200,620,1330),'koira':(500,1470,640,1600),'pihlaja':(1010,540,1150,740),'kallio':(800,1800,1100,1930),'kanerva_maa':(960,900,1060,1040)}
def ori(g,sig):
    gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)
    J=[a.mean() for a in(gx*gx,gy*gy,gx*gy)]; th=.5*np.arctan2(2*J[2],J[0]-J[1])+np.pi/2; coh=np.hypot(J[0]-J[1],2*J[2])/(J[0]+J[1]+1e-6); return np.degrees(th)%180,coh
print('alue           suunta° yhtenäisyys  vedon leveys px  valo-varjo  päävärit (hex)')
crops=[]
for k,b in R.items():
    x0,y0,x1,y1=[int(v*s) for v in b]; c=im[y0:y1,x0:x1]; g=cv2.GaussianBlur(cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.2)
    th,co=ori(g,0)
    # paikallinen yhtenäisyys 24 px ikkunoissa
    gx=cv2.Sobel(g,cv2.CV_32F,1,0);gy=cv2.Sobel(g,cv2.CV_32F,0,1); B=lambda a:cv2.GaussianBlur(a,(0,0),7); A,Bb,C=B(gx*gx),B(gy*gy),B(gx*gy); lc=np.median(np.hypot(A-Bb,2*C)/(A+Bb+1e-6))
    # leveys: autokorrelaatio poikkisuuntaan
    d=g-cv2.GaussianBlur(g,(0,0),14); a=np.radians(th+90); w=0
    for L in range(1,40):
        M=np.float32([[1,0,L*np.cos(a)],[0,1,L*np.sin(a)]]); e=cv2.warpAffine(d,M,(d.shape[1],d.shape[0])); m=(d[40:-40,20:-20]*e[40:-40,20:-20]).mean() if d.shape[0]>100 else (d*e).mean()
        if m<0: w=2*L; break
    Z=c.reshape(-1,3).astype(np.float32); _,l,ce=cv2.kmeans(Z,4,None,(3,20,1),2,cv2.KMEANS_PP_CENTERS); o=np.argsort(-np.bincount(l.ravel()))
    print(f"{k:13s} {th:6.0f}   alue {co:.2f} / paikallinen {lc:.2f}   {w:3d}        {np.percentile(g,95)-np.percentile(g,5):4.0f}   "+' '.join('#%02x%02x%02x'%tuple(int(v) for v in ce[i][::-1]) for i in o))
    crops.append((k,cv2.resize(c,(300,300),interpolation=cv2.INTER_AREA if min(c.shape[:2])>300 else cv2.INTER_CUBIC) if False else c))
W=[('pilvet',(740,300,1000,430)),('honka',(590,300,700,560)),('keloruko',(520,930,760,1090)),('iho_rinta',(740,680,940,980)),('viitta+koira',(440,1180,740,1480)),('jarvi+harju',(520,440,740,830))]
cs=[]
for k,b in W:
    x0,y0,x1,y1=[int(v*s) for v in b]; c=im[y0:y1,x0:x1]; f=480/max(c.shape[:2]); c=cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC); q=np.zeros((480,480,3),np.uint8); q[:c.shape[0],:c.shape[1]]=c; cs.append(q)
cv2.imwrite('vedot.png',np.vstack([np.hstack(cs[:3]),np.hstack(cs[3:])]))
