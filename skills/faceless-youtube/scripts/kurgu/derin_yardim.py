"""Denizaltı yapı taşları: su sisi, yüzey, ışık huzmeleri, deniz karı, ispermeçet balinası, dev kalamar. derin.py kullanır.
Balina modeli: "Animated Sperm Whale", Anees Animates (Sketchfab), CC BY 4.0. Deri dokusu ve yara izleri burada kodla eklenir."""
import math,os
import bpy,numpy as np
from mathutils import Vector as V,Matrix,Quaternion
H=os.path.dirname(os.path.abspath(__file__))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0.,min(1.,(x-a)/(b-a))))
def agla(ad,v,f,uv=None):
    m=bpy.data.meshes.new(ad); n=len(f);k=f.shape[1]; m.vertices.add(len(v)); m.vertices.foreach_set("co",v.astype(np.float32).ravel()); m.loops.add(n*k); m.loops.foreach_set("vertex_index",f.astype(np.int32).ravel()); m.polygons.add(n); m.polygons.foreach_set("loop_start",np.arange(0,n*k,k,dtype=np.int32)); m.polygons.foreach_set("loop_total",np.full(n,k,dtype=np.int32)); m.polygons.foreach_set("use_smooth",np.ones(n,bool)); m.update(calc_edges=True)
    if uv is not None: l=m.uv_layers.new(name="uv"); l.data.foreach_set("uv",uv[f.ravel()].astype(np.float32).ravel())
    o=bpy.data.objects.new(ad,m); bpy.context.scene.collection.objects.link(o); return o
class N:
    def __init__(s,ad,mat=None):
        s.m=mat or bpy.data.materials.new(ad); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.o=s.a('ShaderNodeOutputMaterial')
    def a(s,tip,gir=None,**k):
        n=s.t.nodes.new(tip)
        for a,b in k.items(): setattr(n,a,b)
        for a,b in (gir or {}).items():
            if isinstance(b,bpy.types.NodeSocket): s.t.links.new(b,n.inputs[a])
            else: n.inputs[a].default_value=b
        return n
    def mat(s,op,a,b=0.,c=None,kl=False): 
        n=s.t.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=kl
        for i,x in enumerate((a,b,c)):
            if x is None: continue
            if isinstance(x,bpy.types.NodeSocket): s.t.links.new(x,n.inputs[i])
            else: n.inputs[i].default_value=x
        return n.outputs[0]
    def ss(s,x,a,b): n=s.a('ShaderNodeMapRange',{'Value':x,'From Min':a,'From Max':b},interpolation_type='SMOOTHSTEP'); return n.outputs[0]
    def gur(s,ol,det=4,vec=None,ger=None):
        v=vec or s.a('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']
        if ger: v=s.a('ShaderNodeMapping',{'Vector':v,'Scale':ger}).outputs[0]
        return s.a('ShaderNodeTexNoise',{'Vector':v,'Scale':ol,'Detail':det}).outputs[0]
    def kar(s,u,f): # f: renk karisimi
        n=s.t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; 
        for k,x in ((0,f),(6,u[0]),(7,u[1])):
            if isinstance(x,bpy.types.NodeSocket): s.t.links.new(x,n.inputs[k])
            else: n.inputs[k].default_value=x
        return n.outputs[2]
def rest(me):
    if 'rest' in me.attributes: return
    n=len(me.vertices); c=np.zeros(n*3,np.float32); me.vertices.foreach_get('co',c); q=np.zeros(n*3,np.float32); me.vertex_normals.foreach_get('vector',q)
    for ad,x in(('rest',c),('restn',q)): me.attributes.new(ad,'FLOAT_VECTOR','POINT').data.foreach_set('vector',x)
def kar_ucus(N_,kutu,boy=(.0010,.0034),tohum=1,ad="tane",uz=None,isi=0.):
    r=np.random.RandomState(tohum); lo,hi=np.array(kutu[0]),np.array(kutu[1]); c=lo+r.rand(N_,3)*(hi-lo); b=boy[0]+(boy[1]-boy[0])*r.rand(N_)**3; o8=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float); f8=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]]); v=(c[:,None]+o8[None]*b[:,None,None]*(.6+.8*r.rand(N_,1,3))+(0 if uz is None else np.array(uz[:3])/np.linalg.norm(uz[:3])*(o8[None]@np.array([1.,0,0]))[...,None]*(uz[3]*(.4+r.rand(N_))[:,None,None]))).reshape(-1,3); f=(f8[None]+np.arange(N_)[:,None,None]*6).reshape(-1,3); o=agla(ad,v,f); n=N(ad); p=n.a('ShaderNodeBsdfDiffuse',{'Color':(.92,.95,1,1)}); q=n.a('ShaderNodeBsdfTranslucent',{'Color':(.92,.95,1,1)}); m=n.a('ShaderNodeMixShader',{0:.5,1:p.outputs[0],2:q.outputs[0]}); em=n.a('ShaderNodeEmission',{'Color':(.80,.88,1,1),'Strength':isi}); ad_=n.a('ShaderNodeAddShader',{0:m.outputs[0],1:em.outputs[0]}); n.t.links.new(ad_.outputs[0],n.o.inputs[0]); o.data.materials.append(n.m); o.visible_shadow=uz is None; o.cycles.use_motion_blur=uz is None; return o
# ---------- su sisi: tek dugum grubu, tum malzemeler ayni degeri kullanir
def su_grubu():
    g=bpy.data.node_groups.new("SU",'ShaderNodeTree'); g.interface.new_socket("Yuzey",in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket("Cikti",in_out='OUTPUT',socket_type='NodeSocketShader'); q=g.nodes; L=g.links.new
    gi=q.new('NodeGroupInput');go=q.new('NodeGroupOutput'); cd=q.new('ShaderNodeCameraData'); s=q.new('ShaderNodeValue'); s.name="sigma"; s.outputs[0].default_value=.03
    m=q.new('ShaderNodeMath');m.operation='MULTIPLY';L(cd.outputs['View Distance'],m.inputs[0]);L(s.outputs[0],m.inputs[1]); n=q.new('ShaderNodeMath');n.operation='MULTIPLY';n.inputs[1].default_value=-1;L(m.outputs[0],n.inputs[0]); e=q.new('ShaderNodeMath');e.operation='EXPONENT';L(n.outputs[0],e.inputs[0])
    ge=q.new('ShaderNodeNewGeometry');sx=q.new('ShaderNodeSeparateXYZ');L(ge.outputs['Incoming'],sx.inputs[0]); mr=q.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=1.;mr.inputs[2].default_value=-1.;L(sx.outputs[2],mr.inputs[0])
    a=q.new('ShaderNodeRGB');a.name="alt";b=q.new('ShaderNodeRGB');b.name="ust"; mx=q.new('ShaderNodeMix');mx.data_type='RGBA';L(mr.outputs[0],mx.inputs[0]);L(a.outputs[0],mx.inputs[6]);L(b.outputs[0],mx.inputs[7]); em=q.new('ShaderNodeEmission');L(hale(q,L,mx.outputs[2]),em.inputs[0]); lp=q.new('ShaderNodeLightPath'); ka=q.new('ShaderNodeMath');ka.operation='SUBTRACT';ka.inputs[0].default_value=1;L(e.outputs[0],ka.inputs[1]); k2=q.new('ShaderNodeMath');k2.operation='MULTIPLY';L(ka.outputs[0],k2.inputs[0]);L(lp.outputs['Is Camera Ray'],k2.inputs[1])
    # sonar: C merkezli R yaricapli isikli kabuk
    cx=q.new('ShaderNodeCombineXYZ');cx.name="C";dv=q.new('ShaderNodeVectorMath');dv.operation='DISTANCE';L(ge.outputs['Position'],dv.inputs[0]);L(cx.outputs[0],dv.inputs[1]); R=q.new('ShaderNodeValue');R.name="R";R.outputs[0].default_value=-99
    f1=q.new('ShaderNodeMath');f1.operation='SUBTRACT';L(R.outputs[0],f1.inputs[0]);L(dv.outputs['Value'],f1.inputs[1]); kp=q.new('ShaderNodeMapRange');kp.inputs[1].default_value=0;kp.inputs[2].default_value=1.6;kp.inputs[3].default_value=1;kp.inputs[4].default_value=0;L(f1.outputs[0],kp.inputs[0]); gt=q.new('ShaderNodeMapRange');gt.interpolation_type='SMOOTHSTEP';gt.inputs[1].default_value=0;gt.inputs[2].default_value=.55;L(f1.outputs[0],gt.inputs[0]); pw=q.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=2.4;L(kp.outputs[0],pw.inputs[0]); sg=q.new('ShaderNodeMath');sg.operation='MULTIPLY';L(gt.outputs[0],sg.inputs[0]);L(pw.outputs[0],sg.inputs[1])
    lw=q.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.45; ad1=q.new('ShaderNodeMath');ad1.operation='ADD';ad1.inputs[1].default_value=.12;L(lw.outputs['Facing'],ad1.inputs[0]); s2=q.new('ShaderNodeMath');s2.operation='MULTIPLY';L(sg.outputs[0],s2.inputs[0]);L(ad1.outputs[0],s2.inputs[1]); G=q.new('ShaderNodeValue');G.name="G";G.outputs[0].default_value=0; s3=q.new('ShaderNodeMath');s3.operation='MULTIPLY';L(s2.outputs[0],s3.inputs[0]);L(G.outputs[0],s3.inputs[1]); es=q.new('ShaderNodeEmission');es.inputs[0].default_value=(.16,.72,1,1);L(s3.outputs[0],es.inputs[1]); ads=q.new('ShaderNodeAddShader');L(gi.outputs[0],ads.inputs[0]);L(es.outputs[0],ads.inputs[1])
    ms=q.new('ShaderNodeMixShader');L(k2.outputs[0],ms.inputs[0]);L(ads.outputs[0],ms.inputs[1]);L(em.outputs[0],ms.inputs[2]);L(ms.outputs[0],go.inputs[0]); return g
def hale(q,L,cik):
    ge=q.new('ShaderNodeNewGeometry'); d=q.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; d.name="GDIR"; d.inputs[1].default_value=(0,0,-1); L(ge.outputs['Incoming'],d.inputs[0]); m=q.new('ShaderNodeMath'); m.operation='MAXIMUM'; m.inputs[1].default_value=0; L(d.outputs['Value'],m.inputs[0]); p=q.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=5.; L(m.outputs[0],p.inputs[0]); g=q.new('ShaderNodeMath'); g.operation='MULTIPLY'; g.name="GG"; g.inputs[1].default_value=0; L(p.outputs[0],g.inputs[0]); c=q.new('ShaderNodeRGB'); c.outputs[0].default_value=(.10,.42,.62,1); sc=q.new('ShaderNodeVectorMath'); sc.operation='SCALE'; L(c.outputs[0],sc.inputs[0]); L(g.outputs[0],sc.inputs['Scale']); a=q.new('ShaderNodeVectorMath'); a.operation='ADD'; L(cik,a.inputs[0]); L(sc.outputs[0],a.inputs[1]); return a.outputs[0]
def hale_koy(S,g):
    S=-V(S).normalized()
    for t in(bpy.data.node_groups["SU"],bpy.context.scene.world.node_tree): t.nodes["GDIR"].inputs[1].default_value=S; t.nodes["GG"].inputs[1].default_value=g
def su(renk_alt,renk_ust,sigma):
    g=bpy.data.node_groups["SU"]; g.nodes["alt"].outputs[0].default_value=(*renk_alt,1); g.nodes["ust"].outputs[0].default_value=(*renk_ust,1); g.nodes["sigma"].outputs[0].default_value=sigma
    w=bpy.context.scene.world; w.node_tree.nodes["alt"].outputs[0].default_value=(*renk_alt,1); w.node_tree.nodes["ust"].outputs[0].default_value=(*renk_ust,1)
def sisle():
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('su') or m.get('susuz'): continue
        o=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output]
        if not o or not o[0].inputs[0].links: continue
        g=m.node_tree.nodes.new('ShaderNodeGroup'); g.node_tree=bpy.data.node_groups["SU"]; f=o[0].inputs[0].links[0].from_socket; m.node_tree.links.new(f,g.inputs[0]); m.node_tree.links.new(g.outputs[0],o[0].inputs[0]); m['su']=1
def dunya():
    w=bpy.data.worlds.new("su"); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); L=t.links.new; o=t.nodes.new('ShaderNodeOutputWorld'); b=t.nodes.new('ShaderNodeBackground'); g=t.nodes.new('ShaderNodeNewGeometry'); s=t.nodes.new('ShaderNodeSeparateXYZ'); m=t.nodes.new('ShaderNodeMapRange'); m.interpolation_type='SMOOTHSTEP'; m.inputs[1].default_value=1.;m.inputs[2].default_value=-1.; a=t.nodes.new('ShaderNodeRGB');a.name="alt";u=t.nodes.new('ShaderNodeRGB');u.name="ust";x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA'; L(g.outputs['Incoming'],s.inputs[0]);L(s.outputs[2],m.inputs[0]);L(m.outputs[0],x.inputs[0]);L(a.outputs[0],x.inputs[6]);L(u.outputs[0],x.inputs[7]);L(hale(t.nodes,L,x.outputs[2]),b.inputs[0]);L(b.outputs[0],o.inputs[0]); return w
# ---------- balina (16 m erkek; model boyu 10.1 -> olcek)
class Balina:
    def __init__(s,boy=16.):
        n0=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(H,"model","ispermecet.glb")); y=[o for o in bpy.data.objects if o not in n0]; s.g=bpy.data.objects["Object_31"]; s.arm=bpy.data.objects["Object_5"]; bpy.data.objects.remove(bpy.data.objects["Icosphere"])
        s.k=bpy.data.objects.new("balina",None); bpy.context.scene.collection.objects.link(s.k); ko=[o for o in bpy.data.objects if o not in n0 and o is not s.k and o.parent is None][0]; bpy.context.view_layer.update()
        s.p=bpy.data.objects.new("merkez",None); bpy.context.scene.collection.objects.link(s.p); s.p.parent=s.k; s.p.scale=(boy/10.06,)*3; s.p.location=V((0,0,-2.35))*(boy/10.06); ko.parent=s.p; s.ol=boy/10.06
        s.ac=[a for a in bpy.data.actions if 'ArmatureAction' in a.name]; ad=s.arm.animation_data
        for t in ad.nla_tracks: t.mute=True
        rest(s.g.data); m=s.g.data.materials[0]; s.deri(m)
        for p in s.g.data.polygons: p.use_smooth=True
    def deri(s,m):
        t=m.node_tree; p=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0]; L=t.links.new; at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='rest'; v=at.outputs['Vector']
        def no(sc,d,ger=None):
            u=v
            if ger: mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=ger; L(v,mp.inputs[0]); u=mp.outputs[0]
            n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=d; L(u,n.inputs['Vector']); return n.outputs[0]
        def ma(op,a,b):
            n=t.nodes.new('ShaderNodeMath'); n.operation=op
            for i,x in enumerate((a,b)):
                if isinstance(x,bpy.types.NodeSocket): L(x,n.inputs[i])
                else: n.inputs[i].default_value=x
            return n.outputs[0]
        def rs(x,a,b): n=t.nodes.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; L(x,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=b; return n.outputs[0]
        # yara: vantuz halkalari (kafada yogun) + dis cizikleri
        r=np.random.RandomState(4); hal=None; vo=t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=9.; L(v,vo.inputs['Vector']); d=vo.outputs['Distance']; ren=t.nodes.new('ShaderNodeSeparateColor'); L(vo.outputs['Color'],ren.inputs[0]); hr=ma('ADD',ma('MULTIPLY',ren.outputs[0],.018*9),.012*9); hk=ma('SUBTRACT',1.,rs(ma('ABSOLUTE',ma('SUBTRACT',d,hr),0),.0,.035)); se=ma('GREATER_THAN',ren.outputs[1],.62); sx=t.nodes.new('ShaderNodeSeparateXYZ'); L(v,sx.inputs[0]); bas=rs(sx.outputs[S_AX],*S_AR); kum=rs(no(1.3,2),.46,.58); hk=ma('MULTIPLY',hk,rs(no(26,3),.40,.62)); hal=ma('MULTIPLY',ma('MULTIPLY',hk,se),ma('MULTIPLY',bas,kum)); s.halka=hal
        ciz=ma('MULTIPLY',ma('SUBTRACT',1.,rs(ma('ABSOLUTE',ma('SUBTRACT',no(2.1,3,(1,.35,2.2)),.5),0),.0,.006)),rs(no(.9,2),.48,.62)); yara=ma('MINIMUM',ma('ADD',ma('MULTIPLY',hal,.8),ma('MULTIPLY',ciz,.6)),1.)
        eski=p.inputs['Base Color'].links[0].from_socket; hs=t.nodes.new('ShaderNodeMix'); hs.data_type='RGBA'; L(ma('MULTIPLY',yara,.55),hs.inputs[0]); hv=t.nodes.new('ShaderNodeHueSaturation'); hv.inputs['Value'].default_value=1.55; L(eski,hv.inputs['Color']); L(hv.outputs[0],hs.inputs[6]); hs.inputs[7].default_value=(.42,.43,.43,1); al=t.nodes.new('ShaderNodeMix'); al.data_type='RGBA'; al.blend_type='MULTIPLY'; al.inputs[0].default_value=1.; L(hs.outputs[2],al.inputs[6]); vr=t.nodes.new('ShaderNodeValToRGB'); L(ma('ADD',ma('MULTIPLY',no(1.1,7),.65),ma('MULTIPLY',no(11,6,(1.4,.5,1.4)),.35)),vr.inputs[0]); e_=vr.color_ramp.elements; e_[0].position=.36; e_[0].color=(.40,.41,.44,1); e_[1].position=.66; e_[1].color=(1.05,1.0,.95,1); L(vr.outputs[0],al.inputs[7]); L(al.outputs[2],p.inputs['Base Color'])
        b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.42; b.inputs['Distance'].default_value=.03; gov=ma('ADD',.10,ma('MULTIPLY',ma('SUBTRACT',1.,bas),.75)); L(ma('ADD',ma('ADD',ma('MULTIPLY',no(7.5,6,(1.9,.22,1.9)),gov),ma('MULTIPLY',no(60,5),.10)),ma('MULTIPLY',yara,.22)),b.inputs['Height'])
        if p.inputs['Normal'].links: L(p.inputs['Normal'].links[0].from_socket,b.inputs['Normal'])
        L(b.outputs[0],p.inputs['Normal']); 
        ge=t.nodes.new('ShaderNodeNewGeometry'); mpk=t.nodes.new('ShaderNodeMapping'); mpk.name="KAUS"; mpk.inputs['Scale'].default_value=(.55,.55,.10); L(ge.outputs['Position'],mpk.inputs[0]); wn=t.nodes.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=1.1; L(mpk.outputs[0],wn.inputs['Vector']); vm=t.nodes.new('ShaderNodeVectorMath'); vm.operation='MULTIPLY_ADD'; vm.inputs[1].default_value=(.9,.9,0); L(wn.outputs['Color'],vm.inputs[0]); L(mpk.outputs[0],vm.inputs[2]); vk=t.nodes.new('ShaderNodeTexVoronoi'); vk.feature='SMOOTH_F1'; vk.inputs['Smoothness'].default_value=.35; vk.inputs['Scale'].default_value=1.5; L(vm.outputs[0],vk.inputs['Vector']); kc=ma('POWER',vk.outputs['Distance'],3.); snz=t.nodes.new('ShaderNodeSeparateXYZ'); L(ge.outputs['Normal'],snz.inputs[0]); kg=t.nodes.new('ShaderNodeValue'); kg.name="KG"; kg.outputs[0].default_value=0; ke=ma('MULTIPLY',ma('MULTIPLY',kc,rs(snz.outputs[2],-.1,.8)),kg.outputs[0]); L(p.inputs['Base Color'].links[0].from_socket,p.inputs['Emission Color']); L(ke,p.inputs['Emission Strength']); s.mt=t
        for l in list(p.inputs['Metallic'].links)+list(p.inputs['Roughness'].links): t.links.remove(l)
        p.inputs['Metallic'].default_value=0; p.inputs['Roughness'].default_value=.72; p.inputs['Specular IOR Level'].default_value=.10
    def koy(s,poz,yon,yat=0.,faz=0.,hiz=1.):
        y=V(yon).normalized(); q=(-y).to_track_quat('Y','Z')@Quaternion((0,1,0),math.radians(yat)); s.k.rotation_mode='QUATERNION'; s.k.location=V(poz); s.k.rotation_quaternion=q
S_AX=1; S_AR=(14.6,12.6)
# ---------- dev kalamar: govde -Y yonune kollarini uzatir, kuyruk +Y
def kmat(ad,koyu=1.):
    n=N(ad); rs=n.a('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; soy=n.ss(n.mat('ADD',n.gur(4.2,7),n.mat('MULTIPLY',n.gur(28,4),.16)),.60,.74); nok=n.ss(n.gur(75,3),.50,.66); kir=n.kar(((.20,.034,.018,1),(.07,.010,.009,1)),nok); kir=n.kar((kir,(.33,.085,.045,1)),n.ss(n.gur(2.1,4),.45,.7)); c=n.kar((kir,(.40,.24,.19,1)),n.mat('MULTIPLY',soy,.75)); da=n.mat('ABSOLUTE',n.mat('SUBTRACT',n.gur(5,6),.5)); c=n.kar((c,(.35,.05,.05,1)),n.mat('MULTIPLY',n.ss(da,.02,.0),.5))
    b=n.a('ShaderNodeBump',{'Strength':.5,'Distance':.012,'Height':n.mat('ADD',n.mat('MULTIPLY',soy,-.5),n.mat('ADD',n.mat('MULTIPLY',n.gur(40,5),.5),n.mat('MULTIPLY',n.gur(9,5,ger=(1,.3,1)),.8)))})
    p=n.a('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.34,'Normal':b.outputs[0],'Subsurface Weight':.35,'Subsurface Radius':(.10,.03,.02),'Subsurface Scale':.25,'Coat Weight':.5,'Coat Roughness':.15}); n.t.links.new(p.outputs[0],n.o.inputs[0]); return n.m
class Kalamar:
    KU,KO=64,14
    def __init__(s):
        sc=bpy.context.scene.collection; s.k=bpy.data.objects.new("kalamar",None); sc.objects.link(s.k); s.k.rotation_mode='QUATERNION'; m=kmat("kderi"); s.m=m
        # manto: donel govde + yuzgec
        ny,na=150,72; yy=np.linspace(0,1,ny); prof=.31*np.clip(np.minimum(1,(.86+.5*yy))*(1-np.clip((yy-.42)/.58,0,1)**1.7),0,1)**.92; prof[0]*=.96; T_=np.linspace(0,2*np.pi,na,endpoint=False); Y,A=np.meshgrid(yy*2.15,T_,indexing='ij'); R=prof[:,None]; X=R*np.sin(A)*1.05; Z=R*np.cos(A)*.95; yz=np.clip((yy-.60)/.36,0,1); fw=.40*np.sin(np.pi*np.clip(yz,0,1)**.85)**.8*(yz>0)*(yz<1); fl=np.exp(-((np.abs(A-np.pi/2)/.16)**2))+np.exp(-((np.abs(A-3*np.pi/2)/.16)**2)); X=X+np.sign(np.sin(A))*fl*fw[:,None]; v=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(ny*na).reshape(ny,na); j=np.roll(i,-1,1); f=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4); s.mv=v; s.ma=(np.broadcast_to(fl*fw[:,None],X.shape).reshape(-1),np.repeat(yy,na)); s.manto=agla("manto",v,f)
        # manto ici kenari + bas
        ny=60; yy=np.linspace(0,1,ny); prof=np.interp(yy,[0,.15,.35,.6,.8,1],[.150,.165,.19,.20,.21,.24]); Y,A=np.meshgrid(-.62+yy*.80,T_,indexing='ij'); R=prof[:,None]; v=np.stack([R*np.sin(A)*1.02,Y,R*np.cos(A)*.92],-1).reshape(-1,3); i=np.arange(ny*na).reshape(ny,na); j=np.roll(i,-1,1); f=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4); s.bas=agla("kbas",v,f)
        # agiz yastigi: kollarin birlestigi kapali uc
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,radius=1.); q=bpy.context.object; q.name="agiz"; q.data.transform(Matrix.Translation((0,-.60,0))@Matrix.Diagonal((.158,.13,.142,1))); [setattr(p_,'use_smooth',True) for p_ in q.data.polygons]; s.agiz=q
        for o in(s.manto,s.bas,s.agiz): o.data.materials.append(m); o.parent=s.k; rest(o.data)
        s.goz=[]; e=N("kgoz"); rs=e.a('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; r=e.a('ShaderNodeSeparateXYZ',{0:rs}).outputs; d=e.mat('SQRT',e.mat('ADD',e.mat('MULTIPLY',r[1],r[1]),e.mat('MULTIPLY',r[2],r[2]))); c=e.kar(((.004,.004,.005,1),(.10,.075,.055,1)),e.ss(d,.045,.050)); c=e.kar((c,(.16,.05,.03,1)),e.ss(e.mat('ADD',d,e.mat('MULTIPLY',e.gur(60,4),.01)),.098,.112)); c=e.kar((c,(.30,.27,.24,1)),e.mat('MULTIPLY',e.ss(e.gur(120,3,ger=(1,1,1)),.55,.7),e.mat('MULTIPLY',e.ss(d,.05,.06),.4))); p=e.a('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.25,'Coat Weight':1.,'Coat Roughness':.015,'Coat IOR':1.5}); e.t.links.new(p.outputs[0],e.o.inputs[0])
        for sg in(1,-1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=.135); o=bpy.context.object; o.name="goz"; v=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); v[:,0]*=.62; o.data.vertices.foreach_set('co',v.ravel()); rest(o.data); [setattr(p_,'use_smooth',True) for p_ in o.data.polygons]; o.data.materials.append(e.m); o.parent=s.k; o.location=(.150*sg,-.24,.02); s.goz.append(o)
            # goz kapagi halkasi
            bpy.ops.mesh.primitive_torus_add(major_radius=.130,minor_radius=.017,major_segments=96,minor_segments=18); t=bpy.context.object; t.data.transform(Matrix.Rotation(math.pi/2,4,'Y')); rest(t.data); [setattr(p_,'use_smooth',True) for p_ in t.data.polygons]; t.data.materials.append(m); t.parent=s.k; t.location=(.166*sg,-.24,.02)
        # kollar
        s.kol=[]; vm=giysi_vantuz()
        for i in range(10):
            uz=i>=8; L=7.6 if uz else 2.7+.25*math.sin(i*2.1); nu=200 if uz else 110; v,f=s.boru_f(nu); o=agla("kol%d"%i,np.zeros((nu*s.KO,3)),f); o.data.materials.append(m); o.parent=s.k
            ns=26 if uz else 64; sv,sf=s.vant(); vo=agla("van%d"%i,np.zeros((ns*2*len(sv),3)),(sf[None]+np.arange(ns*2)[:,None,None]*len(sv)).reshape(-1,4)); vo.data.materials.append(vm); vo.parent=s.k
            a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); u=np.repeat(np.linspace(0,L,nu),s.KO); th=np.tile(np.linspace(0,2*np.pi,s.KO,endpoint=False),nu); a.data.foreach_set('vector',np.stack([np.cos(th)*.06+i*3,u,np.sin(th)*.06],-1).astype(np.float32).ravel()); s.kol.append((o,vo,L,nu,uz,ns))
    def boru_f(s,nu): i=np.arange(nu*s.KO).reshape(nu,s.KO); j=np.roll(i,-1,1); return None,np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
    def vant(s):
        pr=[(.55,.0),(1.,.35),(1.05,.62),(.86,.70),(.62,.50),(.25,.30)]; n=12; v=np.array([(math.cos(a)*r,math.sin(a)*r,z) for r,z in pr for a in np.linspace(0,2*np.pi,n,endpoint=False)]); i=np.arange(len(pr)*n).reshape(-1,n); j=np.roll(i,-1,1); return v,np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
    def kol_yol(s,i,t,ac=.35,hedef=None):
        """yerel kol egrisi; ac: acilma (rad); dalga"""
        o,vo,L,nu,uz,ns=s.kol[i]; u=np.linspace(0,1,nu); a=(i+.5)/8*2*np.pi if not uz else (np.pi/2+(.5 if i==8 else -.5)*np.pi*.9); d0=np.array([np.sin(a),0,np.cos(a)*.9]); yan=np.array([np.cos(a),0,-np.sin(a)]); f=i*1.7
        th=ac*(1-np.exp(-u*3))*(1.15 if not uz else .55)+.30*u*np.sin(t*.9+f-u*4)+(-.9*u**2.2 if not uz else 0); ya=.35*u*np.sin(t*.7+f*1.3-u*(3.5 if not uz else 7))+(.25*u*np.sin(t*.5+f) if uz else 0); ds=L/(nu-1); T_=(-np.cos(th)*np.cos(ya))[:,None]*np.array([0,1,0])+(np.sin(th)*np.cos(ya))[:,None]*d0+np.sin(ya)[:,None]*yan; P=np.cumsum(T_*ds,0)-T_[0]*ds+np.array([0,-.50,0])+d0*.095; return P,d0
    def poz(s,t,ac=.35,yollar=None,nab=1.):
        # manto nefesi + yuzgec dalgasi
        v=s.mv.copy(); fl,yy=s.ma; ne=1+.055*math.sin(t*1.7)*nab; g=np.clip(1-yy*1.1,0,1)[:]; k=1+(ne-1)*(.4+g); v[:,0]*=1; mask=fl<.02; v[mask,0]*=k[mask]; v[mask,2]*=k[mask]; v[:,2]+=fl*.55*np.sin(t*3.2-yy*11); s.manto.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); s.manto.data.update()
        for i,(o,vo,L,nu,uz,ns) in enumerate(s.kol):
            P,d0=(yollar[i] if yollar and yollar.get(i) else s.kol_yol(i,t,ac)); T_=np.gradient(P,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9; n=np.zeros_like(P); q=np.array(d0,float); 
            for j in range(nu): q=q-T_[j]*q.dot(T_[j]); q/=np.linalg.norm(q)+1e-9; n[j]=q
            b=np.cross(T_,n); u=np.linspace(0,1,nu); r=(.030*(1-.35*u)+.0) if uz else (.062*(1-u)**.75+.004)*getattr(s,'kal',1.)
            if uz: r=r+.045*np.exp(-((u-.93)/.045)**2); r=r*np.clip((1-u)/.03,0.05,1)
            th=np.linspace(0,2*np.pi,s.KO,endpoint=False); W=P[:,None]+(np.cos(th)[None,:,None]*n[:,None]*1.0+np.sin(th)[None,:,None]*b[:,None]*(1.0 if not uz else 1.0))*r[:,None,None]; o.data.vertices.foreach_set('co',W.astype(np.float32).ravel()); o.data.update()
            sv,_=s.vant(); us=np.linspace(.86,.985,ns) if uz else .05+.93*np.linspace(0,1,ns)**.9; ix=us*(nu-1); a0=ix.astype(int).clip(0,nu-2); w=(ix-a0)[:,None]; al=lambda A:A[a0]*(1-w)+A[a0+1]*w; p,nn,bb,tt=al(P),al(n),al(b),al(T_); rr=np.interp(us,u,r); out=[]
            for sg in(1,-1):
                ic=-(nn*.88)+sg*bb*.47; ic/=np.linalg.norm(ic,axis=1,keepdims=True); e1=tt; e2=np.cross(ic,tt); sz=(rr*(.42 if not uz else .40))[:,None,None]; c=p+ic*rr[:,None]*.90+tt*(sg*.25*L/ns*(.5 if not uz else .13)); out.append(c[:,None]+(sv[None,:,0:1]*e1[:,None]+sv[None,:,1:2]*e2[:,None]+sv[None,:,2:3]*ic[:,None])*sz)
            vo.data.vertices.foreach_set('co',np.concatenate(out).astype(np.float32).ravel()); vo.data.update()
def giysi_vantuz():
    n=N("vantuz"); p=n.a('ShaderNodeBsdfPrincipled',{'Base Color':(.62,.42,.36,1),'Roughness':.3,'Subsurface Weight':.4,'Subsurface Radius':(.08,.03,.02),'Subsurface Scale':.05,'Coat Weight':.4}); n.t.links.new(p.outputs[0],n.o.inputs[0]); return n.m
def isik(ad,poz,hed,guc,boy=2.,renk=(1,1,1),tip='AREA',ac=60):
    l=bpy.data.lights.new(ad,tip); l.energy=guc; l.color=renk
    if tip=='AREA': l.shape='DISK'; l.size=boy
    if tip=='SPOT': l.spot_size=math.radians(ac); l.spot_blend=.6; l.shadow_soft_size=boy
    o=bpy.data.objects.new(ad,l); o.location=V(poz); o.rotation_euler=(V(hed)-V(poz)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o

def yuzey(z=0,R=160,n=420):
    q=np.linspace(-1,1,n); k=3.2; g=R*np.sinh(k*q)/np.sinh(k); X,Y=np.meshgrid(g,g); i=np.arange(n*n).reshape(n,n); o=agla("yuzey",np.stack([X,Y,0*X+z],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)); o['X']=0; m=N("yuzeym"); ge=m.a('ShaderNodeNewGeometry'); P=m.a('ShaderNodeMapping',{'Vector':ge.outputs['Position']}); P.name="KAY"; vm=lambda op,**k: m.a('ShaderNodeVectorMath',{int(q[1:]) if q[0]=='i' else q:w for q,w in k.items()},operation=op)
    b=m.a('ShaderNodeBump',{'Strength':1.,'Distance':.13,'Height':m.mat('ADD',m.mat('ADD',m.gur(.75,4,P.outputs[0]),m.mat('MULTIPLY',m.gur(2.6,4,P.outputs[0]),.30)),m.mat('MULTIPLY',m.gur(8.,3,P.outputs[0]),.07))}); I=vm('SCALE',i0=ge.outputs['Incoming'],Scale=-1.).outputs[0]; R=vm('REFRACT',i0=I,i1=b.outputs[0],Scale=1.333).outputs[0]; rz=m.a('ShaderNodeSeparateXYZ',{0:R}).outputs[2]; T=m.ss(rz,.0,.55); F=vm('REFLECT',i0=I,i1=b.outputs[0]).outputs[0]; fz=m.a('ShaderNodeSeparateXYZ',{0:F}).outputs[2]
    gd=vm('DOT_PRODUCT',i0=R,i1=(0,0,1)); gd.name="GUN"; c_=m.mat('MAXIMUM',gd.outputs['Value'],0.); gk=m.kar(((.10,.36,.62,1),(.20,.56,.84,1)),m.ss(rz,.1,.9)); gu=m.mat('ADD',m.mat('ADD',.62,m.mat('MULTIPLY',m.mat('POWER',c_,10.),2.4)),m.mat('MULTIPLY',m.mat('POWER',c_,260.),26.)); sk=vm('SCALE',i0=gk,Scale=m.mat('MULTIPLY',gu,T)).outputs[0]; al=m.kar(((.012,.115,.215,1),(.002,.022,.060,1)),m.ss(fz,-.15,-.85)); al=vm('SCALE',i0=al,Scale=m.mat('SUBTRACT',1.,T)).outputs[0]; e=m.a('ShaderNodeEmission',{'Color':vm('ADD',i0=sk,i1=al).outputs[0],'Strength':1.}); m.t.links.new(e.outputs[0],m.o.inputs[0]); o.data.materials.append(m.m); o.visible_shadow=False; o.visible_diffuse=False; return o,(X,Y),P,gd
def dalga(o,XY,t,z=0,h=.55):
    X,Y=XY; Z=np.zeros_like(X); r=np.random.RandomState(2)
    for i in range(14): L=.9*1.30**i; a=r.rand()*4.4-2.2; k=2*np.pi/L; Z+=h*.062*L**.55*np.sin(k*(X*np.cos(a)+Y*np.sin(a))-math.sqrt(9.8*k)*t+r.rand()*6)
    o.data.vertices.foreach_set('co',np.stack([X,Y,Z*np.exp(-(X*X+Y*Y)/90**2)+z],-1).astype(np.float32).ravel()); o.data.update()
class Huzme: # gunesten inen isik huzmeleri: kameraya donen yumusak seritler
    def __init__(s,n=150,R=34,boy=42.,sira=10,tohum=1):
        r=np.random.RandomState(tohum); s.n,s.m,s.boy=n,sira,boy; s.P=np.stack([r.uniform(-R,R,n),r.uniform(-R,R,n)],1); s.w=.18+1.5*r.rand(n)**2.6; s.f=r.uniform(0,6.28,(n,3)); s.h=r.uniform(.35,1.1,(n,3)); s.g=r.uniform(.45,1.,n)
        k=7; s.k=k; i=np.arange(sira*k).reshape(sira,k); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); s.o=agla("huzme",np.zeros((n*sira*k,3)),(q[None]+np.arange(n)[:,None,None]*sira*k).reshape(-1,4)); s.a=s.o.data.attributes.new('hz','FLOAT','POINT')
        m=bpy.data.materials.new("huzme"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); L=t.links.new; o=t.nodes.new('ShaderNodeOutputMaterial'); at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='hz'; e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(.22,.66,.90,1); L(at.outputs['Fac'],e.inputs[1]); tr=t.nodes.new('ShaderNodeBsdfTransparent'); ad=t.nodes.new('ShaderNodeAddShader'); L(e.outputs[0],ad.inputs[0]); L(tr.outputs[0],ad.inputs[1]); L(ad.outputs[0],o.inputs[0]); m['susuz']=1; s.o.data.materials.append(m)
        for x in('visible_diffuse','visible_glossy','visible_transmission','visible_shadow','visible_volume_scatter'): setattr(s.o,x,False)
        bpy.context.scene.cycles.transparent_max_bounces=48
    def koy(s,t,kam,S,guc=1.,ust=0.,merkez=(0,0),sig=.035):
        D=-np.array(V(S).normalized()[:]); D[:2]*=.75; D/=np.linalg.norm(D); c=np.array(kam[:]); T0=np.concatenate([s.P+np.array(merkez),np.full((s.n,1),ust)],1); v=np.linspace(0,1,s.m); X=T0[:,None]+D*(v*s.boy)[None,:,None]; g=X-c; d=np.linalg.norm(g,axis=2); sd=np.cross(D,g); sd/=np.linalg.norm(sd,axis=2,keepdims=True)+1e-9; u=np.linspace(-1,1,s.k); en=(s.w[:,None]*(1+.9*v))[...,None,None]; W=X[:,:,None]+sd[:,:,None]*u[None,None,:,None]*en
        ti=np.clip(.35+.5*(np.sin(s.h*t+s.f)).sum(1)/1.6,0,1.3)**1.6*s.g; I=ti[:,None]*np.exp(-2.3*v)*np.clip(v/.05,0,1)*np.exp(-sig*d)*np.clip((d-3)/7,0,1)*guc*.30; J=I[:,:,None]*(np.cos(u*np.pi/2)**2)[None,None]
        s.o.data.vertices.foreach_set('co',W.astype(np.float32).ravel()); s.a.data.foreach_set('value',J.astype(np.float32).ravel()); s.o.data.update()
class Kar: # deniz kari: kamerayi saran donemli kutular
    def __init__(s,n=5200,LK=9.,boy=(.0012,.0052),isi=.0,th=3):
        a=kar_ucus(n,((0,0,0),(LK,LK,LK)),boy,th,"plk"); s.L=[a]; s.K=LK; a.visible_shadow=False
        m=a.data.materials[0]; e=[q for q in m.node_tree.nodes if q.type=='EMISSION'][0]; e.inputs[1].default_value=isi; s.e=e
        for i in range(26): c=a.copy(); bpy.context.scene.collection.objects.link(c); c.visible_shadow=False; s.L.append(c)
    def koy(s,cp,kay):
        c0=np.round((np.array(cp[:])-np.array(kay))/s.K-.5)
        for q in range(27): s.L[q].location=V(np.array(kay)+s.K*(c0+np.array([q%3-1,(q//3)%3-1,q//9-1])))
def kubik(ts,Y):
    ts=np.array(ts,float);Y=np.array(Y,float); n=len(ts);h=np.diff(ts);A=np.zeros((n,n));B=np.zeros((n,Y.shape[1]));A[0,0]=A[-1,-1]=1
    for i in range(1,n-1): A[i,i-1]=h[i-1];A[i,i]=2*(h[i-1]+h[i]);A[i,i+1]=h[i];B[i]=6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])
    M=np.linalg.solve(A,B)
    def f(t): t=min(max(t,ts[0]),ts[-1]); i=int(np.clip(np.searchsorted(ts,t)-1,0,n-2)); a=(ts[i+1]-t);b=(t-ts[i]);H_=h[i]; return (M[i]*a**3+M[i+1]*b**3)/(6*H_)+(Y[i]/H_-M[i]*H_/6)*a+(Y[i+1]/H_-M[i+1]*H_/6)*b
    return f
