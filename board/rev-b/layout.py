"""KiCad PCB primitives for RevB H. Millimetres on the component side, y increases down."""
from collections import Counter
from xml.etree import ElementTree as ET
import argparse
import json
import math
import subprocess

import pcbnew as k

from design import BASE,CAD,LIB,OUT,LEGS,circuit,table
import lands
import project
import schematic

TOP='F.Cu'
G1='In1.Cu'
P2='In2.Cu'
MID='In3.Cu'
G4='In4.Cu'
BOT='B.Cu'
LAYERS=[TOP,G1,P2,MID,G4,BOT]
W_LEG,H_LEG=76,76
BAY=60
MIDDLE=90
W=BAY+3*W_LEG+6
H=2*H_LEG+MIDDLE
MOUNTS=([(x,y) for x in (5,57,135,211,289) for y in (5,H-5)]+
        [(6,59),(6,H-59),(289,63),(289,H-63),(82,110.5),(207.5,153)])
COPPER=.035
DIELECTRIC=[.1,.4,.39,.4,.1]


def laminate(path):
    # pcbnew's Python API does not wrap BOARD_STACKUP. Use the KiCad data
    # format, then require read-back by pcbnew and the command-line checker.
    layers=['(layer "F.SilkS" (type "Top Silk Screen"))',
            '(layer "F.Paste" (type "Top Solder Paste"))',
            '(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))']
    assert math.isclose(len(LAYERS)*COPPER+sum(DIELECTRIC),1.6)
    for i,layer in enumerate(LAYERS):
        if i:
            kind='core' if i%2==0 else 'prepreg'
            layers.append(f'(layer "dielectric {i}" (type "{kind}") (thickness {DIELECTRIC[i-1]}) '
                          '(material "FR4") (epsilon_r 4.3) (loss_tangent 0.02))')
        layers.append(f'(layer "{layer}" (type "copper") (thickness {COPPER}))')
    layers+=['(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))',
             '(layer "B.Paste" (type "Bottom Solder Paste"))','(layer "B.SilkS" (type "Bottom Silk Screen"))',
             '(copper_finish "ENIG")','(dielectric_constraints no)']
    body=path.read_text().replace('(paper "A4")','(paper "A3")')
    assert '(stackup' not in body and body.count('(setup\n')==1
    path.write_text(body.replace('(setup\n','(setup\n\t\t(stackup\n\t\t\t'+'\n\t\t\t'.join(layers)+'\n\t\t)\n'))
    pcb=k.LoadBoard(str(path))
    assert pcb.GetCopperLayerCount()==len(LAYERS) and pcb.GetDesignSettings().m_HasStackup
    return pcb


def track_assignments(board):
    return {t.m_Uuid.AsString():t.GetNetname() for t in board.GetTracks()}


def check_track_assignments(before,pcb):
    after=track_assignments(pcb)
    changes=[(n,before.get(n),after.get(n)) for n in sorted(before.keys()|after.keys())
             if before.get(n)!=after.get(n)]
    if changes:
        wrong=set(n for n,_,_ in changes)
        pos=[xy(t.GetStart()) for t in pcb.GetTracks() if t.m_Uuid.AsString() in wrong]
        raise ValueError(f'PCB net rewrite on {len(changes)} tracks near {pos[:6]}: {changes[:4]}')

def mm(x):
    return round(x*1e6)


def pt(x,y):
    return k.VECTOR2I(mm(x),mm(y))


def xy(v):
    return v.x/1e6,v.y/1e6


def turn(x,y,degrees):
    return {0:(x,y),90:(y,-x),180:(-x,-y),270:(-y,x)}[degrees%360]


def rect(x,y,x2,y2):
    assert x<x2 and y<y2
    return [(x,y),(x2,y),(x2,y2),(x,y2)]


def bbox(fp):
    fp.BuildCourtyardCaches()
    b=fp.GetCourtyard(k.F_CrtYd).BBox()
    return tuple(x/1e6 for x in [b.GetLeft(),b.GetTop(),b.GetRight(),b.GetBottom()])


def new_board(w,h):
    k.KIID.SeedGenerator(251213)
    pcb=k.BOARD()
    pcb.SetCopperLayerCount(len(LAYERS))
    s=pcb.GetDesignSettings()
    s.SetBoardThickness(mm(1.6))
    for prop,rule in [
            ('MinClearance','min_clearance'),('MinConn','min_connection'),
            ('TrackMinWidth','min_track_width'),('ViasMinSize','min_via_diameter'),
            ('ViasMinAnnularWidth','min_via_annular_width'),('MinThroughDrill','min_through_hole_diameter'),
            ('HoleToHoleMin','min_hole_to_hole'),('CopperEdgeClearance','min_copper_edge_clearance'),
            ('HoleClearance','min_hole_clearance'),('SilkClearance','min_silk_clearance')]:
        setattr(s,'m_'+prop,mm(project.RULES[rule]))
    d=s.m_NetSettings.GetDefaultNetclass()
    d.SetClearance(mm(project.DEFAULT['clearance']))
    d.SetTrackWidth(mm(project.DEFAULT['track_width']))
    d.SetViaDiameter(mm(project.DEFAULT['via_diameter']))
    d.SetViaDrill(mm(project.DEFAULT['via_drill']))
    s.m_TentViasBack=True
    s.m_TentViasFront=True
    s.m_SolderMaskExpansion=mm(.025)
    s.m_SolderMaskMinWidth=mm(.075)
    edge=k.PCB_SHAPE(pcb)
    edge.SetShape(k.SHAPE_T_RECT)
    edge.SetStart(pt(0,0))
    edge.SetEnd(pt(w,h))
    edge.SetLayer(k.Edge_Cuts)
    edge.SetWidth(mm(.1))
    pcb.Add(edge)
    return pcb


class Layout:
    def __init__(self,w=W,h=H):
        self.w,self.h=w,h
        self.c=circuit()
        xml=OUT/'electrical/netlist.xml'
        schematic.readback(self.c,xml)
        root=ET.parse(xml).getroot()
        self.paths={}
        for el in root.findall('./components/comp'):
            s=el.find('sheetpath')
            self.paths[el.get('ref')]=(s.get('names'),s.get('tstamps')+el.findtext('tstamps'))
        self.pins={}
        self.pcb=new_board(w,h)
        for n in root.findall('./nets/net'):
            name=n.get('name')
            self.pcb.Add(k.NETINFO_ITEM(self.pcb,name))
            for node in n.findall('node'):
                self.pins[node.get('ref'),node.get('pin')]=(name,node.get('pintype'),node.get('pinfunction'))
        self.placed={}
        self.mounts={}
        self.courts={}
        self.entries={}

    def net(self,n):
        obj=self.pcb.FindNet(n)
        assert obj is not None,'unknown PCB net '+n
        return obj

    def land(self,ref,value,fpname,x,y,angle):
        lib,name=fpname.split(':')
        root=CAD if lib==LIB else lands.SYS
        fp=k.FootprintLoad(str(root/(lib+'.pretty')),name)
        assert fp,fpname
        fp.SetFPID(k.LIB_ID(lib,name))
        fp.SetReference(ref)
        fp.SetValue(value)
        self.pcb.Add(fp)
        fp.SetPosition(pt(x,y))
        fp.SetOrientationDegrees(angle%360)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        return fp

    def place(self,key,x,y,angle=0):
        assert key not in self.placed,key
        p=self.c.parts[key]
        fp=self.land(p.ref,p.value,p.fp,x,y,angle)
        sheet,path=self.paths[p.ref]
        fp.SetPath(k.KIID_PATH(path))
        fp.SetSheetname(sheet)
        fp.SetSheetfile(sheet.strip('/')+'.kicad_sch')
        fp.SetDNP(p.dnp)
        fp.SetExcludedFromBOM(False)
        for name,text in [('MPN',p.mpn),('Function',key),('Manufacturer',p.maker),('Source',p.source)]:
            if fp.HasField(name):
                fp.GetField(name).SetText(text)
            else:
                field=k.PCB_FIELD(fp,k.FIELD_T_USER,name)
                field.SetText(text)
                field.SetVisible(False)
                field.SetLayer(k.F_Fab)
                fp.Add(field)
        seen=set()
        for a in fp.Pads():
            n=a.GetNumber()
            if not n:
                continue
            seen.add(n)
            net,mode,func=self.pins[p.ref,n]
            a.SetNet(self.net(net))
            a.SetPinFunction(p.pins[n].name)
            a.SetPinType(mode)
        assert seen==p.pins.keys(),(key,seen^p.pins.keys())
        self.placed[key]=fp
        self.courts[key]=bbox(fp)
        return fp

    def holes(self,points,small=False):
        for x,y in points:
            ref=f'H{len(self.mounts)+1}'
            name='RevBH:Primer_1.7' if small else 'MountingHole:MountingHole_3.2mm_M3'
            fp=self.land(ref,'1.7mm' if small else 'M3',name,x,y,0)
            fp.SetBoardOnly(True)
            fp.SetExcludedFromBOM(True)
            fp.SetExcludedFromPosFiles(True)
            self.mounts[ref]=fp
            self.courts[ref]=bbox(fp)
            if not small:
                self.bearing(x,y)

    def bearing(self,x,y):
        """Reserve both faces for a 6 mm maximum contact, plus tolerances."""
        area=k.ZONE(self.pcb)
        ls=k.LSET()
        for lid in (k.F_Cu,k.B_Cu):
            ls.AddLayer(lid)
        area.SetLayerSet(ls)
        area.SetIsRuleArea(True)
        area.SetDoNotAllowTracks(True)
        area.SetDoNotAllowVias(True)
        area.SetDoNotAllowZoneFills(True)
        # Keep the non-plated hole footprint itself legal. The surface
        # clearance check measures all metal, including other footprints.
        area.SetDoNotAllowPads(False)
        area.SetDoNotAllowFootprints(False)
        poly=area.Outline()
        poly.NewOutline()
        for i in range(48):
            angle=i*math.tau/48
            poly.Append(mm(x+3.65*math.cos(angle)),mm(y+3.65*math.sin(angle)))
        self.pcb.Add(area)

    def pad(self,key,pad=1):
        a=self.placed[key].FindPadByNumber(str(pad))
        if not a:
            raise KeyError((key,pad))
        return a

    def track(self,net,points,width=.2,layer=TOP):
        for p,q in zip(points,points[1:]):
            if math.dist(p,q)<1e-6:
                continue
            s=k.PCB_TRACK(self.pcb)
            s.SetStart(pt(*p))
            s.SetEnd(pt(*q))
            s.SetWidth(mm(width))
            s.SetLayer(self.pcb.GetLayerID(layer))
            s.SetNet(self.net(net))
            self.pcb.Add(s)

    def via(self,net,x,y,size=.6,drill=.3):
        v=k.PCB_VIA(self.pcb)
        v.SetPosition(pt(x,y))
        v.SetViaType(k.VIATYPE_THROUGH)
        v.SetLayerPair(k.F_Cu,k.B_Cu)
        v.SetWidth(k.F_Cu,mm(size))
        v.SetDrill(mm(drill))
        v.SetNet(self.net(net))
        self.pcb.Add(v)
        return v

    def zone(self,net,layers,outline,priority=1,clearance=.2,minimum=.2):
        z=k.ZONE(self.pcb)
        ls=k.LSET()
        for layer in ([layers] if isinstance(layers,str) else layers):
            ls.AddLayer(self.pcb.GetLayerID(layer))
        z.SetLayerSet(ls)
        z.SetNet(self.net(net))
        poly=z.Outline()
        poly.NewOutline()
        for x,y in outline:
            poly.Append(mm(x),mm(y))
        z.SetAssignedPriority(priority)
        z.SetPadConnection(k.ZONE_CONNECTION_FULL)
        z.SetMinThickness(mm(minimum))
        z.SetLocalClearance(mm(clearance))
        z.SetIslandRemovalMode(k.ISLAND_REMOVAL_MODE_ALWAYS)
        self.pcb.Add(z)
        return z

    def output(self,folder,final=False,fill=False):
        if folder!=CAD:
            folder.mkdir(parents=True,exist_ok=True)
            project.save(folder)
            lands.write(self.c,folder)
        path=folder/(BASE+'.kicad_pcb')
        self.pcb.SetFileName(str(path))
        if final:
            assert self.placed.keys()==self.c.parts.keys(),self.c.parts.keys()-self.placed.keys()
        assignments=track_assignments(self.pcb)
        k.SaveBoard(str(path),self.pcb)
        loaded=laminate(path)
        check_track_assignments(assignments,loaded)
        if fill:
            # The CLI loads the local netclasses and clearance rules before
            # the fill. A standalone BOARD() does not inherit a project.
            drc(path,refill=True,save=True,show=0)
            check_track_assignments(assignments,k.LoadBoard(str(path)))
        out=OUT/('physical' if folder==CAD else folder.name)
        table(out/'placement.csv','Function Reference X_mm Y_mm Degrees',
              [(key,fp.GetReference(),*xy(fp.GetPosition()),fp.GetOrientationDegrees())
               for key,fp in (self.placed|self.mounts).items()])
        print(f'Placed {len(self.placed)} parts, {len(self.mounts)} mounting holes. {len(self.pcb.Zones())} zones.',flush=True)
        return path


class Cell:
    """Use the same coordinates on rotated, repeated sections."""
    def __init__(self,layout,name,x=0,y=0,angle=0):
        self.l=layout
        self.name=name
        self.x,self.y=x,y
        self.angle=angle

    def key(self,tag):
        return self.name+'.'+tag

    def coord(self,x,y):
        dx,dy=turn(x,y,self.angle)
        return round(self.x+dx,6),round(self.y+dy,6)

    def part(self,tag,x,y,angle=0):
        return self.l.place(self.key(tag),*self.coord(x,y),self.angle+angle)

    def pin(self,tag,n=1):
        x,y=xy(self.l.pad(self.key(tag),n).GetPosition())
        return tuple(round(t,6) for t in turn(x-self.x,y-self.y,-self.angle))

    def signal(self,tag,n=1):
        return self.l.pad(self.key(tag),n).GetNetname()

    def net(self,n):
        return self.name+'_'+n[1:] if n.startswith('.') else n

    def point(self,p):
        if isinstance(p,str):
            tag,_,s=p.partition(':')
            return self.pin(tag,s or 1)
        return p

    def track(self,net,points,width=.2,layer=TOP):
        name=self.net(net)
        for p in points:
            if isinstance(p,str):
                tag,_,s=p.partition(':')
                assert self.signal(tag,s or 1)==name,(self.name,tag,s,name,self.signal(tag,s or 1))
        self.l.track(name,[self.coord(*self.point(p)) for p in points],width,layer)

    def via(self,net,x,y,size=.6,drill=.3):
        return self.l.via(self.net(net),*self.coord(x,y),size,drill)

    def zone(self,net,layers,outline,*args,**kwargs):
        return self.l.zone(self.net(net),layers,[self.coord(*p) for p in outline],*args,**kwargs)


def drc(path,parity=False,refill=False,show=8,save=False):
    out=(OUT/'physical' if path.parent==CAD else path.parent)/'drc.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    cmd=['kicad-cli','pcb','drc','--format','json','--severity-all','--all-track-errors','-o',str(out)]
    if parity:
        cmd+=['--schematic-parity']
    if refill:
        cmd+=['--refill-zones']
    if save:
        assert refill
        cmd+=['--save-board']
    run=subprocess.run(cmd+[str(path)],capture_output=True,text=True)
    for ln in run.stderr.splitlines():
        if 'Debug: Adding duplicate image handler' not in ln:
            print(ln)
    run.check_returncode()
    report=json.loads(out.read_text())
    for key in ('violations','unconnected_items','schematic_parity'):
        issues=report.get(key,[])
        if not parity and key=='schematic_parity':
            continue
        print(key,len(issues),dict(Counter(a['type'] for a in issues)))
        for v in issues[:show if key!='unconnected_items' else 0]:
            print(v['description'],' / '.join(i['description'] for i in v['items']))
    return report


def leg_cells(b):
    for i,name in enumerate(LEGS):
        if i<3:
            yield Cell(b,name,BAY+i*W_LEG,0)
        else:
            yield Cell(b,name,BAY+(6-i)*W_LEG,H,180)


def place(b,partial=False):
    from place_leg import position
    cells=[Cell(b,'AU')] if partial else list(leg_cells(b))
    for cell in cells:
        position(cell)
    if not partial:
        import place_supply,place_control,place_ports
        place_supply.position(b)
        place_control.position(b)
        place_ports.position(b)
        b.holes(MOUNTS)
        assert b.placed.keys()==b.c.parts.keys(),b.c.parts.keys()-b.placed.keys()
    return cells


def power_sections(b,cells,partial=False):
    import copper
    import leg_routes
    copper.main_planes(b,partial)
    for cell in cells:
        leg_routes.critical(cell)
        leg_routes.apply(cell)


def peripherals(b):
    import sockets,ethernet,cable
    sockets.apply(b)
    ethernet.apply(b)
    cable.apply(b)


def sensors(b):
    import encoders,logic_copper
    encoders.apply(b,5)
    logic_copper.jtag(Cell(b,'JTAG'))
    logic_copper.clock(Cell(b,'CLK'))


STAGES=('place','bridge','leg','legs','power','network','sensors','controls','routed')


def populate(b,stage,partial=False,*,parallel_link=True):
    cells=place(b,partial)
    if stage in STAGES[3:]:
        power_sections(b,cells,partial)
    if stage in STAGES[4:]:
        assert not partial
        import power_copper
        power_copper.apply(b)
    if stage in STAGES[5:]:
        peripherals(b)
    if stage in STAGES[6:]:
        sensors(b)
    if stage in STAGES[7:]:
        import logic_copper
        logic_copper.controls(b,6)
    if stage in STAGES[8:]:
        import backbone
        backbone.join(b)
        if parallel_link:
            import link_paths
            link_paths.reinforce(b)
        import legend
        legend.apply(b)
    return cells


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--leg',action='store_true')
    cli.add_argument('--stage',default='place',choices=STAGES)
    cli.add_argument('--fill',action='store_true')
    cli.add_argument('--retain',action='store_true')
    args=cli.parse_args()
    b=Layout(W_LEG,H_LEG) if args.leg else Layout()
    cells=populate(b,args.stage,args.leg)
    if args.stage in ('bridge','leg'):
        import copper
        copper.main_planes(b,args.leg)
        for cell in cells:
            copper.bridge(cell)
            if args.stage=="leg":
                for side in "HL":
                    copper.driver(cell,side)
                copper.bias(cell)
                copper.receiver(cell)
                copper.rails(cell)
    if args.retain:
        assert not args.leg
    path=b.output(CAD if args.retain else OUT/('leg' if args.leg else 'board'),final=args.retain)
    expected=track_assignments(b.pcb)
    report=drc(path,parity=args.retain,refill=args.fill,save=args.fill)
    check_track_assignments(expected,k.LoadBoard(str(path)))
    if args.stage in STAGES[8:]:
        assert args.fill
        assert not any(report.get(key) for key in ('violations','schematic_parity','unconnected_items'))
