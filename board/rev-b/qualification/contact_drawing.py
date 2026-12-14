"""Plot derived projections, including the cutout in the older strip assumption."""
from xml.etree import ElementTree as ET


def points(poly):
    return ' '.join(f'{a:.5f},{b:.5f}' for a,b in poly.exterior.coords)


def draw(dest,regions,layers,metal,summary,lead,rev):
    from shapely.affinity import translate
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',viewBox='0 0 1160 710',
                    width='1160',height='710',role='img')
    def add(tag,parent=root,**attributes):
        return ET.SubElement(parent,tag,{k.replace('_','-'):str(v) for k,v in attributes.items()})
    add('title').text='Switch solder placement with supplier model aligned to the board'
    add('desc').text='Left panel shows 50 openings over gate, source and drain. Right panel magnifies the contact recess.'
    def label(x,y,text,size=16,color='#132c36',weight=400):
        add('text',x=x,y=y,font_family='DejaVu Sans, sans-serif',font_size=size,font_weight=weight,fill=color).text=text
    add('rect',x=0,y=0,width=1160,height=710,fill='#f6f7f4')
    label(34,38,'Where solder paste meets the power switch',26,weight=700)
    label(34,66,'Infineon IPT067N20NM6ATMA1   /   top view through the package   /   KiCad 0°   /   PCB '+rev[:8],15)
    for x,w in [(32,622),(670,458)]:
        add('rect',x=x,y=90,width=w,height=536,rx=10,fill='white',stroke='#d4dfe2')
    ink='#18333f'
    teal='#08756f'
    orange='#b25316'
    metal_color='#a2d9d3'
    label(53,124,'One of 16 identical patterns',18,weight=700)
    def layer(group,bodies,fill,stroke,thick):
        for g in bodies:
            add('polygon',group,points=points(g.simplify(.001)),fill=fill,stroke=stroke,stroke_width=thick)
    panel=add('g',transform='translate(343,370) scale(42)')
    layer(panel,regions.values(),'#edf2f2','#91a7b0',.023)
    layer(panel,metal.values(),metal_color,teal,.024)
    for entries in layers.values():
        for x,y,w,h,g in entries:
            if w==h:
                add('circle',panel,cx=x,cy=y,r=w/2,fill='#ffcd8e',fill_opacity=.36,stroke=orange,stroke_width=.034)
            else:
                add('rect',panel,x=x-w/2,y=y-h/2,width=w,height=h,
                    fill='#ffcd8e',fill_opacity=.36,stroke=orange,stroke_width=.034)
    label(45,198,'1',15,ink,700)
    label(45,552,'8',15,ink,700)
    label(86,606,'Gate + seven source leads',14)
    label(377,606,'42 drain openings',14)
    label(693,124,'Pin 1 has a recess at the tip',18,weight=700)
    zoom=add('g',transform='translate(742,245) scale(176)')
    # Local x points from the tip back towards the plastic housing.
    origin=-metal['gate'].bounds[0]
    layer(zoom,[translate(metal['gate'],origin,4.2)],metal_color,teal,.008)
    add('rect',zoom,x=0,y=-.21,width=1.,height=.42,fill='none',stroke='#9e3046',
        stroke_dasharray='.032 .02',stroke_width=.011)
    add('rect',zoom,x=.33,y=-.21,width=.67,height=.42,fill=teal,fill_opacity=.61,
        stroke=teal,stroke_width=.01)
    label(692,350,'The dashed strip counted empty space.',16,'#9e3046',700)
    label(692,377,f"The recess cuts out {lead['old_outside_mm2']:.4f} mm² of 0.4200 mm².",15)
    label(692,402,'The darker block starts 0.33 mm from the tip.',15)
    add('path',d='M692 431 H1107',stroke='#ccd7d9')
    label(692,465,'Drain at the mounting plane',18,weight=700)
    for y,(desc,val) in enumerate([('Flat metal',summary['floor_mm2']),
                                   ('Printed area',summary['aperture_mm2']),
                                   ('Direct overlap',summary['projected_mm2'])]):
        label(692,500+y*32,desc,16)
        label(969,500+y*32,f'{val:.2f} mm²',16,ink,700)
    label(692,601,'No allowance for solder flow or voids.',14)
    for x,c,text in [(35,'#91a7b0','Mask opening'),(249,teal,'Lowest metal'),(454,orange,'Stencil outline')]:
        add('rect',x=x,y=652,width=18,height=12,rx=2,fill=c)
        label(x+26,664,text,15)
    label(755,664,'Nominal dimensions   /   Engineering hold',15,'#76400f',700)
    ET.ElementTree(root).write(dest,encoding='utf-8',xml_declaration=True)
