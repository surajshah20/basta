"""PNG renders -> WebP with alpha, only when newer"""
import glob,os
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
D='/home/user/basta/render/out/';O='/home/user/basta/public/img/'
def go(p):
    n=os.path.basename(p)[:-4];q=O+n+'.webp'
    if n in('t','i_pencil') or n[:2] in('i_','k_') or n.startswith(('bag_','boxfly')) or n.endswith('_all') or (os.path.exists(q) and os.path.getmtime(q)>os.path.getmtime(p)):return
    try:i=Image.open(p);i.load()
    except Exception:return
    if 'shadow' in n or 'shave' in n or n.startswith('box_'):
        # let shadows die away before the picture's edge
        w,h=i.size; a=np.asarray(i).copy(); m=w*.07; x=np.arange(w); y=np.arange(h); sm=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1)); f=sm((w-1-x)/m)[None,:]*sm(x/m)[None,:] if 'shave' not in n else np.ones((1,w)); f=f*sm((h-1-y)/(m*.6))[:,None]*(sm(y/m)[:,None])
        a[...,3]=(a[...,3]*f).astype('uint8'); i=Image.fromarray(a)
    i.save(q,quality=80 if 'shave' in n else 84,alpha_quality=80 if 'shadow' in n else 92,method=4)
with ThreadPoolExecutor(3) as e:list(e.map(go,[D+'box_0.png']))
f=glob.glob(O+'*.webp');print(len(f),sum(map(os.path.getsize,f))//1024,'KB')
# ---- story assets ----
import colorsys
from PIL import ImageFilter
def lin(a):a=a/255;return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def enc(a):a=np.clip(a,0,1);return (np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)*255).astype('uint8')
C=dict(red='#D8261A',blue='#1F49C6',pink='#FF7FAE')
def paint(i,h,box=None):
    """turn only the yellow paint into another colour: paint is far more saturated than bare wood"""
    a=np.asarray(i.convert('RGBA')).astype('float32');r,g,b=a[...,0],a[...,1],a[...,2];mx=a[...,:3].max(-1);mn=a[...,:3].min(-1);s=(mx-mn)/np.maximum(mx,1);hue=np.where(mx>mn,(g-b)/np.maximum(mx-mn,1),0)*60
    m=np.clip((s-.66)/.14,0,1)*np.clip((hue-28)/8,0,1)*np.clip((64-hue)/6,0,1);m=m*(r>=g)
    if box:
        # inside the pencil's own barrel everything yellowish is paint, shine included
        H,W=r.shape;x0,y0,x1,y1=box;q=np.zeros((H,W));q[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=1;m=np.maximum(m,q*np.clip((s-.2)/.1,0,1)*np.clip((hue-9)/7,0,1)*np.clip((78-hue)/8,0,1)*(r>=g*.98))
    L=lin(a[...,:3]);y=lin(np.array([255,194,14.]));t=lin(np.array([int(h[k:k+2],16) for k in(1,3,5)],float));shade=(L[...,0]/y[0])[...,None];spec=np.clip(L[...,2:3]-.06,0,1)*.7
    o=enc(L*(1-m[...,None])+(t*shade+spec)*m[...,None]);return Image.fromarray(np.dstack([o,a[...,3].astype('uint8')]))
def under(i,dx,dy,bl,k):
    """soft contact shadow baked under a loose object"""
    al=i.getchannel('A');s=Image.new('L',i.size,0);s.paste(al,(dx,dy));s=s.filter(ImageFilter.GaussianBlur(bl)).point(lambda v:int(v*k));b=Image.new('RGBA',i.size,(60,12,20,0));b.putalpha(s);b.alpha_composite(i);return b
def out(i,n,q=84):i.save(O+n+'.webp',quality=q,alpha_quality=90,method=4)
def newer(p,n):return os.path.exists(p) and (not os.path.exists(O+n+'.webp') or os.path.getmtime(O+n+'.webp')<max(os.path.getmtime(p),os.path.getmtime(__file__)))
def fade(i,m=.06):
    a=np.asarray(i).copy();h,w=a.shape[:2];x=np.arange(w);y=np.arange(h);sm=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1));p=w*m
    a[...,3]=(a[...,3]*(sm(x/p)*sm((w-1-x)/p))[None]*(sm(y/p)*sm((h-1-y)/p))[:,None]).astype('uint8');return Image.fromarray(a)
def story(p):
    n=os.path.basename(p)[:-4]
    if n=='i_pencil' and newer(p,'i_pencil_pink'):
        i=fade(Image.open(p).convert('RGBA'),.012);out(i,'i_pencil_yellow',88);[out(paint(i,h,(.17,0,.985,1)),'i_pencil_'+c,88) for c,h in C.items()]
    elif n=='boxfly_4' and newer(p,'tinp_pink'):
        i=Image.open(p).convert('RGBA');out(under(i,16,14,9,.5),'tinp_yellow');[out(under(paint(i,h,(.15,.2,.652,1)),16,14,9,.5),'tinp_'+c) for c,h in C.items()]
    elif n.startswith('boxfly') and newer(p,n):out(under(Image.open(p).convert('RGBA'),16,14,9,.5),n)
    elif n.startswith('shave') and int(n[-2:])%2==1:
        k=int(n[-2:])//2
        if newer(p,f'sh_pink_{k:02d}'):
            i=fade(Image.open(p).convert('RGBA'),.03);i2=Image.open(p).convert('RGBA');a=np.asarray(i2).copy();f=np.asarray(i)[...,3];w=a.shape[1];f2=a[...,3].copy();f2[-120:]=np.minimum(f2[-120:],f[-120:]);a[...,3]=f2;i=Image.fromarray(a);out(i,f'sh_yellow_{k:02d}',78);[out(paint(i,h,(.33,.5,1,.66)),f'sh_{c}_{k:02d}',78) for c,h in C.items()]
    elif n.startswith(('i_','k_','bag_')) and n!='i_pencil' and newer(p,n):
        i=Image.open(p).convert('RGBA');out(i if n=='bag_front' else fade(i,.07 if n[0]=='b' else .13 if n in('i_glue','i_ink') else .05),n,86)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as e:list(e.map(story,sorted(glob.glob(D+'*.png'))))
    print('story ok')
