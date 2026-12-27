"""Manzil product kit: geometry, materials, set and light. Units: 1 = 1 cm."""
import bpy, bmesh, math, random
from mathutils import Vector
P=5.5; R=6.0
COL={'red':'#C22A1E','green':'#1F6B52','haldi':'#EDA515','sky':'#79B4CF','pink':'#EE9F98','milk':'#F1EBDD'}
def lin(h):
    h=h.lstrip('#'); f=lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def reset(w,h,spp=64,alpha=False,exp=0):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
    c.max_bounces=8; c.sample_clamp_indirect=6; c.caustics_reflective=False; c.caustics_refractive=False
    s.render.resolution_x,s.render.resolution_y=w,h; s.render.film_transparent=alpha
    s.view_settings.view_transform='Khronos PBR Neutral'; s.view_settings.exposure=exp
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA' if alpha else 'RGB'
    w_=bpy.data.worlds.new('w'); s.world=w_; w_.use_nodes=True; return s
def world(col,st):
    n=bpy.context.scene.world.node_tree.nodes; b=n.get('Background') or n.new('ShaderNodeBackground')
    b.inputs[0].default_value=lin(col); b.inputs[1].default_value=st
def mat(name,col,rough=.5,metal=0,coat=0,bump=0,bscale=3,var=0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    c=lin(col) if isinstance(col,str) else col
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.06
    if bump or var:
        tc=t.nodes.new('ShaderNodeTexCoord'); nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=bscale; nz.inputs['Detail'].default_value=5
        t.links.new(tc.outputs['Object'],nz.inputs['Vector'])
        if bump:
            bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.1
            t.links.new(nz.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
            if coat: t.links.new(bp.outputs[0],b.inputs['Coat Normal'])
        if var:
            r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=tuple(x*(1-var) for x in c[:3])+(1,); r.color_ramp.elements[1].color=tuple(min(1,x*(1+var)) for x in c[:3])+(1,)
            r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
            t.links.new(nz.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
    return m
def enamel(k): return mat('en_'+k,COL[k],.22,0,.9,.035,.9)
def steel(): 
    return mat('steel',(.62,.61,.59,1),.2,1,0,.03,14)
def obj(name,me,m,loc=(0,0,0),par=None,smooth=True):
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.location=loc
    if m: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    if par: o.parent=par
    return o
def fillet(pts,seg=5):
    """pts: (r,z,radius) polyline with rounded corners"""
    out=[]
    for i,(r,z,q) in enumerate(pts):
        if q==0 or i in(0,len(pts)-1): out.append((r,z)); continue
        p=Vector((r,z)); a=Vector(pts[i-1][:2])-p; b=Vector(pts[i+1][:2])-p
        q=min(q,a.length*.49,b.length*.49); A=p+a.normalized()*q; B=p+b.normalized()*q
        for k in range(seg+1):
            t=k/seg; out.append(tuple(A*(1-t)**2+p*2*t*(1-t)+B*t*t))
    return out
def lathe(name,pts,m,loc=(0,0,0),par=None,n=160):
    prof=fillet(pts); v=[];f=[]
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; v.append((max(r,1e-4)*math.cos(a),max(r,1e-4)*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update()
    return obj(name,me,m,loc,par)
def box(name,sx,sy,sz,m,loc=(0,0,0),par=None,bev=.1):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=4,profile=.5,affect='EDGES')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=obj(name,me,m,loc,par); 
    return o
def empty(loc=(0,0,0),rz=0):
    e=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler[2]=rz; return e
def tier(k,z=0,par=None,ears=True):
    """one storey: enamel outside, steel inside, steel bead rim, foot that nests into the rim below"""
    e=empty((0,0,z)); e.parent=par
    lathe('body',[(0,-.28,0),(5.35,-.28,.15),(5.45,0,.1),(5.85,.05,.35),(R,.55,.4),(R,P-.42,.1),(5.93,P-.36,0)],enamel(k),par=e)
    lathe('in',[(5.93,P-.36,0),(5.8,P-.4,.05),(5.76,.9,.6),(5.1,.12,.4),(0,.1,0)],steel(),par=e)
    lathe('rim',[(5.74,P-.42,0),(6.08,P-.42,.1),(6.12,P-.2,.12),(6.0,P-.08,.1),(5.74,P-.1,.08),(5.74,P-.42,0)],steel(),par=e)
    if ears:
        for s in(-1,1):
            box('ear',.5,2.0,1.0,steel(),(s*6.2,0,P*.52),e,.12)
    return e
def lid(z=0,par=None,k=None):
    e=empty((0,0,z)); e.parent=par; m=enamel(k) if k else steel()
    lathe('lid',[(5.4,-.3,0),(5.45,0,.1),(6.05,0,.1),(6.1,.3,.12),(6.0,.95,.45),(5.2,1.25,.4),(4.7,1.25,.2),(4.45,1.0,.2),(0,1.0,0)],m,par=e); return e
def ribbon(name,path,w,t,m,par=None,bev=.06):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); sp.points.add(len(path)-1)
    for p,q in zip(sp.points,path): p.co=(*q,1)
    # cross-section
    bc=bpy.data.curves.new(name+'b','CURVE'); bc.dimensions='2D'; b=bc.splines.new('POLY')
    ps=[]; h,g=w/2,t/2
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(4):
            a=math.radians(a0+30*i); ps.append((sx*(g-bev)+bev*math.cos(a),sy*(h-bev)+bev*math.sin(a)))
    b.points.add(len(ps)-1); b.use_cyclic_u=True
    for p,q in zip(b.points,ps): p.co=(*q,0,1)
    bo=bpy.data.objects.new(name+'b',bc); bpy.context.collection.objects.link(bo); bo.hide_render=True
    cu.bevel_mode='OBJECT'; cu.bevel_object=bo; cu.use_fill_caps=True
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); cu.materials.append(m); o.parent=par; return o
def arch(x,z0,z1,q,y=0,n=12):
    p=[(-x,y,z0)]
    for i in range(n+1): a=math.pi-(math.pi/2)*i/n; p.append((-x+q+q*math.cos(a),y,z1-q+q*math.sin(a)))
    for i in range(n+1): a=math.pi/2-(math.pi/2)*i/n; p.append((x-q+q*math.cos(a),y,z1-q+q*math.sin(a)))
    return p+[(x,y,z0)]
def frame(n,z=0,par=None,grip='milk'):
    """strap that clamps the storeys; grip is an enamelled tube"""
    e=empty((0,0,z)); e.parent=par; H=n*P
    ribbon('strap',arch(6.62,-.1,H+4.6,2.2),1.15,.2,steel(),e)
    for s in(-1,1):
        o=lathe('pivot',[(0,.34,0),(.5,.34,.12),(.62,0,.05),(.62,-.1,0)],steel(),(s*6.7,0,H+.55),e,48); o.rotation_euler=(0,s*math.pi/2,0)
        box('toe',.5,1.6,.9,steel(),(s*6.45,0,.35),e,.12)
    g=lathe('grip',[(0,-3,0),(.42,-3,.1),(.62,-2.85,.15),(.62,2.85,.15),(.42,3,.1),(0,3,0)],enamel(grip),(0,0,H+4.6),e,64); g.rotation_euler=(0,math.pi/2,0)
    return e
def tiffin(cols,loc=(0,0,0),rz=0,lidc=None,grip='milk'):
    e=empty((loc[0],loc[1],loc[2]+.3),rz)
    for i,k in enumerate(cols): tier(k,i*P,e)
    lid(len(cols)*P-.08,e,lidc); frame(len(cols),0,e,grip); return e
def wall(top,bot,line,stripe,y=20,z=0):
    """two-tone oil-painted wall; colour break at height z"""
    m=bpy.data.materials.new('wall'); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sx.inputs[0])
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.35; nz.inputs['Detail'].default_value=6; L.new(tc.outputs['Object'],nz.inputs['Vector'])
    ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.12; L.new(nz.outputs[0],ad.inputs[0]); L.new(sx.outputs[2],ad.inputs[2])
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-100; mr.inputs[2].default_value=100; L.new(ad.outputs[0],mr.inputs[0])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements; f=lambda h:(h+100)/200
    e[0].position=0; e[0].color=lin(bot); e[1].position=f(z-stripe); e[1].color=lin(line); q=e.new(f(z)); q.color=lin(top)
    L.new(mr.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    gt=N.new('ShaderNodeMath'); gt.operation='LESS_THAN'; gt.inputs[1].default_value=z; L.new(ad.outputs[0],gt.inputs[0])
    rr=N.new('ShaderNodeMapRange'); rr.inputs[3].default_value=.85; rr.inputs[4].default_value=.36; L.new(gt.outputs[0],rr.inputs[0]); L.new(rr.outputs[0],b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.45; bp.inputs['Distance'].default_value=.35; L.new(nz.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    me=bpy.data.meshes.new('w'); me.from_pydata([(-300,0,-150),(300,0,-150),(300,0,200),(-300,0,200)],[],[(0,1,2,3)]); return obj('wall',me,m,(0,y,0),smooth=False)
def terrazzo(base='#D9CDBD',chips=('#8E3B2E','#2F5D50','#F2ECE0','#B99B77','#40403E'),scale=1.1):
    m=bpy.data.materials.new('tz'); m.use_nodes=True; t=m.node_tree;N=t.nodes;L=t.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.28
    tc=N.new('ShaderNodeTexCoord'); prev=None
    wn=N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=1.7; wn.inputs['Detail'].default_value=2; L.new(tc.outputs['Object'],wn.inputs['Vector'])
    wm=N.new('ShaderNodeVectorMath'); wm.operation='MULTIPLY_ADD'; wm.inputs[1].default_value=(1.5,1.5,1.5); L.new(wn.outputs['Color'],wm.inputs[0]); L.new(tc.outputs['Object'],wm.inputs[2])
    for i,sc in enumerate((scale,scale*2.4)):
        v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=sc; v.distance='MANHATTAN'; L.new(wm.outputs[0],v.inputs['Vector'])
        s=N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'],s.inputs[0])
        r=N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements; e[0].color=lin(chips[0]); e[1].position=.2; e[1].color=lin(chips[1])
        for j in(2,3,4): q=e.new(.2*j); q.color=lin(chips[j])
        L.new(s.outputs[0],r.inputs[0])
        lt=N.new('ShaderNodeMath'); lt.operation='LESS_THAN'; ml=N.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=.52; L.new(s.outputs[1],ml.inputs[0]); L.new(v.outputs['Distance'],lt.inputs[0]); L.new(ml.outputs[0],lt.inputs[1])
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(lt.outputs[0],mx.inputs[0])
        if prev: L.new(prev,mx.inputs[6])
        else: mx.inputs[6].default_value=lin(base)
        L.new(r.outputs[0],mx.inputs[7]); prev=mx.outputs[2]
    L.new(prev,b.inputs['Base Color']); return m
def sun(rx,rz,st,col='#FFE2B8',ang=.6):
    l=bpy.data.lights.new('sun','SUN'); l.energy=st; l.color=lin(col)[:3]; l.angle=math.radians(ang); o=bpy.data.objects.new('sun',l); bpy.context.collection.objects.link(o); o.rotation_euler=(math.radians(rx),0,math.radians(rz)); return o
def area(loc,tgt,size,pw,col='#FFFFFF',sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=pw; l.size=size; l.color=lin(col)[:3]
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,tgt,lens=85,ortho=None,fstop=None,focus=None,shift=(0,0)):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    c.lens=lens; c.clip_end=2000; c.shift_x,c.shift_y=shift
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop/10; c.dof.focus_distance=(Vector(focus or tgt)-Vector(loc)).length
    bpy.context.scene.camera=o; return o
def grille(sunobj,dist=90,center=(0,0,14),w=60,h=70,nx=4,nz=5,t=2.0):
    """window grille that shapes the sunlight on the wall"""
    m=mat('blk','#111111',1); e=empty(); q=sunobj.rotation_euler.to_quaternion(); d=q@Vector((0,0,1)); e.location=Vector(center)+d*dist; e.rotation_mode='QUATERNION'; e.rotation_quaternion=q
    for i in range(nx+1): box('v',t,1,h+t,m,((i/nx-.5)*w,0,0),e,0).rotation_euler=(math.pi/2,0,0)
    for i in range(nz+1): box('h',w+t,t,1,m,(0,(i/nz-.5)*h,0),e,0)
    for s in(-1,1): 
        box('o',200,300,1,m,(s*(w/2+100),0,0),e,0); box('o2',w+4,150,1,m,(0,s*(h/2+75),0),e,0)
    for o in e.children: o.visible_camera=False
    return e
def go(path): bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
