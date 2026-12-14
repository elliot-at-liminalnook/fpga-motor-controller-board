"""Record the existing AU temperature pickup evidence against the affected positions."""
from itertools import product
from math import isclose
from part_evidence import DESIGN,ROOT,need,read,rows,verify_sha,digest

# A signal description applies only to the installed parts on this particular net.
AFFECTED={'U105':'driving the bit stream','R121':'damping the data edge',
    'J2501':'loading the data line at the module','R1406':'setting the pull-up current',
    'TH101':'setting the cold voltage','U1401':'testing for an open connection',
    'C1403':'filtering the temperature signal','R1920':'isolating the converter input'}
DIR=DESIGN/'out/fields/sensor-noise'


def compare(four,long):
    actual=[v for v in four if v['name']=='cold_stack']
    need(len(actual)==114 and len({(v['load'],v['case'],v['supply']) for v in actual})==114,
         'Missing operating state on AU temperature circuit')
    need(all(float(v['series_ohm'])==33. and float(v['pin_pF'])==2. and float(v['local_pF'])==0.
             and v['spacing_trial']=='False' and isclose(float(v['minimum_margin_mV']),
             float(v['cold_mV'])-float(v['max_positive_mV']),abs_tol=1e-6) for v in actual),
         'Incorrect signed margin or substituted layout')
    coarse=min(float(v['minimum_margin_mV']) for v in actual)
    profiles={'cold_stack'+s for s in ('','_47','_68','_470p','_spacing')}
    need(len(long)==20 and {(v['name'],float(v['pitch_mm'])) for v in long}==
         set(product(profiles,(5.,2.5,1.25,.625))),'Incomplete temperature refinement')
    fine,=[v for v in long if v['name']=='cold_stack' and float(v['pitch_mm'])==.625]
    value=float(fine['margin_mV'])
    need(isclose(value,float(fine['cold_mV'])-float(fine['long_positive_mV']),abs_tol=1e-6)
         and float(fine['margin_with_tail_mV'])<=value+1.e-6,'Incorrect fine temperature margin')
    return coarse,value


def unresolved(study,long,coarse,fine,tail):
    """Numerical agreement cannot close a physical threshold crossing."""
    return (study['status']!='agreement' or long['status']!='agreement'
            or min(coarse,fine,tail)<=0.)


def inspect(e):
    paths={}
    studies={}
    for name in ('study','train','cold-edges','modes'):
        p=DIR/(name+'.json')
        rec=read(p)
        studies[name]=rec
        need(rec['board_sha256']==e.rev and rec['inputs'] and rec['files'],'Stale temperature pickup')
        paths[p]=digest(p)
        for key,h in rec['inputs'].items():
            paths[ROOT/key]=h
            verify_sha(ROOT/key,h)
        for key,h in rec['files'].items():
            paths[DIR/key]=h
            verify_sha(DIR/key,h)
    e.more.update({str(p.relative_to(ROOT)):h for p,h in paths.items()})
    e.noise_paths=[DIR/k for k in ('train.json','cold-edges.json','modes.json','ramp-fixtures.csv',
                                   'trains.csv','cold-edges.csv','modes.csv')]
    need(all(p in paths for p in e.noise_paths),'Missing evidence for AU pickup')
    need(AFFECTED.keys()<=e.parts.keys(),'Changed AU membership')
    cases=rows(DIR/'modes.csv')
    coarse,fine=compare(rows(DIR/'cold-edges.csv'),cases)
    limit,=[r for r in cases if r['name']=='cold_stack' and float(r['pitch_mm'])==.625]
    crossing=float(limit['crossing_ns'])
    need(0.<=crossing<1000./18. and (fine>=0.)==(crossing==0.),'Inconsistent pickup duration')
    study=studies['train']
    long=studies['modes']
    need(study['depth']==4 and long['mode_count']==64,'Unexpected history in pickup study')
    e.noise_text=(f"AU_SD can disturb the temperature input at U1401 pin 6. The fast −40 °C trial left "
        f"{coarse:.3f} mV to the open-wire threshold with four bits and {fine:.3f} mV with 64 bits "
        f"and a finer line model. Negative margin indicates a modeled threshold crossing. "
        f"The limiting pattern spends {crossing:.3f} ns in total above threshold in the final bit period. "
        f"The actual modulator may never emit that pattern. The initial "
        f"refinement changed a peak by {study['refinement_change_mV']:.2f} mV. The longer comparison "
        f"reported {long['status']}. Neither result predicts whether the comparator will latch a shutdown.")
    e.noise={ref:'This position affects the test by '+job+'. '+e.noise_text for ref,job in AFFECTED.items()}
    e.noise_conflict=unresolved(study,long,coarse,fine,float(limit['margin_with_tail_mV']))
