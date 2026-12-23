"""Smaller pictures: the request, a piece of the circuit with its signal, and a screen showing the simulated arm.
Usage: blender -b --factory-startup -P extras.py -- bubble|circuit|screen OUT SIZE [arm picture for the screen]"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from studio import *
kind,out,size=sys.argv[sys.argv.index('--')+1:][:3]; size=int(size); rest=sys.argv[sys.argv.index('--')+4:]
shell=mat('Shell','f1efe8',.05,.26,.06); ink=mat('Graphite','1c1d20',.3,.34,.1); edge=mat('Edge','b9bdc0',.9,.22,.05); blue=mat('Blue','0a34e0',.25,.27); chip=mat('Chip','17181b',.05,.42,.15); board=mat('Board','15171c',.1,.36); gold=mat('Gold','ffb455',.94,.24)
glow=mat('Signal','0a3cf0',.1,.3); g=glow.node_tree.nodes['Principled BSDF']; g.inputs['Emission Color'].default_value=col('0a3cf0'); g.inputs['Emission Strength'].default_value=.5
def plate(p,y0,y1,m,b):
    p=list(p)
    if sum(a[0]*c[1]-a[1]*c[0] for a,c in zip(p,p[1:]+p[:1]))<0: p.reverse()
    n=len(p); add([(x,y,z) for y in (y1,y0) for x,z in p],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,b)
def rounded(x0,z0,x1,z1,r,n=14):
    o=[]
    for cx,cz,q in ((x1-r,z1-r,0),(x0+r,z1-r,1),(x0+r,z0+r,2),(x1-r,z0+r,3)): o+=[(cx+r*cos((q+t/n)*pi/2),cz+r*sin((q+t/n)*pi/2)) for t in range(n+1)]
    return o
def tube(pts,r,m):
    cu=bpy.data.curves.new('Tube','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,c in zip(s.points,pts): p.co=(*c,1)
    s.use_smooth=True; cu.use_fill_caps=True; o=new('Tube',cu); o.data.materials.append(m)
if kind=='bubble':
    def shape(g):
        b=rounded(-70-g,-34-g,70+g,44+g,17+g); i=45  # start of the bottom edge, going right
        return b[:i]+[(-46-g*.4,-34-g),(-44-g*.6,-62-g*1.6),(-14+g*.9,-34-g)]+b[i:]
    plate(shape(4),-3,13,ink,3); plate(shape(0),-9,-1,shell,2.6)
    f=bpy.data.fonts.load('/usr/share/fonts/TTF/OpenSans-SemiBold.ttf')
    for t,z in (('Pick up',20),('the cup',-10)):
        o=textbody(t,0,-9.2,z,27,ink); o.data.font=f; o.data.extrude=.9; o.data.bevel_depth=.25; o.rotation_euler.x=radians(90)
    finish(); C=(0,0,-7); az,el,span=radians(-19),radians(9),168
elif kind=='circuit':
    box(0,0,-3,150,104,3.4,board,1); box(0,0,-3.6,150.6,104.6,1,gold,.2)
    random.seed(4)
    for sx in (-1,1):
        for sy in (-1,1): ring(sx*68,sy*45,.4,5,.35,gold,.1,hole=2.9)
    for i in range(3):   # three pairs of power switches
        x=-44+i*36
        for y in (22,-6):
            box(x,y,.4,21,20,.4,gold,.1); box(x,y-1,.6,17,15,5.2,chip,.7); ring(x-5.6,y+3.6,5.75,1.1,.12,etch,0)
            for j in range(4): box(x-6.6+j*4.4,y-10,.6,2.2,4,1,tin,.25)
        box(x,-27,.4,15,3,.3,gold,.1); box(x-3.6,-25,.4,5,9,4.6,ceramic,.5)
        for s in (-1,1): box(x-3.6,-25+s*3.9,.35,5.2,1.8,4.8,tin,.4)
        for j in range(3): box(x+5+j*0,-20-j*6,.4,6,3,1.9,black,.3); box(x+2.5,-20-j*6,.38,1.3,3.1,2,tin,.2); box(x+7.5,-20-j*6,.38,1.3,3.1,2,tin,.2)
    for y in (26,2): ring(61,y,.4,8.6,1.8,black,.4); ring(61,y,2,8.2,17,alu,1.1,n=96); ring(61,y,18.6,6.6,.5,ink,.1); 
    box(54,-31,.4,24,24,3.2,chip,.6); ring(46.5,-23.5,3.62,1.2,.1,etch,0)
    for j in range(9):
        for s in (-1,1): box(54+s*13.2,-41+j*2.5,.4,3,1.2,.9,tin,.15); box(44+j*2.5,-31+s*13.2,.4,1.2,3,.9,tin,.15)
    pts=[]; z=44   # the switching signal above the board
    x=-70
    for w in (10,16,22,16,10):
        pts+=[(x,34,z),(x,34,z+26),(x+w,34,z+26),(x+w,34,z)]; x+=28.6
    pts=[(-76,34,z)]+pts+[(72,34,z)]
    def soft(P,r=2.4):
        o=[P[0]]
        for a,b,c in zip(P,P[1:],P[2:]):
            a,b,c=map(Vector,(a,b,c)); u=(a-b).normalized(); v=(c-b).normalized(); o+=[tuple(b+u*r*(1-t)**2+v*r*t*t) for t in [i/6 for i in range(7)]]
        return o+[P[-1]]
    tube(soft(pts),1.9,glow); finish(); C=(0,0,26); az,el,span=radians(20),radians(27),176
else:
    plate(rounded(-74,-2,74,88,6),-4,6,ink,1.8); plate(rounded(-73,-1,73,87,5),5,10,edge,1.5); plate(rounded(-7,-26,7,20,3),8,13,edge,1); box(0,8,-29,58,34,3.4,edge,1.2)
    m=bpy.data.materials.new('Picture'); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(rest[0]); e=n.new('ShaderNodeEmission'); e.inputs[1].default_value=float(os.getenv('SCREEN','.6')); o=n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(t.outputs[0],e.inputs[0]); m.node_tree.links.new(e.outputs[0],o.inputs[0])
    me=bpy.data.meshes.new('Screen'); me.from_pydata([(-70,-4.15,2),(70,-4.15,2),(70,-4.15,84),(-70,-4.15,84)],[],[(0,1,2,3)]); uv=me.uv_layers.new()
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    new('Screen',me).data.materials.append(m); finish(); C=(0,0,28); az,el,span=radians(22),radians(11),162
f=900; pointcamera((C[0]+sin(az)*cos(el)*f,-cos(az)*cos(el)*f,C[2]+sin(el)*f),C,span,0,True); k=span/224
for n,p,wh,e,c in (('Softbox',(-199,-149,305),(255,236),123000,'fff7eb'),('Side',(280,53,203),(190,275),57400,'eef6ff'),('Flag',(11,-365,105),(435,160),45300,'ffffff'),('Banner',(-365,-215,148),(86,278),57000,'ffffff'),('Top',(15,187,253),(240,142),80000,'fff4df')): light(n,tuple(a*k for a in p),tuple(a*k for a in wh),e*k*k,c,C)
scene.view_settings.view_transform='Khronos PBR Neutral'; scene.view_settings.look='None'; scene.view_settings.exposure=float(os.getenv('EXPOSURE','.75')); render(out,size,size)
