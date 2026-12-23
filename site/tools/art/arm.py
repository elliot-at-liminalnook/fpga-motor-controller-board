"""The robot arm for the bump test, drawn as separate layers that the page moves with the recorded data.

One unit here is one unit of the page's 720 x 440 drawing. x is right, z is up (minus the drawing's y), and the arm moves in that plane.
Usage: blender -b --factory-startup -P arm.py -- OUTDIR WIDTH [layer,layer|all]"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from studio import *
out,W,which=(sys.argv[sys.argv.index('--')+1:]+['layers'])[:3]; W=int(W)
K=250/240*4; S=(90,372); REST=dict(arm=14.0,tip=12.0)   # pose used for the pictures, near the middle of the movement
shell=mat('Shell','efede6',.1,.27,.1); ink=mat('Graphite','232528',.4,.32,.12); edge=mat('Edge','b9bdc0',.9,.22,.05); yel=mat('Yellow block','ffc400',0,.36,.18); acc=mat('Yellow trim','ffc400',.1,.32); pad=mat('Pad','1b1c1e',0,.55,.3); chrome=mat('Rod','e4e6e8',.9,.18)
for m,g in ((yel,.1),(acc,.3)):   # keeps the site's yellow from going brown in shade
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=col('ffc400'); b.inputs['Emission Strength'].default_value=g
def plate(pts,y0,y1,m,b):
    """Extrude an x,z outline from y0 (front) to y1 (back)."""
    p=list(pts)
    if sum(a[0]*c[1]-a[1]*c[0] for a,c in zip(p,p[1:]+p[:1]))<0: p.reverse()
    n=len(p); add([(x,y,z) for y in (y1,y0) for x,z in p],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,b)
def disc(x,z,r,y0,y1,m,b=.6,n=96): plate([(x+r*cos(i*tau/n),z+r*sin(i*tau/n)) for i in range(n)],y0,y1,m,b)
def pill(x0,z0,r0,x1,z1,r1,n=40):
    """Outline round two circles of different size."""
    a=math.atan2(z1-z0,x1-x0); d=math.hypot(x1-x0,z1-z0); t=math.acos((r0-r1)/d)
    return [(x1+r1*cos(a-t+2*t*i/n),z1+r1*sin(a-t+2*t*i/n)) for i in range(n+1)]+[(x0+r0*cos(a+t+(tau-2*t)*i/n),z0+r0*sin(a+t+(tau-2*t)*i/n)) for i in range(n+1)]
def bolt(x,z,y,r):
    disc(x,z,r,y-1.6,y+1,edge,.4,40); disc(x,z,r*.52,y-1.75,y,black,0,6)
def tube(pts,r,m):
    cu=bpy.data.curves.new('Cable','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.resolution_u=20; s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for p,c in zip(s.bezier_points,pts): p.co=c; p.handle_left_type=p.handle_right_type='AUTO'
    o=new('Cable',cu); o.data.materials.append(m)
sets={}
def store(n):
    old=set(q for g in sets.values() for q in g); sets[n]=[o for o in scene.objects if o not in old]+finish(n)
def solve(arm):
    y=352-arm*K; dx,dy=475-S[0],y-S[1]; L=math.hypot(dx,dy); u=math.atan2(dy,dx)-math.acos((L*L+250**2-170**2)/(500*L)); return y,(S[0]+250*cos(u),S[1]+250*sin(u))
wy,E=solve(REST['arm']); fy=252-REST['tip']*K
def joint(x,z,r,front,back):
    """Joint housing: dark drum, bright ring, white cap. The page draws the status light in the groove."""
    disc(x,z,r,front+7,back,ink,2.4); disc(x,z,r-1.5,front+4,front+8,edge,.8); disc(x,z,r-4,front+1,front+7,ink,1.2); disc(x,z,r*.5,front-3,front+4,shell,2)
    disc(x,z,r*.19,front-3.6,front,edge,.4,48)
def link(a,b,ra,rb,front,back):
    """Hollow-looking white link with a dark inset, seams and screws."""
    (x0,z0),(x1,z1)=a,b; d=math.hypot(x1-x0,z1-z0); ux,uz=(x1-x0)/d,(z1-z0)/d; at=lambda s,o=0:(x0+ux*s-uz*o,z0+uz*s+ux*o)
    plate(pill(x0,z0,ra,x1,z1,rb),front,back,shell,9)
    s0,s1=ra*1.62,d-rb*1.62; m0,m1=at(s0),at(s1); w0=ra*.52; w1=rb*.52
    plate(pill(*m0,w0+2.5,*m1,w1+2.5),front-.7,front+4,edge,.6); plate(pill(*m0,w0,*m1,w1),front-1.4,front+3,ink,.8)
    c0,c1=at(s0+2),at(s0+(s1-s0)*.42); plate(pill(*c0,3,*c1,3,16),front-2.2,front,acc,.6)
    for s in (.62,.74,.86):
        p,q=at(s0+(s1-s0)*s,-w1*.6),at(s0+(s1-s0)*s,w1*.6); plate(pill(*p,1.6,*q,1.6001,12),front-1.7,front,black,0)
    for s,o in ((s0*.98,ra*.79),(s0*.98,-ra*.79),(s1+rb*.1,rb*.79),(s1+rb*.1,-rb*.79)): bolt(*at(s,o),front+.3,2.5)
SX,SZ=S[0],-S[1]; EX,EZ=E[0],-E[1]; WX,WZ=475,-wy
# Pedestal and shoulder
box(SX,14,-428,152,112,9,ink,3); box(SX,14,-419,132,94,5,edge,1.4)
for i in (-1,1):
    for k in (-1,1): ring(SX+i*66,14+k*46,-419,5,3.4,edge,.8,n=40); ring(SX+i*66,14+k*46,-415.6,2.7,.1,black,0,n=6)
ring(SX,16,-414,44,14,shell,3,n=128); ring(SX,16,-400,45.5,3,acc,.7,n=128); ring(SX,16,-397,43,9,ink,2,n=128)
plate([(SX-40,-392),(SX+40,-392),(SX+36,SZ+6)]+[(SX+36*cos(i*pi/40),SZ+6+34*sin(i*pi/40)) for i in range(1,40)]+[(SX-36,SZ+6)],8,52,shell,8)
disc(SX,SZ,33,4,10,ink,1.2); tube([(SX-22,44,-398),(SX-52,46,-388),(SX-56,40,SZ+10),(SX-30,34,SZ+36)],4,black)
store('base')
link((SX,SZ),(EX,EZ),37,31,-26,8); joint(SX,SZ,30,-34,6); disc(EX,EZ,27,-31,0,ink,1.4); store('up')
link((EX,EZ),(WX,WZ),30,25,-60,-29); joint(EX,EZ,25,-68,-28); joint(WX,WZ,20,-66,-30); store('fore')
# Tool: wrist drum, socket and the sprung contact pad
YT=-44
disc(WX,WZ,24,-58,-18,ink,2.4); ring(WX,YT,WZ+8,24,14,shell,3,n=96); ring(WX,YT,WZ+22,26,3,acc,.6,n=96); ring(WX,YT,WZ+25,29,9,ink,1.8,n=112,hole=9); store('tool')
ring(WX,YT,-fy-52,7,42,chrome,.4,n=64); ring(WX,YT,-fy-16,30,4,edge,.9,n=112); ring(WX,YT,-fy-12.4,50,7,ink,1.8,n=144); ring(WX,YT,-fy-5.8,47,5.8,pad,1.8,n=144); store('face')
top=189; ring(WX,YT,-62,22,120,chrome,.5,n=96); ring(WX,YT,-62,38,8,ink,1.6,n=112); ring(WX,YT,-54,30,4,edge,.8,n=96); store('post')
box(WX,YT,-top,110,96,top-62,yel,7)
for i in (-1,1):
    for z in (-top+16,-78): disc(WX+i*41,z,4.4,YT-48.6,YT-46,ink,.4,40)
store('obj')
for j in range(10):   # the spring at ten lengths, 50 down to 14
    L=50-j*4; n=5*48; cu=bpy.data.curves.new('Spring','CURVE'); cu.dimensions='3D'; cu.bevel_depth=2.7; cu.bevel_resolution=5; s=cu.splines.new('POLY'); s.points.add(n)
    for i,p in enumerate(s.points): a=i*tau/48; p.co=(WX+17*cos(a),YT+17*sin(a),WZ+34+2.7+(L-5.4)*i/n,1)
    s.use_smooth=True; o=new('Spring',cu); o.data.materials.append(chrome); store(f'spring{j}')
hero=which=='hero'
az,el=(radians(float(os.getenv('AZ','32'))),radians(float(os.getenv('EL','15')))) if hero else (radians(14),radians(8)); f=3000; C=(300,0,-220)
if hero: C=(290,0,-245)
pointcamera((C[0]+sin(az)*cos(el)*f,-cos(az)*cos(el)*f,C[2]+sin(el)*f),C,float(os.getenv('SPAN','620')) if hero else 720,0,True)
k=3.0; q3=lambda p:tuple(x*k+c for x,c in zip(p,(C[0],0,C[2]-87*k))); q2=lambda p:tuple(x*k for x in p)
for n,p,wh,e,c in (('Softbox',(-199,-149,305),(255,236),123000,'fff7eb'),('Side',(280,53,203),(190,275),57400,'eef6ff'),('Flag',(11,-365,105),(435,160),45300,'ffffff'),('Banner',(-365,-215,148),(86,278),57000,'ffffff'),('Top',(15,187,253),(240,142),80000,'fff4df')): light(n,q3(p),q2(wh),e*k*k,c,C)
scene.view_settings.view_transform='Khronos PBR Neutral'; scene.view_settings.look='None'; scene.view_settings.exposure=float(os.getenv('EXPOSURE','.8'))
def show(names,cast):
    for g,obs in sets.items():
        for o in obs: o.visible_camera=g in names; o.visible_shadow=o.visible_glossy=o.visible_diffuse=(g in cast) or (g in names)
if which in('all','hero'):
    a=[n for n in sets if not n.startswith('spring')] if not hero else ['base','up','fore','tool','face','spring2']
    show(a+['spring2'] if not hero else a,[]); render(f'{out}/{which}',W,round(W*(440/720 if not hero else .75)))
else:
    near=dict(up=['base'],fore=['up'],tool=['fore'],face=['obj'],obj=['post'],post=['obj'])
    for n in (list(sets) if which=='layers' else which.split(',')):
        show([n],near.get(n,[])); render(f'{out}/{n}',W,round(W*440/720))
json.dump(dict(rest=REST,E=E,wy=wy,fy=fy,top=top,az=14,el=8,C=[300,220]),open(f'{out}/arm-pose.json','w'))
