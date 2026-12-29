import bpy, math, random
from mathutils import Vector, Matrix, noise, Euler
R=random.Random(7)
def nollaa(w=1280,h=640,samples=96,exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=samples
    s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.max_bounces=5; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=0.03
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=exposure
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True
    return s
def maailma(col,st):
    b=bpy.context.scene.world.node_tree.nodes.get('Background'); b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st
def mat(nimi): 
    m=bpy.data.materials.new(nimi); m.use_nodes=True; return m
def puu(nimi,vaalea=(.62,.40,.21),tumma=(.30,.155,.065),skaala=1.0,akseli='Z',maali=None,kuluma=.45,hiili=0.0,lastu=1.0,karheus=.62):
    """Veistetty puu: syyt, veitsen viistepinnat, halutessa kulunut maali tai hiiltymä."""
    m=mat(nimi); n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'],mp.inputs[0])
    sc={'Z':(1,1,.09),'X':(.09,1,1),'Y':(1,.09,1)}[akseli]
    mp.inputs['Scale'].default_value=[skaala*x for x in sc]
    oi=n.new('ShaderNodeObjectInfo'); 
    va=n.new('ShaderNodeVectorMath'); va.operation='SCALE'; va.inputs['Scale'].default_value=0
    ad=n.new('ShaderNodeVectorMath'); ad.operation='ADD'; l.new(mp.outputs[0],ad.inputs[0])
    cx=n.new('ShaderNodeCombineXYZ'); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=37.0; l.new(oi.outputs['Random'],mu.inputs[0])
    l.new(mu.outputs[0],cx.inputs[0]); l.new(mu.outputs[0],cx.inputs[1]); l.new(cx.outputs[0],ad.inputs[1])
    n1=n.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=22; n1.inputs['Detail'].default_value=6; n1.inputs['Distortion'].default_value=.6; l.new(ad.outputs[0],n1.inputs['Vector'])
    n2=n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=140; n2.inputs['Detail'].default_value=3; l.new(ad.outputs[0],n2.inputs['Vector'])
    cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.36; cr.color_ramp.elements[1].position=.64
    cr.color_ramp.elements[0].color=(*tumma,1); cr.color_ramp.elements[1].color=(*vaalea,1); l.new(n1.outputs[0],cr.inputs[0])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.55
    cr2=n.new('ShaderNodeValToRGB'); cr2.color_ramp.elements[0].position=.42; cr2.color_ramp.elements[0].color=(.35,.27,.2,1); cr2.color_ramp.elements[1].position=.58; l.new(n2.outputs[0],cr2.inputs[0])
    l.new(cr.outputs[0],mx.inputs[6]); l.new(cr2.outputs[0],mx.inputs[7]); vari=mx.outputs[2]
    # veitsen viisteet
    vo=n.new('ShaderNodeTexVoronoi'); vo.feature='SMOOTH_F1'; vo.inputs['Smoothness'].default_value=.12; vo.inputs['Scale'].default_value=30*lastu
    mp2=n.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value={'Z':(1,1,.42),'X':(.42,1,1),'Y':(1,.42,1)}[akseli]; l.new(tc.outputs['Object'],mp2.inputs[0]); l.new(mp2.outputs[0],vo.inputs['Vector'])
    if maali:
        g=n.new('ShaderNodeNewGeometry'); n3=n.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=26; n3.inputs['Detail'].default_value=8; l.new(ad.outputs[0],n3.inputs['Vector'])
        a=n.new('ShaderNodeMath'); a.operation='ADD'; l.new(n3.outputs[0],a.inputs[0]); 
        pm=n.new('ShaderNodeMath'); pm.operation='MULTIPLY_ADD'; pm.inputs[1].default_value=1.6; pm.inputs[2].default_value=-.8; l.new(g.outputs['Pointiness'],pm.inputs[0]); l.new(pm.outputs[0],a.inputs[1])
        rr=n.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position=1-kuluma-.02; rr.color_ramp.elements[1].position=1-kuluma+.04
        l.new(a.outputs[0],rr.inputs[0])
        mm=n.new('ShaderNodeMix'); mm.data_type='RGBA'; l.new(rr.outputs[0],mm.inputs[0])
        pv=n.new('ShaderNodeMix'); pv.data_type='RGBA'; pv.blend_type='MULTIPLY'; pv.inputs[0].default_value=.35; pv.inputs[6].default_value=(*maali,1); l.new(cr2.outputs[0],pv.inputs[7])
        l.new(pv.outputs[2],mm.inputs[6]); l.new(vari,mm.inputs[7]); vari=mm.outputs[2]
    if hiili>0:
        n4=n.new('ShaderNodeTexNoise'); n4.inputs['Scale'].default_value=9; n4.inputs['Detail'].default_value=7; l.new(tc.outputs['Object'],n4.inputs['Vector'])
        r4=n.new('ShaderNodeValToRGB'); r4.color_ramp.elements[0].position=max(0,.75-hiili); r4.color_ramp.elements[0].color=(0,0,0,1); r4.color_ramp.elements[1].position=min(1,.9-hiili*.8); l.new(n4.outputs[0],r4.inputs[0])
        m4=n.new('ShaderNodeMix'); m4.data_type='RGBA'; l.new(r4.outputs[0],m4.inputs[0]); m4.inputs[7].default_value=(*vaalea,1); 
        m4.inputs[6].default_value=(.012,.010,.009,1); 
        iv=n.new('ShaderNodeMix'); 
        l.new(vari,m4.inputs[7]); vari=m4.outputs[2]
    l.new(vari,b.inputs['Base Color']); b.inputs['Roughness'].default_value=karheus
    try: b.inputs['Specular IOR Level'].default_value=.3
    except: pass
    bu1=n.new('ShaderNodeBump'); bu1.inputs['Strength'].default_value=.55; bu1.inputs['Distance'].default_value=.004/max(1,lastu*.6); l.new(vo.outputs['Distance'],bu1.inputs['Height'])
    bu2=n.new('ShaderNodeBump'); bu2.inputs['Strength'].default_value=.35; bu2.inputs['Distance'].default_value=.0009/max(1,skaala*.35); l.new(n1.outputs[0],bu2.inputs['Height']); l.new(bu1.outputs[0],bu2.inputs['Normal'])
    l.new(bu2.outputs[0],b.inputs['Normal'])
    return m
def hehku(nimi,col,st):
    m=mat(nimi); n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); e=n.new('ShaderNodeEmission'); o=n.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st; l.new(e.outputs[0],o.inputs[0]); return m
def pinta(nimi,col,r=.6,metal=0,sss=0):
    m=mat(nimi); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal; return m
def ob_from(nimi,verts,faces,m=None,smooth=False,parent=None):
    me=bpy.data.meshes.new(nimi); me.from_pydata(verts,[],faces); me.update(); o=bpy.data.objects.new(nimi,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    if parent: o.parent=parent
    return o
def viiste(o,w=.002,seg=2):
    b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(28); return o
def laatikko(nimi,koko,paikka,m,rot=(0,0,0),bev=.0015,vino=0.0,parent=None):
    x,y,z=[k/2 for k in koko]; v=[(sx*x,sy*y,sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    v=[(a+R.uniform(-vino,vino),b+R.uniform(-vino,vino),c+R.uniform(-vino,vino)) for a,b,c in v]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=ob_from(nimi,v,f,m,parent=parent); o.location=paikka; o.rotation_euler=rot; viiste(o,bev); return o
def sorvi(nimi,prof,m,paikka=(0,0,0),rot=(0,0,0),n=20,faset=0.0,parent=None,smooth=False,sk=(1,1)):
    """prof=[(r,z)..]; faset = veitsen epätasaisuus"""
    v=[];f=[]
    for i,(r,z) in enumerate(prof):
        for j in range(n):
            a=2*math.pi*(j+(i%2)*.5*(faset>0))/n; rr=r*(1+R.uniform(-faset,faset)); v.append((rr*math.cos(a)*sk[0],rr*math.sin(a)*sk[1],z+R.uniform(-faset,faset)*r*.5))
    for i in range(len(prof)-1):
        for j in range(n):
            a=i*n+j; b=i*n+(j+1)%n; c=(i+1)*n+(j+1)%n; d=(i+1)*n+j; f.append((a,b,c,d))
    f.append(tuple(range(n-1,-1,-1))); k=(len(prof)-1)*n; f.append(tuple(k+j for j in range(n)))
    o=ob_from(nimi,v,f,m,parent=parent,smooth=smooth); o.location=paikka; o.rotation_euler=rot; viiste(o,.0008,1); return o
def valo(laji,paikka,teho,col,koko=.1,kohde=None,spot=45,blend=.6):
    d=bpy.data.lights.new('v',laji); d.energy=teho; d.color=col
    if laji=='AREA': d.size=koko
    elif laji!='SUN': d.shadow_soft_size=koko
    else: d.angle=koko
    if laji=='SPOT': d.spot_size=math.radians(spot); d.spot_blend=blend
    o=bpy.data.objects.new('v',d); bpy.context.scene.collection.objects.link(o); o.location=paikka
    if kohde is not None: o.rotation_euler=(Vector(kohde)-Vector(paikka)).to_track_quat('-Z','Y').to_euler()
    return o
def kamera(paikka,kohde,mm=50,f=2.8,tarkka=None,rulla=0):
    d=bpy.data.cameras.new('k'); d.lens=mm; d.sensor_width=36; d.clip_start=.005; o=bpy.data.objects.new('k',d); bpy.context.scene.collection.objects.link(o)
    o.location=paikka; q=(Vector(kohde)-Vector(paikka)).to_track_quat('-Z','Y'); o.rotation_euler=q.to_euler(); o.rotation_euler.rotate_axis('Z',math.radians(rulla))
    d.dof.use_dof=True; d.dof.aperture_fstop=f; d.dof.focus_distance=(Vector(tarkka or kohde)-Vector(paikka)).length; bpy.context.scene.camera=o; return o
def usva(koko,paikka,tih=.6,col=(1,1,1),aniso=.5):
    m=mat('usva'); n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); v=n.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=tih; v.inputs['Color'].default_value=(*col,1); v.inputs['Anisotropy'].default_value=aniso; o=n.new('ShaderNodeOutputMaterial'); l.new(v.outputs[0],o.inputs['Volume'])
    return laatikko('usva',koko,paikka,m,bev=0)
def tallenna(p):
    bpy.context.scene.render.filepath=p; bpy.context.scene.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)

# ---------- poika ----------
def paa(m_iho,m_silma,m_suu,parent,s=1.0,suu=0.0):
    """Veistetty pää: pallo, josta veitsi on ottanut otsan, silmäkuopat, nenän ja leuan."""
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1.0)
    def g(x,s): return math.exp(-(x/s)**2)
    for v in bm.verts:
        x,y,z=v.co; f=-y  # kasvot -Y
        k=Vector((x*.86,y*.92,z*1.08))
        if z<-.1: t=(-z-.1); k.x*=1-.34*t; k.y*=1-.10*t       # kapeneva leuka
        if f>0:
            k.y-= .30*g(x,.17)*g(z+.10,.30)*(1 if z<.12 else g(z-.12,.16))        # nenä
            k.y-= .09*g(z-.24,.13)*g(x,.62)                                         # kulmat
            for sx in(-1,1): k.y+= .20*g(x-sx*.33,.19)*g(z-.04,.13)                 # silmäkuopat
            for sx in(-1,1): k.y-= .07*g(x-sx*.40,.24)*g(z+.30,.20)                 # posket
            k.y+= .06*g(z+.46,.05)*g(x,.26)                                         # suuviilto
            k.y-= .05*g(z+.58,.09)*g(x,.20)
            k.y-= .06*g(z+.80,.14)*g(x,.25)
        v.co=k*.028*s
    me=bpy.data.meshes.new('paa'); bm.to_mesh(me); bm.free(); me.materials.append(m_iho)
    o=bpy.data.objects.new('paa',me); bpy.context.scene.collection.objects.link(o); o.parent=parent
    d=o.modifiers.new('d','DECIMATE'); d.ratio=.075          # veitsen pinnat
    viiste(o,.0005,2)
    for sx in(-1,1):
        e=sorvi('silma',[(.0001,-.0034),(.0026,-.0022),(.0034,0),(.0026,.0022),(.0001,.0034)],m_silma,parent=o,smooth=True,n=16); e.location=(sx*.0088*s,-.0232*s,.0012*s)
    sl=laatikko('suu',(.0125*s,.003,.0011+suu*.004),(0,-.0240*s,-.0138*s),m_suu,parent=o,bev=.0003)
    for sx in(-1,1):
        kv=sorvi('korva',[(.001,0),(.0062,.001),(.0058,.0032),(.002,.004)],m_iho,parent=o,n=9,faset=.06); kv.location=(sx*.0225*s,.002*s,-.001*s); kv.rotation_euler=(0,sx*math.radians(80),sx*math.radians(-18)); kv.scale=(1,.8,1)
    return o
def lastutukka(paa,m,maara=120,s=1.0,siemen=3):
    """Hiukset höylänlastuista: kiertyviä ohuita suikaleita."""
    r=random.Random(siemen)
    for i in range(maara):
        th=r.uniform(0,2*math.pi); ph=r.uniform(0,1.32)
        # ei kasvojen päälle
        fr=-math.sin(th)*math.sin(ph)
        if fr>.62 and ph>.78: continue
        if fr>.45 and ph>1.0: continue
        p=Vector((math.cos(th)*math.sin(ph)*.86,math.sin(th)*math.sin(ph)*.92,math.cos(ph)*1.08))*.0275*s
        nrm=p.normalized(); down=(Vector((0,0,-1))-nrm*nrm.dot(Vector((0,0,-1)))); 
        if down.length<.05: down=Vector((math.cos(th),math.sin(th),0))
        down.normalize(); sivu=nrm.cross(down)
        L=r.uniform(.016,.030)*s; w=r.uniform(.0022,.0042)*s; tur=r.uniform(.3,1.5); rad=r.uniform(.002,.0045)*s
        v=[];f=[];N=16; suunta=(down+sivu*r.uniform(-.5,.5)).normalized(); poik=nrm.cross(suunta)
        for k in range(N+1):
            t=k/N; a=t*tur*2*math.pi*t
            c=p+suunta*L*(t-.45*t*t)+nrm*(.0025+.004*t+rad*(1-math.cos(a))*.8)*s+suunta*rad*math.sin(a)*.8
            ww=w*(1-.55*t); v+= [tuple(c-poik*ww/2),tuple(c+poik*ww/2)]
        for k in range(N): f.append((2*k,2*k+1,2*k+3,2*k+2))
        o=ob_from('lastu',v,f,m,smooth=True,parent=paa); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.0003
def niveljuuri(nimi,parent,loc): 
    e=bpy.data.objects.new(nimi,None); bpy.context.scene.collection.objects.link(e); e.parent=parent; e.location=loc; return e
def raaja(parent,m1,m2,l1,l2,r1,r2,mn,kasi=None,m_kasi=None,jalka=None):
    """Kaksi veistettyä osaa ja pallonivelet. Palauttaa (juuri, kyynär, ranne)."""
    J=niveljuuri('j1',parent,(0,0,0)); 
    sorvi('niv',[(.0001,-r1*1.05),(r1*.8,-r1*.7),(r1*1.08,0),(r1*.8,r1*.7),(.0001,r1*1.05)],mn,parent=J,n=14,smooth=True)
    sorvi('o1',[(r1*.7,-.003),(r1*1.05,-.008),(r1,-l1*.5),(r1*.8,-l1+.005),(r1*.6,-l1+.002)],m1,parent=J,n=11,faset=.05)
    K=niveljuuri('j2',J,(0,0,-l1)); sorvi('niv2',[(.0001,-r2*1.1),(r2*.85,-r2*.75),(r2*1.12,0),(r2*.85,r2*.75),(.0001,r2*1.1)],mn,parent=K,n=14,smooth=True)
    sorvi('o2',[(r2*.6,-.002),(r2*1.02,-.007),(r2*.95,-l2*.5),(r2*.72,-l2+.003),(r2*.5,-l2)],m2,parent=K,n=11,faset=.05)
    W=niveljuuri('j3',K,(0,0,-l2))
    if kasi:
        sorvi('kämmen',[(r2*.55,.001),(r2*1.0,-.004),(r2*1.15,-.010),(r2*.95,-.016),(r2*.4,-.0195)],m_kasi,parent=W,n=9,faset=.07,sk=(1.05,.62))
        p=sorvi('peukalo',[(.0012,0),(.0021,-.003),(.0019,-.007),(.0008,-.0095)],m_kasi,parent=W,n=7,faset=.05); p.location=(kasi*r2*.8,-.001,-.004); p.rotation_euler=(0,-kasi*math.radians(38),0)
    if jalka:
        k=laatikko('kenkä',(.0135,.029,.0095),(0,-.0065,-.003),jalka,parent=W,bev=.0035,vino=.0005)
    return J,K,W
def poika(paikka=(0,0,0),rot=(0,0,0),hiili=0,suu=0,s=1.0,arvet=0):
    iho=puu('iho',(.76,.52,.31),(.60,.37,.19),skaala=5,lastu=7,hiili=hiili)
    paita=puu('paita',maali=(.52,.46,.36),kuluma=.33,skaala=9,lastu=7,hiili=hiili); housu=puu('housu',maali=(.060,.052,.048),kuluma=.34,skaala=9,lastu=7)
    sukka=puu('sukka',maali=(.028,.105,.30),kuluma=.33,skaala=9,lastu=7); kenka=puu('kenkä',maali=(.075,.035,.018),kuluma=.46,skaala=9,lastu=7)
    niv=puu('niv',(.46,.28,.14),(.24,.13,.06),skaala=9,lastu=3); tukka=puu('tukka',(.86,.60,.22),(.66,.40,.12),skaala=3,lastu=.4,karheus=.5)
    tukka.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.0
    silma=pinta('silma',(.010,.007,.005),.12); suum=pinta('suu',(.06,.02,.012),.8)
    J=niveljuuri('poika',None,paikka); J.rotation_euler=rot; J.scale=(s,)*3
    lantio=niveljuuri('lantio',J,(0,0,0))
    sorvi('lantiopala',[(.010,-.006),(.0165,-.002),(.018,.006),(.0165,.013)],housu,parent=lantio,n=12,faset=.03,sk=(1,.74))
    V=niveljuuri('vartalo',lantio,(0,0,.010))
    sorvi('vartalo',[(.0185,-.006),(.0205,.000),(.0185,.014),(.0195,.030),(.0215,.041),(.0165,.049),(.0075,.0535)],paita,parent=V,n=13,faset=.032,sk=(1,.70))
    sorvi('kaula',[(.0070,.050),(.0066,.064)],iho,parent=V,n=10,faset=.04)
    P=niveljuuri('paaj',V,(0,0,.0865)); hp=paa(iho,silma,suum,P,suu=suu); lastutukka(hp,tukka)
    osat={'juuri':J,'lantio':lantio,'vartalo':V,'paa':P}
    for sx,n in((-1,'o'),(1,'v')):
        A=niveljuuri('olka_'+n,V,(sx*.0245,0,.0405)); osat['olka_'+n]=raaja(A,paita,paita,.030,.028,.0072,.0060,niv,kasi=-sx,m_kasi=iho)
        L=niveljuuri('lonkka_'+n,lantio,(sx*.0098,0,-.004)); osat['lonkka_'+n]=raaja(L,housu,sukka,.034,.034,.0086,.0068,niv,jalka=kenka)
    return osat
def asento(o,**k):
    for n,r in k.items():
        kohta,i=(n[:-1],int(n[-1])) if n[-1].isdigit() else (n,None)
        x=o[kohta] if i is None else o[kohta][i]; x.rotation_euler=[math.radians(a) for a in r]
