"""Indexed top assembly and drill-location drawings. Local review only.

The board supplies the pad coordinates. Qualification supplies independently
sourced maximum body envelopes. Do not use a body centre for pick-and-place.
"""
import csv
import math
from pathlib import Path
import re
import subprocess

import cairo

WIDTH,HEIGHT=294.,242.
COLS,ROWS=4,4
DX,DY=WIDTH/COLS,HEIGHT/ROWS
SCALE=72./25.4
PAGE=(420.,297.)
INK='#142e46'
TEAL='#076761'
DARK='#0a534f'
LIGHT='#d9eeea'
GOLD='#efb345'
BROWN='#844c0d'
RED='#9d3024'
SLATE='#5c7080'
BLUE='#315d91'
PLAIN='#ffffff'
PALE='#edf2f6'


def sort_key(ref):
    m=re.fullmatch('([A-Z]+)([0-9]+)',ref)
    if not m:
        raise ValueError('Unrecognized reference '+ref)
    return m[1],int(m[2])


def index(r):
    i=int(r['x']//DX)
    j=int(r['y']//DY)
    if not 0<=i<COLS or not 0<=j<ROWS:
        raise ValueError('Reference outside outline')
    return chr(65+i)+str(j+1),j*COLS+i+2


def make_index(board,geometry):
    lookup={r['id']:r for r in geometry if r['kind'] in ('component','wire')}
    if set(lookup)!={k for k,v in board.items() if not k.startswith(('H','TP'))}:
        raise ValueError('Incomplete body-to-board relation')
    rows=[]
    for ref,p in sorted(board.items(),key=lambda x:sort_key(x[0])):
        if ref!=p['ref'] or p['side']!='top':
            raise ValueError('Assembly side or identifier changed')
        zone,page=index(p)
        g=lookup.get(ref)
        if g:
            if g['kind']=='component' and (p['mpn']!=g['mpn'] or str(p['dnp'])!=g['optional']):
                raise ValueError('Body identity changed at '+ref)
            x,y,w,h=(float(g[k]) for k in ('x','y','w','h'))
            typ='omit' if p['dnp'] else 'wire' if g['kind']=='wire' else 'fit'
        else:
            x,y=p['x'],p['y']
            w,h=p['pads'][0]['xywh'][2:]
            typ='mount' if ref.startswith('H') else 'test'
        if not all(math.isfinite(k) for k in (x,y,w,h)) or min(w,h)<=0:
            raise ValueError('Invalid geometry at '+ref)
        first=[q for q in p['pads'] if q['pin']=='1']
        if (typ=='mount' and first) or (typ!='mount' and len(first)!=1):
            raise ValueError('No unique pad 1 at '+ref)
        q=first[0] if first else {}
        rows.append(dict(ref=ref,zone=zone,page=page,action=typ,side=p['side'],
                         x_mm=p['x'],y_mm=p['y'],degrees=p['deg'],value=p['value'],
                         maker=p['maker'],code=p['mpn'],function=p['function'],footprint=p['footprint'],
                         pin1_x_mm=q.get('x',''),pin1_y_mm=q.get('y',''),pin1_net=q.get('net',''),
                         body_x_mm=x,body_y_mm=y,body_w_mm=w,body_h_mm=h))
    return rows


def paint(c,colour):
    c.set_source_rgb(*(int(colour[i:i+2],16)/255. for i in (1,3,5)))


def rect(c,x,y,w,h,fill=None,line=None,t=.2):
    c.rectangle(x,y,w,h)
    style(c,fill,line,t)


def style(c,fill,line,t):
    if fill:
        paint(c,fill)
        c.fill_preserve()
    if line:
        paint(c,line)
        c.set_line_width(t)
        c.stroke()
    else:
        c.new_path()


def dot(c,x,y,r,fill,line=None,t=.2):
    c.new_sub_path()
    c.arc(x,y,r,0,2*math.pi)
    style(c,fill,line,t)


def text(c,x,y,s,size=3.,colour=INK,bold=False,align=0.,max_w=None):
    s=str(s)
    c.select_font_face('Liberation Sans',cairo.FONT_SLANT_NORMAL,
        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    if max_w is not None:
        w=c.text_extents(s).width
        if w>max_w:
            c.set_font_size(size*max_w/w)
    ext=c.text_extents(s)
    c.move_to(x-ext.x_bearing-align*ext.width,y-ext.y_bearing-.5*ext.height)
    paint(c,colour)
    c.show_text(s)


def frame(c,rev,title,subtitle,n,total):
    c.set_matrix(cairo.Matrix(xx=SCALE,yy=SCALE))
    rect(c,0,0,*PAGE,PLAIN)
    rect(c,0,0,420,1.5,TEAL)
    text(c,14,10,title,6.2,INK,True)
    text(c,14,18,subtitle,3.35,SLATE)
    rect(c,321,6,85,12,'#fae5de')
    text(c,363.5,12,'ENGINEERING HOLD',4.3,RED,True,.5)
    rect(c,14,278,392,.32,'#9db3c3')
    text(c,14,286,'REV B   /   DUAL H     •     '+rev[:16]+'     •     TOP VIEW     •     mm',3.45,INK,True)
    text(c,211,286,'Local review only. Do not order, assemble or power.',3.35,RED,True,.5)
    text(c,406,286,f'{n:02d}   /   {total:02d}',3.45,INK,True,1.)


def tiny(r):
    """Show a larger key when the body leaves under 1.45 mm for the label."""
    return max(float(r['body_w_mm']),float(r['body_h_mm']))<1.45


def label_space(w,h,mark):
    """Return the offset and width in the reading direction, after rotation."""
    extent=w*.425
    size=min(1.2,.63*h)
    if mark is None:
        return 0.,extent*2,size
    x,y=mark
    if h>w:
        raise ValueError('Use label axes')
    # Keep the ink clear of a 0.16 mm dot plus its rim. Reserve 0.30 mm
    # from the dot centre. The character height stays within the font size.
    if abs(y)>=.30+size*.5 or abs(x)>=extent+.30:
        return 0.,extent*2,size
    inside=abs(x)-.30
    if inside+extent<=0:
        raise ValueError('No room for the reference and pin 1')
    offset=math.copysign((extent-inside)*.5,-x)
    return offset,inside+extent,size


def body(c,r,detail=False,active=True):
    role=r['action']
    x,y,w,h=(r['body_'+k+'_mm'] for k in 'xywh')
    a,b=x-w/2,y-h/2
    key=r['ref']
    large=key.startswith(('U','Q','J','L','Y','D'))
    edge,bg=({'omit':(RED,'#fff1ea'),'wire':(BROWN,'#fae5bd'),
        'mount':(INK,PLAIN),'test':(BROWN,'#fae5bd')}.get(role,
        (DARK,LIGHT) if large else (BLUE,'#e6eef9')))
    if not active:
        edge,bg='#a8b8c3','#f1f5f7'
    if role in ('mount','wire','test'):
        dot(c,x,y,w*.5,bg,edge,.065)
    else:
        rect(c,a,b,w,h,bg,edge,.06)
    if role=='omit':
        c.move_to(a,b)
        c.line_to(a+w,b+h)
        c.move_to(a+w,b)
        c.line_to(a,b+h)
        style(c,None,'#db8b7a',.07)
    mark=None
    if detail and role in ('fit','omit') and (large or key.startswith('C') and w*h>50.):
        dot(c,r['pin1_x_mm'],r['pin1_y_mm'],.16,RED,PLAIN,.035)
        mark=(r['pin1_x_mm']-x,r['pin1_y_mm']-y)
    if not detail:
        return
    c.save()
    c.translate(x,y)
    if h>w:
        c.rotate(-.5*math.pi)
        w,h=h,w
        if mark is not None:
            mark=(-mark[1],mark[0])
    # Body labels locate parts, they are never copper or silkscreen.
    offset,extent,size=label_space(w,h,mark)
    text(c,offset,0,key,size,edge,True,.5,extent)
    c.restore()


def overview(c,rows,rev):
    frame(c,rev,'Assembly guide  /  front','Choose a grid cell to see every reference. The index also lists pin 1 and the placement origin.',1,17)
    c.save()
    c.translate(20,29)
    rect(c,0,0,WIDTH,HEIGHT,'#fbfcfe',INK,.45)
    for r in rows:
        body(c,r)
    for j in range(ROWS):
        for i in range(COLS):
            c.set_dash([1.,1.])
            rect(c,i*DX,j*DY,DX,DY,None,SLATE,.2)
            c.set_dash([])
            rect(c,i*DX,j*DY,15.,5.4,INK)
            text(c,i*DX+7.5,j*DY+2.7,f'{chr(65+i)}{j+1}   p{j*4+i+2}',2.9,PLAIN,True,.5)
    c.restore()
    text(c,330,36,'Read the drawing',4.7,INK,True)
    for i,(col,label) in enumerate([(TEAL,'Larger devices'),(BLUE,'Other components'),
            (GOLD,'Wires and test pads'),(INK,'Mounting holes'),(RED,'Omit R2304')]):
        rect(c,330,44+9*i,5,5,col)
        text(c,339,46.5+9*i,label,3.5)
    lines=[
        ('Coordinates',['Top left is (0, 0).','X increases right.','Y increases down.','KiCad position files use','negative Y below zero.']),
        ('Pin 1',['Red dots identify pad 1 on','ICs, diodes, power switches,','connectors, inductors, the','clock and large capacitors.','Use the pin table for function.']),
        ('Scope',['Boxes show body envelopes.','Some exceed pad boundaries.','Inspect the sockets before','adding the separate module.','Check wire and rear clearance.'])]
    y=100.
    for heading,bodylines in lines:
        text(c,330,y,heading,4.35,INK,True)
        for j,s in enumerate(bodylines):
            text(c,330,y+9.+j*6.2,s,3.35,SLATE,max_w=75.)
        y+=56.
    c.show_page()

def bounds(rows,i,j):
    # Expand a detail page to include the complete bodies assigned to it.
    def span(r,axis,size):
        pos=r['body_'+axis+'_mm']
        half=r['body_'+size+'_mm']/2
        pin=r['pin1_'+axis+'_mm']
        return [pos-half,pos+half] if pin=='' else [pos-half,pos+half,pin]
    xs=[i*DX,(i+1)*DX]
    ys=[j*DY,(j+1)*DY]
    for r in rows:
        xs.extend(span(r,'x','w'))
        ys.extend(span(r,'y','h'))
    return min(xs)-1,min(ys)-1,max(xs)+1,max(ys)+1


def grid(c,rows,rev,i,j):
    n=j*COLS+i+2
    zone=chr(65+i)+str(j+1)
    chosen=[r for r in rows if r['page']==n]
    label=f'Cell {zone}  /  {len(chosen)} positions'
    frame(c,rev,label,'Dark labels belong to this cell. Pale parts are shown for context. Red dots mark selected pad 1 locations.',n,17)
    x1,y1,x2,y2=bounds(chosen,i,j)
    width,height=x2-x1,y2-y1
    mag=min(351./width,235./height)
    u=19+(351.-mag*width)*.5
    v=32+(235.-mag*height)*.5
    for x in range(math.ceil(x1/5)*5,math.ceil(x2),5):
        if 0<=x<=WIDTH:
            text(c,u+(x-x1)*mag,v-4,x,2.75,SLATE,align=.5)
            text(c,u+(x-x1)*mag,v+4+mag*height,x,2.75,SLATE,align=.5)
    for y in range(math.ceil(y1/5)*5,math.ceil(y2),5):
        if 0<=y<=HEIGHT:
            text(c,u-4,v+(y-y1)*mag,y,2.75,SLATE,align=1.)
    c.save()
    c.translate(u,v)
    c.scale(mag,mag)
    c.translate(-x1,-y1)
    c.rectangle(x1,y1,width,height)
    c.clip()
    rect(c,x1,y1,width,height,PALE)
    rect(c,0,0,WIDTH,HEIGHT,PLAIN,INK,.14)
    for x in range(0,295,5):
        rect(c,x-.01,0,.02,HEIGHT,'#d5e2ea')
    for y in range(0,243,5):
        rect(c,0,y-.01,WIDTH,.02,'#d5e2ea')
    rect(c,i*DX,j*DY,DX,DY,None,TEAL,.07)
    for r in rows:
        x,y,w,h=(r['body_'+k+'_mm'] for k in 'xywh')
        if x+w/2>=x1 and x-w/2<=x2 and y+h/2>=y1 and y-h/2<=y2:
            body(c,r,True,r['page']==n)
    c.restore()
    text(c,391,43,'Top view',3.35,INK,True,.5)
    for ix in range(COLS):
        for iy in range(ROWS):
            rect(c,377+7*ix,49+6*iy,6.6,5.6,TEAL if (ix,iy)==(i,j) else '#e5ecf3')
    text(c,391,80,'5 mm grid',3.,SLATE,align=.5)
    for t,kind in enumerate(['fit','omit','wire','test','mount']):
        count=sum(r['action']==kind for r in chosen)
        text(c,391,105+16*t,str(count),4.4,INK if count else SLATE,True,.5)
        word={'fit':'fitted','omit':'omitted','wire':'wire posts','test':'test pads','mount':'holes'}[kind]
        text(c,391,111+16*t,word,3.05,SLATE,align=.5)
    small=sorted((r for r in chosen if tiny(r)),key=lambda r:(r['y_mm'],r['x_mm']))
    if len(small)>9:
        raise ValueError('Revise small label key for cell '+zone)
    if small:
        rect(c,374,185,43,61,'#f0f6f8')
        text(c,395.5,190,'Small parts  /  mm',3.,INK,True,.5)
        for pos,label in [(381,'Ref'),(396,'X'),(409,'Y')]:
            text(c,pos,196,label,2.7,SLATE,True,.5)
        for z,r in enumerate(small):
            level=202+5*z
            text(c,381,level,r['ref'],2.7,INK,True,.5,12.)
            for pos,k in [(396,'x_mm'),(409,'y_mm')]:
                text(c,pos,level,format(r[k],'.3f').rstrip('0').rstrip('.'),2.7,INK,False,.5,12.)
    text(c,391,253,'See index',3.,INK,True,.5)
    text(c,391,259,'for centres',3.,SLATE,align=.5)
    c.show_page()


def mechanical(c,board,geoms,rev):
    frame(c,rev,'Mechanical outline  /  nominal locations',
          'Front view. Dashed areas show the proposed insulated contacts on the back. Use the drill files for every hole.',1,2)
    c.save()
    c.translate(21,28)
    rect(c,0,0,WIDTH,HEIGHT,'#f8fbfd',INK,.35)
    for b in geoms:
        if b['kind'] not in ('interface','module'):
            continue
        x,y,w,h=(float(b[k]) for k in ('x','y','w','h'))
        c.set_dash([1.4,1])
        rect(c,x-w/2,y-h/2,w,h,LIGHT if b['kind']=='interface' else '#d8e9fd',TEAL,.22)
        c.set_dash([])
        text(c,x,y,b['id'],3.,DARK,True,.5)
    for i in range(0,295,10):
        rect(c,i-.07,0,.14,2.3,INK)
        if i%50==0:
            text(c,i,5.2,i,2.8,SLATE,align=.5)
    for j in range(10,243,10):
        rect(c,0,j-.07,2.3,.14,INK)
        if j%50==0:
            text(c,5.5,j,j,2.8,SLATE,align=.5)
    holes=[r for r in board.values() if r['no_bom'] or r['mpn']=='WIRE_6MM2']
    for p in holes:
        x,y=p['x'],p['y']
        hole=p['pads'][0]['drill'][0]
        post=p['mpn']=='WIRE_6MM2'
        radius=hole/2.
        dot(c,x,y,radius,PLAIN,BROWN if post else INK,.25)
        dot(c,x,y,.18,INK)
    c.restore()
    text(c,329,34,'294 × 242 mm',4.9,INK,True)
    text(c,329,43,'1.60 mm study thickness',3.5,SLATE)
    y=57
    for title,lines in [
        ('Datum',['Top left (0, 0). X right, Y down.','16 chassis holes, Ø 3.2 mm.','4 module holes, Ø 1.7 mm.','All 20 are unplated.']),
        ('Hardware',['Limit chassis contact to Ø 6 mm.','Check rear lead and screw height.','Module hardware is separate.']),
        ('Wire connections',['14 plated wire holes, Ø 4.4 mm.','Confirm strand bundle, support','and joint process before release.']),
        ('Insulated contact',['Both rear areas are 218 × 32 mm.','Centres (173, 48) and (173, 194).','Rear copper can carry bus voltage.','Solder mask alone is insufficient.']),
        ('Process holds',['Confirm stack, bow, finish, hole','plating, allowances and panel.','Dimensions are nominal.'])]:
        text(c,329,y,title,4.15,INK,True)
        for idx,s in enumerate(lines):
            text(c,329,y+8+idx*5.8,s,3.35,SLATE,max_w=77.)
        y+=43
    c.show_page()
    frame(c,rev,'Mounting and wire coordinates','Read nominal millimetres from the top left. X increases right and Y increases down. No drill compensation is included.',2,2)
    specs=[('Unplated mounting holes',False,15.),('Plated wire holes',True,211.)]
    for title,wire,x in specs:
        text(c,x,36,title,5.2,INK,True)
        rect(c,x,44,186,8,INK)
        for offset,s in zip([4,33,66,99,134],['Reference','X (mm)','Y (mm)','Hole Ø (mm)','Role']):
            text(c,x+offset,48,s,3.35,PLAIN,True)
        selected=sorted([p for p in holes if (p['mpn']=='WIRE_6MM2')==wire],key=lambda p:sort_key(p['ref']))
        for i,p in enumerate(selected):
            y=57+i*10
            if i%2==0:
                rect(c,x,y-5,186,10,PALE)
            detail=p['pads'][0]['net'] if wire else 'Chassis' if p['value']=='M3' else 'Module'
            values=[p['ref'],f"{p['x']:.3f}",f"{p['y']:.3f}",f"{p['pads'][0]['drill'][0]:.2f}",detail]
            for off,s in zip([4,33,66,99,134],values):
                text(c,x+off,y,s,3.65,DARK if off==0 else INK,off==0)
    text(c,211,210,'Other holes',4.6,INK,True)
    for idx,s in enumerate(['The Ethernet jack has its own drilled contacts and locating pegs.',
                            'Use the plated and unplated drill maps for those holes and the vias.',
                            'Check mating access, the panel opening and socket retention.']):
        text(c,211,220+idx*7,s,3.6,SLATE)
    c.show_page()


def site_table(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def build(folder,board,geometry,rev):
    rows=make_index(board,geometry)
    site_table(folder/'index.csv',rows)
    for name in ['assembly','outline']:
        surf=cairo.PDFSurface(str(folder/(name+'.pdf')),*(q*SCALE for q in PAGE))
        surf.set_metadata(cairo.PDF_METADATA_TITLE,'Rev B dual H  /  '+name+'  /  ENGINEERING HOLD')
        c=cairo.Context(surf)
        opts=cairo.FontOptions()
        opts.set_hint_metrics(cairo.HINT_METRICS_OFF)
        opts.set_hint_style(cairo.HINT_STYLE_NONE)
        c.set_font_options(opts)
        if name=='assembly':
            overview(c,rows,rev)
            for j in range(ROWS):
                for i in range(COLS):
                    grid(c,rows,rev,i,j)
        else:
            mechanical(c,board,geometry,rev)
        surf.finish()


def check_pdf(path,count):
    info=subprocess.check_output(['pdfinfo',str(path)],text=True,timeout=60,env={'LC_ALL':'C'})
    m=re.search('^Pages: +([0-9]+)',info,re.M)
    if m is None or int(m[1])!=count:
        raise ValueError('Incorrect sheet count for '+path.name)
    return count
