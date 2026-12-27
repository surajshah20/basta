import sys,json
from rig import *
W,H=2200,1300
def group(k):
    if k=='sharp':
        a=put(book('Science'),(-9.5,7,0),(-.09,0,.16)); b=put(pencils([(YEL,RED),(BLU,YEL),(RED,YEL),(PNK,BLU),(ORG,BLU),(YEL,RED),(PUR,YEL)]),(.5,2,0),(0,0,-.12)); c=put(eraser(),(-9.2,-6.5,0),(0,0,.28)); d=put(sharpener(),(9.4,-4.5,0),(0,0,-.55)); f=lay(pencil(YEL,17.5,RED),-3,-9.5,.07)
        d.scale=(1.55,)*3; c.scale=(1.3,)*3; return dict(book=a,cup=b,eraser=c,sharpener=d,pencil=f)
    if k=='angles':
        a=put(setsquare(s=12.5),(-14.5,5,0),(-.06,0,.1)); b=put(protractor(R=7.4),(8.2,4.5,0),(-.08,0,-.12)); c=put(compass(op=.3),(-.4,-1,0),(0,0,.12)); c.scale=(1.18,)*3; d=put(ruler(),(3.2,-7.5,.0),(-.35,0,-.05)); d.scale=(1.2,)*3; f=put(eraser(),(-10.5,-6.5,0),(0,0,.3)); f.scale=(1.3,)*3; return dict(square=a,protractor=b,compass=c,ruler=d,eraser=f)
    if k=='messy':
        a=put(paints(),(3.8,5.5,0),(0,0,-.1)); b=put(crayons(),(-9.6,1,0),(0,0,.2)); b.scale=(1.3,)*3; c=put(glue(),(-1.2,-2.6,0),(0,0,.12)); c.scale=(1.15,)*3; d=lay(brush(RED,17,'#D8261A'),1,-8.4,.14,.36); f=lay(crayon('#12915A'),-9.5,-8.6,-.25,.44); f.scale=(1.25,)*3; return dict(paints=a,crayons=b,glue=c,brush=d,crayon=f)
    if k=='exam':
        a=put(clipboard(),(-3.6,7.5,0),(-.12,0,.1)); a.scale=(.86,)*3; b=put(book('Maths'),(9.8,5,0),(-.09,0,-.2)); b.scale=(.86,)*3; c=put(ink(),(7.6,-4.6,0),(0,0,-.25)); c.scale=(1.12,)*3; d=lay(pen(RED),-12.2,-8.6,.06,.7); d.scale=(1.18,)*3; return dict(clipboard=a,book=b,ink=c,pen=d)
WALL=dict(sharp='#0d8a5a',angles='#ffb91a',messy='#ff86b4',exam='#2459dc')
def tall(k,g):
    P=dict(sharp=dict(book=(-3.6,7.5),cup=(4,1.5),eraser=(-6.4,-5.5),sharpener=(7,-5.5),pencil=(-8.8,-10)),
      angles=dict(square=(-9.6,6),protractor=(4.6,5),compass=(-.6,0),ruler=(0,-6.5),eraser=(5,-11)),
      messy=dict(paints=(1.4,7),crayons=(-5.4,1.5),glue=(3.4,-1),brush=(-8.4,-7),crayon=(-6,-11)),
      exam=dict(clipboard=(-2.6,8.5),book=(5.2,5),ink=(5.4,-3.5),pen=(-8.6,-9.6)))[k]
    for n,(x,y) in P.items(): g[n].location.x=x; g[n].location.y=y
    if k=='exam': g['book'].scale=(.68,)*3; g['book'].location.x=6.6; g['clipboard'].location.x=-3
    if k=='angles': g['protractor'].scale=(.88,)*3; g['ruler'].scale=(1.12,)*3; g['ruler'].rotation_euler[2]=0
def main(k,spp,scale,only=None):
    t=k.endswith('_t'); K=k; k=k.replace('_t','')
    s=studio(1300,1500,spp,WALL[k],(0,-88,17),(0,0,8.8),124) if t else studio(W,H,spp,WALL[k],(0,-88,17),(0,0,8.9),78); s.render.resolution_percentage=scale; f=floor(); g=group(k); t and tall(k,g); k=K; everything=[o for e in g.values() for o in tree(e)]
    if only=='all': shoot(f'{OUT}/{k}_all.png'); return
    for n,e in g.items():
        f.visible_camera=False; f.is_shadow_catcher=False
        if ONLY and n not in ONLY: continue
        for q,z in g.items(): cam_vis(z,q==n)
        border(tree(e)); shoot(f'{OUT}/{k}_{n}.png')
    for z in g.values(): cam_vis(z,False)
    f.visible_camera=True; f.is_shadow_catcher=True; s.render.use_border=False; s.cycles.samples=max(16,spp//2); shoot(f'{OUT}/{k}_shadow.png')
import os; ONLY=[x for x in os.environ.get('ONLY','').split(',') if x]; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out')
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4] if len(sys.argv)>4 else None)
