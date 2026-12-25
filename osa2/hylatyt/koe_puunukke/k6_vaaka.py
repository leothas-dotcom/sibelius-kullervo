from yhteinen import *
nollaa(W,H,S,.05); maailma((.04,.045,.05),.3)
# pajan pöytä ja vaaka: poika yhdessä kupissa, romu toisessa
for i in range(9): laatikko('p',(1.6,.070,.03),(0,-.15+i*.072,-.015),puu('p%d'%i,(.28,.18,.11),(.12,.07,.04),akseli='X',skaala=2,lastu=2),bev=.003)
sein=puu('seinä',(.22,.15,.10),(.10,.065,.042),akseli='X',skaala=1.2,lastu=1.1)
for i in range(10): laatikko('s',(2.4,.05,.088),(0,.80,.03+i*.089),sein,bev=.012,vino=.002)
rauta=pinta('rauta',(.12,.115,.11),.42,1); mes=pinta('messinki',(.70,.42,.15),.33,1); tp=puu('tolppa',(.46,.29,.16),(.23,.13,.06),skaala=5,lastu=4)
X=.02; sorvi('jalka',[(.058,0),(.056,.012),(.030,.020),(.016,.034),(.0125,.06),(.0115,.30),(.017,.318),(.010,.336),(.004,.342)],tp,(X,.13,0),n=18,faset=.025)
kul=math.radians(-8); B=niveljuuri('orsi',None,(X,.118,.318)); B.rotation_euler=(0,-kul,0)
laatikko('orsi',(.47,.009,.015),(0,0,0),tp,parent=B,bev=.003,vino=.001); q=sorvi('naula',[(.0065,-.012),(.0078,-.009),(.0065,.012)],mes,(0,-.006,0),(math.radians(90),0,0),n=18,parent=B)
bpy.context.view_layer.update()
def tanko(a,b,r,m,n=8):
    a=Vector(a);b=Vector(b);d=b-a; o=sorvi('t',[(r,0),(r,d.length)],m,n=n,smooth=True); o.location=a; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
def kuppi(sx,L=.180,rr=.078):
    p=B.matrix_world@Vector((sx*.226,0,-.004)); c=p-Vector((0,0,L)); 
    sorvi('kuppi',[(.012,-.015),(.050,-.011),(rr*.94,-.001),(rr,.005),(rr*.965,.005),(rr*.90,.001),(.045,-.007),(.010,-.011)],mes,c,n=44,smooth=True)
    for k in range(3): a=math.radians(90+120*k); tanko(p,c+Vector((rr*.97*math.cos(a),rr*.97*math.sin(a),.004)),.0009,rauta)
    return c
cr=kuppi(-1); cp=kuppi(1)
o=poika((cp.x+.004,cp.y-.050,cp.z+.004),(0,0,math.radians(-8)))
asento(o,vartalo=(16,0,3),paa=(6,3,-6),lonkka_o0=(-90,0,-6),lonkka_v0=(-90,0,6),lonkka_o1=(84,0,0),lonkka_v1=(76,0,0),olka_o0=(-40,0,12),olka_v0=(-46,0,-12),olka_o1=(-48,0,0),olka_v1=(-46,0,0))
o['juuri'].location.z+=.006
# romu: kaksi kattilanrania, kolme koukun puolikasta, viikatteen ja kuokan teriä
ruo=mat('ruoste'); b=ruo.node_tree.nodes['Principled BSDF']; no=ruo.node_tree.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=95; no.inputs['Detail'].default_value=9; c2=ruo.node_tree.nodes.new('ShaderNodeValToRGB'); c2.color_ramp.elements[0].color=(.055,.045,.040,1); c2.color_ramp.elements[1].color=(.36,.115,.032,1); c2.color_ramp.elements[0].position=.42; c2.color_ramp.elements[1].position=.62; T=ruo.node_tree.nodes.new('ShaderNodeTexCoord'); L=ruo.node_tree.links; L.new(T.outputs['Object'],no.inputs[0]); L.new(no.outputs[0],c2.inputs[0]); L.new(c2.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.72; b.inputs['Metallic'].default_value=.45
def tera(L_,w,kaari,loc,rot):
    v=[];f=[];N=18
    for i in range(N+1):
        t=i/N; a=kaari*t; r=L_/max(.2,kaari); x=r*math.sin(a); z=r*(1-math.cos(a)); ww=w*(1-t*.85); n_=Vector((-math.sin(a),0,math.cos(a)))
        for s_,d in((0,-.0009),(0,.0009),(1,0)): v.append((x+n_.x*ww*s_,d,z+n_.z*ww*s_))
    for i in range(N): b_=3*i; f+=[(b_,b_+3,b_+5,b_+2),(b_+1,b_+2,b_+5,b_+4),(b_,b_+1,b_+4,b_+3)]
    o=ob_from('terä',v,f,ruo); o.location=loc; o.rotation_euler=[math.radians(q) for q in rot]
c=cr; r2=random.Random(4)
for i in range(5): tera(.105,.011,1.4,(c.x-.055+.018*i,c.y-.03+.012*i,c.z+.012+.004*i),(70-20*i,r2.uniform(-24,10),r2.uniform(-40,50)))
for i in range(3): tera(.040,.0045,2.7,(c.x+.018-.02*i,c.y-.04+.012*i,c.z+.018),(20+40*i,-60+10*i,30*i))
for i,(dx,dy,ry) in enumerate(((-.022,.018,38),(.026,.010,-52))):
    v=[];f=[];N=16;M=7
    for j in range(M+1):
        t=j/M*math.pi/2
        for k in range(N+1): a=math.pi*1.25*k/N; v.append((.030*math.cos(t)**.6*math.cos(a),.030*math.cos(t)**.6*math.sin(a),-.030*math.sin(t)))
    for j in range(M):
        for k in range(N): b_=j*(N+1)+k; f.append((b_,b_+1,b_+N+2,b_+N+1))
    k_=ob_from('kattila',v,f,ruo,smooth=True); so=k_.modifiers.new('s','SOLIDIFY'); so.thickness=.002; k_.location=(c.x+dx,c.y+dy,c.z+.032); k_.rotation_euler=(math.radians(28),math.radians(ry),math.radians(50*i))
for i in range(3): laatikko('kuokka',(.030,.0022,.022),(c.x+.030-.026*i,c.y-.044,c.z+.012+.004*i),ruo,rot=(math.radians(62),math.radians(20*i-14),math.radians(28*i)),bev=.001,vino=.002)
# ahjo oikealla poissa kuvasta, ikkuna vasemmalla
valo('AREA',(.78,-.10,.20),9,(1,.42,.13),.22,(.1,.1,.15)); valo('AREA',(-.55,-.35,.55),4.2,(.52,.66,1),.22,(0,.1,.15)); valo('AREA',(.05,-.62,.34),1.8,(1,.80,.60),.2,(.18,.1,.2)); valo('AREA',(.75,.55,.28),6,(1,.36,.10),.2,(-.1,.8,.3))
kamera((.035,-.70,.205),(.020,.12,.193),46,3.5,(cp.x,cp.y-.02,cp.z+.10)); tallenna(OUT)
