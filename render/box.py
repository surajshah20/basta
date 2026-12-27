import sys
from rig import *
OUT='/home/user/basta/render/out'
def items():
    P=math.pi/2; o=[]
    def flat(e,x,y,z,rz,sc=1): h=empty((x,y,z)); h.rotation_euler=(0,0,rz); e.parent=h; e.rotation_euler=(-P,0,0); h.scale=(sc,)*3; return h
    o.append(('protractor',flat(protractor(R=4.3),-5.6,-.2,.3,.03))); o.append(('square',flat(setsquare(s=5.6),1.0,-1.6,.32,0)))
    o.append(('ruler',flat(ruler(),-1.6,2.2,.72,-.01))); 
    c=compass(op=.035); h=empty((8.2,1.2,1.0)); h.rotation_euler=(0,0,P); c.parent=h; c.rotation_euler=(-P,0,0); c.location=(0,0,0); h.rotation_euler=(0,0,P); h.scale=(.98,)*3; c.location=(0,-0,0); h.location=(-4.4,1.05,1.05); o.append(('compass',h)); h.rotation_euler=(0,0,-P)
    o.append(('pencil',lay(pencil(YEL,17.5,RED),-9.6,-.75,0,1.0))); o.append(('pen',lay(pen(GRN),-9.7,-2.4,0,.85)))
    e=eraser(); h=empty((8.0,-2.5,.16)); h.rotation_euler=(0,0,.0); e.parent=h; h.scale=(1.0,)*3; e.rotation_euler=(-P,0,0); e.location=(0,-1.0,.66); o.append(('eraser',h))
    o.append(('sharpener',put(sharpener(),(8.5,2.5,.15),(0,0,.12)))); o.append(('coin',put(coin(),(5.1,-1.4,.2),(0,0,.25)))); return o
def main(spp,scale,what):
    s=studio(2000,1250,spp,'#ff86b4',(0,-52,62),(0,2.6,4.6),74); s.render.resolution_percentage=scale; f=floor(); t=tray(); it=items()
    if what=='all': shoot(OUT+'/box_all.png'); return
    lo,hi=[int(x) for x in what.split('-')]
    for k in range(lo,hi):
        for i,(n,e) in enumerate(it):
            for q in tree(e): q.hide_render=(i>=k) or q.display_type=='WIRE'
        s.render.use_border=False; f.is_shadow_catcher=True; f.visible_camera=True; cam_vis(t,True); shoot(f'{OUT}/box_{k}.png')
        if k<len(it):
            n,e=it[k]
            for q in tree(e): q.hide_render=q.display_type=='WIRE'
            f.is_shadow_catcher=False; f.visible_camera=False; cam_vis(t,False)
            for i in range(k): cam_vis(it[i][1],False)
            border(tree(e)); shoot(f'{OUT}/boxfly_{k}.png')
            for i in range(k): cam_vis(it[i][1],True)
def extra(n):
    # what Class 1 and Class 10 carry; same tin, same light
    P=math.pi/2
    if n=='glue':
        h=lay(glue(),-7.2,2.9,0,1.78); h.children[0].rotation_euler=(0,P,0); [setattr(c,'rotation_euler',(0,0,-.75)) for c in h.children[0].children]; return h
    if n=='brush': return lay(brush(RED,17,'#1F49C6'),-9.3,.55,0,.5)
    if n in('red','blue','green'): i=['red','blue','green'].index(n); return lay(crayon([RED,BLU,GRN][i]),[-9.4,-8.7,-9.2][i],[-1.8,-2.68,-3.56][i],[.0,.02,-.01][i],.58)
    if n=='ink': h=put(ink(),(8.35,2.3,.15),(0,0,-.06)); h.scale=(.7,)*3; return h
    if n=='clipboard':
        c=clipboard(); h=empty((10.9,-3.4,.2)); h.rotation_euler=(0,0,-.13); c.parent=h; c.rotation_euler=(-P,0,0); h.scale=(.76,)*3; return h
def one(spp,scale,n):
    s=studio(2000,1250,spp,'#ff86b4',(0,-52,62),(0,2.6,4.6),74); s.render.resolution_percentage=scale; f=floor(); t=tray(); e=extra(n); f.is_shadow_catcher=False; f.visible_camera=False; cam_vis(t,False)
    if n=='clipboard':
        for o in tree(t): o.hide_render=True
    border(tree(e)); shoot(f'{OUT}/boxfly_{n}.png')
if sys.argv[3].isalpha() and sys.argv[3]!='all': one(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
else: main(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
