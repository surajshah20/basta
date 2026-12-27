from rig import *
s=studio(1500,900,24,'#cfd6e6',(0,-120,34),(0,0,11),88)
floor().is_shadow_catcher=False
put(pencil(),(-27,0,0),(0,0,.1)); q=put(pencil(BLU,dip=YEL),(-23,-9,.33),(math.pi/2,0,0)); q.rotation_euler=(0,math.pi/2,0.2)
put(eraser(),(-14,-10,0),(0,0,.3)); put(sharpener(),(-8,-11,0),(0,0,-.5)); put(can(),(-20,2,0)); put(ruler(),(4,-11,0),(-.0,0,.08))
put(setsquare(),(-13,3,0),(0,0,.15)); put(protractor(),(6,3,0),(0,0,-.1)); put(compass(),(-1.5,-4,0),(0,0,.2)); put(book(),(20,8,0),(-.1,0,-.2))
put(crayons(),(17,-8,0),(0,0,.25)); put(paints(),(27,-14,0),(0,0,-.2)); put(brush(),(31,0,0)); put(ink(),(14,-1,0),(0,0,.4)); put(pen(),(35,0,0),(0,0,.4)); put(glue(),(29,2,0)); put(clipboard(),(-32,12,0),(-.1,0,.2))
shoot('/home/user/basta/render/out/sheet.png')
