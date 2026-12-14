"""Mechanical check of both population options and the fitted clearance STEP."""
import math

from cq_runtime import ENV,HOST,LOCK,isolated,files
from isolate import launch
from provenance import HERE,DESIGN,PCB,read,sha


METHOD=('Compare analytic separations with CadQuery solids at the same package dimensions. '
        'Measure the aperture at the Ethernet jack, thermal strips, module, posts and plug approach. '
        'Use the unmodified solid kernel via a namespace import. The Workplane and GUI are unused. '
        'Models bound component bodies. Cable bends, actual hardware, solder and tolerance stacks remain open.')
QUAL=DESIGN/'qualification'
ART=DESIGN/'out'/'qualification'/'live'
MODEL=ART/'model-input.json'
EXPECT=ART/'model-gaps.json'
TOL=1.e-5
STEP='RevB-H-HOLD-envelopes.step'


def inputs():
    docs=['reconciliation','board','ti','devices','module-check','chip-sources']
    scripts=['inventory','module_audit','ti','ti_audit','devices','device_audit','chips','mold','envelope']
    return [LOCK,HERE/'cq_runtime.py',HERE/'solid_run.py',HERE/'step_out.py',MODEL,EXPECT,
            *[path for _,path in files()],*[ART/(k+'.json') for k in docs],
            *[QUAL/(k+'.py') for k in scripts],QUAL/'ti-sources.json',QUAL/'maker-sources.json',
            DESIGN/'fields'/'plate.py',DESIGN/'fields'/'fasteners.py']


def compare(primary,cad,identity):
    if any(d['board_sha256']!=identity for d in (primary,cad)):
        raise ValueError('Board mismatch')
    expected={(r['left'],r['right']):r['mm'] for r in primary['checks']}
    found={(x,y):d for x,y,d in cad['separations']}
    if (not expected or expected.keys()!=found.keys() or len(found)!=len(cad['separations'])
        or len(expected)!=len(primary['checks']) or cad['count']!=len(primary['positions'])):
        raise ValueError('Unmatched body or pair count')
    if not all(math.isfinite(x) and x>=0. for x in [*found.values(),*expected.values()]):
        raise ValueError('Invalid distance')
    largest=max(abs(found[k]-v) for k,v in expected.items())
    closest=min(found,key=found.get)
    return dict(max_mm=largest,tolerance_mm=TOL,compared=len(found),accepted=largest<=TOL and min(found.values())>0,
                nearest=closest,min_mm=found[closest])


def result(ok):
    return 'pass' if ok else 'disagreement'


def run(job):
    geometry=read(MODEL)
    calculated=read(EXPECT)
    identity=sha(PCB)
    if geometry['board_sha256']!=identity:
        raise ValueError('Stale geometry')
    for key,hashcode in geometry['source_hashes'].items():
        if sha(ART/(key+'.json'))!=hashcode:
            raise ValueError('Rebuild envelope after '+key)
    scene=geometry['models']
    inventory=read(ART/'reconciliation.json')['counts']
    positions=[p for p in scene if p['kind']=='component']
    n=len(positions)
    actual=n-sum(int(p['optional']) for p in positions)
    if n!=inventory['orderable'] or actual!=inventory['fitted']:
        raise ValueError('Missing placement')
    job.data['runtime']=dict(wheels=read(LOCK),host=HOST)
    with isolated() as mounts:
        launch(job.tool,['/adapter/solid_run.py','--step'],job.work,
               mounts={**mounts,'/input/geometry.json':MODEL},env=ENV,output=job.log,timeout=400)
    job.retain(*(job.work/name for name in ('fit.json','solid-count.json',STEP)))
    measured=read(job.work/'fit.json')
    exported=read(job.work/'solid-count.json')
    details=compare(calculated,measured,identity)
    job.case('Solid distances',result(details['accepted']),
             f"{n} component positions in both options. {details['compared']} distances compared. "
             f"Closest {' to '.join(details['nearest'])} at {details['min_mm']:.3f} mm. "
             f"Largest difference {details['max_mm']:.2g} mm vs {TOL} mm numerical tolerance.",
             compare=details,calibration=measured['self_test'])
    low=min(calculated['nearby'],key=lambda x:x['with_shift_mm'])
    job.case('Shift and rotation screen',result(low['with_shift_mm']>0.),
             f"Smallest projected clearance {low['with_shift_mm']:.3f} mm between {low['left']} and {low['right']}. "
             "Trial allowances only. Confirm assembly capabilities.",tightest=low)
    panel=measured['jack']
    rule=calculated['jack']
    ok=(abs(panel['signed_gap_mm']-rule['panel_gap_mm'])<=TOL and rule['adverse_gap_mm']>0.
        and abs(panel['panel_distance_mm']-rule['panel_gap_mm'])<=TOL
        and panel['board_collision_mm3']<1.e-6 and panel['jack_collision_mm3']<1.e-6)
    job.case('Ethernet panel',result(ok),
          f"Panel-to-board gap {panel['signed_gap_mm']:.3f} mm. "
          f"Adverse axial trial {rule['adverse_gap_mm']:.3f} mm. "
          "Panel cutout alignment and plug latch still need a physical check.",primary=rule,cad=panel)
    worst={key:measured[key]['jack_collision_mm3'] for key in ('side_trial','height_trial')}
    # These are trials against a maximum rectangular body, not manufacturing tolerances.
    job.case('Panel registration sensitivity',result(min(worst.values())>1.e-6),
          "Predicted interference at 0.10 mm lateral or 0.20 mm downward offset for a small cutout "
          "and maximum jack. Specify case alignment or enlarge the opening before committing the case.",
          overlap_mm3=worst)
    gaps=measured['thermal_strip_mm']
    access=measured['vertical_entry_mm']
    som=measured['module_mm']
    plugs={p['id'] for p in positions if p['mpn'].startswith('BM')}
    minimum=min(v[0] for v in gaps.values())
    job.case('Assembly and cooling',result(set(gaps)=={'BarA','BarB','PadA','PadB'} and minimum>0. and
             set(access)==plugs and min(v[0] for v in access.values())>0. and som[0]>0.),
             f"Nearest lead or spacer to a cooling strip {minimum:.3f} mm. "
             f"Module to another body {som[0]:.3f} mm. Checked {len(access)} vertical plug entries.",
             strips=gaps,plugs=access,module=som)
    test=measured['mutations_mm3']
    job.case('Physical negative controls',result(set(test)=={'body','post','module','rear lead','panel'}
             and min(test.values())>1.e-6 and measured['previous']['signed_gap_mm']<0.),
             'Check interference after moving a resistor, enlarging a post, lowering the module, '
             'moving a cooling bar onto a terminal and restoring the recessed jack.',volume_mm3=test)
    job.case('Reopen fitted STEP',result(exported['board_sha256']==identity and
             exported['fitted']==actual and exported['items']==len(scene)+1-(n-actual)
             and exported['solids']>=exported['items'] and exported['max_extent_error_mm']<=.0001),
             f"Read back {exported['solids']} solids, including {actual} component envelopes. "
             f"Maximum absolute bounding coordinate change {exported['max_extent_error_mm']:.2g} mm "
             "against 0.0001 mm. This file is for space planning.",export=exported)


def validate(record):
    expected={'Solid distances','Shift and rotation screen','Ethernet panel','Assembly and cooling',
              'Physical negative controls','Reopen fitted STEP','Panel registration sensitivity'}
    if expected!={c['name'] for c in record['cases']}:
        raise ValueError('Incomplete geometry evidence')
    if not any(name.endswith('/'+STEP) for name in record['files']):
        raise ValueError('Missing STEP file')
