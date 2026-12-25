from yhteinen import *
nollaa(W,H,S,.0); maailma((.05,.03,.06),.30)
def veistos(nimi,pallot,m,vox=.004,dec=.08,parent=None):
    import bmesh
    bm=bmesh.new()
    for (x,y,z,rx,ry,rz) in pallot: bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1,matrix=Matrix.Translation((x,y,z))@Matrix.Diagonal((rx,ry,rz,1)))
    me=bpy.data.meshes.new(nimi); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new(nimi,me); bpy.context.scene.collection.objects.link(o); o.parent=parent
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; s=o.modifiers.new('s','SMOOTH'); s.iterations=5; d=o.modifiers.new('d','DECIMATE'); d.ratio=dec; viiste(o,.0008,2); return o
def ket(a,b,ra,rb,n=6): return [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,)+((ra+(rb-ra)*t),)*3 for t in[i/n for i in range(n+1)]]
silma=hehku('hiili',(1,.33,.05),34)
def elain(laji,x,y,s,vaihe,kulma=0):
    J=niveljuuri(laji,None,(x,y,0)); J.scale=(s,)*3; J.rotation_euler=(0,0,kulma)
    if laji=='karhu':
        m=puu('karhu',(.20,.115,.062),(.070,.038,.020),skaala=5,lastu=4,akseli='X')
        p=[(0,0,.115,.075,.046,.046),(-.055,0,.112,.046,.045,.047),(.045,0,.132,.048,.043,.046),(.075,0,.128,.035,.030,.032),(.118,0,.118,.031,.028,.027),(.146,0,.106,.021,.015,.014),(.108,-.022,.143,.009,.005,.010),(.108,.022,.143,.009,.005,.010)]
        for i,(lx,ly) in enumerate(((.055,-.026),(.055,.026),(-.070,-.026),(-.070,.026))): dx=.028*math.sin(vaihe+[0,math.pi,math.pi*1.2,.2][i]); p+=ket((lx,ly,.095),(lx+dx,ly,.016),.024,.017); p+=[(lx+dx+.008,ly,.012,.019,.013,.010)]
        o=veistos('karhu',p,m,parent=J); e=(.139,.0135,.124); re=.0032
    else:
        m=puu('susi',(.26,.24,.23),(.095,.085,.082),skaala=5,lastu=4,akseli='X')
        p=[(0,0,.112,.062,.026,.028),(-.045,0,.110,.034,.024,.025),(.040,0,.118,.036,.027,.031)]+ket((.055,0,.128),(.092,0,.150),.021,.017)+[(.104,0,.152,.021,.016,.016),(.128,0,.145,.019,.008,.0075),(.094,-.011,.173,.005,.004,.013),(.094,.011,.173,.005,.004,.013)]+ket((-.072,0,.112),(-.118,0,.076),.011,.008)
        for i,(lx,ly) in enumerate(((.045,-.015),(.045,.015),(-.052,-.015),(-.052,.015))): dx=.030*math.sin(vaihe+[0,math.pi,math.pi*1.2,.2][i]); p+=ket((lx,ly,.095),(lx+dx,ly,.010),.013,.0075); p+=[(lx+dx+.006,ly,.007,.012,.008,.006)]
        o=veistos('susi',p,m,.0035,.10,parent=J); e=(.116,.0085,.156); re=.0026
    for sy in(-1,1): q=sorvi('silmä',[(.0001,-re),(re*.8,-re*.6),(re,0),(re*.8,re*.6),(.0001,re)],silma,parent=J,n=10); q.location=(e[0],sy*e[1],e[2])
    return J
# lava: maalatut laudat, takana iso punainen aurinko sahatun kuusirivin takana
for i in range(26): laatikko('l',(.079,1.7,.02),(-1.0+i*.08,.35,-.0102),puu('lt%d'%i,(.20,.13,.08),(.09,.055,.035),akseli='Y',skaala=1.6,lastu=1.4),bev=.002)
sorvi('aurinko',[(.262,-.004),(.266,0),(.262,.004)],hehku('aur',(1,.10,.022),1.7),(-.02,1.16,.235),(math.radians(90),0,0),n=80)
for i in range(16): laatikko('t',(.198,.012,1.4),(-1.5+i*.2,1.20+R.uniform(-.002,.002),.55),puu('ta%d'%i,(.34,.16,.12),(.16,.07,.055),maali=(.115,.022,.040),kuluma=.36,skaala=1.5,lastu=1.1),bev=.002)
kuusi=puu('kuusi',(.085,.062,.045),(.035,.025,.02),maali=(.018,.022,.022),kuluma=.36,skaala=3,lastu=3)
def kuusiaita(y,n,h0,h1):
    for i in range(n):
        x=-1.25+2.5*i/(n-1)+R.uniform(-.03,.03); h=R.uniform(h0,h1); w=h*.17; k=9; vas=[];oik=[]
        for j in range(k): t=j/k; ww=w*(1-t)**.9+.004; vas+= [(-ww*R.uniform(.92,1.1),.05*h+h*t),(-ww*.52,.05*h+h*(t+.55/k))]; oik+=[(ww*R.uniform(.92,1.1),.05*h+h*t),(ww*.52,.05*h+h*(t+.55/k))]
        pr=[(-.008,-.01),(-.008,.05*h)]+vas+[(0,h*1.06)]+oik[::-1]+[(.008,.05*h),(.008,-.01)]; N=len(pr); v=[(a,-.004,b) for a,b in pr]+[(a,.004,b) for a,b in pr]
        o=ob_from('kuusi',v,[tuple(range(N)),tuple(range(2*N-1,N-1,-1))]+[(q,(q+1)%N,N+(q+1)%N,N+q)[::-1] for q in range(N)],kuusi); o.location=(x,y+R.uniform(-.02,.02),0)
kuusiaita(1.02,17,.20,.36); kuusiaita(.84,12,.30,.50); kuusiaita(-.20,2,.62,.66)
elain('karhu',.045,.30,1.05,.4); elain('susi',-.165,.22,1.0,1.9,.05); elain('karhu',-.36,.36,1.22,2.6); elain('susi',-.56,.25,1.0,.2); elain('susi',-.03,.52,1.0,3.3); elain('karhu',-.62,.52,1.2,1.2); elain('susi',-.42,.60,1.0,.9)
o=poika((.262,.245,.079),(math.radians(-3),0,math.radians(72)))
asento(o,vartalo=(-4,0,0),paa=(-15,0,-8),olka_o0=(-92,0,20),olka_o1=(-24,0,0),olka_v0=(-88,0,-21),olka_v1=(-28,0,0),lonkka_o0=(-24,0,0),lonkka_o1=(8,0,0),lonkka_v0=(20,0,0),lonkka_v1=(16,0,0))
# tuohitorvi
bpy.context.view_layer.update(); sa=o['paa'].matrix_world@Vector((0,-.026,-.0135)); kk=[o[n][2].matrix_world@Vector((0,0,-.012)) for n in('olka_o','olka_v')]; d=((kk[0]+kk[1])/2+Vector((0,0,.0085))-sa).normalized()
to=sorvi('torvi',[(.0030,0),(.0042,.03),(.0075,.07),(.0150,.108),(.0135,.108),(.006,.07)],puu('tuohi',(.72,.56,.38),(.42,.27,.15),skaala=8,lastu=1.5),n=18,faset=.01); to.location=sa; to.scale=(1,1,.70); to.rotation_mode='QUATERNION'; to.rotation_quaternion=d.to_track_quat('Z','Y')
valo('AREA',(-.1,1.05,.42),16,(1,.24,.08),.5,(0,.2,.05)); valo('AREA',(-.30,-.62,.52),2.4,(.55,.50,.80),.4,(-.05,.3,.08)); valo('SPOT',(.72,-.40,.34),6,(1,.66,.38),.04,(.26,.23,.13),spot=20)
usva((3.4,1.5,.6),(0,.45,.28),.22,(1,.62,.45),.35)
kamera((.00,-.80,.095),(-.055,.35,.140),42,3.2,(.20,.24,.14)); tallenna(OUT)
