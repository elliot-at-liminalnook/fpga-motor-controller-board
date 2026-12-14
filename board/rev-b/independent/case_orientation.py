"""Winding, pin order, dimensions, assembly openings and the module mounting pose."""
from collections import Counter
import math
import json
from provenance import DESIGN, HERE, PCB, read
from isolate import launch
from drawings import TWO_PADS,TWO_ROWS

CACHE=DESIGN.parents[1]/'docs'/'datasheets'
SIPEED=CACHE/'sipeed_tang_primer_25k'/'footprint.kicad_pcb'
METHOD=('KiCad Chirality, Keith and Rune Lynx Claude. Original parser, winding and row checks. '
    'For a row, pass each actual pad to check_row as a local position. Independent pad and '
    'stencil calculations use the manufacturer drawings in ORIENTATION.md. PCB mounting '
    'coordinates verified separately through pcbnew against Sipeed. Dimensions in mm. '
    'No physical fit or solderability claim.')


def inputs():
    docs={p[-1].split(':')[0] for p in (*TWO_PADS.values(),*TWO_ROWS.values())}
    docs.update(('ads7038','revb/kemet-c1010','revb/dp83825i','revb/IPT067N20NM6-cn','revb/HSOF8-1','vishay_v10p10',
                 'jst_gh','hirose_df40','revb/sit1602B','sipeed_tang_primer_25k/som_52300_dimension',
                 'onsemi_bzx84c','revb/nex-bat54h','revb/W7499010121A-drawing','lm5164'))
    return [HERE/'drawings.py',HERE/'orientation_run.py',HERE/'transistor_pdf.py',SIPEED,*[CACHE/(n+'.pdf') for n in sorted(docs)],
            *sorted((PCB.parent/'RevBH.pretty').glob('*.kicad_mod'))]


def compare_socket(actual,reference,centers):
    required={(k,str(n)) for k in ('J1','J2') for n in range(1,61)}
    if set(actual)!=required or set(reference)!=required:
        raise ValueError('Require all 120 mating positions')
    def centered(data):
        cx,cy=(sum(v[j] for v in data.values())/len(data) for j in range(2))
        return (cx,cy),{k:(x-cx,y-cy) for k,(x,y) in data.items()}
    center,a=centered(actual)
    _,b=centered(reference)
    errors={k:math.dist(a[k],b[k]) for k in required}
    if len(centers)!=4:
        raise ValueError('Require all four module holes')
    offsets=sorted((x-center[0],y-center[1]) for x,y in centers)
    expected=[(u,v) for u in (-9.525,9.525) for v in (-6.985,6.985)]
    holes=max(math.dist(u,v) for u,v in zip(offsets,expected,strict=True))
    return dict(worst_alignment_mm=max(errors.values()),hole_error_mm=holes,
                accepted=max(errors.values())<=.02 and holes<=.001,
                center_mm=center)


def sockets():
    import pcbnew as k
    def mm(where):
        return tuple(u*1.e-6 for u in where)
    def read_file(path,mounted):
        pcb=k.LoadBoard(str(path))
        pos={}
        centers=[]
        for f in pcb.GetFootprints():
            key=f.GetReference()
            if mounted:
                if f.GetFPIDAsString().endswith('Primer_1.7'):
                    centers.append(mm(f.GetPosition()))
                if not f.HasField('Function'):
                    continue
                name=f.GetField('Function').GetText()
                if name not in ('SOM.J1','SOM.J2'):
                    continue
                key=name[4:]
            if key in ('J1','J2'):
                if f.GetLayer()!=k.F_Cu:
                    raise ValueError('Sockets must be on front')
                for p in f.Pads():
                    if not p.GetNumber():
                        continue
                    pin=(key,p.GetNumber())
                    if pin in pos:
                        raise ValueError('Duplicate socket pad')
                    pos[pin]=mm(p.GetPosition())
        return pos,centers
    a,holes=read_file(PCB,True)
    b,_=read_file(SIPEED,False)
    actual=compare_socket(a,b,holes)
    defect={(('J1' if k=='J2' else 'J2'),n):xy for (k,n),xy in a.items()}
    planted=compare_socket(defect,b,holes)
    return dict(actual=actual,swapped=planted,pcbnew=k.GetBuildVersion())


def run(job):
    launch(job.tool,['/adapter/orientation_run.py'],job.work,board=PCB,output=job.log,timeout=180)
    detail=job.work/'board-check.json'
    job.retain(detail)
    out=read(detail)
    from transistor_pdf import replay,defect
    mos=out['transistors']
    result=replay(mos)
    audit=job.work/'power-apertures.json'
    audit.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
    job.retain(audit)
    mismatches=[ref for ref,report in result['results'].items() if not report['passed']]
    job.case('Infineon PDF vectors','disagreement' if mismatches else 'pass',
        f"Compared all 16 masks and 800 stencil openings with actual PG-HSOF-8-1 drawing vectors. "
        f"{len(mismatches)} differences by placement. Drawing tolerance {result['tolerance_mm']} mm.",
        mismatches=mismatches,drawing=result['drawing_sha256'],tool=result['cairo'],
        worst_mm=max(q['max_delta_mm'] for q in result['results'].values()),rows=result['rows_from_leads'])
    checks=out['checks']
    controls=out['controls']
    mount=sockets()
    controls['swapped sockets']=not mount['swapped']['accepted']
    controls['reflected rows']=defect(next(iter(mos.values())))
    counts=Counter(q['land'] for q in checks)
    custom=[r for r in checks if r['land'].startswith('RevBH:')]
    if not counts or not custom or sum(counts.values())+sum(out['other'].values())!=out['total']:
        raise ValueError('Missing placement coverage')
    job.data['populations']=dict(compared=counts,excluded=out['other'])
    job.case('Negative controls','pass' if len(controls)==10 and all(controls.values()) else 'disagreement',
             'Mirror, rotation, reversed row, altered ground pad, swapped sockets, reversed drain diode, gate short, excess paste, square corner and reflected edge openings. '
             f'{sum(controls.values())} of 10 caught.',controls=controls)
    rows=[q for q in checks if q['orientation'] is not None]
    wrong=[q['ref'] for q in rows if not q['orientation']]
    job.case('Chirality','pass' if rows and not wrong else 'disagreement',
             f'{len(rows)} orientations. {sum(r["method"] in ("ccw","cw") for r in rows)} winding tests. '
             f'{len(wrong)} mismatches. Excluded symmetric commodity parts, wire pads, test points and holes.',
             wrong=wrong,methods=Counter(q['method'] for q in rows))
    p=mount['actual']
    job.case('Sipeed module','pass' if p['accepted'] else 'disagreement',
             f'120 pad centers within {p["worst_alignment_mm"]*1000:.2f} µm of Sipeed after translation. '
             f'Hole position error {p["hole_error_mm"]*1000:.2f} µm. Tolerances 20 and 1 µm.',**mount)
    job.case('Placement inventory','pass',
             f'{len(checks)} of {out["total"]} positions inspected, including {len(custom)} across '
             f'{len(set(r["land"] for r in custom))} custom types. Other {sum(out["other"].values())} '
             'positions are outside this orientation screen.')
    for name,num in sorted(counts.items()):
        selected=[q for q in checks if q['land']==name]
        wrong={q['ref']:q['errors'] for q in selected if q['errors']}
        why=', '.join(sorted(set(k for items in wrong.values() for k in items)))
        row=selected[0]
        job.case(name,'disagreement' if wrong else 'pass',
                 f'{num} positions. {row["reference"]}. '+(f'Check {why}. ' if why else '')+' '.join(row['notes']),
                 wrong=wrong)
