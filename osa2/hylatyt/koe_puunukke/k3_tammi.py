from yhteinen import *
nollaa(W,H,S,.1); maailma((.03,.05,.09),.35)
# runko: iso kovera-kupera pinta, kuori mustaa tervaa, viillot vaaleaa puuta
Rr=.46; NX,NZ=260,220; v=[];f=[];uv=[]
for j in range(NZ+1):
    for i in range(NX+1):
        a=math.radians(-68+136*i/NX); z=-.10+.80*j/NZ
        ur=.010*noise.noise(Vector((a*9,z*1.2,1)))+.006*noise.noise(Vector((a*26,z*2.6,4)))
        rr=Rr+ur+.05*max(0,(.10-z))**1.2*3; v.append((rr*math.sin(a),-rr*math.cos(a),z)); uv.append((i/NX,j/NZ))
for j in range(NZ):
    for i in range(NX): b=j*(NX+1)+i; f.append((b,b+1,b+NX+2,b+NX+1))
m=mat('tammi'); n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
im=n.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(__import__('os').path.abspath('tammi.png')); im.image.colorspace_settings.name='Non-Color'; im.extension='CLIP'
uvn=n.new('ShaderNodeUVMap'); mp=n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-.20,-.10,0); mp.inputs['Scale'].default_value=(1.45,1.12,1); l.new(uvn.outputs[0],mp.inputs[0]); l.new(mp.outputs[0],im.inputs[0])
tc=n.new('ShaderNodeTexCoord'); mg=n.new('ShaderNodeMapping'); mg.inputs['Scale'].default_value=(9,9,1.1); l.new(tc.outputs['Object'],mg.inputs[0])
n1=n.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=6; n1.inputs['Detail'].default_value=9; n1.inputs['Distortion'].default_value=1.0; l.new(mg.outputs[0],n1.inputs[0])
cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.36; cr.color_ramp.elements[0].color=(.020,.014,.010,1); cr.color_ramp.elements[1].position=.68; cr.color_ramp.elements[1].color=(.135,.085,.050,1); l.new(n1.outputs[0],cr.inputs[0])
mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(im.outputs[0],mx.inputs[0]); l.new(cr.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.80,.53,.28,1); l.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.7
b1=n.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=.8; b1.inputs['Distance'].default_value=.010; l.new(n1.outputs[0],b1.inputs['Height'])
b2=n.new('ShaderNodeBump'); b2.invert=True; b2.inputs['Strength'].default_value=.9; b2.inputs['Distance'].default_value=.005; l.new(im.outputs[0],b2.inputs['Height']); l.new(b1.outputs[0],b2.inputs['Normal']); l.new(b2.outputs[0],b.inputs['Normal'])
o=ob_from('runko',v,f,m,smooth=True); ul=o.data.uv_layers.new(name='UVMap')
for lp in o.data.loops: ul.data[lp.index].uv=uv[lp.vertex_index]
# poika riippuu köydestä kainaloiden alta kuin keinussa ja piirtää
o=poika((.170,-.535,.285),(math.radians(0),math.radians(-5),math.radians(-122)))
asento(o,vartalo=(-6,0,0),paa=(-10,-4,26),olka_o0=(-112,0,-20),olka_o1=(-22,0,0),olka_v0=(-30,0,-14),olka_v1=(-62,0,0),lonkka_o0=(-24,0,-6),lonkka_v0=(-8,0,6),lonkka_o1=(32,0,0),lonkka_v1=(20,0,0))
kois=puu('köysi',(.55,.42,.26),(.32,.22,.12),skaala=12,lastu=2)
bpy.ops.mesh.primitive_torus_add(major_radius=.0235,minor_radius=.0032,major_segments=40,minor_segments=8); t=bpy.context.object; t.parent=o['vartalo']; t.location=(0,0,.026); t.scale=(1,.80,1); t.data.materials.append(kois)
bpy.context.view_layer.update(); a=o['vartalo'].matrix_world@Vector((0,-.0165,.034))
def koysi(a,b,r,m):
    a=Vector(a);b=Vector(b);d=b-a;v=[];f=[];N=90;K=10
    for i in range(N+1):
        for j in range(K):
            an=2*math.pi*j/K+i*.42; rr=r*(1+.22*math.cos(3*(2*math.pi*j/K))); v.append((rr*math.cos(an),rr*math.sin(an),d.length*i/N))
    for i in range(N):
        for j in range(K): f.append((i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j))
    o=ob_from('köysi',v,f,m,smooth=True); o.location=a; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
a=o['vartalo'].matrix_world@Vector((0,.0185,.027)); koysi(a,(a.x+.150,a.y-.03,a.z+.42),.0030,kois)
bpy.context.view_layer.update(); k=o['olka_o'][2].matrix_world; piikki=sorvi('piikki',[(.0014,.012),(.0016,0),(.0010,-.012),(.0001,-.022)],pinta('rauta',(.55,.55,.58),.3,1),parent=o['olka_o'][2]); piikki.location=(0,-.002,-.014)
valo('AREA',(-.62,-.66,.66),9.0,(1,.74,.46),.05,(.05,-.45,.33)); valo('AREA',(.75,-.60,.55),4.5,(.40,.58,1),.18,(.15,-.5,.37)); valo('AREA',(.0,-1.2,.0),.8,(.5,.6,1),.4,(.0,-.4,.3))
kamera((.02,-1.10,.335),(.015,-.42,.345),44,4.0,(.13,-.50,.38)); tallenna(OUT)
