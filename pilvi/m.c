// Kullervo 2027: piirtomoottori. Maailma: X pohjoinen, Y ylos, Z itaan, metreja. Lineaarinen HDR-kuva.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float F;
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;}
static inline F mix(F a,F b,F t){return a+(b-a)*t;}
static inline F ss(F a,F b,F x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
#define TN 1024
static F *Z;static int NX,NZ;static F X0,Z0,CELL;      // korkeusmalli
static F *BS;                                          // rinteen valo (aurinko, varjot)
static F *N1;                                          // kohina 1024, 0..1, jaksollinen
static F *TH[8],*TS[8],*TK[8];static int TM[8];        // puut: korkeus, valo, laji
int W,H;F *C,*D,*R;unsigned char *FL;                  // vari, syvyys, heijastus, liput(1 vesi,2 maa,4 hahmo)
typedef struct{F x,y,z,sy,cy,hor,f;}Cam;static Cam K;
typedef struct{
 F sun[3],sunc[3],zen[3],hrz[3],glow[3],amb[3],glowk,sund,  // valon suunta, vari, taivas
 fogd,mistd,mistk,misty,                                 // etaisyyssumu, matala usva (tiheys, vaimeneminen, taso)
 snow,ice,autumn,ripple,cloud,cloudk,cloudc[3],ct,       // lumi, jaa, ruska, aallot, pilvet
 moon[3],moonr,mooni,halo, aur,aurt,aurc[3],treeh,wet,time,starfade,suoni,puulumi,kayra,vaski,vdir;
}P;static P p;
typedef struct{F x,y,z,r,g,b,rad;}PL;static PL L[8];static int NL;
typedef struct{F x,z,r,w,cr,cg,cb;}Ren;static Ren RN[24];static int NR;void rings(F*q,int n){NR=n;memcpy(RN,q,n*sizeof(Ren));}
static inline void ring(F x,F z,F t,F*o){for(int i=0;i<NR;i++){F dx=x-RN[i].x,dz=z-RN[i].z,d=sqrtf(dx*dx+dz*dz),w=RN[i].w+t*.0016f;F e=(d-RN[i].r)/w;if(e>3||e<-9)continue;F k=e>0?expf(-e*e*1.4f):(.75f*expf(-e*e*1.4f)+.25f*expf(e*.55f));k*=RN[i].w/w*1.0f+.35f;o[0]+=RN[i].cr*k;o[1]+=RN[i].cg*k;o[2]+=RN[i].cb*k;}}
typedef struct{F x,z,h,r0,r1;}Pad;static Pad PD[64];static int NP;
void init(int w,int h,F*z,int nx,int nz,F x0,F z0,F cell,F*n1){W=w;H=h;Z=z;NX=nx;NZ=nz;X0=x0;Z0=z0;CELL=cell;N1=n1;
 C=malloc(w*h*12);R=malloc(w*h*12);D=malloc(w*h*4);FL=malloc(w*h);BS=malloc((size_t)nx*nz*4);}
void trees(int m,int n,F*h,F*s,F*k){TH[m]=h;TS[m]=s;TK[m]=k;TM[m]=n;}
void params(F*q){memcpy(&p,q,sizeof(P));}
int psize(){return sizeof(P)/4;}
void lights(F*q,int n){NL=n;memcpy(L,q,n*sizeof(PL));}
void pads(F*q,int n){NP=n;memcpy(PD,q,n*sizeof(Pad));}
void cam(F x,F y,F z,F yaw,F tp,F f){K.x=x;K.y=y;K.z=z;K.sy=sinf(yaw);K.cy=cosf(yaw);K.f=f;K.hor=H*.5f+f*tp;}
F*pC(){return C;}F*pD(){return D;}unsigned char*pFL(){return FL;}
static inline F bil(const F*a,int n,F x,F y){int i=(int)floorf(x),j=(int)floorf(y);F u=x-i,v=y-j;i&=n-1;j&=n-1;int i1=(i+1)&(n-1),j1=(j+1)&(n-1);
 return (a[i*n+j]*(1-v)+a[i*n+j1]*v)*(1-u)+(a[i1*n+j]*(1-v)+a[i1*n+j1]*v)*u;}
static inline F ns(F x,F y){return bil(N1,TN,x,y);}
static inline F zb(const F*A,F x,F z){F a=(x-X0)/CELL,b=(z-Z0)/CELL;a=cl(a,1,NX-3.01f);b=cl(b,1,NZ-3.01f);int i=a,j=b;F u=a-i,v=b-j;const F*q=A+(size_t)i*NZ+j;
 return (q[0]*(1-v)+q[1]*v)*(1-u)+(q[NZ]*(1-v)+q[NZ+1]*v)*u;}
static inline F cub(F a,F b,F c,F d,F t){return b+.5f*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)));}
static F zc(F x,F z){F a=(x-X0)/CELL,b=(z-Z0)/CELL;a=cl(a,1,NX-3.01f);b=cl(b,1,NZ-3.01f);int i=a,j=b;F u=a-i,v=b-j;F r[4];
 for(int k=0;k<4;k++){const F*q=Z+(size_t)(i+k-1)*NZ+j-1;r[k]=cub(q[0],q[1],q[2],q[3],v);}return cub(r[0],r[1],r[2],r[3],u);}
static F clr(F x,F z){if(p.wet<=0||!NP)return 0;F m=1e9;for(int i=0;i<NP;i+=3){F dx=x-PD[i].x,dz=z-PD[i].z,d=dx*dx+dz*dz;if(d<m)m=d;}m=sqrtf(m);return 1-ss(p.wet*.8f,p.wet*1.1f,m+(ns(x*.6f,z*.6f)-.5f)*p.wet*.5f);}
static inline F padf(F x,F z,F h,F*cv){F sw=0,sh=0,mw=0;for(int i=0;i<NP;i++){F dx=x-PD[i].x,dz=z-PD[i].z,d2=dx*dx+dz*dz,r1=PD[i].r1;if(d2<r1*r1*1.6f){F d=sqrtf(d2);
  F c=1-ss(r1*.8f,r1*1.25f,d);if(c>*cv)*cv=c;if(d<r1){F w=1-ss(PD[i].r0,r1,d);if(w>mw)mw=w;F q=1/(d2+.6f);q*=q*w;sw+=q;sh+=q*PD[i].h;}}}return sw>0?mix(h,sh/sw,mw):h;}
F ground(F x,F z){F c=0;F h=zc(x,z);if(h<.35f)h=0;return padf(x,z,h,&c);}
F canopy(F x,F z){F cv=0;padf(x,z,0,&cv);F h=ground(x,z);if(h<=.4f)return h;F q=1/.5f;return h+bil(TH[0],TM[0],x*q,z*q)*p.treeh*(1-cv)*(clr(x,z)>.5f?0:1);}
void baseshade(int shadows){F sx=p.sun[0],sy=p.sun[1],sz=p.sun[2];F hl=sqrtf(sx*sx+sz*sz)+1e-6f,tn=sy/hl,ux=sx/hl,uz=sz/hl;
 for(int i=1;i<NX-1;i++)for(int j=1;j<NZ-1;j++){size_t q=(size_t)i*NZ+j;F dx=(Z[q+NZ]-Z[q-NZ])/(2*CELL),dz=(Z[q+1]-Z[q-1])/(2*CELL),n=1/sqrtf(1+dx*dx+dz*dz);F s=(-dx*sx+sy-dz*sz)*n;s=cl(s,0,1);
  if(shadows&&s>0&&sy<.5f&&Z[q]>.3f){F v=1,h=Z[q]+2;for(F t=20;t<2600;t*=1.22f){F a=i+ux*t/CELL,b=j+uz*t/CELL;if(a<1||b<1||a>=NX-2||b>=NZ-2)break;F e=Z[(size_t)(int)a*NZ+(int)b]-(h+tn*t);F k=1-ss(-t*.02f,t*.02f,e);if(k<v)v=k;if(v<=0)break;}s*=v;}
  BS[q]=.24f*cl(sy*8,0,1)+(1-.24f*cl(sy*8,0,1))*s;}}
// ---- taivas ----
static void skyc(F dx,F dy,F dz,F*o,int disc){F e=dy;F a=cl(e,0,1);F t=1-expf(-a*4.2f);F sd=dx*p.sun[0]+dy*p.sun[1]+dz*p.sun[2];
 F g=expf((sd-1)*p.glowk)*expf(-a*2.2f)+.45f*expf((sd-1)*p.glowk*9);
 for(int c=0;c<3;c++)o[c]=mix(p.hrz[c],p.zen[c],t)+p.glow[c]*g;
 if(p.vaski>0){F hh=sqrtf(dx*dx+dz*dz)+1e-6f;F q=(dx*sinf(p.vdir)+dz*cosf(p.vdir))/hh;F k=p.vaski*expf((q-1)*7)*expf(-a*6.5f);o[0]+=1.25f*k;o[1]+=.20f*k;o[2]+=.07f*k;}
 if(disc&&p.sund>0&&dy>-.01f){F q=ss(.99990f,.99997f,sd);for(int c=0;c<3;c++)o[c]+=p.sunc[c]*q*p.sund;}
}
static inline void fogc(F dx,F dz,F*o){F n=1/sqrtf(dx*dx+dz*dz+1e-9f);skyc(dx*n,0.01f,dz*n,o,0);}
void sky(){F f=K.f;
 for(int y=0;y<H;y++){if(y>K.hor+2){memset(C+y*W*3,0,W*12);for(int x=0;x<W;x++){D[y*W+x]=1e9;FL[y*W+x]=0;}continue;}
  for(int x=0;x<W;x++){F a=(x+.5f-W*.5f)/f,b=(K.hor-y)/f;F n=1/sqrtf(1+a*a+b*b);F dx=(K.sy-K.cy*a)*n,dz=(K.cy+K.sy*a)*n,dy=b*n;F*o=C+(y*W+x)*3;skyc(dx,dy,dz,o,1);D[y*W+x]=1e9;FL[y*W+x]=0;
   F cov=0;
   if(p.cloud>0&&dy>0){F s=1/(dy+.10f),u=dx*s*60+p.ct*3,v=dz*s*60+p.ct;F q=ns(u*1.0f,v*1.0f)*.55f+ns(u*2.7f+90,v*2.7f+p.ct*2)*.30f+ns(u*7.1f,v*7.1f+40)*.15f;
    cov=ss(1-p.cloud,1-p.cloud+p.cloudk,q)*ss(0,.09f,dy);F th=ss(1-p.cloud,1-p.cloud+p.cloudk*2.2f,q);F sd=dx*p.sun[0]+dy*p.sun[1]+dz*p.sun[2];F lit=.35f+.65f*(1-th);F g=expf((sd-1)*3.f);
    for(int c=0;c<3;c++){F cc=p.cloudc[c]*lit+p.sunc[c]*.10f*g*(1.2f-th)+p.glow[c]*.35f*g;o[c]=mix(o[c],cc,cov*.92f);}}
   if(p.mooni>0){F md=dx*p.moon[0]+dy*p.moon[1]+dz*p.moon[2];if(md>.5f){F an=acosf(cl(md,-1,1));F disc=1-ss(p.moonr*.985f,p.moonr*1.015f,an);
     F mu=0;if(disc>0){F ax=(dx-p.moon[0]*md)/p.moonr*60,az=(dy-p.moon[1]*md)/p.moonr*60;mu=.72f+.5f*(ns(ax+300,az+200)-.35f);}
     F gl=.05f*expf(-an*7)+.22f*expf(-an*38);F ha=0;if(p.halo>0){F w=(an-.384f)/.012f;ha=p.halo*(w<0?expf(-w*w*2.2f):expf(-w*.55f))*.16f*(1+.0f);ha+=p.halo*.02f*(an>.384f)*expf(-(an-.384f)*5);}
     
     F cc=1-cov*.75f;o[0]+=p.mooni*(disc*1.5f*mu*cc+gl*.85f+ha*1.05f);o[1]+=p.mooni*(disc*1.45f*mu*cc+gl*.95f+ha);o[2]+=p.mooni*(disc*1.3f*mu*cc+gl*1.15f+ha*.98f);}}
   if(p.aur>0&&dy>.0f){F az=atan2f(dx,dz),I=0,T=0;for(int k=0;k<3;k++){F u=az*(26+7*k)+k*137;F w=ns(u*.55f+p.aurt*1.1f,p.aurt*.7f+k*40)*.9f+ns(u*1.6f-p.aurt*1.7f,k*77)*.35f;F base=.05f+.13f*k+.42f*(w-.55f)+.10f*k;F h=dy-base;if(h<0){h=-h*9;F e=expf(-h*h*30);I+=.25f*e*0;if(h<.3f){F r=ns(u*9+p.aurt*3,k*31+p.aurt*.6f);I+=(1-h/.3f)*(.25f+r*r*1.6f)*.7f*(1-.22f*k);}continue;}
      F r=ns(u*9+p.aurt*3+h*4,k*31+p.aurt*.6f);r=.25f+r*r*1.6f;F e=expf(-h*(5.5f-1.0f*k));F q=e*r*(1-.22f*k)*(.35f+1.3f*ns(u*.8f-p.aurt*2,k*55+p.aurt));I+=q;T+=q*cl(h*3.2f,0,1);}
     F cc=(1-cov*.85f)*p.aur;F tt=T/(I+1e-5f);o[0]+=cc*I*mix(p.aurc[0],.55f,tt);o[1]+=cc*I*mix(p.aurc[1],.12f,tt);o[2]+=cc*I*mix(p.aurc[2],.55f,tt);}
  }}
}
void stars(F*s,int n,F tw){ // s: dir3, kirkkaus, vaihe
 for(int i=0;i<n;i++){F*q=s+i*5;F d=q[0]*K.sy+q[2]*K.cy;if(d<.05f)continue;F r=-q[0]*K.cy+q[2]*K.sy;F x=W*.5f+K.f*r/d,y=K.hor-K.f*q[1]/d;int xi=x,yi=y;if(xi<1||yi<1||xi>=W-2||yi>=H-2||D[yi*W+xi]<1e8)continue;
  F b=q[3]*(1-.35f*(.5f+.5f*sinf(p.time*(2.5f+3*q[4])+q[4]*60)))*tw*(1-.8f*p.cloud);F u=x-xi,v=y-yi;for(int j=0;j<2;j++)for(int k=0;k<2;k++){F w=b*(j?v:1-v)*(k?u:1-u);F*o=C+((yi+j)*W+xi+k)*3;o[0]+=w*(.9f+.3f*q[4]);o[1]+=w;o[2]+=w*(1.25f-.3f*q[4]);}}}
// ---- maasto ----
static inline void fogit(F*c,F t,F y,F dx,F dz){F fc[3];fogc(dx,dz,fc);F L=t*sqrtf(dx*dx+dz*dz);F a=1-expf(-L*p.fogd);
 if(p.mistd>0){F k=p.mistk,y0=K.y-p.misty,y1=y-p.misty;F dyy=y1-y0;F I=fabsf(dyy)<.01f?expf(-k*cl(y0,-5,500)):(expf(-k*cl(y0,-5,500))-expf(-k*cl(y1,-5,500)))/(k*dyy);a=1-(1-a)*expf(-L*p.mistd*cl(I,0,3));}
 for(int c1=0;c1<3;c1++)c[c1]=mix(c[c1],fc[c1],a);}
static inline void plit(F x,F y,F z,F nx,F ny,F nz,F*o,F wrap){for(int i=0;i<NL;i++){F dx=L[i].x-x,dy=L[i].y-y,dz=L[i].z-z;F d2=dx*dx+dy*dy+dz*dz;F d=sqrtf(d2)+1e-4f;F n=(dx*nx+dy*ny+dz*nz)/d;n=cl((n+wrap)/(1+wrap),0,1);F a=n*L[i].rad*L[i].rad/(d2+L[i].rad*L[i].rad);o[0]+=L[i].r*a;o[1]+=L[i].g*a;o[2]+=L[i].b*a;}}
void terrain(F tmax,F k){F f=K.f;memcpy(R,C,W*H*12);
 for(int x=0;x<W;x++){F a=(x+.5f-W*.5f)/f;F dx=K.sy-K.cy*a,dz=K.cy+K.sy*a;F yb=H;F pc[3]={0,0,0},pit=0;F pys=H+50;int first=1;F t=.35f;int pw=0;
  F lod0=1.0f/(f*.5f);
  while(t<tmax&&yb>0){F X=K.x+dx*t,ZZ=K.z+dz*t;F hb=t<350?zc(X,ZZ):zb(Z,X,ZZ);if(hb<.35f)hb=0;F cv=0;if(t<900)hb=padf(X,ZZ,hb,&cv);int wat=hb<=0.001f&&cv<.5f;F h=hb,col[3];
   F th=0;int ice=0;
   if(!wat){F gn=ns(X*.05f,ZZ*.05f);F rock=ss(.84f,.93f,ns(X*.11f+300,ZZ*.11f))*.85f;rock=fmaxf(rock,ss(232,249,hb)*.9f);if(cv>rock)rock=mix(rock,.75f,cv);
     F mask=ss(.4f,3.f,hb)*(1-ss(.45f,.6f,cv))*(t<900?(clr(X,ZZ)>.5f?0:1):1)*(1-.45f*ss(205,240,hb))*(1-ss(.35f,.8f,rock));F lodf=log2f(fmaxf(t*lod0*1.3f,1));int m=lodf;if(m>5)m=5;F q=2.f/(1<<m);
     F tre=0,tsh=.5f,tk=0;if(mask>0&&p.treeh>0){tre=bil(TH[m],TM[m],X*q,ZZ*q)*mask*p.treeh;tsh=bil(TS[m],TM[m],X*q,ZZ*q);tk=bil(TK[m],TM[m],X*q,ZZ*q);}
     F small=t<120?(ns(X*3.1f,ZZ*3.1f)-.5f)*.075f*(1-.75f*cv)+(ns(X*17.f,ZZ*17.f)-.5f)*.022f:0;
     h=hb+small+tre;th=tre;
     F bs=t<4000||1?zb(BS,X,ZZ):0;F isT=ss(.3f,1.5f,tre);
     F det=ns(X*7.3f,ZZ*7.3f),d2=t<60?ns(X*41.f,ZZ*41.f):.5f;
     F g[3]={.10f,.085f,.05f},rk[3]={.125f,.118f,.112f};g[0]=mix(g[0],.17f,p.autumn*gn);g[1]=mix(g[1],.085f,p.autumn*gn);
     F tr[3]={.021f,.032f,.022f};F bi=tk*p.autumn*(1-ss(195,222,hb));tr[0]=mix(tr[0],.42f,bi);tr[1]=mix(tr[1],.19f,bi);tr[2]=mix(tr[2],.03f,bi);
     F al[3];F sno=fmaxf(p.snow,p.puulumi*.8f)*ss(.25f,.6f,.62f+(det-.5f)*.7f-(rock)*.12f);
     F gd=.30f+1.3f*(det*.55f+d2*.45f);if(t<90){F q1=fabsf(ns(X*2.1f+40,ZZ*2.6f)-.5f);gd*=1-.55f*(1-ss(.004f,.022f,q1))*rock;F q3=ns(X*1.3f+9,ZZ*1.1f+80);gd*=1-.45f*ss(.55f,.72f,q3)*rock;}
     for(int c=0;c<3;c++){F gg=mix(g[c],rk[c],rock)*gd;gg=mix(gg,.80f+.05f*(c==2),sno);F tt=tr[c]*(.7f+.6f*det);tt=mix(tt,.62f,fmaxf(p.snow,p.puulumi)*ss(.42f,.85f,tsh)*.75f);al[c]=mix(gg,tt,isT);}
     F ao=isT>0?mix(1,.25f+.75f*cl(tre/(9*p.treeh+.1f),0,1),isT):1;
     F sl=bs*mix(.85f+.3f*d2,tsh*1.7f,isT);F lt[3];for(int c=0;c<3;c++)lt[c]=p.amb[c]*ao+p.sunc[c]*sl*(isT>.5f?ao:1);
     if(NL)plit(X,h,ZZ,0,1,0,lt,.6f);
     for(int c=0;c<3;c++)col[c]=al[c]*lt[c];
     if(p.kayra>0&&t<5000){F iv=9.f,q=hb/iv,fr=fabsf(q-floorf(q+.5f))*iv;if(fr<2.2f){F gx=zb(Z,X+5,ZZ)-zb(Z,X-5,ZZ),gz=zb(Z,X,ZZ+5)-zb(Z,X,ZZ-5);F g=sqrtf(gx*gx+gz*gz)*.1f+.02f;F ds=fr/g,wd=.10f+t*.0011f;F l=(1-ss(wd*.4f,wd*1.5f,ds))*fminf(1,.30f/wd+.25f)+.10f*(1-ss(0,wd*7,ds));F br=ns(X*.035f-p.time*1.1f,ZZ*.035f+p.time*.8f+hb*.02f);l*=p.kayra*(.15f+1.7f*ss(.35f,.85f,br))*(1-ss(3000,5000,t))*(isT>.5f?.18f:1);col[0]+=1.05f*l;col[1]+=.66f*l;col[2]+=.24f*l;}}
     if(NR){F o3[3]={0,0,0};ring(X,ZZ,t,o3);for(int c1=0;c1<3;c1++)col[c1]+=o3[c1]*(isT>.5f?.35f:1);}
     fogit(col,t,h,dx,dz);
   }
   F ys=K.hor+f*(K.y-h)/t;
   if(wat){col[0]=col[1]=col[2]=0;}
   if(ys<yb){ // tayta ys..yb
     int y1=(int)ceilf(yb),y0=(int)floorf(ys);if(y0<0)y0=0;if(y1>H)y1=H;F sp=pys-ys;if(sp<1e-3f)sp=1e-3f;F it=1/t;
     for(int y=y0;y<y1;y++){F cvr=1;if(y<ys)cvr-=ys-y;if(y+1>yb)cvr-=y+1-yb;if(cvr<=0)continue;F w=first?1:cl((pys-(y+.5f))/sp,0,1);if(w<0)w=0;F*o=C+(y*W+x)*3;int i=y*W+x;
       F cc[3];for(int c=0;c<3;c++)cc[c]=mix(pc[c],col[c],pw==wat?w:1);
       if(y+1>yb&&yb<H&&cvr<.999f){{F*s0=R+(y*W+x)*3;for(int c=0;c<3;c++)o[c]+=(cc[c]-s0[c])*cvr;}} // alareuna jo osin peitetty
       else for(int c=0;c<3;c++)o[c]=o[c]*(1-cvr)+cc[c]*cvr;
       if(cvr>.5f){D[i]=1/mix(pit?pit:it,it,w);FL[i]=wat?1:2;}}
     yb=ys;}
   for(int c=0;c<3;c++)pc[c]=col[c];pys=ys;pit=1/t;pw=wat;first=0;
   F st=t*k;if(wat&&t>30)st=t*k*1.6f;t+=fmaxf(st,.02f);
  }
  // avovesi horisonttiin asti
  for(int y=(int)fmaxf(ceilf(K.hor),0);y<H;y++){int i=y*W+x;if(FL[i]==0){FL[i]=1;D[i]=f*K.y/(y+.5f-K.hor+1e-3f);}}
 }}
// ---- vesi ja jaa ----
void water(){F f=K.f;memcpy(R,C,W*H*12);int yh=K.hor;
 for(int y=(yh<0?0:yh);y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;if(FL[i]!=1)continue;F a=(x+.5f-W*.5f)/f;F dx=K.sy-K.cy*a,dz=K.cy+K.sy*a;F t=f*K.y/(y+.5f-K.hor+.02f);D[i]=t;F X=K.x+dx*t,ZZ=K.z+dz*t;
  F gr=K.y/sqrtf(K.y*K.y+t*t*(1+a*a));F fr=.03f+.97f*powf(1-cl(gr,0,1),5);fr=cl(fr*1.0f+.10f,0,1);
  F col[3];F rp=p.ripple*(1-p.ice);F nn=(ns(X*1.9f+p.time*1.3f,ZZ*1.9f+p.time*.7f)-.5f)+(ns(X*.45f-p.time*.35f,ZZ*.6f+p.time*.4f)-.5f)*1.4f;F nx=(ns(X*1.7f+77,ZZ*1.7f-p.time)-.5f);
  F far=ss(15,600,t);nn*=1-.75f*far;
  F refl[3]={0,0,0};F spr=(4+26*rp)*(1-.6f*far)*(f/1000);if(p.ice>0)spr=mix(spr,5*(f/1000),p.ice);
  for(int k=0;k<5;k++){F yy=2*K.hor-y+nn*rp*90*(f/1000)*(.4f+gr*3)+(k-2)*spr*.5f;F xx=x+nx*rp*22*(1-far);int yi=cl(yy,0,H-1),xi=cl(xx,0,W-1);if(yi>K.hor)yi=cl(K.hor-1,0,H-1);F*q=R+(yi*W+xi)*3;if(FL[yi*W+xi]==1){yi=cl(K.hor-1,0,H-1);q=R+(yi*W+xi)*3;}F sk[3];F om=ss(-60,40,yy);if(om<1){F n=1/sqrtf(1+a*a+(K.hor-yy)*(K.hor-yy)/f/f);skyc(dx*n,(K.hor-yy)/f*n,dz*n,sk,0);}else sk[0]=sk[1]=sk[2]=0;for(int c=0;c<3;c++)refl[c]+=mix(sk[c],fminf(q[c],40),om)*.2f;}
  F deep[3]={.006f,.013f,.020f};F lt[3];for(int c=0;c<3;c++)lt[c]=p.amb[c]+p.sunc[c]*cl(p.sun[1],0,1);
  if(NL){plit(X,0,ZZ,0,1,0,lt,.25f);}
  for(int c=0;c<3;c++)col[c]=refl[c]*fr+deep[c]*lt[c]*3;
  if(p.ice>0){F n1=ns(X*.21f,ZZ*.21f)*.6f+ns(X*.9f+50,ZZ*.9f)*.4f;F sn=ss(.62f-.5f*p.snow,.78f-.5f*p.snow,n1);F fine=t<80?ns(X*13,ZZ*13):.5f;
   F cr=0,vn=0;for(int s=0;s<3;s++){F fr0[3]={.17f,.33f,.071f},R0[3]={400,220,1500};if(t>R0[s])continue;F sc=fr0[s],o1=s*317.f+100;F u0=X*sc+o1,v0=ZZ*sc+o1*.7f;F wx=ns(X*.9f+o1,ZZ*.9f)*.5f,wz=ns(X*.9f,ZZ*.9f+o1)*.5f;u0+=wx*sc*3;v0+=wz*sc*3;F q=ns(u0,v0),h=.35f;F lev=s==1?1.f:3.f;F gx=(ns(u0+h,v0)-ns(u0-h,v0))/(2*h),gz=(ns(u0,v0+h)-ns(u0,v0-h))/(2*h);F gm=sqrtf(gx*gx+gz*gz)+.004f;F qq=q*lev;F ds=fabsf(qq-floorf(qq)-.5f)/lev/gm/sc;F wd=(s==1?.010f:.018f)+t*.0011f;F L0=(1-ss(wd*.5f,wd*1.6f,ds))*(1-ss(R0[s]*.5f,R0[s],t))*ss(.004f,.012f,gm)*fminf(1,.022f/wd*2.2f);
     cr=fmaxf(cr,L0*(s==1?.35f:.5f));if(p.suoni>0){F br=ns(X*.13f-p.time*2.2f,ZZ*.13f+p.time*1.3f+s*200);F vv=ss(.42f,.80f,br);vn+=(L0*1.5f+.16f*(1-ss(0,wd*9,ds))*ss(.004f,.012f,gm)*fminf(1,.05f/wd))*(.18f+1.5f*vv*vv);}}
   F iceb[3]={.016f,.034f,.050f};for(int c=0;c<3;c++){F ic=refl[c]*(fr*.75f+.05f)+iceb[c]*lt[c]*1.3f+cr*lt[c]*.35f;F s=lt[c]*(.74f+.05f*(c==2))*(.80f+.38f*fine);F vc[3]={.32f,.85f,1.0f};ic=mix(ic,s,sn)+vn*p.suoni*vc[c]*(1-sn*.6f);col[c]=mix(col[c],ic,p.ice);}}
  if(NR)ring(X,ZZ,t,col);
  fogit(col,t,0,dx,dz);
  F*o=C+i*3;for(int c=0;c<3;c++)o[c]=col[c];}
}
// ---- kolmioverkko 2x ylinaytteella ----
static F*mb,*mz,*mn;static int mcap;
typedef struct{F x,y,iz;}V2;
static F SM[256*256];
void shadowmap(F*v,int nv,int*t,int nt,F*c0,F*u,F*w){for(int i=0;i<65536;i++)SM[i]=-1e9;F*q=malloc(nv*12);for(int i=0;i<nv;i++){F a=v[i*3]-c0[0],b=v[i*3+1]-c0[1],c=v[i*3+2]-c0[2];q[i*3]=128+(a*u[0]+b*u[1]+c*u[2])*100;q[i*3+1]=128+(a*w[0]+b*w[1]+c*w[2])*100;q[i*3+2]=a*p.sun[0]+b*p.sun[1]+c*p.sun[2];}
 for(int k=0;k<nt;k++){F*a=q+t[k*3]*3,*b=q+t[k*3+1]*3,*c=q+t[k*3+2]*3;int x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0]))+1,y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]))+1;if(x0<0)x0=0;if(y0<0)y0=0;if(x1>255)x1=255;if(y1>255)y1=255;F ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(ar)<1e-6f)continue;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){F w1=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/ar,w2=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/ar;if(w1<-.02f||w2<-.02f||w1+w2>1.02f)continue;F z=a[2]+(b[2]-a[2])*w1+(c[2]-a[2])*w2;if(z>SM[y*256+x])SM[y*256+x]=z;}}
 free(q);}
static F smq(F a,F b,F z){F s=0;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){int x=a+i*1.3f,y=b+j*1.3f;if(x<0||y<0||x>255||y>255){s+=1;continue;}s+=1-ss(.012f,.035f,SM[y*256+x]-z);}return s/9;}
// v paikat, n normaalit, alb rgb+tyyppi(0 kangas,1 iho,2 neule,3 silma), rest lepopaikka; heij: 0 tavallinen, 1 peilikuva veteen (vain vesipikselit)
void mesh(F*v,F*n,F*alb,F*rest,int nv,int*t,int nt,F*hs,F*hc,int nh,int npt,F*c0,F*su,F*sw,F rim,int mir,F op,F hairw){
 V2*s=malloc(nv*sizeof(V2));F bx0=1e9,bx1=-1e9,by0=1e9,by1=-1e9;F sg=mir?-1:1;
 for(int i=0;i<nv;i++){F a=v[i*3]-K.x,b=sg*v[i*3+1]-K.y,c=v[i*3+2]-K.z;F d=a*K.sy+c*K.cy,r=-a*K.cy+c*K.sy;if(d<.12f){s[i].iz=-1;continue;}s[i].iz=1/d;s[i].x=W*.5f+K.f*r/d;s[i].y=K.hor-K.f*b/d;
  if(s[i].x<bx0)bx0=s[i].x;if(s[i].x>bx1)bx1=s[i].x;if(s[i].y<by0)by0=s[i].y;if(s[i].y>by1)by1=s[i].y;}
 if(nh>0){F d=1e9;for(int i=0;i<nh*npt*3;i+=npt*9){F a=hs[i]-K.x,b=sg*hs[i+1]-K.y,c=hs[i+2]-K.z;F e=a*K.sy+c*K.cy;if(e<.12f)continue;F xx=W*.5f+K.f*(-a*K.cy+c*K.sy)/e,yy=K.hor-K.f*b/e,m=K.f*.1f/e;if(xx-m<bx0)bx0=xx-m;if(xx+m>bx1)bx1=xx+m;if(yy-m<by0)by0=yy-m;if(yy+m>by1)by1=yy+m;}(void)d;}
 int X_0=cl(floorf(bx0)-6,0,W),X_1=cl(ceilf(bx1)+6,0,W),Y_0=cl(floorf(by0)-6,0,H),Y_1=cl(ceilf(by1)+6,0,H);int w=(X_1-X_0)*2,h=(Y_1-Y_0)*2;if(w<=0||h<=0){free(s);return;}
 if(w*h>mcap){mcap=w*h;mb=realloc(mb,mcap*12);mz=realloc(mz,mcap*4);}memset(mb,0,w*h*12);memset(mz,0,w*h*4);
 for(int k=0;k<nt;k++){int ia=t[k*3],ib=t[k*3+1],ic=t[k*3+2];if(s[ia].iz<0||s[ib].iz<0||s[ic].iz<0)continue;F ax=(s[ia].x-X_0)*2,ay=(s[ia].y-Y_0)*2,bx=(s[ib].x-X_0)*2,by=(s[ib].y-Y_0)*2,cx=(s[ic].x-X_0)*2,cy=(s[ic].y-Y_0)*2;
  F ar=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);if(fabsf(ar)<1e-5f)continue;int x0=cl(floorf(fminf(ax,fminf(bx,cx))),0,w-1),x1=cl(ceilf(fmaxf(ax,fmaxf(bx,cx))),0,w-1),y0=cl(floorf(fminf(ay,fminf(by,cy))),0,h-1),y1=cl(ceilf(fmaxf(ay,fmaxf(by,cy))),0,h-1);ar=1/ar;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){F px=x+.5f,py=y+.5f;F w1=((px-ax)*(cy-ay)-(py-ay)*(cx-ax))*ar,w2=((bx-ax)*(py-ay)-(by-ay)*(px-ax))*ar;F w0=1-w1-w2;if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;
   F iz=w0*s[ia].iz+w1*s[ib].iz+w2*s[ic].iz;int i=y*w+x;if(iz<=mz[i])continue;mz[i]=iz;F q0=w0*s[ia].iz/iz,q1=w1*s[ib].iz/iz,q2=1-q0-q1;
   F P3[3],N3[3],A[4],Q[3];for(int c=0;c<3;c++){P3[c]=q0*v[ia*3+c]+q1*v[ib*3+c]+q2*v[ic*3+c];N3[c]=q0*n[ia*3+c]+q1*n[ib*3+c]+q2*n[ic*3+c];Q[c]=q0*rest[ia*3+c]+q1*rest[ib*3+c]+q2*rest[ic*3+c];}for(int c=0;c<4;c++)A[c]=q0*alb[ia*4+c]+q1*alb[ib*4+c]+q2*alb[ic*4+c];
   F VV[3]={K.x-P3[0],sg*K.y-P3[1],K.z-P3[2]};F l=1/sqrtf(VV[0]*VV[0]+VV[1]*VV[1]+VV[2]*VV[2]);VV[0]*=l;VV[1]*=l;VV[2]*=l;
   int ty=alb[ia*4+3]+.5f;
   if(ty==2){F u=atan2f(Q[2]-.0f,Q[0])*(fabsf(Q[0])<.2f?46.f:0)+ (fabsf(Q[0])>=.2f?Q[2]*330.f:0);F rib=sinf(u);F row=sinf(Q[1]*520.f+ (rib>0?1.5f:0));N3[0]+=rib*.05f;N3[1]+=row*.05f;A[0]*=1+.10f*rib+.05f*row;A[1]*=1+.10f*rib+.05f*row;A[2]*=1+.10f*rib+.05f*row;}
   if(ty==0){F g=ns(Q[0]*300,Q[1]*300+Q[2]*200)-.5f;F fo=ns(Q[0]*28,Q[1]*17+Q[2]*20)-.5f;N3[0]+=fo*.55f;N3[1]+=fo*.35f;for(int c=0;c<3;c++)A[c]*=1+g*.4f;}
   l=1/sqrtf(N3[0]*N3[0]+N3[1]*N3[1]+N3[2]*N3[2]+1e-12f);N3[0]*=l;N3[1]*=l;N3[2]*=l;F nv_=N3[0]*VV[0]+N3[1]*VV[1]+N3[2]*VV[2];if(nv_<0){if(ty!=1){N3[0]=-N3[0];N3[1]=-N3[1];N3[2]=-N3[2];}nv_=fabsf(nv_);}
   F nd=N3[0]*p.sun[0]+N3[1]*p.sun[1]+N3[2]*p.sun[2];F sh=1;if(c0){F a=P3[0]-c0[0],b=P3[1]-c0[1],c=P3[2]-c0[2];sh=smq(128+(a*su[0]+b*su[1]+c*su[2])*100,128+(a*sw[0]+b*sw[1]+c*sw[2])*100,a*p.sun[0]+b*p.sun[1]+c*p.sun[2]+N3[0]*0);}
   F wr=ty==1?.35f:.12f;F df=cl((nd+wr)/(1+wr),0,1)*mix(sh,1,ty==1?.12f:0);F lt[3];F up=.5f+.5f*N3[1];F ao=.55f+.45f*cl(Q[1]*0+up,0,1);
   for(int c=0;c<3;c++)lt[c]=p.amb[c]*(.35f+.65f*up)*ao+p.sunc[c]*df*(ty==1&&c==0?1.06f:1);
   F pl[3]={0,0,0};if(NL)plit(P3[0],P3[1],P3[2],N3[0],N3[1],N3[2],pl,wr);
   F fr=powf(1-cl(nv_,0,1),3.2f);F back=cl(-(VV[0]*p.sun[0]+VV[1]*p.sun[1]+VV[2]*p.sun[2])*.5f+.5f,0,1);
   F HV[3]={VV[0]+p.sun[0],VV[1]+p.sun[1],VV[2]+p.sun[2]};l=1/sqrtf(HV[0]*HV[0]+HV[1]*HV[1]+HV[2]*HV[2]+1e-9f);F nh_=cl((N3[0]*HV[0]+N3[1]*HV[1]+N3[2]*HV[2])*l,0,1);F sp=ty==1?powf(nh_,22)*.10f:ty==3?powf(nh_,160)*2.2f+.02f:powf(nh_,8)*.02f;
   F*o=mb+i*3;for(int c=0;c<3;c++)o[c]=A[c]*(lt[c]+pl[c])+(sp*sh*(nd>0)+fr*rim*back*mix(sh,1,.5f)*(nd>-.35f))*p.sunc[c]+fr*.10f*(pl[c]+p.zen[c]);
  }}
 // hiukset
 if(nh>0){for(int k=0;k<nh;k++){F*q=hs+k*npt*3;F cc=hc[k];V2 pr;int ok=0;for(int j=0;j<npt;j++){F a=q[j*3]-K.x,b=sg*q[j*3+1]-K.y,c=q[j*3+2]-K.z;F d=a*K.sy+c*K.cy,r=-a*K.cy+c*K.sy;if(d<.12f){ok=0;continue;}V2 cu={(W*.5f+K.f*r/d-X_0)*2,(K.hor-K.f*b/d-Y_0)*2,1/d};
   if(ok){F tx=q[j*3]-q[j*3-3],ty=q[j*3+1]-q[j*3-2],tz=q[j*3+2]-q[j*3-1];F l=1/sqrtf(tx*tx+ty*ty+tz*tz+1e-12f);tx*=l;ty*=l;tz*=l;F tl=tx*p.sun[0]+ty*p.sun[1]+tz*p.sun[2];F sl=sqrtf(cl(1-tl*tl,0,1));F vx=-a,vy=K.y*sg-q[j*3+1],vz=-c;l=1/sqrtf(vx*vx+vy*vy+vz*vz);F tv=(tx*vx+ty*vy+tz*vz)*l;F sv=sqrtf(cl(1-tv*tv,0,1));F spc=powf(cl(sl*sv-tl*tv,0,1),14);F spb=powf(cl(sl*sv+tl*tv,0,1),6);
     F sh=1;if(c0){F aa=q[j*3]-c0[0],bb=q[j*3+1]-c0[1],c2=q[j*3+2]-c0[2];sh=.25f+.75f*smq(128+(aa*su[0]+bb*su[1]+c2*su[2])*100,128+(aa*sw[0]+bb*sw[1]+c2*sw[2])*100,aa*p.sun[0]+bb*p.sun[1]+c2*p.sun[2]+.03f);}
     F al[3]={.47f*cc,.285f*cc,.105f*cc};F pl[3]={0,0,0};if(NL)plit(q[j*3],q[j*3+1],q[j*3+2],0,1,0,pl,.9f);F o3[3];F root=.45f+.55f*j/(npt-1.f);for(int c1=0;c1<3;c1++)o3[c1]=root*(al[c1]*(p.amb[c1]*.8f+p.sunc[c1]*sl*.55f*sh+pl[c1]*.8f)+p.sunc[c1]*sh*(spc*.10f+spb*.16f*rim)*(al[c1]+.1f));
     F X1=pr.x,Y1=pr.y,DX=cu.x-X1,DY=cu.y-Y1;int st=fmaxf(fabsf(DX),fabsf(DY))+1;if(st<400)for(int m=0;m<=st;m++){F u=(F)m/st;F fx=X1+DX*u,fy=Y1+DY*u,iz=mix(pr.iz,cu.iz,u)*1.0015f;int hw=hairw;for(int yy=0;yy<hw;yy++)for(int xx=0;xx<hw;xx++){int ix=fx+xx,iy=fy+yy;if(ix<0||iy<0||ix>=w||iy>=h)continue;int i=iy*w+ix;if(iz>mz[i]){mz[i]=iz;memcpy(mb+i*3,o3,12);}}}}
   pr=cu;ok=1;}}}
 for(int y=Y_0;y<Y_1;y++)for(int x=X_0;x<X_1;x++){int i=y*W+x;F c[3]={0,0,0},cv=0,izm=0;for(int j=0;j<2;j++)for(int k=0;k<2;k++){int q=((y-Y_0)*2+j)*w+(x-X_0)*2+k;if(mz[q]<=0)continue;if(!mir&&1/mz[q]>D[i]+.35f)continue;cv+=.25f;for(int m=0;m<3;m++)c[m]+=fminf(mb[q*3+m],30)*.25f;if(mz[q]>izm)izm=mz[q];}
  if(cv<=0)continue;if(mir&&FL[i]!=1)continue;for(int m=0;m<3;m++)c[m]/=cv;F t=1/izm;F a=(x+.5f-W*.5f)/K.f;fogit(c,t,1,K.sy-K.cy*a,K.cy+K.sy*a);
  if(mir){F gr=K.y/sqrtf(K.y*K.y+D[i]*D[i]);F fr=cl(.13f+.97f*powf(1-gr,5),0,1);cv*=op*(p.ice>0?mix(1,.75f,p.ice):1)*cl(fr*2.2f,0,1);}else cv*=op;
  F*o=C+i*3;for(int m=0;m<3;m++)o[m]=mix(o[m],c[m],cv);if(!mir&&cv>.4f){D[i]=t;FL[i]=4;}}
 free(s);}
// ---- maavarjo: verkko projisoidaan tasolle y=g suuntaan s ----
void gshadow(F*v,int nv,int*t,int nt,F g,F*sd,F str,F blur){static F*m,*m2;int w=W/2,h=H/2;if(!m){m=malloc(w*h*4);m2=malloc(w*h*4);}memset(m,0,w*h*4);V2*s=malloc(nv*sizeof(V2));int X_0=w,X_1=0,Y_0=h,Y_1=0;
 for(int i=0;i<nv;i++){F k=(v[i*3+1]-g)/sd[1];if(k<0)k=0;F a=v[i*3]-sd[0]*k-K.x,b=g-K.y,c=v[i*3+2]-sd[2]*k-K.z;F d=a*K.sy+c*K.cy,r=-a*K.cy+c*K.sy;if(d<.2f){s[i].iz=-1;continue;}s[i].iz=1/d;s[i].x=(W*.5f+K.f*r/d)/2;s[i].y=(K.hor-K.f*b/d)/2;}
 for(int k=0;k<nt;k++){V2 a=s[t[k*3]],b=s[t[k*3+1]],c=s[t[k*3+2]];if(a.iz<0||b.iz<0||c.iz<0)continue;F ar=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);if(fabsf(ar)<1e-5f)continue;int x0=cl(fminf(a.x,fminf(b.x,c.x)),0,w-1),x1=cl(fmaxf(a.x,fmaxf(b.x,c.x))+1,0,w-1),y0=cl(fminf(a.y,fminf(b.y,c.y)),0,h-1),y1=cl(fmaxf(a.y,fmaxf(b.y,c.y))+1,0,h-1);
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){F px=x+.5f,py=y+.5f;F w1=((px-a.x)*(c.y-a.y)-(py-a.y)*(c.x-a.x))/ar,w2=((b.x-a.x)*(py-a.y)-(b.y-a.y)*(px-a.x))/ar;if(w1<0||w2<0||w1+w2>1)continue;m[y*w+x]=1;if(x<X_0)X_0=x;if(x>X_1)X_1=x;if(y<Y_0)Y_0=y;if(y>Y_1)Y_1=y;}}
 free(s);if(X_1<X_0)return;int r=blur;if(r<1)r=1;X_0=cl(X_0-3*r,0,w-1);X_1=cl(X_1+3*r,0,w-1);Y_0=cl(Y_0-3*r,0,h-1);Y_1=cl(Y_1+3*r,0,h-1);
 for(int it=0;it<2;it++){for(int y=Y_0;y<=Y_1;y++){F q=0;for(int x=X_0-r;x<=X_1;x++){int a=x+r,b=x-r-1;if(a<=X_1)q+=m[y*w+a];if(b>=X_0)q-=m[y*w+b];if(x>=X_0)m2[y*w+x]=q/(2*r+1);}}
  for(int x=X_0;x<=X_1;x++){F q=0;for(int y=Y_0-r;y<=Y_1;y++){int a=y+r,b=y-r-1;if(a<=Y_1)q+=m2[a*w+x];if(b>=Y_0)q-=m2[b*w+x];if(y>=Y_0)m[y*w+x]=q/(2*r+1);}}}
 for(int y=Y_0*2;y<=Y_1*2+1&&y<H;y++)for(int x=X_0*2;x<=X_1*2+1&&x<W;x++){int i=y*W+x;if(!(FL[i]&3))continue;F gy=K.y+(K.hor-y)/K.f*D[i];if(fabsf(gy-g)>.6f)continue;F q=1-str*cl(m[(y/2)*w+x/2],0,1);C[i*3]*=q;C[i*3+1]*=q;C[i*3+2]*=q;}}
// ---- valohiukkaset: pos, prev, rgb, koko (m) ----
void part(F*q,int n,F tail,int mir,F minpx,F fogk){F sg=mir?-1:1;
 for(int i=0;i<n;i++){F*u=q+i*10;F e=u[6]+u[7]+u[8];if(e<=1e-5f)continue;if(mir&&u[1]<0)continue;
  F a=u[0]-K.x,b=sg*u[1]-K.y,c=u[2]-K.z;F d=a*K.sy+c*K.cy;if(d<.25f)continue;F r=-a*K.cy+c*K.sy;F x=W*.5f+K.f*r/d,y=K.hor-K.f*b/d;if(x<-60||y<-60||x>W+60||y>H+60)continue;
  F x2=x,y2=y;if(tail>0){F a2=u[0]+(u[3]-u[0])*tail-K.x,b2=sg*(u[1]+(u[4]-u[1])*tail)-K.y,c2=u[2]+(u[5]-u[2])*tail-K.z;F d2=a2*K.sy+c2*K.cy;if(d2>.25f){F r2=-a2*K.cy+c2*K.sy;x2=W*.5f+K.f*r2/d2;y2=K.hor-K.f*b2/d2;}}
  F rp=u[9]*K.f/d;F g=1;if(rp<minpx){g=(rp*rp)/(minpx*minpx);g=fmaxf(g,.0f);g=sqrtf(g);rp=minpx;}if(rp>9){g*=9/rp;rp=9;}if(d<3)g*=d/3;
  F fa=expf(-d*p.fogd*fogk)*g;if(mir){F gr=K.y/sqrtf(K.y*K.y+d*d);fa*=cl(.10f+.97f*powf(1-gr,5),0,1)*(p.ice>0?mix(1,.6f*(1-.55f*p.snow),p.ice):1);}
  F len=sqrtf((x2-x)*(x2-x)+(y2-y)*(y2-y));int st=1+(int)fminf(len/(rp*.8f),90);if(len>260)st=1;fa/=sqrtf(st);
  for(int s=0;s<st;s++){F v=st>1?(F)s/(st-1):0;F fx=mix(x,x2,v),fy=mix(y,y2,v);F fade=st>1?(1-v)*1.6f+.05f:1;
   int R_=ceilf(rp*1.0f);
   if(mir){int yy=fy;if(yy<0||yy>=H)continue;F X=fx+(ns(fy*3.1f+p.time*40,i*.37f)-.5f)*p.ripple*14*(1-p.ice);fx=X;fy+=(ns(i*1.7f,p.time*30)-.5f)*p.ripple*20*(1-p.ice);}
   int x0=fx-R_,x1=fx+R_+1,y0=fy-R_,y1=fy+R_+1;if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;F ir=1/(rp*rp);
   for(int yy=y0;yy<=y1;yy++)for(int xx=x0;xx<=x1;xx++){F dx=xx+.5f-fx,dy=yy+.5f-fy;F k=1-(dx*dx+dy*dy)*ir;if(k<=0)continue;int j=yy*W+xx;if(mir?FL[j]!=1:d>D[j])continue;k=k*k*fa*fade;C[j*3]+=u[6]*k;C[j*3+1]+=u[7]*k;C[j*3+2]+=u[8]*k;}}
 }}
// tummat linnut: siivet kahtena viivana
void bird(F x,F y,F z,F hx,F hz,F span,F flap,F*col,F al,int mir){F sg=mir?-1:1;F px[5][3];F rx=-hz,rz=hx;F u=sinf(flap);F lift=u*.55f,l2=sinf(flap-.9f)*.75f;
 F pts[5][3]={{-1,0,0},{-.45f,0,0},{0,0,.0f},{.45f,0,0},{1,0,0}};(void)px;F S[5][2],dd[5];for(int k=0;k<5;k++){F s=pts[k][0]*span*.5f;F yy=(k==0||k==4)?(lift*.45f+l2*.55f):(k==1||k==3)?lift*.45f:0;F bk=(k==0||k==4)?-.16f:0.03f;F wx=x+rx*s+hx*span*bk,wy=y+yy*span*.5f,wz=z+rz*s+hz*span*bk;F a=wx-K.x,b=sg*wy-K.y,c=wz-K.z,d=a*K.sy+c*K.cy;if(d<.5f)return;S[k][0]=W*.5f+K.f*(-a*K.cy+c*K.sy)/d;S[k][1]=K.hor-K.f*b/d;dd[k]=d;}
 // runko
 F nk[2][3]={{x+hx*span*.42f,y+span*.02f,z+hz*span*.42f},{x-hx*span*.20f,y,z-hz*span*.20f}};F B[2][2];for(int k=0;k<2;k++){F a=nk[k][0]-K.x,b=sg*nk[k][1]-K.y,c=nk[k][2]-K.z,d=a*K.sy+c*K.cy;if(d<.5f)return;B[k][0]=W*.5f+K.f*(-a*K.cy+c*K.sy)/d;B[k][1]=K.hor-K.f*b/d;}
 F ppm=K.f/dd[2];
 for(int g=0;g<5;g++){F ax,ay,bx,by,w0,w1;if(g<4){ax=S[g][0];ay=S[g][1];bx=S[g+1][0];by=S[g+1][1];F t0[5]={.012f,.075f,.085f,.075f,.012f};w0=t0[g]*span*ppm;w1=t0[g+1]*span*ppm;}else{ax=B[0][0];ay=B[0][1];bx=B[1][0];by=B[1][1];w0=.022f*span*ppm;w1=.075f*span*ppm;}
  F mw=fmaxf(w0,w1)+1.5f;int x0=cl(fminf(ax,bx)-mw,0,W-1),x1=cl(fmaxf(ax,bx)+mw,0,W-1),y0=cl(fminf(ay,by)-mw,0,H-1),y1=cl(fmaxf(ay,by)+mw,0,H-1);F ex=bx-ax,ey=by-ay,l=ex*ex+ey*ey+1e-6f;
  for(int yy=y0;yy<=y1;yy++)for(int xx=x0;xx<=x1;xx++){F qx=xx+.5f-ax,qy=yy+.5f-ay;F t=cl((qx*ex+qy*ey)/l,0,1);F e1=qx-ex*t,e2=qy-ey*t;F ds=sqrtf(e1*e1+e2*e2);F w=mix(w0,w1,t);F cv=cl(w-ds+.5f,0,1)*(w<.5f?w+.5f:1);if(cv<=0)continue;int j=yy*W+xx;if(mir?FL[j]!=1:dd[2]>D[j])continue;cv*=al;if(mir)cv*=.5f;for(int c=0;c<3;c++)C[j*3+c]=mix(C[j*3+c],col[c],cv);}}
}
// ---- jalkikasittely ----
static void blur(F*a,F*t,int w,int h,int r,int ch){F k=1.f/(2*r+1);for(int it=0;it<2;it++){for(int y=0;y<h;y++)for(int c=0;c<ch;c++){F q=0;for(int x=-r;x<w;x++){int i=x+r,o=x-r-1;q+=a[(y*w+(i>=w?w-1:i))*ch+c];if(o>=0)q-=a[(y*w+o)*ch+c];if(x>=0)t[(y*w+x)*ch+c]=q*k;}}
  F*s=calloc(w*ch,4);for(int y=-r;y<h;y++){int i=y+r>=h?h-1:y+r,o=y-r-1;for(int x=0;x<w*ch;x++){s[x]+=t[i*w*ch+x];if(o>=0)s[x]-=t[o*w*ch+x];if(y>=0)a[y*w*ch+x]=s[x]*k;}}free(s);}}
static F *b1,*b2,*tm;static unsigned rs=1;
void post(unsigned char*out,F expo,F bloom,F sat,F*tint,F vig,F grain,F fade,F*fcol){int w=W/4,h=H/4;if(!b1){b1=malloc(w*h*12);b2=malloc(w*h*12);tm=malloc(w*h*12);}
 for(int y=0;y<h;y++)for(int x=0;x<w;x++)for(int c=0;c<3;c++){F s=0;for(int j=0;j<4;j++)for(int i=0;i<4;i++)s+=fminf(C[((y*4+j)*W+x*4+i)*3+c],60);b1[(y*w+x)*3+c]=s/16;}
 memcpy(b2,b1,w*h*12);blur(b1,tm,w,h,2,3);blur(b2,tm,w,h,13,3);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){F gx=(x+.5f)/4-.5f,gy=(y+.5f)/4-.5f;int i=gx<0?0:gx,j=gy<0?0:gy;if(i>w-2)i=w-2;if(j>h-2)j=h-2;F u=cl(gx-i,0,1),v=cl(gy-j,0,1);F vx=(x-W*.5f)/(W*.5f),vy=(y-H*.5f)/(H*.5f);F vg=1-vig*ss(.25f,1.9f,vx*vx+vy*vy);
  F c3[3];for(int c=0;c<3;c++){F A=0,B=0;F ww[4]={(1-u)*(1-v),u*(1-v),(1-u)*v,u*v};int ii[4]={j*w+i,j*w+i+1,(j+1)*w+i,(j+1)*w+i+1};for(int q=0;q<4;q++){A+=b1[ii[q]*3+c]*ww[q];B+=b2[ii[q]*3+c]*ww[q];}
   c3[c]=(C[(y*W+x)*3+c]*(1-bloom*.4f)+bloom*(.55f*A+.45f*B))*expo*vg*tint[c];}
  F l=.25f*c3[0]+.65f*c3[1]+.10f*c3[2];rs=rs*1664525u+1013904223u;F g=((rs>>16)&1023)/1023.f+((rs>>6)&1023)/1023.f-1;
  for(int c=0;c<3;c++){F q=fmaxf(l+(c3[c]-l)*sat-.0035f,0);q=q*(q+.05f)/(q+.085f);q=(q*(2.51f*q+.03f))/(q*(2.43f*q+.59f)+.14f);q=powf(cl(q,0,1),1/2.2f);q+=g*grain*(.35f+q*(1-q)*2.6f);q=mix(q,fcol[c],fade);out[(y*W+x)*3+c]=cl(q*255+.5f,0,255);}}
}
// ---- parven jousto: pos,vel -> tavoite, kohinavirta ----
void swarm(F*x,F*v,F*tg,F*kk,int n,F dt,F damp,F noise,F ns_,F time,F vmax){for(int i=0;i<n;i++){F*a=x+i*3,*b=v+i*3,*g=tg+i*3;F k=kk[i];F s=ns_;F e=time*2.1f;F f[3];f[0]=ns(a[1]*s+e,a[2]*s+13+i*.0031f)-.5f;f[1]=ns(a[2]*s+300-e,a[0]*s+77)-.5f;f[2]=ns(a[0]*s+600,a[1]*s+e*1.3f)-.5f;
  F sp=0;for(int c=0;c<3;c++){b[c]+=((g[c]-a[c])*k-b[c]*damp*sqrtf(k+.01f)*1.0f+f[c]*noise)*dt;sp+=b[c]*b[c];}sp=sqrtf(sp);if(sp>vmax)for(int c=0;c<3;c++)b[c]*=vmax/sp;for(int c=0;c<3;c++)a[c]+=b[c]*dt;}}
void skin(F*v0,int nv,int*bi,F*bw,int nb,F*R3,F*T3,F*o,F*n0,F*no){for(int i=0;i<nv;i++){F x=v0[i*3],y=v0[i*3+1],z=v0[i*3+2],a=0,b=0,c=0,d=0,e=0,f=0;F nx=n0[i*3],ny=n0[i*3+1],nz=n0[i*3+2];for(int k=0;k<nb;k++){F w=bw[i*nb+k];if(w<=0)continue;F*r=R3+bi[i*nb+k]*9,*t=T3+bi[i*nb+k]*3;a+=w*(r[0]*x+r[1]*y+r[2]*z+t[0]);b+=w*(r[3]*x+r[4]*y+r[5]*z+t[1]);c+=w*(r[6]*x+r[7]*y+r[8]*z+t[2]);d+=w*(r[0]*nx+r[1]*ny+r[2]*nz);e+=w*(r[3]*nx+r[4]*ny+r[5]*nz);f+=w*(r[6]*nx+r[7]*ny+r[8]*nz);}o[i*3]=a;o[i*3+1]=b;o[i*3+2]=c;no[i*3]=d;no[i*3+1]=e;no[i*3+2]=f;}}
