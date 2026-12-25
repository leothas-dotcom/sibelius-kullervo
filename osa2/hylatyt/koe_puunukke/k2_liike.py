from yhteinen import *
nollaa(768,384,10,.15); maailma((.02,.035,.07),.35)
# aaltokone: sahattuja lautoja rivissä kuin vanhassa teatterissa
AALLOT=[]
for r in range(13):
    y=-.16+r*.062; t=r/12; amp=.017-.006*t; per=.19-.05*t; v=[];f=[];N=150; x0=-1.0; fas=r*1.9+R.uniform(0,1); h0=.012+.0085*r
    m=puu('aalto%d'%r,(.40,.30,.20),(.2,.13,.07),akseli='X',maali=(.018+.012*t,.075+.055*t,.135+.10*t),kuluma=.40+.05*(r%3==0),skaala=2.6,lastu=2.6)
    for i in range(N+1):
        x=x0+2.0*i/N; u=(x/per+fas)%1.0; h=(u**1.7 if u<.72 else (1-((u-.72)/.28)**.6)*(.72**1.7)/1.0)
        z=h0+amp*2.2*h
        for d in(-.004,.004): v+= [(x,y+d,-.05),(x,y+d,z)]
    for i in range(N):
        b=4*i; f+=[(b,b+4,b+5,b+1),(b+2,b+3,b+7,b+6),(b+1,b+5,b+7,b+3)]
    o=ob_from('aalto',v,f,m); viiste(o,.0011,2); AALLOT.append((o,r))
# tausta: siniseksi maalatut laudat, kuu sahattu reiäksi
for i in range(15):
    laatikko('t',(.139,.012,1.1),(-.98+i*.14,.80+R.uniform(-.002,.002),.42),puu('ta%d'%i,(.30,.22,.16),(.15,.1,.06),maali=(.014,.030,.075),kuluma=.36,skaala=1.6,lastu=1.2),bev=.002)
o=sorvi('kuu',[(.0785,-.004),(.080,0),(.0785,.004)],hehku('kuu',(1,.86,.62),2.6),(.235,.785,.392),(math.radians(90),0,0),n=64); 
o=sorvi('kuunreuna',[(.088,-.003),(.089,0),(.088,.003)],puu('kr',(.62,.42,.24),(.4,.24,.12),skaala=5,lastu=3),(.235,.790,.392),(math.radians(90),0,0),n=48,faset=.004)
# tynnyri
tp=puu('tyn',(.50,.32,.18),(.26,.14,.065),skaala=6,lastu=5); T=niveljuuri('T',None,(-.055,.056,.052)); T.rotation_euler=(math.radians(-6),math.radians(-13),math.radians(10))
for i in range(15):
    a=2*math.pi*i/15; laatikko('kimpi',(.0215,.0062,.082),(.048*math.sin(a),-.048*math.cos(a),0),tp,rot=(0,0,a),parent=T,vino=.0007,bev=.0014)
for z in(-.026,.026):
    bpy.ops.mesh.primitive_torus_add(major_radius=.0525,minor_radius=.0019,major_segments=60,minor_segments=8); t=bpy.context.object; t.parent=T; t.location=(0,0,z); t.scale=(1,1,1.9); t.data.materials.append(puu('vanne',(.33,.17,.07),(.14,.07,.03),skaala=8,lastu=4))
o=poika((0,.012,.036),(0,0,math.radians(28))); o['juuri'].parent=T
asento(o,vartalo=(4,0,0),paa=(-6,-6,-22),lonkka_o0=(-86,0,-8),lonkka_v0=(-86,0,8),lonkka_o1=(80,0,0),lonkka_v1=(78,0,0),olka_o0=(-66,0,18),olka_v0=(-58,0,-22),olka_o1=(-34,0,0),olka_v1=(-40,0,0))
o['juuri'].location=(0,.006,.040)
for n in('lonkka_o','lonkka_v'):
    for c in [o[n][0]]+list(o[n][0].children_recursive): c.hide_render=True
# onki: vaskinen vapa, silkkinen siima
def tanko(a,b,r1,r2,m,n=10):
    a=Vector(a);b=Vector(b);d=b-a; o=sorvi('tanko',[(r1,0),((r1+r2)/2,d.length/2),(r2,d.length)],m,n=n,smooth=True); o.location=a; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
bpy.context.view_layer.update(); k=o['olka_v'][2].matrix_world@Vector((0,-.001,-.010)); k2=o['olka_o'][2].matrix_world@Vector((0,-.001,-.010))
vaski=pinta('vaski',(.80,.42,.16),.28,1); suunta=Vector((.80,-.16,.42)).normalized(); a=k-suunta*.03; b=k+suunta*.215; tanko(a,b,.0020,.0008,vaski); tanko(b,(b.x+.012,b.y-.01,.020),.00028,.00028,pinta('siima',(.9,.86,.75),.3))
valo('AREA',(.30,.70,.60),5.5,(.55,.72,1),.22,(-.05,.05,.07))
valo('AREA',(-.42,-.45,.42),3.6,(1,.74,.48),.16,(-.05,.05,.11))
valo('AREA',(.0,.62,.95),5,(.36,.52,.95),.7,(0,.8,.3))
usva((3,1.1,.5),(0,.40,.24),.25,(.6,.75,1))
kamera((.045,-.62,.155),(.055,.10,.155),44,2.6,(-.055,.045,.15))

A,B,N=int(sys.argv[3]),int(sys.argv[4]),66          # 5,5 s, saumaton silmukka: kolme keinahdusta
T0=T.rotation_euler.copy(); TL=T.location.copy(); jm=[ob for ob in bpy.data.objects if ob.name.startswith('tanko')]
from mathutils import Matrix
bpy.context.view_layer.update(); kasi0=o['olka_v'][2].matrix_world.copy(); M0={ob.name:ob.matrix_world.copy() for ob in jm}; vapa=jm[0]; siima=jm[1]; karki0=Vector((b.x,b.y,b.z))
bpy.context.scene.cycles.use_animated_seed=False
for fr in range(A,B):
    ph=2*math.pi*3*fr/N; s=math.sin(ph); 
    for ob,r in AALLOT: ob.location.x=.034*math.sin(ph+r*.9); ob.location.z=.0065*math.sin(ph+r*.9+1.3)
    T.rotation_euler=(T0.x+.03*math.sin(ph+.6),T0.y+.12*math.sin(ph-.5),T0.z); T.location=TL+Vector((.010*math.sin(ph-.2),0,.0075*math.sin(ph+1.0)))
    o['vartalo'].rotation_euler=(math.radians(4),-.085*math.sin(ph-1.0),0); o['paa'].rotation_euler=(math.radians(-6+2*math.sin(ph*1/3)),math.radians(-6)-.07*math.sin(ph-1.35),math.radians(-22+7*math.sin(ph/3)))
    bpy.context.view_layer.update(); D=o['olka_v'][2].matrix_world@kasi0.inverted(); vapa.matrix_world=D@M0[vapa.name]
    kk=D@karki0; siima.rotation_quaternion=(1,0,0,0); a_=kk; b_=Vector((kk.x*.35+(karki0.x+.012)*.65+.034*.5*math.sin(ph+1.4),kk.y-.01,.020)); d_=b_-a_; siima.location=a_; siima.rotation_quaternion=d_.to_track_quat('Z','Y'); siima.scale=(1,1,d_.length/(karki0-Vector((karki0.x+.012,karki0.y-.01,.020))).length)
    tallenna('%s/m_%04d.png'%(OUT,fr))
