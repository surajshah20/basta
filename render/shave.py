import sys
from rig import *
OUT='/home/user/basta/render/out'; N=48
def shaving(turns,seed=2):
    """one continuous curl: newest edge at the blade, older wood carried round and loosened"""
    if turns<=.01: return None
    e=empty(); nu=max(6,int(turns*110)); nv=22; v=[];f=[];mi=[]; T=2*math.pi*turns
    for i in range(nu+1):
        a=T*i/nu; loose=.17*a/6.283; hx=.10*math.cos(6*(T-a)*1.0); x0=.98-.62*a/6.283-.05*(a/6.283)**2
        for j in range(nv+1):
            t=j/nv; w=1.95+(hx if t>.6 else 0)*(t-.6)/.4; rho=.42+loose+t*.52+.03*math.sin(a*3.1+seed)*t; th=a-math.pi/2+.12*t
            v.append((x0-1.95+t*w+.22*math.sin(a*.5)*0, .05-rho*math.cos(th)*1.0, 1.42+.42+rho*math.sin(th)+.10*a/6.283))
    for i in range(nu):
        for j in range(nv): q=i*(nv+1)+j; f.append((q,q+1,q+nv+2,q+nv+1)); mi.append(1 if j>=nv-2 else 0)
    me=bpy.data.meshes.new('sh'); me.from_pydata(v,[],f); me.update(); w=wood('curl','#F2CC9A','#DDAF7C',3.2,.7,.12); me.materials.append(w); me.materials.append(mat('pt'+YEL,YEL,.24,0,.8,.02,2)); o=obj('sh',me,None,(0,0,0),e)
    for p,q in zip(me.polygons,mi): p.material_index=q
    m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.035; m.offset=0; return e
def main(lo,hi,step,spp,scale):
    for k in range(lo,hi,step):
        t=k/(N-1); s=studio(1900,1060,spp,'#2459dc',(3.7,-34,15.5),(3.9,0,1.45),90); s.render.resolution_percentage=scale; f=floor()
        L=17.5-6.0*t; put(sharpener(),(0,0,0)); p=pencil(YEL,L,RED,foil=False); lim=min(4.1,L-2.3-9.6); d=plate('foil.png',8.2,(0,-.3175,9.6),(0,-math.pi/2,0),p,.3,0,.6); d.data.vertices[1].co.x=lim; d.data.vertices[2].co.x=lim; [setattr(l,'uv',(min(l.uv[0],lim/8.2+.5),l.uv[1])) for l in d.data.uv_layers[0].data]; h=empty((-1.15,0,.62)); p.parent=h; h.rotation_euler=(0,-math.pi/2,0); p.location=(0,0,-L); g=empty((0,0,0)); h.parent=g; p.rotation_euler=(0,0,-2*math.pi*3.1*t); shaving(3.1*t)
        shoot(f'{OUT}/shave_{k:02d}.png')
main(*[int(x) for x in sys.argv[1:6]])
