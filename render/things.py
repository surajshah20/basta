"""Basta: every object in the shop. 1 unit = 1 cm. Each returns an empty you can move and turn."""
from base import *
import os
TX=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex/')
YEL,RED,BLU,GRN,PNK,ORG,PUR='#FFC20E','#D8261A','#1F49C6','#12915A','#FF7FAE','#FF7A1A','#6E35B0'
def img(name,png,rough=.5,coat=0,bump=0,bscale=3):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=mat(name,'#ffffff',rough,0,coat,bump,bscale); t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(TX+png); i.extension='EXTEND'; t.links.new(i.outputs[0],b.inputs['Base Color']); return m
def uvw(o,f):
    l=o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices: l.data[li].uv=f(o.data.vertices[o.data.loops[li].vertex_index].co)
def plate(png,w,loc,rot=(0,0,0),par=None,rough=.55,coat=0,metal=0):
    im=bpy.data.images.load(TX+png,check_existing=True); a=im.size[1]/im.size[0]; me=bpy.data.meshes.new('d'); me.from_pydata([(-w/2,0,-w*a/2),(w/2,0,-w*a/2),(w/2,0,w*a/2),(-w/2,0,w*a/2)],[],[(0,1,2,3)])
    n='pl'+png; m=bpy.data.materials.get(n)
    if not m:
        m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=next(k for k in t.nodes if k.type=='BSDF_PRINCIPLED'); i=t.nodes.new('ShaderNodeTexImage'); i.image=im; t.links.new(i.outputs[0],b.inputs['Base Color']); t.links.new(i.outputs[1],b.inputs['Alpha']); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Metallic'].default_value=metal
    o=obj('d',me,m,loc,par,False); o.rotation_euler=rot; uvw(o,lambda c:(c.x/w+.5,c.z/(w*a)+.5)); return o
def wood(name='wood',c1='#E2B27A',c2='#C98F52',sc=1.0,rough=.55,flat=0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=mat(name,c1,rough); t=m.node_tree;N=t.nodes;L=t.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(5*sc,5*sc,.35*sc); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2; nz.inputs['Detail'].default_value=8; nz.inputs['Roughness'].default_value=.65
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35-flat; r.color_ramp.elements[1].position=.68+flat; r.color_ramp.elements[0].color=lin(c2); r.color_ramp.elements[1].color=lin(c1); L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],nz.inputs['Vector']); L.new(nz.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.03; L.new(nz.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def metal(name='alu',c=(.72,.72,.73,1),r=.3): return mat(name,c,r,1,0,.02,20)
def plastic(name,col,tr=.22,rough=.1):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=mat(name,col,rough); b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Transmission Weight'].default_value=tr; b.inputs['IOR'].default_value=1.3; return m
def hexr(a,R=.365,q=.045):
    f=R*math.cos(math.pi/6); a=(a+math.pi/6)%(math.pi/3)-math.pi/6; r=f/math.cos(a); lim=R-q; return r if r<lim else lim+(r-lim)*.35
def pencil(col=YEL,L=17.5,dip=RED,foil=True,cone=2.15,lead='#2b2a2d',par=None,sharp=True):
    """tip at z=L, painted hexagon, dipped end. The cone cuts the hexagon, which gives the real scalloped paint line"""
    e=empty(); e.parent=par; n=192; rows=[]; mats=[]; RL=.105; k=.365/cone
    A=[2*math.pi*i/n for i in range(n)]; H=[hexr(a) for a in A]
    def row(fr,m): rows.append([(fr(i)[0]*math.cos(A[i]),fr(i)[0]*math.sin(A[i]),fr(i)[1]) for i in range(n)]); mats.append(m)
    row(lambda i:(1e-3,0),0); row(lambda i:(H[i]-.05,0),1); row(lambda i:(H[i]-.012,.02),1); row(lambda i:(H[i],.07),1); row(lambda i:(H[i],1.1),1); row(lambda i:(H[i],1.1),2); row(lambda i:(H[i],1.35),2); row(lambda i:(H[i],1.35),0)
    if sharp:
        for t in(.25,.5,.75,.98): row(lambda i,t=t:(H[i],1.35+(L-H[i]/k-1.35)*t),0)
        row(lambda i:(H[i],L-H[i]/k),0); 
        for t in range(1,13): row(lambda i,t=t:(H[i]+(RL-H[i])*t/12,L-(H[i]+(RL-H[i])*t/12)/k),3)
        row(lambda i:(RL*.98,L-RL/k),4); row(lambda i:(.03,L-.03/k),4); row(lambda i:(.012,L-.10),4); row(lambda i:(1e-3,L-.085),4)
    v=[p for r in rows for p in r]; f=[];mi=[]
    for j in range(len(rows)-1):
        for i in range(n): q=(i+1)%n; f.append((j*n+i,j*n+q,(j+1)*n+q,(j+1)*n+i)); mi.append(mats[j+1])
    me=bpy.data.meshes.new('pencil'); me.from_pydata(v,[],f); me.update()
    for m in (mat('pt'+col,col,.24,0,.8,.02,2),mat('pt'+dip,dip,.24,0,.8,.02,2),mat('band','#F6EFDD',.3,0,.6),wood('cedar','#E9BE8B','#CF945C',2.2,.62),mat('lead'+lead,lead,.32,.35,0,.1,14)): me.materials.append(m)
    o=obj('pencil',me,None,(0,0,0),e)
    for p,q in zip(me.polygons,mi): p.material_index=q
    if foil:
        d=plate('foil.png',8.2,(0,-.3175,9.6),(0,-math.pi/2,0),e,.3,0,.6)
    return e
def eraser(par=None):
    e=empty(); e.parent=par; box('er',4.6,1.25,2.1,mat('vinyl','#F7F3EA',.55,0,0,.12,2),(0,0,1.05),e,.22); s=box('sl',3.2,1.33,2.18,mat('slv',BLU,.5),(-.55,0,1.05),e,.1); plate('eraser.png',3.05,(-.55,-.676,1.05),(0,0,0),e,.45,.15); return e
def bool_cut(o,c):
    m=o.modifiers.new('b','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='EXACT'; c.hide_render=True; c.display_type='WIRE'
def prism(name,pts,d,m,par=None,bev=.05,y0=0):
    bm=bmesh.new(); vs=[bm.verts.new((x,y0-d/2,z)) for x,z in pts]; f=bm.faces.new(vs); r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,d,0),verts=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,profile=.5,affect='EDGES',clamp_overlap=True)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name,me,m,(0,0,0),par)
def sharpener(par=None):
    """metal wedge lying on its side: pencil goes in along +x from the right"""
    e=empty(); e.parent=par; b=prism('wedge',[(-1.3,0),(1.3,0),(1.3,1.5),(-1.3,1.05)],1.55,metal('mag',(.6,.61,.63,1),.36),e,.05)
    for s in(-1,1):
        c=lathe('grip',[(0,-1.5,0),(1.5,-1.5,0),(1.5,1.5,0),(0,1.5,0)],None,(0,s*2.12,.62),e,96); c.rotation_euler=(0,0,0); c.scale=(.62,1,1); bool_cut(b,c)
    c=lathe('hole',[(0,-1.6,0),(.42,1.02,0),(.42,1.6,0),(0,1.6,0)],None,(0,0,.62),e,64); c.rotation_euler=(0,math.pi/2,0); bool_cut(b,c)
    sl=box('slot',2.1,.5,.9,None,(-.15,-.18,1.22),e,0); sl.rotation_euler=(0,-.171,0); bool_cut(b,sl)
    for p in b.data.polygons: p.use_smooth=False
    bl=box('blade',2.25,.95,.06,metal('blade',(.8,.81,.83,1),.14),(-.02,.22,1.33),e,.015); bl.rotation_euler=(0,-.171,0)
    sc=lathe('screw',[(0,.0,0),(.3,.0,0),(.3,.08,.05),(0,.12,0)],metal('brass',(.83,.62,.28,1),.25),(0,.3,1.365),e,48); sc.rotation_euler=(0,-.171,0); s=box('sslot',.5,.06,.05,mat('dark','#1a1a1c',.6),(0,.3,1.475),e,0); s.rotation_euler=(0,-.171,.6); return e
def ruler(par=None):
    e=empty(); e.parent=par; box('r',16,.32,2.8,wood('beech','#F0C98F','#DDAA68',.8,.4),(0,0,1.4),e,.06); plate('ruler.png',15.9,(0,-.163,1.4),(0,0,0),e,.4); return e
def setsquare(col='#FF6A2B',par=None,s=11):
    e=empty(); e.parent=par; m=plastic('pl'+col,col); b=prism('ss',[(0,0),(s,0),(0,s*1.25)],.28,m,e,.05); q=.22; c=prism('sc',[(s*q*.8,s*q*.8),(s*.56,s*q*.8),(s*q*.8,s*.62)],1,None,e,0); bool_cut(b,c); 
    for p in b.data.polygons: p.use_smooth=False
    t=mat('tick','#1c1a3a',.5)
    for k in range(int(s*1.1*2)): box('t',.45 if k%2==0 else .28,.01,.035,t,((.225 if k%2==0 else .14)+.03,-.15,.9+k*.5),e,0)
    return e
def protractor(col='#3FA7FF',par=None,R=6.2):
    e=empty(); e.parent=par; m=plastic('pl'+col,col); pts=[(R*math.cos(a),R*math.sin(a)+.7) for a in [math.pi*i/72 for i in range(73)]]; b=prism('pr',[(-R,0),(R,0)]+pts,.26,m,e,.04); c=prism('pc',[(R*.42*math.cos(a),R*.42*math.sin(a)+1.3) for a in [math.pi*i/40 for i in range(41)]],1,None,e,0); bool_cut(b,c)
    for p in b.data.polygons: p.use_smooth=False
    plate('protractor.png',2*R*1.045,(0,-.14,R*.535+.52),(0,0,0),e,.5); return e
def compass(par=None,op=.27):
    e=empty(); e.parent=par; a=metal('chrome',(.78,.78,.8,1),.16); H=11.6; h=empty((0,0,H)); h.parent=e
    k=lathe('kn',[(0,0,0),(.34,0,.05),(.34,1.5,.08),(.2,1.65,0),(0,1.65,0)],a,(0,0,.5),h,40)
    for i in range(18): q=6.283*i/18; box('rg',.05,.05,1.1,a,(.35*math.cos(q),.35*math.sin(q),1.25),h,.01)
    d=lathe('hub',[(0,-.42,0),(.72,-.42,.06),(.72,.42,.06),(0,.42,0)],a,(0,0,0),h,64); d.rotation_euler=(math.pi/2,0,0); d=lathe('hub2',[(0,.42,0),(.3,.42,.03),(.26,.55,.04),(0,.55,0)],metal('brass',(.83,.62,.28,1),.25),(0,0,0),h,40); d.rotation_euler=(math.pi/2,0,0)
    for s in(-1,1):
        l=empty(); l.parent=h; l.rotation_euler=(0,-s*op,0); g=prism('leg',[(-.32,-.3),(.32,-.3),(.2,-8.4),(-.2,-8.4)],.42,a,l,.07)
        if s<0: lathe('nd',[(0,-11.95,0),(.03,-11.5,0),(.07,-9.8,0),(.17,-9.6,.03),(.17,-8,.03),(0,-8,0)],a,(0,0,0),l,32)
        else:
            c=lathe('col',[(.38,-9.2,.04),(.5,-9.2,.04),(.5,-7.9,.04),(.38,-7.9,.04)],a,(.62,0,0),l,48); box('arm',.5,.3,.7,a,(.22,0,-8.5),l,.06); s_=lathe('th',[(0,.4,0),(.16,.4,.02),(.16,.95,.04),(0,.95,0)],a,(.62,0,-8.55),l,24); s_.rotation_euler=(0,math.pi/2,0)
            p=pencil(BLU,8.6,YEL,False,1.8,par=l); p.location=(.62,0,-3.35); p.rotation_euler=(math.pi,0,0)
    return e
def book(sub='Maths',w=15,h=19,t=1.1,par=None,cover='#B98350'):
    """covered in brown paper, the way every school book was. Stands on its bottom edge, front to -y"""
    e=empty(); e.parent=par; k=mat('kraft'+cover,cover,.78,0,0,.55,1.3,.09); box('pages',w-.25,t-.14,h-.3,mat('pg','#F4EFDF',.8,0,0,.2,30),(.02,0,h/2),e,.03)
    for s in(-1,1): box('cv',w,.07,h,k,(0,s*(t/2-.03),h/2),e,.02)
    sp=lathe('sp',[(t/2,0,0),(t/2,h,0)],k,(-w/2+.02,0,0),e,40); sp.scale=(.45,1,1)
    pp=plate('label_%s.png'%sub.lower(),8.4,(.6,-t/2-.012,h*.6),(0,0,0),e,.6); return e
def can(png='can.png',r=3.7,h=10.5,par=None):
    e=empty(); e.parent=par; a=metal('tin',(.74,.73,.71,1),.24); b=lathe('can',[(r,.5,0),(r,h-.6,0)],img('i'+png,png,.38,.35),(0,0,0),e); n=160; l=b.data.uv_layers.new()
    for p in b.data.polygons:
        i=p.index%n
        for li,(u,v) in zip(p.loop_indices,((i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1))): l.data[li].uv=((u*1+.42)%1.0001 if 0 else u,v)
    lathe('b',[(0,.12,0),(r-.2,.12,0),(r+.02,0,.08),(r+.1,.28,.1),(r,.52,0)],a,par=e); lathe('t',[(r,h-.62,0),(r+.1,h-.3,.1),(r+.02,h,.08),(r-.14,h-.02,.05),(r-.12,h-.5,0),(r-.1,.3,0),(0,.25,0)],a,par=e); return e
def crayon(col,L=8,par=None):
    e=empty(); e.parent=par; w=mat('wx'+col,col,.42,0,.15,.12,3); lathe('w',[(0,0,0),(.4,0,.05),(.4,L-1.2,.03),(.3,L-1.15,.03),(.17,L-.05,.06),(0,L,0)],w,par=e,n=64); lathe('s',[(.41,.35,0),(.425,.36,0),(.425,L-1.75,0),(.41,L-1.74,0)],mat('sl'+col,tuple(min(1,c*1.0+.02) for c in lin(col)[:3])+(1,),.7),par=e,n=64)
    for z in(.75,L-2.3): lathe('bd',[(.427,z,0),(.43,z,0),(.43,z+.16,0),(.427,z+.16,0)],mat('dark','#1a1a1c',.6),par=e,n=64)
    return e
CR=['#D8261A','#FF7A1A','#FFC20E','#7CB82F','#12915A','#22A7C9','#1F49C6','#6E35B0','#FF7FAE','#8A4B24','#26242B','#F4EFE4']
def crayons(par=None):
    e=empty(); e.parent=par; y=mat('ctn','#FFCF24',.5); W,D,H=6.3,2.3,6.6
    for a in((W,.06,H,0,-D/2),(W,.06,H+1.5,0,D/2),(.06,D,H+.5,-W/2,0),(.06,D,H+.5,W/2,0)): box('p',a[0],a[1],a[2],y,(a[3],a[4],a[2]/2),e,.02)
    box('bt',W,D,.06,y,(0,0,.05),e,0); plate('carton.png',W-.05,(0,-D/2-.034,H*.375),(0,0,0),e,.42,.2)
    for i,c in enumerate(CR): k=crayon(c,8.9-(i%6%2)*.12-(i//6)*0,e); k.location=(-2.6+(i%6)*1.04,-.52+(i//6)*1.04,.1+(i//6)*.75); 
    return e
def brush(col=RED,L=17,tip='#1F49C6',par=None):
    e=empty(); e.parent=par; lathe('h',[(0,0,0),(.12,.05,.05),(.34,3.2,2),(.3,7,2),(.22,11.8,0)],mat('bh'+col,col,.2,0,.9),par=e,n=64); lathe('f',[(.23,11.6,0),(.27,11.7,.02),(.27,12.1,.03),(.25,12.15,.02),(.27,12.2,.03),(.3,13.9,.02),(.26,14,0)],metal('brass',(.83,.62,.28,1),.25),par=e,n=64)
    lathe('b',[(.26,13.9,0),(.36,14.9,.6),(.25,16,.5),(.03,L,.05),(0,L,0)],mat('bt'+tip,tip,.3,0,.5,.9,9),par=e,n=64); return e
def paints(par=None,col=BLU):
    """tin of twelve paint blocks, lid up"""
    e=empty(); e.parent=par; W,D=17,7.4; m=mat('ptin','#F7F4EC',.25,0,.8); o=mat('ptout',col,.25,0,.8)
    box('b',W,D,.12,m,(0,0,.1),e,.04)
    for a in((W,.12,1.2,0,-D/2),(W,.12,1.2,0,D/2),(.12,D,1.2,-W/2,0),(.12,D,1.2,W/2,0)): box('w',a[0],a[1],a[2],o,(a[3],a[4],.65),e,.04)
    for i,c in enumerate(CR):
        x=-6.6+(i%6)*2.64; y=-1.6+(i//6)*3.2; box('pan',2.3,2.8,.6,m,(x,y,.4),e,.1); bm=box('pt',2.02,2.5,.3,mat('pn'+c,c,.5,0,.3,1.6,1.1,.12),(x,y,.72),e,.14)
    l=empty((0,D/2,1.25)); l.parent=e; l.rotation_euler=(-.42,0,0); box('l',W,.12,D,o,(0,0,D/2),l,.05); box('li',W-.5,.05,D-.5,m,(0,-.07,D/2),l,.03); return e
def ink(par=None):
    e=empty(); e.parent=par; g=plastic('glass','#F2F7FF',1,.02); g.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.45
    def sq(name,pts,m,p=3.4):
        o=lathe(name,pts,m,par=e,n=192)
        for v in o.data.vertices:
            r=math.hypot(v.co.x,v.co.y)
            if v.co.z<4.6 and r>.01: a=math.atan2(v.co.y,v.co.x); k=1/((abs(math.cos(a))**p+abs(math.sin(a))**p)**(1/p)); b=max(0,min(1,(4.7-v.co.z)/.8)); s=1+(k-1)*b; v.co.x*=s; v.co.y*=s
        return o
    sq('g',[(0,0,0),(2.75,0,.35),(2.8,3.9,.8),(1.5,4.75,.4),(1.42,5.7,.05),(1.25,5.7,.05),(1.25,4.7,.3),(2.5,3.75,.6),(2.45,.35,.3),(0,.35,0)],g); sq('i',[(0,.37,0),(2.43,.37,.3),(2.47,3.3,.05),(0,3.3,0)],mat('inkl','#0B1E8C',.08,0,.6))
    lathe('c',[(0,5.2,0),(1.75,5.2,.08),(1.75,6.7,.18),(0,6.7,0)],mat('cap','#17161c',.35,0,.4),par=e)
    for i in range(48): q=6.283*i/48; box('r',.06,.06,1.15,mat('cap','#17161c',.35),(1.75*math.cos(q),1.75*math.sin(q),5.9),e,.015)
    plate('ink.png',3.7,(0,-2.815,2.0),(0,0,0),e,.6); return e
def pen(col=BLU,par=None):
    e=empty(); e.parent=par; c=mat('pen'+col,col,.12,0,1); g=metal('gold',(.9,.67,.3,1),.18); lathe('b',[(0,0,0),(.45,.05,.3),(.62,1.2,.5),(.62,7.2,0)],c,par=e,n=96); lathe('r',[(.62,7.1,0),(.67,7.12,.03),(.67,7.42,.03),(.62,7.44,0)],g,par=e,n=96); lathe('cp',[(.62,7.4,0),(.69,7.45,.04),(.69,12.2,.3),(.5,13.3,.4),(0,13.45,0)],c,par=e,n=96); lathe('r2',[(.69,7.6,0),(.73,7.62,.03),(.73,8.1,.03),(.69,8.12,0)],g,par=e,n=96)
    ribbon('clip',[(0,-.62,12.3),(0,-.95,12.35),(0,-1.0,11.8),(0,-.86,9),(0,-.98,8.7)],.36,.09,g,e,.03); return e
def glue(par=None):
    e=empty(); e.parent=par; r=1.55; can_=lathe('g',[(r,.6,0),(r,6.4,0)],img('iglue','glue.png',.3,.5),par=e); n=160; l=can_.data.uv_layers.new()
    for p in can_.data.polygons:
        i=p.index%n
        for li,(u,v) in zip(p.loop_indices,((i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1))): l.data[li].uv=(u,v)
    y=mat('gy',YEL,.25,0,.6); lathe('b',[(0,0,0),(r+.05,0,.12),(r+.05,.62,.05),(r,.64,0)],y,par=e); lathe('c',[(r,6.38,0),(r+.1,6.4,.05),(r+.1,9.2,.3),(0,9.25,0)],y,par=e); return e
def clipboard(par=None):
    e=empty(); e.parent=par; box('b',17,.32,23.5,wood('mason','#8A5630','#6E411F',.5,.45),(0,0,11.75),e,.12); plate('exam.png',14.6,(0,-.19,10.6),(0,0,0),e,.75); a=metal('chrome',(.78,.78,.8,1),.16); prism('cl',[(-3.4,20.3),(3.4,20.3),(3.1,22),(1.2,22.4),(1.0,23.6),(-1.0,23.6),(-1.2,22.4),(-3.1,22)],.35,a,e,.1,-.42); c=lathe('rv',[(0,0,0),(.45,0,.02),(.35,.15,.08),(0,.18,0)],a,(0,-.6,21.3),e,40); c.rotation_euler=(math.pi/2,0,0); return e
def put(e,loc,rot=(0,0,0)): e.location=loc; e.rotation_euler=rot; return e

def pencils(cols,par=None):
    """a can of sharpened pencils"""
    e=empty(); e.parent=par; can(par=e); rnd=random.Random(4)
    for i,(c,d) in enumerate(cols):
        a=6.283*i/len(cols)+.5; q=1.9; L=[17.5,16.2,17,15.4,17.5,16.6,14.8,17.2][i%8]; tilt=math.asin(min(.9,1.35/10)); p=pencil(c,L,d,par=e); p.location=(q*math.cos(a),q*math.sin(a),.4); ax=Vector((math.cos(a),math.sin(a),0)); 
        from mathutils import Quaternion
        p.rotation_mode='QUATERNION'; p.rotation_quaternion=Vector((ax.x*tilt*1.0,ax.y*tilt,1)).to_track_quat('Z','Y')@Quaternion((0,0,1),rnd.random()*6)
    return e
def lay(e,x,y,rz,r=.33):
    """lie a long thing on the table, tip pointing along rz"""
    h=empty((x,y,r)); h.rotation_euler=(0,0,rz); e.parent=h; e.rotation_euler=(0,math.pi/2,0); return h
def tray(par=None,col=RED,W=21.4,D=10.2,H=2.5):
    e=empty(); e.parent=par; o=mat('tro'+col,col,.24,0,.9); m=mat('tri','#F4EFE2',.32,0,.5)
    box('b',W,D,.14,m,(0,0,.07),e,.05)
    for a in((W,.14,H,0,-D/2),(W,.14,H,0,D/2),(.14,D,H,-W/2,0),(.14,D,H,W/2,0)): box('w',a[0],a[1],a[2],o,(a[3],a[4],H/2),e,.05)
    st=metal('tin',(.74,.73,.71,1),.24)
    for a in((W+.1,.26,.16,0,-D/2),(W+.1,.26,.16,0,D/2),(.26,D+.1,.16,-W/2,0),(.26,D+.1,.16,W/2,0)): box('rm',a[0],a[1],a[2],st,(a[3],a[4],H),e,.06)
    for s in(-1,1): h=lathe('hg',[(0,-1.4,0),(.2,-1.4,.03),(.2,1.4,.03),(0,1.4,0)],st,(s*6.5,D/2+.2,H+.02),e,24); h.rotation_euler=(0,math.pi/2,0)
    l=empty((0,D/2+.28,H+.05)); l.parent=e; l.rotation_euler=(-.3,0,0); box('l',W,.14,D,o,(0,0,D/2),l,.05); 
    for a in((W,.7,.14,0,.04),(W,.7,.14,0,D),(.14,.7,D,-W/2,D/2),(.14,.7,D,W/2,D/2)): box('le',a[0],a[1],a[2],o,(a[3],-.35,a[4]),l,.05)
    plate('tables.png',W-.8,(0,-.085,D/2),(0,0,0),l,.4,.3); return e
def coin(par=None):
    e=empty(); e.parent=par; lathe('c',[(0,0,0),(1.2,0,.04),(1.2,.18,.04),(1.08,.18,.01),(1.06,.15,.01),(0,.15,0)],metal('brass',(.83,.62,.28,1),.25),par=e,n=96); p=plate('coin.png',2.1,(0,0,.155),(-math.pi/2,0,0),e,.4); return e
