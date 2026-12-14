"""Attach matched steady copper temperatures to exact assembly sites.

Read the two native mesh studies. Keep a device rating distinct from a
calculated board temperature and expose every trial boundary condition.
"""
import math
from part_evidence import (ROOT,DESIGN,read,rows,digest,need,sets,unique,verify_sha,PROBLEM,PARTIAL)

BASE=DESIGN/'out/fields/heat'
OPTIONS=BASE/'options'
SCENES=('as_drawn','extra_patches','better_contact','better_both','airflow','combined','contact_limit')
COOLERS=(2.,1.,.5,.25,.05)


def verified(path,hashes):
    rel=str(path.relative_to(ROOT))
    value=digest(path)
    need(rel not in hashes or hashes[rel]==value,'Thermal evidence changed '+rel)
    hashes[rel]=value


def records(e,h):
    label=f'{h:g}'
    for kind in ('record','ports'):
        path=OPTIONS/(kind+'-'+label+'.json')
        data=read(path)
        need(data['pcb']==e.rev and data['pitch_mm']==h,'Wrong thermal source '+path.name)
        verified(path,e.more)
        for name,sha in data['inputs'].items():
            p=DESIGN/name if kind=='ports' else ((DESIGN/'fields' if name.endswith('.py') else BASE)/name)
            verify_sha(p,sha)
            verified(p,e.more)
        for name,sha in data['outputs'].items():
            p=OPTIONS/name
            verify_sha(p,sha)
            verified(p,e.more)
    bench=rows(OPTIONS/f'options-{label}.csv')
    keys=unique([(x['case'],float(x['rth_K_W'])) for x in bench],'mount')
    sets(((a,b) for a in SCENES for b in COOLERS),keys,'Thermal options')
    for x in bench:
        need(float(x['pitch_mm'])==h and float(x['ambient_C'])==45.
             and math.isclose(float(x['air_W'])+float(x['plate_W']),float(x['load_W']),abs_tol=2.e-5),
             'Thermal balance')
    ports=rows(OPTIONS/f'ports-{label}.csv')
    expected={(k,r,j) for k,paths in [('as_drawn',(2.,1.,.5,.25)),('airflow',(1.,.5)),('combined',(1.,.5,.25))]
              for r in paths for j in ('10000','20000')}
    split=unique([(p['case'],float(p['rth_K_W']),p['freq_Hz'],p['split'],p['connector_K_W'],p['module_air_K_W'])
                  for p in ports],'module heat case')
    sets({x[:3] for x in split},expected,'Module heat coverage')
    need(len(ports)==len(expected)*17,'Missing module heat study')
    site=rows(OPTIONS/f'land-{label}.csv')
    by_scene={k:{} for k in keys}
    included={r for r,p in e.board.items() if not p['board_only']}
    for x in site:
        k=(x['case'],float(x['rth_K_W']))
        mean,top=float(x['mean_C']),float(x['peak_C'])
        need(k in by_scene and x['ref'] not in by_scene[k] and float(x['pitch_mm'])==h and
             45.-1.e-7<=mean<=top+1.e-7 and math.isfinite(top),'Invalid thermal placement '+x['ref'])
        by_scene[k][x['ref']]=(mean,top)
    for v in by_scene.values():
        sets(included,v,'Thermal placement')
    for x in bench:
        v=by_scene[x['case'],float(x['rth_K_W'])]
        for r in ('Q301','Q401','TH301','TH401','J2501','J2502','U701'):
            need(abs(float(x[r+'_C'])-v[r][0])<1.e-7,'Unmatched probe '+r)
    return by_scene,ports


def screens(row):
    ref=row['ref']
    if ref in ('J2501','J2502'):
        need(row['mpn']=='DF40C-60DS-0.4V(51)','Review module connector limit')
        basis,level='mean',85.
    elif ref.startswith('Q'):
        basis,level='peak',110.
    else:
        basis,level='',None
    row.update(screen_basis=basis,screen_C=level)
    for case in ('frame','sink','airflow','combined'):
        row[case+'_above_screen']=(row[case+'_'+basis+'_C']>level if basis else None)


def thermal_sites(e):
    coarse,_=records(e,1.)
    fine,variants=records(e,.5)
    coupled=[x for x in variants if x['case']=='as_drawn' and float(x['rth_K_W'])==1.
             and x['freq_Hz']=='20000' and x['split']=='two_way']
    need(len(coupled)==15,'Module coverage')
    result={}
    for r,p in e.parts.items():
        a,b=fine['as_drawn',1.][r]
        row=dict(ref=r,mpn=p['mpn'],use=p['function'],population='omit' if p['dnp'] else 'fit',
                 region='drain tab' if r.startswith('Q') else 'front lands',ambient_C=45.,
                 phase_A=30,frequency_Hz=20000,frame_mean_C=fine['as_drawn',2.][r][0],
                 frame_peak_C=fine['as_drawn',2.][r][1],sink_mean_C=a,sink_peak_C=b,
                 frame_change_from_1mm_C=fine['as_drawn',2.][r][0]-coarse['as_drawn',2.][r][0],
                 sink_change_from_1mm_C=a-coarse['as_drawn',1.][r][0],
                 airflow_mean_C=fine['airflow',1.][r][0],combined_mean_C=fine['combined',.25][r][0],
                 airflow_peak_C=fine['airflow',1.][r][1],combined_peak_C=fine['combined',.25][r][1],
                 module_range_low_C=None,module_range_high_C=None)
        screens(row)
        if r+'_C' in coupled[0]:
            values=[float(case[r+'_C']) for case in coupled]
            row.update(module_range_low_C=min(values),module_range_high_C=max(values))
        result[r]=row
    return result


def text(row):
    r=row['ref']
    words=[f"Both motors at 30 A phase current in 45 °C air. The average across the {row['region']} is "
           f"{row['frame_mean_C']:.1f} °C on the frame and {row['sink_mean_C']:.1f} °C on the heatsink. "
           f"Hottest cell touching the land on the frame {row['frame_peak_C']:.1f} °C and on the heatsink "
           f"{row['sink_peak_C']:.1f} °C. "
           f"Airflow with a stronger heatsink and better contact gives {row['combined_mean_C']:.1f} °C on average."]
    status=PARTIAL
    for key,term in [('frame','frame'),('sink','heatsink')]:
        shift=row[key+'_change_from_1mm_C']
        if abs(shift)>5.:
            words.append(f"Refining the grid from 1 to 0.5 mm changes the {term} mean by "
                         f"{shift:+.1f} °C. Resolve the local heat path.")
    if r in ('J2501','J2502'):
        words.append(f"Putting all FPGA heat through the power contacts is a stress assumption. "
                     f"With separate module cooling paths, the mean spans {row['module_range_low_C']:.1f}–"
                     f"{row['module_range_high_C']:.1f} °C. The connector limit is 85 °C including self-heating.")
    if row['mpn'] in ('AM26LV31EIPWR','DP83825IRMQR'):
        page='SLLS848C p. 4' if row['mpn']=='AM26LV31EIPWR' else 'SNLS638C p. 5'
        words.append(f"TI {page} specifies 85 °C maximum free-air temperature. The predicted land "
                     "temperature on the frame calls for local air and junction checks. Copper temperature "
                     "alone cannot establish a violation of that air limit.")
    names=[title for key,title in [('frame','frame'),('sink','heatsink'),('airflow','heatsink with airflow'),
           ('combined','enhanced cooling')] if row[key+'_above_screen']]
    if names:
        status=PROBLEM
        budget='connector screening value' if r.startswith('J') else 'power stage design screen'
        words.append(f"The calculated {row['screen_basis']} exceeds the {row['screen_C']:g} °C "
                     f"{budget} with "+', '.join(names)+'.')
    if r=='U901':
        words.append('Local peaks depend strongly on concentrating converter losses on its small pads.')
    if row['population']=='omit':
        words.append('Unpopulated site. No device loss.')
    words.append('These are fixed-loss board estimates at steady state. Package and junction temperatures remain unknown.')
    return status,' '.join(words)
