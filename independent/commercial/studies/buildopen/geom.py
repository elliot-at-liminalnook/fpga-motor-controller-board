"""Read each open board with KiCad's own Python module: size, layers, finest features, pads, leadless packages.
Works on copies in build/buildopen because KiCad writes rule files beside an Eagle board. Writes geom.json.
Usage (from independent/commercial): bin/light python3 -B -m studies.buildopen.geom"""
import json,pathlib,re,shutil,sys
HERE=pathlib.Path(__file__).resolve().parent; TOP=HERE.parents[1]; WORK=TOP/'build/buildopen'
HW=TOP/'vendor/moteus/hw'; R=TOP/'data/raw/buildopen/repos'
BOARDS={'moteus-c1':HW/'c1/moteus_c1.kicad_pcb','moteus-r5':HW/'r5/moteus_r5.kicad_pcb','moteus-x1':HW/'x1/moteus_x1.kicad_pcb',
 'moteus-n1':HW/'n1/moteus_n1.brd','moteus-r4.11':HW/'controller/r4.11/controller.brd',
 'VESC6-open':R/'VESC6_OPEN_HARDWARE/VESC6_OPEN_HARDWARE.kicad_pcb','CheapFOCer2':R/'Cheap-FOCer-2/source/Cheap FOCer 2 60mm.kicad_pcb',
 'VESC-4.12':R/'bldc-hardware/design/BLDC_4.kicad_pcb',
 'MiniCheetah-V4':R/'3phase_integrated/New Version/Cheetah Driver Integrated V4 connector/HKCV4.brd',
 'uOmodri':R/'open-motor-driver-initiative/hardware/udriver3/omodri_laas.kicad_pcb',
 'RoboMotor-GIM6010-V2':R/'RoboMotor/Hardware/RoboMotor-GIM6010-V2/RoboMotor-GIM6010-V2.kicad_pcb'}
LEADLESS=re.compile(r'QFN|BGA|DFN|SON|RTA|21-0|DRL|MXM|UMLP|LGA|SOP_ADV|TPCA|POWER_?SO8|PQFN',re.I)
def geom(path):
    import pcbnew
    mm=pcbnew.ToMM
    b=pcbnew.PCB_IO_MGR.Load(pcbnew.PCB_IO_MGR.EAGLE,str(path)) if path.suffix=='.brd' else pcbnew.LoadBoard(str(path))
    box=b.GetBoardEdgesBoundingBox(); out=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(out,True)
    items=list(b.GetTracks()); vias=[t for t in items if t.GetClass()=='PCB_VIA']; tracks=[t for t in items if t.GetClass()!='PCB_VIA']
    smd=tht=leadless=0; sides=set(); surface=[]
    for f in b.GetFootprints():
        s=[q for q in f.Pads() if q.GetAttribute()==pcbnew.PAD_ATTRIB_SMD and q.GetNumber()]
        t=[q for q in f.Pads() if q.GetAttribute()==pcbnew.PAD_ATTRIB_PTH and q.GetNumber()]
        name=str(f.GetFPID().GetLibItemName()); surface+=s
        if len(s)>1: smd+=len(s); sides.add(bool(f.IsFlipped()))
        if len(s)>1 and LEADLESS.search(name): leadless+=1
        if len(t)>1: tht+=len(t)
    inpad=sum(any(q.HitTest(v.GetPosition()) for q in surface) for v in vias)
    w,h=mm(box.GetWidth()),mm(box.GetHeight()); a=out.Area()/1e12
    return dict(source=str(path.relative_to(TOP) if TOP in path.parents else path.name),size_mm=[round(w,1),round(h,1)],
        area_cm2=round(a/100 if a>1 else w*h/100,1),layers=b.GetCopperLayerCount(),
        min_via_drill_mm=round(min(mm(v.GetDrillValue()) for v in vias),3),min_track_mm=round(min(mm(t.GetWidth()) for t in tracks),3),
        vias=len(vias),vias_in_smd_pads=inpad,smd_pads=smd,through_pads=tht,leadless=leadless,sides=len(sides))
def main():
    WORK.mkdir(parents=True,exist_ok=True); res={}
    for name,p in BOARDS.items():
        d=WORK/name; d.mkdir(exist_ok=True); q=d/p.name; shutil.copyfile(p,q)
        res[name]=geom(q); res[name]['source']=str(p.relative_to(TOP)); print(name,json.dumps(res[name]))
    (HERE/'geom.json').write_text(json.dumps(res,indent=1)+'\n')
if __name__=='__main__': main()
