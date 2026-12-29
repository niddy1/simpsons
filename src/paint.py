import numpy as np, os
from scipy.ndimage import gaussian_filter as G, shift
from PIL import Image
def noise(r,h,w,sy,sx):
    n=G(r.standard_normal((h,w)),(sy,sx),mode='wrap'); return n/n.std()
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# Each cloud is drawn by hand as slabs (long capsules: x0,x1,y,half-height) and bumps (cx,base y,rx,ry), in units of 100 = cloud height
def cloud(seed,H,ratio,slabs,bumps,arcs=(),plain=False):
    q=2; h=H*q; w=int(H*ratio)*q; u=h/100; r=np.random.default_rng(seed)
    Y,X=np.mgrid[0:h,0:w].astype(float)
    # unsteady hand: slow wobble only, no fractal fuss
    Xw=X+noise(r,h,w,7*u,9*u)*.55*u; Yw=Y+noise(r,h,w,6*u,9*u)*.5*u
    d=np.full((h,w),1e9)
    for x0,x1,y,t in slabs:
        m=(x0+x1)/2*u; a=(x1-x0)/2*u; e=(np.abs(Xw-m)/a)**3.2+(np.abs(Yw-y*u)/(t*u))**2; d=np.minimum(d,(e**.45-1)*t*u)
    for cx,by,rx,ry in bumps:
        e=np.hypot((Xw-cx*u)/(rx*u),(Yw-by*u)/(ry*u)); d=np.minimum(d,np.where(Yw<(by+4)*u,(e-1)*min(rx,ry)*u,1e9))
    d=G(d.clip(-30*u,30*u),.7*u)                       # brush rounds the inner corners
    dry=noise(r,h,w,1.1*u,2.6*u)
    edge=1.0*u
    A=1-ss(-edge*.5,edge*.7,d+dry*.12*u)
    k=int(11*u); lit=np.full_like(d,30*u); lit[:h-k]=d[k:]           # the light shape: same cloud, lifted
    shade=ss(-1.1*u,1.1*u,lit+dry*.22*u+noise(r,h,w,3*u,14*u)*.9*u)
    for cx,cy,rx,ry in arcs:                           # long flat strokes of shadow, tapering at both ends
        e=(np.abs(Xw-cx*u)/(rx*u))**1.5+(np.abs(Yw-cy*u-(Xw-cx*u)*.03)/(ry*u))**2
        shade=np.maximum(shade,1-ss(.75,1.15,e+dry*.05))
    white=np.array([255,254,249.]); tone=np.array([190,220,243.]) if not plain else np.array([214,233,247.])
    C=white*(1-shade[...,None])+tone*shade[...,None]
    C+=(noise(r,h,w,1.2*u,11*u)*.9)[...,None]
    A*=1-.28*shade*ss(52*u,86*u,Y)                    # the shadow thins into the sky at the base
    im=Image.fromarray(np.dstack([np.clip(C,0,255),A*255]).astype('uint8'),'RGBA')
    return im.resize((w//q,h//q),Image.LANCZOS)
def sky(W=1440,H=900):
    r=np.random.default_rng(4); Y,X=np.mgrid[0:H,0:W]; t=Y/H+noise(r,H,W,26,240)*.012
    S=np.array([[78,164,232],[104,184,240],[150,210,246],[190,229,248]],float); xs=[0,.4,.8,1.05]
    C=np.dstack([np.interp(t,xs,S[:,i]) for i in range(3)])+(noise(r,H,W,3,70)*.8+noise(r,H,W,.7,.7)*.9)[...,None]
    return Image.fromarray(np.clip(C,0,255).astype('uint8'))
ART={
 'k1':(1,220,5.6,[(20,530,74,13),(95,440,55,14),(330,552,60,8)],[(150,58,50,20),(232,54,78,46),(318,56,50,33),(385,60,44,17)],[(330,57,58,2.6)]),
 'k2':(2,220,6.6,[(12,560,76,12),(120,640,62,12),(70,330,58,11)],[(165,62,56,22),(250,60,58,31),(345,58,82,50),(440,60,56,36),(512,62,46,18)],[(235,60,66,2.6),(455,54,40,2.2)]),
 'k3':(3,150,6.4,[(20,600,66,13),(170,470,48,12)],[(250,52,60,27),(325,52,48,19),(405,54,52,13)],[]),
 'k4':(4,250,6.8,[(15,480,70,13),(150,665,80,12),(240,600,62,13)],[(120,66,58,22),(200,62,62,36),(290,60,84,49),(385,60,60,34),(462,64,58,25),(540,66,48,16)],[(215,58,54,2.4),(420,62,74,2.8)]),
 'hero':(5,420,3.5,[(6,300,76,15),(40,342,58,24),(120,300,44,22),(200,345,79,10)],[(78,54,42,22),(130,46,46,31),(190,44,54,37),(248,48,42,29),(292,54,32,20)],[],True),
 'puff':(6,130,2.3,[(6,222,72,18),(35,200,54,20)],[(66,56,32,20),(110,54,46,40),(158,56,36,25)],[],True)}
if __name__=='__main__':
    os.makedirs('art',exist_ok=True); sky().save('art/sky.webp',quality=93)
    for n,a in ART.items(): cloud(*a).save(f'art/{n}.webp',quality=86,alpha_quality=90)
    S=Image.open('art/sky.webp').convert('RGBA').resize((1750,1650)); y=0
    for n in ART:
        c=Image.open(f'art/{n}.webp').convert('RGBA'); S.alpha_composite(c,(max(0,(1750-c.width)//2),y)); y+=c.height+15; print(n,c.size)
    S.convert('RGB').save('/tmp/art.png')
