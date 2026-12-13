"""Small CAD inspection plots from KiCad's actual pads, tracks and zone fills."""
import argparse
import math
from pathlib import Path

import cairo
import pcbnew as k

from design import G,V,P,A,F,CAD,OUT,BASE,circuit

PALETTE={G:'359485',V:'cc65d1',F:'7f80eb',A:'dc679d',P:'ec6c65',
         'FEED':'c27e35','SH_LINK':'e59e75','SH_IN':'853a35','SAFE12':'b780ad',
         'SW':'dd993e','MOTOR':'77b850','GND_SENSE':'3a9cbd','SENSE_I':'b480ee','GL':'d7d030','GH':'d7d030',
         'FLOAT':'bd76c9','V5ISO':'d8838d','SNH':'ed805f','SNL':'ea9968'}
COLS=['a4bff0','65adae','cd9ff2','89d1be','ffabbb','f4c66d','7ab7e7','b9bf81','a291c4','eee2bc','f8ae7f']


def copper(net):
    if net in PALETTE:
        return PALETTE[net]
    if '_' in net and net.split('_',1)[1] in PALETTE:
        return PALETTE[net.split('_',1)[1]]
    if net.startswith('unconnected') or not net:
        return '54687a'
    return COLS[sum(ord(q)*(i+1) for i,q in enumerate(net))%len(COLS)]


def loop(ctx,chain):
    for j in range(chain.PointCount()):
        p=chain.CPoint(j)
        (ctx.move_to if j==0 else ctx.line_to)(p.x/1e6,p.y/1e6)
    ctx.close_path()


def polygons(ctx,ps):
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    for j in range(ps.OutlineCount()):
        loop(ctx,ps.Outline(j))
        for i in range(ps.HoleCount(j)):
            loop(ctx,ps.Hole(j,i))
        ctx.fill()


def render(path,box,layer,target,width=1100,labels=True,numbers=False,nets=None,grid=0):
    b=k.LoadBoard(str(path))
    ref=circuit().byref
    lid=b.GetLayerID(layer)
    x0,y0,x1,y1=box
    scale=width/(x1-x0)
    height=round(scale*(y1-y0))
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,width,height)
    c=cairo.Context(s)
    c.scale(scale,scale)
    c.translate(-x0,-y0)
    def color(name,alpha=1):
        c.set_source_rgba(*[int(name[q:q+2],16)/255 for q in (0,2,4)],alpha)
    def filter(item):
        bb=item.GetBoundingBox()
        return (bb.GetRight()>=x0*1e6 and bb.GetLeft()<=x1*1e6 and
                bb.GetBottom()>=y0*1e6 and bb.GetTop()<=y1*1e6)
    def txt(text,x,y,size):
        c.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(size)
        a=c.text_extents(text)
        c.move_to(x-a.x_bearing-a.width/2,y-a.y_bearing-a.height/2)
        c.text_path(text)
        color('091927',.95)
        c.set_line_width(.19*size)
        c.stroke_preserve()
        color('fafae2')
        c.fill()
    color('102636')
    c.paint()
    for z in b.Zones():
        net=z.GetNetname()
        if z.GetIsRuleArea() or not z.IsOnLayer(lid) or (nets and net not in nets):
            continue
        color(copper(net),.7)
        polygons(c,z.GetFilledPolysList(lid))
    holes=[]
    def item(a,via=False,pad=False):
        net=a.GetNetname()
        if not a.IsOnLayer(lid) or (nets and net not in nets):
            return
        if via or pad:
            d=(a.GetDrillValue() if via else a.GetDrillSize().x)/1e6
            if d:
                holes.append((a.GetPosition().x/1e6,a.GetPosition().y/1e6,d))
        if (pad or via) and not a.FlashLayer(lid):
            return
        color(copper(net))
        ps=k.SHAPE_POLY_SET()
        a.TransformShapeToPolygon(ps,lid,0,3000,k.ERROR_INSIDE)
        polygons(c,ps)
        if pad:
            color('f6f9f4',.55)
            for i in range(ps.OutlineCount()):
                loop(c,ps.Outline(i))
            c.set_line_width(.045)
            c.stroke()
            if numbers and a.GetNumber():
                txt(a.GetNumber(),a.GetPosition().x/1e6,a.GetPosition().y/1e6,min(.72,.72*min(a.GetSizeX(),a.GetSizeY())/1e6))
    for t in b.GetTracks():
        if filter(t):
            item(t,via=isinstance(t,k.PCB_VIA))
    titles=[]
    for f in b.GetFootprints():
        if not filter(f):
            continue
        r=f.GetReference()
        if lid==k.F_Cu and labels:
            f.BuildCourtyardCaches()
            bb=f.GetCourtyard(k.F_CrtYd).BBox()
            x,y,w,h=[q/1e6 for q in [bb.GetLeft(),bb.GetTop(),bb.GetWidth(),bb.GetHeight()]]
            c.rectangle(x,y,w,h)
            color('cedde4',.3)
            c.set_line_width(.045)
            c.stroke()
            key=ref[r].key.split('.')[1] if r in ref else r
            titles.append((key,x+w/2,y+h/2,min(.9,h*.6,w*1.45/len(key))))
        for a in f.Pads():
            item(a,pad=True)
    for x,y,d in holes:
        c.arc(x,y,d/2,0,math.tau)
        color('071621')
        c.fill()
    if grid:
        for axis in range(2):
            start,end=(x0,x1) if not axis else (y0,y1)
            for v in range(math.ceil(start/grid)*grid,math.ceil(end),grid):
                color('cddae6',.12 if v%5 else .3)
                c.set_line_width(.025)
                c.move_to(*(v,y0) if not axis else (x0,v))
                c.line_to(*(v,y1) if not axis else (x1,v))
                c.stroke()
                if v%5==0:
                    txt(str(v),v if not axis else x0+.7,y0+.65 if not axis else v,.8)
    for title in titles:
        txt(*title)
    s.write_to_png(str(target))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('view',nargs='?',default='leg')
    cli.add_argument('--layer',default='F.Cu')
    cli.add_argument('--box',type=float,nargs=4,default=[0,0,76,76])
    cli.add_argument('--width',type=int,default=1100)
    cli.add_argument('--quiet',action='store_true')
    cli.add_argument('--numbers',action='store_true')
    cli.add_argument('--grid',type=int,default=0)
    cli.add_argument('--nets',nargs='*')
    cli.add_argument('--target',type=Path,default=OUT/'inspection.png')
    a=cli.parse_args()
    folder=CAD if a.view=='board' else OUT/a.view
    render(folder/(BASE+'.kicad_pcb'),a.box,a.layer,a.target,a.width,not a.quiet,a.numbers,a.nets,a.grid)
