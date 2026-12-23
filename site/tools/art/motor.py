"""Brushless motors with a window cut in the side, so the windings and magnets show.

Sizes, magnet counts and tooth counts are typical of each kind of motor. They are illustrations, not a maker's part.
Usage: blender -b --factory-startup -P motor.py -- KIND OUT FRAMES SIZE [FIRST LAST]
Frames cover one repeat of the rotor, so playing them in a loop looks like steady turning."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from studio import *
kind,out,frames,size=sys.argv[sys.argv.index('--')+1:][:4]; frames=int(frames); size=int(size); rest=sys.argv[sys.argv.index('--')+5:]
first,last=(int(rest[0]),int(rest[1])) if rest else (0,frames)
#            R   H  pairs teeth spokes  shaft
K=dict(medium=(25,36,7,12,7,4),large=(31.5,46,7,12,7,5),hub=(47,24,15,27,5,6),flat=(45,13,21,36,7,7),servo=(21,54,4,12,4,5))[kind]
R,H,P,T,SP,SH=K
shell=mat('Shell','eceae2',.12,.3,.12); ink=mat('Graphite','26282a',.45,.3,.1); blue=mat('Blue anodized','0a34e0',.35,.27); edge=mat('Edge','b4b9bd',.9,.2,.05)
wire=mat('Winding wire','d9692a',.82,.27); lam=mat('Core steel','83868b',.85,.36); south=mat('Magnet S','c9ccd0',.9,.24); yellow=mat('Yellow wire','ffc400',0,.35); tyre=mat('Tyre','17181a',0,.62,.35)
LO,HI=radians(-90-62),radians(-90+58)   # window in the side wall, facing the camera
MAG=(radians(-90-24),radians(-90+22))   # smaller window in the magnets, so the cut looks stepped
def inside(a0,a1,LO=LO,HI=HI):
    """Parts of the arc a0..a1 that lie outside the window."""
    o=[]
    for k in (-1,0,1):
        lo,hi=LO+tau*k,HI+tau*k
        if a0<hi and a1>lo:
            if a0<lo-1e-3: o.append((a0,lo))
            if a1>hi+1e-3: o.append((hi,a1))
            return o
    return [(a0,a1)]
def tube(pts,r,m,name='Wire',cyclic=False,smooth=True):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; cu.resolution_u=6
    if smooth:
        s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
        for p,c in zip(s.bezier_points,pts): p.co=c; p.handle_left_type=p.handle_right_type='AUTO'
    else:
        s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
        for p,c in zip(s.points,pts): p.co=(*c,1)
        s.use_smooth=True
    s.use_cyclic_u=cyclic; o=new(name,cu); o.data.materials.append(m); return o
def coil(a,r0,r1,w,z0,z1,d,m):
    """One tooth's winding: a continuous wire wrapped round the tooth, two layers deep."""
    n=max(3,int((r1-r0)/(2*d*1.02)))
    for layer in range(2):
        pts=[]; e=d*(1+2*layer)*.98; hw=w/2+e; c=min(hw*.8,2.2)
        ring_=[]
        for cx,cz,q in ((hw-c,z1+e-c,0),(-hw+c,z1+e-c,1),(-hw+c,z0-e+c,2),(hw-c,z0-e+c,3)):
            ring_+=[(cx+c*cos(q*pi/2+t*pi/8),cz+c*sin(q*pi/2+t*pi/8)) for t in range(5)]
        L=len(ring_)
        for i in range(n*L+1):
            u,z=ring_[i%L]; r=r0+d+(r1-r0-2*d)*i/(n*L); pts.append((r*cos(a)-u*sin(a),r*sin(a)+u*cos(a),z))
        tube(pts,d,m,smooth=False)
def screw(x,y,z,r):
    ring(x,y,z,r,r*.75,steel,.14,n=32); ring(x,y,z+r*.75,r*.55,.06,black,0,n=6)
if kind=='servo':
    # Square industrial motor: wound teeth outside, magnets on the inner rotor.
    ro=R*.5; z0,z1=8,H-6; sides=(LO,HI)=(radians(-90-58),radians(-90+58))
    for z,h,m in ((0,7,ink),(H-5,6,ink)): box(0,0,z,2*R+4,2*R+4,h,m,1.6)
    box(0,0,H+1,2*R+4.4,2*R+4.4,2.6,shell,.7); box(0,0,H-6.2,2*R+4.4,2*R+4.4,1.3,blue,.3)
    ring(0,0,H+3.4,R*.72,1.6,edge,.4)
    for sx in (-1,1):
        for sy in (-1,1): screw(sx*(R-1.6),sy*(R-1.6),H+3.6,2)
    spin(0,0,[(R+1.2,7),(R+1.2,H-5),(R-1.6,H-5),(R-1.6,7)],shell,120,.3,(HI,LO+tau-HI))
    for i in range(int((z1-z0)/1.6)):
        spin(0,0,[(R-1.8,z0+i*1.6),(R-1.8,z0+i*1.6+1.25),(R-4.4,z0+i*1.6+1.25),(R-4.4,z0+i*1.6)],lam,90,.12,(HI,LO+tau-HI))
    for k in range(T):
        a=k*tau/T+pi/T
        if inside(a-.02,a+.02) and not (LO<a<HI or LO<a-tau<HI):
            coil(a,ro+2.8,R-4.4,2.6,z0,z1,.42,wire); box((ro+R)/2*cos(a),(ro+R)/2*sin(a),z0,R-ro-3.5,2.6,z1-z0,lam,.2,a)
    box(0,R+3,2,15,6,12,ink,1); tube([(-3,R+5,6),(-10,R+16,2),(-34,R+20,1.6)],1.7,black); tube([(3,R+5,9),(14,R+18,3),(34,R+22,1.6)],1.7,blue)
else:
    big=kind=='hub'; zb=7; rs=R-1.9-2.5-.7; z0,z1=zb+3,zb+H-6 if kind!='flat' else zb+H-3
    # Fixed base, core and windings
    ring(0,0,0,R*.62 if not big else R*.5,3.2,ink,.6,n=96); ring(0,0,2.4,R-1.4,2.6,ink,.5,n=160); ring(0,0,3.2,R*.42,3.6,edge,.4,n=80)
    if not big:
        for i in range(4):
            a=i*pi/2+pi/4; box(R*.62*cos(a),R*.62*sin(a),0,R*.5,8,3.2,ink,.7,a); ring(R*.8*cos(a),R*.8*sin(a),0,4,3.2,ink,.6,n=48); screw(R*.8*cos(a),R*.8*sin(a),3.2,1.9)
    rh=rs*.5 if kind!='flat' else rs*.76
    if big: rh=rs*.72
    n=max(5,int((z1-z0)/1.5)); dz=(z1-z0)/n; tw=tau*rs/T; w=tw*.3
    for i in range(n):
        z=z0+i*dz; spin(0,0,[(rh,z),(rh,z+dz*.8),(rh-rs*.13,z+dz*.8),(rh-rs*.13,z)],lam,120,.1)
        for k in range(T):
            a=k*tau/T; h=tau/T*.3; spin(0,0,[(rs,z),(rs,z+dz*.8),(rs-1.3,z+dz*.8),(rs-1.3,z)],lam,8,.08,(a-h,2*h))
    ring(0,0,3,rh-rs*.13,z1-3,ink,.5,n=96)
    d=.5 if R<40 else .42
    for k in range(T):
        a=k*tau/T; box((rh+rs)/2*cos(a),(rh+rs)/2*sin(a),z0,rs-rh,w,z1-z0,lam,.15,a); coil(a,rh+.2,rs-1.4,w,z0,z1,d,wire)
    # Three power wires
    for i,m in enumerate((yellow,black,blue)):
        y=(i-1)*4.4; tube([(-R*.45,8+y,4.4),(-R*.95,10+y,3.4),(-R*1.35,13+y*1.1,2.1),(-R*1.75,10+y*1.25,1.9)],1.45,m); tube([(-R*1.75,10+y*1.25,1.9),(-R*1.75-5.5,9.4+y*1.27,1.9)],1.9,brass)
for o in finish('Fixed'): pass
fixed=set(scene.objects)
def rotor(t):
    """Everything that turns, at angle t. The window stays put, so the magnets pass behind its edges."""
    if kind=='servo':
        ro=R*.5; ring(0,0,4,SH,H+17,nickel,.5,n=64); ring(0,0,z0,ro-2,z1-z0,lam,.3,n=80); ring(0,0,H+4.9,SH*1.45,.7,ink,.2)
        for i in range(2*P):
            a=t+i*pi/P; spin(0,0,[(ro,z0+.5),(ro,z1-.5),(ro-2.2,z1-.5),(ro-2.2,z0+.5)],blue if i%2 else south,24,.25,(a+.035,pi/P-.07))
        
        for i in range(4): box(SH*cos(t+i*pi/2),SH*sin(t+i*pi/2),H+8,1.4,2,10,brass,.25,t+i*pi/2)
        return
    rm=R-1.9; top=zb+H
    for a0,a1 in inside(HI,LO+tau): spin(0,0,[(R,zb),(R,top-1),(rm,top-1),(rm,zb)],shell,160,.25,(a0,a1-a0))
    spin(0,0,[(R,top-3.4),(R,top+1.6),(rm-3.4,top+1.6),(rm-3.4,top-1.4),(rm,top-1.4),(rm,top-3.4)],shell,192,.45)
    spin(0,0,[(R+.25,top-3.1),(R+.25,top-1.5),(R-.4,top-1.5),(R-.4,top-3.1)],blue,192,.2)
    spin(0,0,[(R+.2,zb-.4),(R+.2,zb+1.6),(rm,zb+1.6),(rm,zb-.4)],ink,192,.3)
    for i in range(2*P):
        a=(t+i*pi/P)%tau; g=.05*pi/P*1.4
        for a0,a1 in inside(a+g,a+pi/P-g,*MAG):
            if a1-a0>.004: spin(0,0,[(rm-.1,z0-1),(rm-.1,z1+1),(rm-2.5,z1+1),(rm-2.5,z0-1)],blue if i%2 else south,max(4,int((a1-a0)*50)),.12,(a0,a1-a0))
    hb=R*.3; ring(0,0,top-1.4,hb,3.4,shell,.6,n=96); ring(0,0,top+2,hb*.78,.9,ink,.25,n=80); ring(0,0,2,SH/1.6,top+ (9 if kind!='flat' else 3),nickel,.4,n=48)
    wsp=dict(hub=9,flat=8.5).get(kind,R*.2)
    for i in range(SP):
        a=t+i*tau/SP; r=(hb+rm-3)/2; box(r*cos(a),r*sin(a),top-1.4,rm-1.4-hb,wsp,2.8,shell,.7,a)
        if kind in('hub','flat'): screw((rm-7 if kind=='flat' else hb+4)*cos(a),(rm-7 if kind=='flat' else hb+4)*sin(a),top+1.4,1.5)
    for i in range(SP if SP<6 else SP): 
        a=t+(i+.5)*tau/SP; screw(hb*.55*cos(a),hb*.55*sin(a),top+2.7,1.05)
    if kind=='hub':
        # Rubber tyre with tread, cut open at the same window
        ro,zc=R+11,zb+H/2-1; prof=[(R+.3,zc-10.5),(R+4,zc-13),(ro-3,zc-12),(ro,zc-7.5),(ro+.6,zc),(ro,zc+7.5),(ro-3,zc+12),(R+4,zc+13),(R+.3,zc+10.5)]
        spin(0,0,prof,tyre,180,.5,(HI,LO+tau-HI))
        for i in range(60):
            a=(t+i*tau/60)%tau
            if inside(a-.02,a+.02)==[(a-.02,a+.02)]:
                for s in(-1,1): box((ro+.2)*cos(a+s*.012),(ro+.2)*sin(a+s*.012),zc+s*5.2-4,1.5,2.7,8,tyre,.5,a+s*.12)
fx={'hub':1.42,'flat':1.3}.get(kind,1.0)
el=radians({'flat':42,'hub':42,'servo':27}.get(kind,33)); az=radians(17); f=900
mid={'medium':20,'large':24,'hub':14,'flat':8,'servo':31}[kind]; span={'medium':118,'large':124,'hub':150,'flat':128,'servo':97}[kind]; cx={'servo':0,'hub':0}.get(kind,-7*R/31)
pointcamera((sin(az)*cos(el)*f+cx,-cos(az)*cos(el)*f,mid+sin(el)*f),(cx,0,mid),span*float(os.getenv('ZOOM','1')),0,True)
k=span/224
def P3(p): return tuple(x*k for x in p)
light('Large softbox',P3((-199,-149,305)),P3((255,236)),123000*k*k,'fff7eb',(0,0,mid)); light('Side',P3((280,53,203)),P3((190,275)),64000*k*k,'eef6ff',(0,0,mid))
light('Flag',P3((11,-365,105)),P3((435,160)),42000*k*k,'ffffff',(0,0,mid)); light('Banner',P3((-365,-215,148)),P3((86,278)),57000*k*k,'ffffff',(0,0,mid)); light('Top',P3((15,187,253)),P3((240,142)),80000*k*k,'fff4df',(0,0,mid))
scene.view_settings.exposure=float(os.getenv('EXPOSURE','.95')); scene.render.use_persistent_data=False
from math import gcd
period=tau/gcd(P,SP) if kind!='servo' else tau/P
for i in range(first,last):
    rotor(period*i/frames); moving=finish('Rotor'); render(f'{out}-{i:02d}',size,size)
    for o in moving: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
