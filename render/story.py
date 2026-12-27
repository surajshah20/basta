import sys
from rig import *
from mathutils import noise,Matrix
OUT='/home/user/basta/render/out'
def setup(w,h,spp,cam,look,scale):
    s=studio(w,h,spp,'#d9d2c4',cam,look); c=s.camera.data; c.type='ORTHO'; c.sensor_fit='HORIZONTAL' if w>=h else 'VERTICAL'; c.ortho_scale=scale; return s
def flat(e): h=empty(); e.parent=h; e.rotation_euler=(-math.pi/2,0,0); return h
def top(n,spp):
    mk=dict(protractor=(lambda:put(flat(protractor(R=4.3)),(0,-2.4,.15)),11,7),square=(lambda:put(flat(setsquare(s=5.6)),(-2.8,-3.5,.15)),9,10),ruler=(lambda:put(flat(ruler()),(0,-1.4,.17)),18.5,5),compass=(lambda:put(flat(compass(op=.035)),(-.2,-6.2,.45)),6.5,16.5),pencil=(None,20.5,3),pen=(lambda:lay(pen(GRN),-6.7,0,0,.72),16.5,4),eraser=(lambda:put(flat(eraser()),(0,-1.05,.66)),7,4.4),sharpener=(lambda:put(sharpener(),(0,0,0),(0,0,.2)),5,4),coin=(lambda:put(coin(),(0,0,0),(0,0,.2)),4.6,4.6),
      red=(lambda:lay(crayon(RED),-4,0,0,.43),10,2.2),blue=(lambda:lay(crayon(BLU),-4,0,0,.43),10,2.2),green=(lambda:lay(crayon(GRN),-4,0,0,.43),10,2.2),brush=(lambda:lay(brush(RED,17,'#1F49C6'),-8.5,0,0,.4),19.5,2.6),
      glue=(lambda:gl(),13,6.8),ink=(lambda:put(flat(ink()),(0,-3.35,2.85)),10.4,11.4),clipboard=(lambda:put(flat(clipboard()),(0,-11.8,.2)),20,27))
    f,W,H=mk[n]; w=2000 if n=='pencil' else int(min(1100,W*85)); s=setup(w,int(w*H/W),spp,(0,-.01,80),(0,0,0),max(W,H)); floor()
    if n=='pencil':
        p=pencil(YEL,17.5,RED,foil=False); h=empty((8.75,0,.33)); p.parent=h; h.rotation_euler=Matrix(((0,0,-1),(1,0,0),(0,-1,0))).to_euler()
    else: f()
    shoot(f'{OUT}/i_{n}.png')
def gl():
    h=lay(glue(),-4.6,0,0,1.66); [setattr(c,'rotation_euler',(0,0,math.pi/2)) for c in h.children[0].children]; return h
def wallc(y): o=floor(); o.rotation_euler=(math.pi/2,0,0); o.location=(0,y,0); return o
def bk(n,spp):
    s=setup(840,1040,spp,(0,-80,9.5),(0,0,9.5),21.4); wallc(.62)
    if n=='kraft': book('blank')
    else:
        e=empty(); box('pages',14.75,.96,18.7,mat('pg','#F4EFDF',.8,0,0,.2,30),(.02,0,9.5),e,.03); m=img('cv'+n,f'cover_{n}.png',.42,.25)
        for q in(-1,1): box('cv',15,.07,19,mat('cvb','#F6EFDD',.5),(0,q*.52,9.5),e,.02)
        plate(f'cover_{n}.png',14.96,(0,-.565,9.5),(0,0,0),e,.42,.25)
    shoot(f'{OUT}/k_{n}.png')
def tin(spp):
    s=setup(1300,760,spp,(0,-80,5.6),(0,0,5.6),24.6); wallc(1.6); o=mat('tro'+RED,RED,.24,0,.9); b=box('t',21.4,2.9,10.6,o,(0,0,5.3),None,.5); box('r',21.55,.2,10.75,metal('tin',(.74,.73,.71,1),.24),(0,.2,5.375),None,.09); box('in',19.6,.2,8.8,o,(0,-1.42,5.3),None,.09); plate('lid.png',16.5,(0,-1.535,5.3),(0,0,0),None,.35,.4); shoot(f'{OUT}/k_tin.png')
# ---- the bag ----
W,D,H=15.5,5.6,33
def cloth(name,c):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=mat(name,c,.86,0,0,.0,1); t=m.node_tree;N=t.nodes;L=t.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); b.inputs['Sheen Weight'].default_value=.06; tc=N.new('ShaderNodeTexCoord'); ad=None
    for ax in((1,0,.0),(0,0,1)):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,0); w=N.new('ShaderNodeTexWave'); w.bands_direction='X' if ax[0] else 'Z'; w.inputs['Scale'].default_value=2.6; w.inputs['Distortion'].default_value=.6; L.new(tc.outputs['Object'],w.inputs['Vector'])
        if ad: a2=N.new('ShaderNodeMath'); a2.operation='ADD'; L.new(ad,a2.inputs[0]); L.new(w.outputs[1],a2.inputs[1]); ad=a2.outputs[0]
        else: ad=w.outputs[1]
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.06; L.new(ad,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.35; nz.inputs['Detail'].default_value=8; L.new(tc.outputs['Object'],nz.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); q=lin(c); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[0].color=tuple(x*.78 for x in q[:3])+(1,); r.color_ramp.elements[1].color=tuple(min(1,x*1.2) for x in q[:3])+(1,); L.new(nz.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); return m
def sq(a,rx,ry,p=5): k=1/((abs(math.cos(a)/1)**p+abs(math.sin(a)/1)**p)**(1/p)); return rx*k*math.cos(a),ry*k*math.sin(a)
def wob(v,a=.35): n=noise.noise_vector(Vector(v)*.13); return (v[0]+n.x*a,v[1]+n.y*a*1.2,v[2]+n.z*a*.5)
def body(front):
    n=200; prof=[(0,.0,0),(.5,.0,0),(.86,.15,0),(.965,1.0,0),(1,2.6,0)]+[(1+.035*math.sin(math.pi*z/H),z,0) for z in range(4,H,1)]+[(1,H,0),(.985,H+.25,0),(.96,H+.1,0),(.95,H-1,1)]+[(.94,z,1) for z in range(H-3,2,-3)]+[(0,2,1)]
    v=[];f=[]
    for k,z,_ in prof:
        for i in range(n): x,y=sq(2*math.pi*i/n,W*max(k,1e-3),D*max(k,1e-3)); v.append(wob((x,y,z)))
    for j in range(len(prof)-1):
        for i in range(n):
            q=(i+1)%n; mid=2*math.pi*(i+.5)/n; 
            if (math.sin(mid)<0)==front: f.append((j*n+i,j*n+q,(j+1)*n+q,(j+1)*n+i))
    me=bpy.data.meshes.new('body'); me.from_pydata(v,[],f); me.update(); return obj('body',me,cloth('canvas','#1F49C6'))
HY,HZ=D+.1,H-.4   # hinge: back top edge
def path(t,L,off):
    """arc-length walk along the flap; t 0 open, 1 closed"""
    p=[];y,z=HY,HZ; n=90; ds=L/n; run=2*D+1.3
    for i in range(n+1):
        s=i*ds; a=0
        if s<1.6: ca=90+90*s/1.6
        elif s<run: ca=180
        else: ca=180+min(1,(s-run)/2.4)*91
        oa=90-14*min(1,s/6)+9*s/L; th=math.radians(oa+(ca-oa)*t); ny,nz=math.cos(th-math.pi/2),math.sin(th-math.pi/2)
        p.append((s,y+ny*off,z+nz*off)); y+=math.cos(th)*ds; z+=math.sin(th)*ds
    return p
def strip(t,L,s0,s1,w,x0,off,th,m,rnd=0,tip=0):
    P=[q for q in path(t,L,off) if s0<=q[0]<=s1]; nx=24; v=[];f=[]
    for s,y,z in P:
        k=w; e=s1-s
        if rnd and e<rnd: k=w-rnd+math.sqrt(max(0,rnd*rnd-(rnd-e)**2))
        if tip and e<tip: k=w*(e/tip)**.5 if e>0 else .02
        for i in range(nx+1): x=x0+k*(2*i/nx-1); v.append(wob((x,y,z),.22))
    for j in range(len(P)-1):
        for i in range(nx): q=j*(nx+1)+i; f.append((q,q+1,q+nx+2,q+nx+1))
    me=bpy.data.meshes.new('st'); me.from_pydata(v,[],f); me.update(); o=obj('st',me,m); b=o.modifiers.new('s','SOLIDIFY'); b.thickness=th; b.offset=0; return o
def bag(t):
    L=36.5; blue=cloth('canvas','#1F49C6'); lea=mat('leather','#B5662B',.42,0,.25,.35,2.2,.14); br=metal('brass',(.83,.62,.28,1),.25); th=mat('thread','#FFE9B8',.7)
    fr=[body(True)]; bk=[body(False)]; fl=[strip(t,L,0,L,W+.55,0,.25,.35,blue,4)]
    fl.append(strip(t,L,.3,L-.55,W+.05,0,.44,.03,blue,3.6))
    # stitched leather label window on the flap, straps
    fl.append(strip(t,L,19.6,28.6,7.6,0,.55,.22,lea,.8)); fl.append(strip(t,L,20.3,27.9,6.9,0,.7,.06,mat('lab','#FBF6E6',.7),0))
    pk=[]; m=box('pk',2*W-7,3.2,12.5,blue,(0,-D-.1,8.6),None,1.4); pk.append(m)
    for x in(-9.6,9.6):
        fl.append(strip(t,L+7.5,14.5,L+6.4,1.25,x,.62,.28,lea,0,1.3))
        for j,dx in((0,-1),(1,1)): fl.append(strip(t,L+7.5,14.7,L+5,.05,x+dx,.8,.03,th))
        # buckles sit on the pocket
        y=-D-2.75; pk.append(box('tab',2.7,.3,5,lea,(x,-D-1.85,9.6),None,.12))
        for a in((3.6,.42,.42,0,1.25),(3.6,.42,.42,0,-1.25),(.42,.42,2.9,1.6,0),(.42,.42,2.9,-1.6,0)): pk.append(box('bu',a[0],a[1],a[2],br,(x+a[3],y-.45,9.6+a[4]),None,.16))
    # handle loop, hung on the hook, and shoulder straps showing at the sides
    p=[(4.2*math.cos(a),D-.2,H+.2+6.6*math.sin(a)**.8) for a in [math.pi*i/40 for i in range(41)]]; hd=[ribbon('hd',p,1.7,.42,lea)]; 
    for s in(-1,1):
        q=[(s*(10+5.8*math.sin(math.pi*u)),D+.7,H-1-(H-4)*u) for u in [i/40 for i in range(41)]]; hd.append(ribbon('ss',q,2.6,.4,lea))
    return fr+pk,bk+hd,fl
def bagr(what,spp):
    s=setup(1350,1800,spp,(0,-150,53),(0,0,23.6),56); s.view_settings.exposure=.15; w=wallc(D+2.2); w.visible_diffuse=False
    hk=[box('pl',5,1,8,wood('peg','#F0C98F','#DDAA68',.5),(0,D+1.7,H+9),None,.45)]; c=ribbon('hook',[(0,D+1.4,H+8.2),(0,D-.8,H+6.6),(0,D-2.4,H+6.3),(0,D-3.4,H+7.4),(0,D-3.6,H+9)],1.1,.7,metal('brass',(.83,.62,.28,1),.25)); hk.append(c)
    t={'closed':1,'back':0,'front':0,'hook':0}.get(what); t=int(what[1:])/8 if t is None else t; fr,bk_,fl=bag(t)
    if what=='hook':
        for o in fr+bk_+fl: o.hide_render=True
    if what=='front':
        for o in bk_+fl+hk: o.visible_camera=False
        w.is_shadow_catcher=False; w.visible_camera=False
    if what=='back':
        for o in fr: o.visible_camera=False
    shoot(f'{OUT}/bag_{what}.png')
a,spp=sys.argv[1],int(sys.argv[2]); k,n=a.split(':')
dict(top=lambda:top(n,spp),book=lambda:bk(n,spp),tin=lambda:tin(spp),bag=lambda:bagr(n,spp))[k]()
