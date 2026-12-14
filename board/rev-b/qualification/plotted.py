"""Measure actual fabrication artwork in the manufacturing review package."""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys
import tempfile

from cam_dimensions import FORMATS,plot,component_flashes,drills,component_holes
from inventory import table,write,BASE
from part_evidence import (BOARD,DESIGN,OUT,HERE,ROOT,assembly,read,need,digest,sets,rows,verify_sha,grouped)


def location(archive):
    return OUT/('dimensions-'+digest(archive)[:12])


def project(folder):
    # The closing comparison is tied to these explicit source settings.
    source=folder/'source'
    cfg=next(source.rglob(BASE+'.kicad_pro'))
    doc=read(cfg)
    pcb=next(source.rglob(BOARD.name))
    need(digest(pcb)==digest(BOARD),'Wrong artwork board')
    thickness=re.findall(r'\(solder_mask_min_width ([0-9.]+)\)',pcb.read_text())
    need(len(thickness)==1 and float(thickness[0])==.075,'Mask design rule changed')
    need(doc['board']['design_settings']['rules']['max_error']==.005,'Curve resolution changed')
    return float(thickness[0])


def read_plots(board,folder):
    from mask_plot import compare
    from socket_plot import Window
    import legend_plot
    web=project(folder)
    sockets=Window()
    from shield_plot import ShieldPlot
    shield=ShieldPlot()
    from ethernet_plot import Plot
    ethernet=Plot()
    def top(*args):
        sockets.add(*args)
        ethernet.top.add(*args)
        shield.metal['F'].add(*args)
    callbacks={'F_Cu':top,'B_Cu':shield.metal['B'].add}
    flashes=[]
    windows=[]
    drills_found=[]
    files={}
    for layer in FORMATS:
        path=folder/'fabrication'/f'{BASE}-{layer}.gbr'
        files[path.name]=digest(path)
        f,c=plot(path.read_text().splitlines(),layer,record=callbacks.get(layer))
        if layer=='F_Mask':
            ethernet.masks(c)
        if layer=='F_Paste':
            ethernet.print_layer(f)
        if layer.endswith('Mask'):
            windows.extend(compare(board,layer,c,web))
            shield.record(layer,c)
        else:
            flashes.extend(component_flashes(board,layer,f))
    for kind in ('PTH','NPTH'):
        path=folder/'fabrication'/f'{BASE}-{kind}.drl'
        files[path.name]=digest(path)
        drills_found.extend(drills(path.read_text().splitlines(),kind=='PTH',record=ethernet.drill))
    holes=component_holes(board,drills_found)
    silk=folder/'fabrication'/f'{BASE}-F_Silkscreen.gbr'
    files[silk.name]=digest(silk)
    legends=legend_plot.check(board,next((folder/'source').rglob(BOARD.name)),silk)
    contacts=sockets.check(board,rows(OUT/'live'/'socket-pattern.csv'))
    from lead_plot import inspect as landing
    contacts_replayed=list(landing(board,flashes,windows,rows(OUT/'live/lead-worst.csv')))
    protect=shield.verify(rows(OUT/'live'/'shield-layers.csv'))
    return {'plotted-leads':contacts_replayed,'plotted-ethernet':ethernet.verify(board),'plotted-shield':protect,'plotted-pads':flashes,'plotted-mask':windows,'plotted-holes':holes,'plotted-sockets':contacts,'plotted-legend':legends},files


def overview(tables):
    flashes,windows,holes=[tables['plotted-'+t] for t in ('pads','mask','holes')]
    sockets=tables['plotted-sockets']
    need(len(sockets)==120 and all(str(r['conflict'])=='False' for r in sockets),'DF40 in plot')
    legend=tables['plotted-legend']
    shield=tables['plotted-shield']
    need([r['layer'] for r in shield]==['F.Cu','B.Cu'] and
         all(abs(float(r['change_um']))<=10.01 and float(r['mask_distance_mm'])>0. for r in shield),
         'Missing or incorrect shield artwork')
    from ethernet_plot import reconcile
    ethernet=reconcile(tables['plotted-ethernet'],rows(OUT/'live/ethernet-lands.csv'))
    from lead_plot import summarize
    return dict(lead_positions=summarize(tables['plotted-leads']),
                ethernet_ground_percent={r['package']+' '+r['layer']:float(r['common_pct']) for r in ethernet},
                shield_gap_mm=min(float(r['plot_gap_mm']) for r in shield),
                shield_max_change_um=max(abs(float(r['change_um'])) for r in shield),legend=Counter(r['kind'] for r in legend),
                label_strokes=sum(int(r['strokes']) for r in legend if r['kind']=='label'),
                DF40_minimum_um=min(1000.*float(r['clearance_mm']) for r in sockets),
                DF40_max_delta_um=max(float(r['delta_um']) for r in sockets),
                flashes=Counter(r['layer'] for r in flashes),
                openings=Counter(r['layer'] for r in windows),
                holes=Counter('PTH' if str(r['plated'])=='True' else 'NPTH' for r in holes),
                max_flash_difference_um=max(float(r['difference_um']) for r in flashes),
                max_contour_um=max(float(r['distance_um']) for r in windows),
                max_after_closing_um=max(float(r['closed_um']) for r in windows),
                max_edge_um=max(float(r['edge_um']) for r in windows),
                smallest_web_mm=min(float(r['web_mm']) for r in windows),
                checked_refs=len(set(r['ref'] for r in windows)))


def provenance():
    names=['plotted','inventory','cam_dimensions','mask_plot','part_evidence','socket_pattern','socket_plot','legend_plot','shield_contact','shield_plot','ethernet_art','ethernet_lands','ethernet_plot','lead_plot','lead_pose','lead_position','adjacent_review','adjacent_pose','alignment','ti']
    files=[HERE/(s+'.py') for s in names]+[DESIGN/'manufacturing/cam.py',BOARD.with_suffix('.kicad_pro')]
    files.extend(OUT/'live'/name for name in ('socket-pattern.csv','socket-pattern.json','shield-layers.csv','shield.json','ethernet-lands.json','ethernet-lands.csv','lead-worst.csv','lead-poses.json'))
    return {str(k.relative_to(ROOT)):digest(k) for k in files}


def run(archive):
    import shapely
    sys.path.insert(0,str(DESIGN/'manufacturing'))
    import cam
    base,rec,info=assembly(archive)
    board=read(base/'board.json')
    inputs=provenance()
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        folder=Path(tmp)/'unpacked'
        cam.unpack(archive,folder)
        tables,sources=read_plots(board,folder)
    target=location(archive)
    target.mkdir(exist_ok=True)
    files={}
    for k,v in tables.items():
        path=target/(k+'.csv')
        table(path,v)
        files[path.name]=digest(path)
    need(inputs==provenance() and info['archive_sha256']==digest(archive),'Inputs changed')
    result=dict(pcb=rec['board_sha256'],archive_sha256=info['archive_sha256'],
                source_sha256=digest(base/'board.json'),inputs=inputs,plots=sources,
                shapely=shapely.__version__,geos=shapely.geos_version_string,
                measurements=overview(tables),files=files)
    write(target/'dimensions.json',result)
    print('Review artwork, hold remains',result['measurements'])
    return result


def inspect(e,archive):
    e.art={}
    e.shapes={}
    e.plot_paths=[]
    e.legend={}
    e.narrow={}
    if archive is None:
        return
    dest=location(archive)
    summary=dest/'dimensions.json'
    seal=read(summary)
    need(seal['pcb']==e.rev and seal['archive_sha256']==digest(archive)
         and seal['source_sha256']==digest(e.base/'board.json')
         and seal['inputs']==provenance(),'Stale artwork measurement')
    required={'plotted-'+k+'.csv' for k in ('pads','mask','holes','sockets','legend','shield','ethernet','leads')}
    sets(required,seal['files'],'Measured files')
    result={}
    for name,h in seal['files'].items():
        path=dest/name
        verify_sha(path,h)
        result[path.stem]=rows(path)
    need(overview(result)==seal['measurements'],'Plot count readback')
    e.legend=grouped(result['plotted-legend'],'ref')
    e.shield_plot=result['plotted-shield']
    e.ethernet_plot=result['plotted-ethernet']
    from lead_plot import by_ref,inspect as landing
    compare=landing(e.board,result['plotted-pads'],result['plotted-mask'],rows(OUT/'live/lead-worst.csv'))
    for tested,old in zip(compare,result['plotted-leads'],strict=True):
        need({k:str(v) for k,v in tested.items()}==old,'Exported position replay mismatch')
    e.narrow=by_ref(result['plotted-leads'])
    positions=grouped(result['plotted-mask'],'ref')
    sets(e.board,positions,'Plotted mask references')
    pads=grouped(result['plotted-pads'],'ref')
    holes=grouped(result['plotted-holes'],'ref')
    for ref,p in e.board.items():
        counts=Counter(r['layer'] for r in pads.get(ref,[]))
        need(counts['F_Cu']==sum(bool(t['pin']) for t in p['pads']),'Land count '+ref)
        need(counts['F_Paste']==len(e.apertures.get(ref,[])),'Printed count '+ref)
        need(len(holes.get(ref,[]))==sum(t['drill'][0]>0. for t in p['pads']),'Hole count '+ref)
        windows=positions[ref]
        need(sum(len(r['ordinals'].split()) for r in windows)==sum(
             ('F.Mask' in t['layers'])+('B.Mask' in t['layers']) for t in p['pads']),'Mask count '+ref)
        # Draw only the front-side plot, in actual board orientation.
        visible=[[v['layer'],v['pin'],v['net'],*[float(v[k]) for k in
                  ('x_mm','y_mm','w_mm','h_mm','radius_mm')]]
                 for v in pads.get(ref,[]) if v['layer'].startswith('F_')]
        opened=[v['outline_mm'] for v in windows if v['layer']=='F_Mask']
        drilled=[[float(v[k]) for k in ('x_mm','y_mm','hole_mm')] for v in holes.get(ref,[])]
        body=e.bodies.get(ref,{})
        box=[float(body[k]) for k in ('x','y','w','h','dz')] if body else []
        e.shapes[ref]=dict(pads=visible,mask=opened,holes=drilled,body=box)
        e.art[ref]=dict(pads=counts['F_Cu'],paste=counts['F_Paste'],openings=len(windows),
            nearest_mm=min(float(q['web_mm']) for q in windows),
            worst_um=max(float(q['closed_um']) for q in windows))
    e.plot_paths=[summary]+[dest/k for k in sorted(required)]
    e.more.update({str(p.relative_to(ROOT)):digest(p) for p in e.plot_paths})


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--archive',required=True,type=Path)
    run(parser.parse_args().archive)
