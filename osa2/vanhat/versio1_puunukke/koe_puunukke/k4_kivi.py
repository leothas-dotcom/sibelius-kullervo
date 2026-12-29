from yhteinen import *
nollaa(W,H,S,.1); maailma((.10,.12,.10),.45)
def veistos(nimi,pallot,m,vox=.0035,dec=.10,parent=None):
    import bmesh
    bm=bmesh.new()
    for (x,y,z,rx,ry,rz) in pallot: bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1,matrix=Matrix.Translation((x,y,z))@Matrix.Diagonal((rx,ry,rz,1)))
    me=bpy.data.meshes.new(nimi); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new(nimi,me); bpy.context.scene.collection.objects.link(o); o.parent=parent
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; s=o.modifiers.new('s','SMOOTH'); s.iterations=6; d=o.modifiers.new('d','DECIMATE'); d.ratio=dec; viiste(o,.0006,2); return o
# mätäs: kanto
kp=puu('kanto',(.44,.29,.17),(.20,.11,.055),skaala=3,lastu=2); sorvi('kanto',[(.17,-.10),(.150,-.03),(.142,0),(.138,.004)],kp,(0,0,0),n=30,faset=.02)
ren=puu('kansi',(.60,.42,.25),(.34,.20,.10),skaala=4,lastu=2); sorvi('kansi',[(.136,.003),(.136,.0062)],ren,n=30)
maa=puu('maa',maali=(.045,.075,.028),kuluma=.3,skaala=2,lastu=1.5); laatikko('maa',(3,3,.02),(0,.6,-.09),maa)
for i in range(16):
    a=R.uniform(-.75,.75); y=R.uniform(.45,1.2); sorvi('runko',[(.030,-.1),(.026,.3),(.022,.9)],puu('r%d'%i,(.30,.20,.13),(.12,.075,.045),skaala=2,lastu=2),(a,y,0),n=11,faset=.05)
# leipä: kaksi puolikasta, välissä kivi
kuori=puu('kuori',(.42,.22,.09),(.20,.09,.035),skaala=5,lastu=3,karheus=.55); sisus=puu('sisus',(.70,.50,.30),(.52,.33,.17),skaala=9,lastu=9,karheus=.9)
def leipa(x,rot,peili):
    J=niveljuuri('l',None,(x,-.052,.0065)); J.rotation_euler=rot; v=[];f=[];N=22;M=8
    for j in range(M+1):
        t=j/M*math.pi/2
        for i in range(N+1):
            a=-math.pi/2+math.pi*i/N; r=.050*math.cos(t)**.55; v.append((peili*r*math.cos(a)*.92,r*math.sin(a),.034*math.sin(t)))
    for j in range(M):
        for i in range(N): b=j*(N+1)+i; f.append((b,b+1,b+N+2,b+N+1))
    o=ob_from('kuori',v,f,kuori,parent=J,smooth=True); 
    vv=[(0,.050*math.cos(u)**.55*s,.034*math.sin(u)) for s,rng in((-1,range(0,10)),(1,range(9,-1,-1))) for u in [k/9*math.pi/2 for k in rng]]
    ob_from('sisus',vv,[tuple(range(len(vv)))],sisus,parent=J); return J
leipa(-.078,(0,math.radians(-26),math.radians(20)),-1); leipa(-.030,(0,math.radians(20),math.radians(-4)),1)
kivi=mat('kivi'); b=kivi.node_tree.nodes['Principled BSDF']; no=kivi.node_tree.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=170; no.inputs['Detail'].default_value=8; cr=kivi.node_tree.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.09,.095,.10,1); cr.color_ramp.elements[1].color=(.36,.37,.38,1); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[1].position=.65; tc=kivi.node_tree.nodes.new('ShaderNodeTexCoord'); L=kivi.node_tree.links; L.new(tc.outputs['Object'],no.inputs[0]); L.new(no.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.75
s=veistos('kivi',[(0,0,0,.0165,.013,.0125),(.007,.003,.002,.012,.013,.010)],kivi,.0018,.12); s.location=(-.054,-.066,.0172)
# puukko: terä katkennut
te=pinta('terä',(.80,.82,.85),.17,1); kahva=puu('kahva',(.50,.27,.12),(.25,.11,.045),skaala=9,lastu=3)
def puukko(parent):
    J=niveljuuri('pk',parent,(0,-.002,-.012)); sorvi('kahva',[(.0030,-.021),(.0046,-.018),(.0040,-.004),(.0044,.010),(.0052,.017),(.0036,.020)],kahva,parent=J,n=14,faset=.012,sk=(.75,1))
    sorvi('hela',[(.0036,.0195),(.0038,.0225)],pinta('hela',(.75,.5,.2),.3,1),parent=J,n=14,sk=(.7,1))
    v=[(-.0009,.0032,.022),(.0009,.0032,.022),(0,-.0036,.022),(-.0008,.0032,.037),(.0008,.0032,.037),(0,-.0036,.0335)]; o=ob_from('terä',v,[(0,1,4,3),(1,2,5,4),(2,0,3,5),(3,4,5),(0,2,1)],te,parent=J); return J
v=[(-.0008,.0032,0),(.0008,.0032,0),(0,-.0036,-.003),(0,.0010,.027)]; pala=ob_from('pala',v,[(0,1,3),(1,2,3),(2,0,3),(0,2,1)],te); pala.scale=(1.75,)*3; pala.location=(-.004,-.108,.0088); pala.rotation_euler=(math.radians(90),math.radians(78),math.radians(30))
o=poika((.030,.055,.002),(0,0,math.radians(-10)))
asento(o,vartalo=(13,0,0),paa=(13,-9,17),olka_o0=(-40,0,8),olka_o1=(-52,0,0),olka_v0=(-26,0,-16),olka_v1=(-92,0,0),lonkka_o0=(-88,0,-14),lonkka_v0=(-88,0,14))
for c in list(o['lonkka_o'][0].children_recursive)+list(o['lonkka_v'][0].children_recursive): c.hide_render=True
pihka=mat('pihka'); pb=pihka.node_tree.nodes['Principled BSDF']; pb.inputs['Base Color'].default_value=(1,.42,.05,1); pb.inputs['Roughness'].default_value=.04; pb.inputs['Transmission Weight'].default_value=.75; pb.inputs['Emission Color'].default_value=(1,.38,.04,1); pb.inputs['Emission Strength'].default_value=.25
hd=[c for c in o['paa'].children if c.name.startswith('paa')][0]
for (zz,yy,rr,sz) in((-.0052,-.0240,.00085,2.6),(-.0100,-.0245,.0019,1.35)):
    q=sorvi('pihka',[(.0001,-1),(.55,-.82),(.95,-.3),(.92,.2),(.45,.75),(.0001,1.1)],pihka,parent=hd,smooth=True,n=18); q.scale=(rr,rr,rr*sz); q.location=(-.0092,yy,zz)
P=puukko(o['olka_v'][2]); P.scale=(1.35,)*3; P.location=(0,-.001,-.010); P.rotation_euler=(math.radians(84),math.radians(44),0)
valo('AREA',(-.40,.34,.48),9,(1,.80,.52),.10,(0,-.03,.05)); valo('AREA',(.45,-.35,.40),1.9,(.50,.66,1),.25,(0,-.02,.08)); valo('AREA',(-.35,-.50,.22),1.5,(1,.86,.66),.2,(0,-.02,.08))
usva((3,2,.8),(0,.75,.3),.30,(.8,.9,.7))
kamera((-.058,-.385,.150),(-.012,-.02,.055),47,5.6,(.0,-.02,.08)); tallenna(OUT)
