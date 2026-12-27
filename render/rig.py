from things import *
def studio(w,h,spp,wall,cam=(0,-88,17),look=(0,0,8.2),lens=92,exp=.0):
    s=reset(w,h,spp,True,exp); s.cycles.film_transparent_glass=True; s.cycles.max_bounces=10; s.cycles.transmission_bounces=8; world(wall,.34)
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=cam; o.rotation_euler=(Vector(look)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); s.camera=o
    def soft(loc,to,sx,sy,p,col='#ffffff'):
        l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=lin(col)[:3]; a=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(a); a.location=loc; a.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return a
    soft((-52,-46,62),(0,0,6),11,11,60000,'#FFF1DC'); soft((60,-30,26),(0,0,8),14,50,6500,'#EAF1FF'); soft((-30,40,50),(0,0,8),60,20,9000); soft((0,-90,60),(0,0,6),80,30,4200)
    return s
def floor():
    me=bpy.data.meshes.new('f'); me.from_pydata([(-200,-120,0),(200,-120,0),(200,120,0),(-200,120,0)],[],[(0,1,2,3)]); o=obj('floor',me,mat('fl','#ffffff',.9),smooth=False); o.is_shadow_catcher=True; return o
def tree(e): return [e]+list(e.children_recursive)
def cam_vis(e,v):
    for o in tree(e): o.visible_camera=v
def shoot(path): s=bpy.context.scene; s.render.filepath=path; bpy.ops.render.render(write_still=True)

def border(objs,pad=.02):
    """render only the part of the frame these objects can touch"""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    s=bpy.context.scene; bpy.context.view_layer.update(); P=[w2c(s,s.camera,o.matrix_world@Vector(c)) for o in objs if o.type=='MESH' and not o.hide_render for c in o.bound_box]
    x0,x1=min(p.x for p in P)-pad,max(p.x for p in P)+pad; y0,y1=min(p.y for p in P)-pad,max(p.y for p in P)+pad; r=s.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=max(0,x0),min(1,x1),max(0,y0),min(1,y1)
