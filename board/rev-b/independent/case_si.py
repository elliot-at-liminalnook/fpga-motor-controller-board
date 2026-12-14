"""Independent transmission-line and coupled-trace checks on the retained board."""
import math
import sys
from provenance import DESIGN,HERE,PCB
from kisi_runtime import cli,inputs as runtime_inputs
from line_inputs import MDI,FAST,ANALOG,configure,coupon

METHOD=('kisi v0.3.4 by riehlies, standalone CLI and bundled 2D field solver based on '
        'Henrik Forstén’s js_2d_fields. Unmodified. Straight controls and the actual routed '
        'board use the same six-layer stack, 10 µm, εr 3.6 mask and a provisional 1 ns edge. '
        'Matched 2D calculations distinguish the model difference from pad and plane effects. '
        'Near and far coupling sum the aggressors in each direction. No measured impedances, '
        'broadside coupling model, supply transients, real terminations or received voltage claim.')


def inputs():
    return [*runtime_inputs(),HERE/'line_inputs.py',PCB.with_suffix('.kicad_pro'),
            *[DESIGN/(k+'.py') for k in ('signal_audit','microstrip','layout','design')]]


def solved(record):
    sweep=record['field_solver_run']
    if sweep['failed_now']:
        raise ValueError('kisi failed a requested cross section')
    if sweep['planned']!=sum(sweep[k] for k in ('from_cache','solved_now','not_solved')):
        raise ValueError('Invalid field coverage')
    return not sweep['not_solved']


def impedance(d,net,target):
    if d['net']!=net or d['target']!={'diff':target==100,'ohm':target}:
        raise ValueError('Wrong net, polarity class or impedance target')
    if not math.isclose(d['tdr']['rise_ps'],1000.,abs_tol=.001):
        raise ValueError('Unexpected step assumption')
    z=d['impedance']
    if not 0<z['min']<=z['mean']+.000001 or not z['mean']<=z['max']+.000001:
        raise ValueError('Missing or invalid impedance')
    measured=d['accuracy']['impedance']
    n=2 if target==100 else 1
    length=d['length_mm']
    spans=[]
    distance=0.
    missing=0.
    discontinuous=0.
    for segment in d['segments']:
        width=segment['len_mm']
        if not width>0 or segment['layer']!='F.Cu':
            raise ValueError('Unexpected span length or layer')
        value=segment['z_ohm_per_line']
        if value is None:
            missing+=width
        elif not (0<value<1000.):
            raise ValueError('Nonphysical segment impedance')
        elif abs(n*value/target-1.)>.10:
            discontinuous+=width
        if value is None or abs(n*value/target-1.)>.10:
            spans.append(dict(start_mm=distance,length_mm=width,ohm=None if value is None else n*value))
        distance+=width
    if d['vias'] or not 0.<length or abs(distance-length)>.001:
        raise ValueError('Missing or unexpected via / length in result')
    return dict(net=net,mean_ohm=z['mean'],min_ohm=z['min'],max_ohm=z['max'],
                fraction_in_5pct=z['within_5pct'],target_ohm=target,length_mm=length,
                delay_ps=d['delay_ps'],field_fraction=measured['field_share'],
                complete=solved(d) and measured['field_share']>=.99999,
                missing_mm=missing,outside_ten_mm=discontinuous,exceptions=spans,
                direction=d['path'],warnings=d['warnings'],mixed_mode=d.get('mixed_mode'))


def check_void(d):
    return (d['net']=='VOID' and d['impedance']['mean'] is None and
            any('without a reference plane' in s for s in d['warnings']) and
            all(seg['z_ohm_per_line'] is None for seg in d['segments']) and
            abs(sum(seg['len_mm'] for seg in d['segments'])-30.)<.001)


def coupled(d,required):
    rows=d['rows']
    if (d['rows_omitted'] or len(rows)!=d['victims'] or d['threshold']!=.01 or
        not math.isclose(d['rise_ps'],1000.,abs_tol=.01)):
        raise ValueError('Truncated crosstalk or different guide/rise time')
    names=[n for row in rows for n in [row['net'],row['partner']] if n]
    # A differential pair shares a row. Non-routing signals must be reported as omissions.
    if len(names)!=len(set(names)) or set(names)-set(required):
        raise ValueError('Duplicate or unrequested victim')
    bad=[]
    for row in rows:
        for field in ('next','fext'):
            if not math.isfinite(row[field]) or row[field]<0:
                raise ValueError('Missing or nonphysical coupling')
        if row['critical']:
            bad.append(row)
    if len(bad)!=d['critical']:
        raise ValueError('Crosstalk count mismatch')
    return sorted(set(required)-set(names)),bad


def run(job):
    sys.path.insert(0,str(DESIGN))
    from microstrip import Strip
    from signal_audit import k,cross_check
    primary={s:float(Strip(*param).evaluate(step=1.25)[-2])
             for s,param in [('D_P',(150,450)),('SIG',(160,)),('WIDE',(320,))]}
    job.data['primary_ohm']=primary
    work=job.work
    test=work/'control.kicad_pcb'
    with cli(work) as call:
        def task(cmd,name,args,pcb=PCB):
            print('kisi',cmd,name,flush=True)
            dest=work/(name+'.json')
            response=call(cmd,args,dest,filename=pcb)
            job.retain(dest)
            if dest.with_suffix('.log').exists():
                job.retain(dest.with_suffix('.log'))
            return response

        def settings(opt,pcb,name):
            config=work/'test.kisi.json'
            prev=work/(name+'.kisi.json')
            prev.write_bytes(config.read_bytes())
            job.retain(prev)
            d=task('config-check',name,opt,pcb)
            if not d['ok'] or d['errors'] or d['warnings']:
                raise ValueError('Rejected or ambiguous kisi config')

        def line(net,pcb):
            return task('net',net,[*opt,net,'--rise-ps','1000','--field-time','120'],pcb)

        opt=coupon(PCB,test)
        job.retain(test)
        settings(opt,test,'coupon-config')
        fixtures={}
        for name,ref in primary.items():
            r=impedance(line(name,test),name,100 if name=='D_P' else 50)
            r['primary_ohm']=ref
            r['error_pct']=100.*(r['mean_ohm']/ref-1.)
            fixtures[name]=r
        solved_all=all(n['complete'] and abs(n['length_mm']-30.)<.001 for n in fixtures.values())
        within=all(abs(n['error_pct'])<=3. for n in fixtures.values())
        summary=', '.join(f"{name} {d['primary_ohm']:.2f} / {d['mean_ohm']:.2f} Ω" for name,d in fixtures.items())
        job.case('Matching 30 mm controls','skipped' if not solved_all else 'pass' if within else 'disagreement',
                 'Primary / kisi. '+summary+'. Allow 3% for field mesh, boundary and mask approximations.',
                 rows=fixtures)
        void=check_void(line('VOID',test))
        bad=fixtures['WIDE']['mean_ohm']<40.
        job.case('Planted defects','pass' if void and bad and solved_all else 'failed execution',
                 f'Doubled line width below 40 Ω = {bad}. Missing ground reference detected = {void}.')
        opt=configure(work)
        settings(opt,PCB,'board-config')
        raw=k.LoadBoard(str(PCB))
        try:
            rows,missing=cross_check(raw,step=.05)
            if missing:
                raise ValueError(f'{len(missing)} unreferenced primary sample points')
            lengths={r[1]:r[2] for r in rows}
        except (AssertionError,ValueError) as error:
            job.case('Primary return paths and length matching','disagreement',f'Primary failure. {error}')
            lengths={}
        actual={}
        for name in [*MDI,'CLK50']:
            d=impedance(line(name,PCB),name,100 if name in MDI else 50)
            ref=primary['D_P' if name in MDI else 'SIG']
            d.update(primary_ohm=ref,primary_mm=lengths.get(name))
            actual[name]=d
            summary=(f"{d['length_mm']:.3f} mm. Uniform {ref:.2f} Ω. Routed {d['mean_ohm']:.2f} Ω, "
                     f"range {d['min_ohm']:.2f}–{d['max_ohm']:.2f} Ω. "
                     f"{d['fraction_in_5pct']:.1%} within 5%. Outside 10% for {d['outside_ten_mm']:.3f} mm. "
                     f"Without reference {d['missing_mm']:.3f} mm.")
            match=(name in lengths and abs(d['length_mm']-lengths[name])<.005
                   and abs(d['mean_ohm']/ref-1.)<=.05)
            job.case(name+' average and length',
                     'skipped' if not d['complete'] else 'pass' if match else 'disagreement',summary,row=d)
        excursions=[name for name,d in actual.items() if d['outside_ten_mm']>.001]
        gaps=[name for name,d in actual.items() if d['missing_mm']>.001]
        job.case('Local impedance outside 10%','disagreement' if excursions else 'pass',
                 'Sensitivity flag for launches and local pads. '+(', '.join(excursions) or 'None detected.'))
        if gaps:
            job.case('No field impedance at a void','unsupported',
                     'No continuous reference in parts of '+', '.join(gaps)+'. Verify the hole transitions separately.')
        for kind,required in [('digital',FAST+MDI),('analog',ANALOG)]:
            d=task('crosstalk',kind,['--nets',','.join(required),*opt,'--all','--max','300',
                                   '--field-xt','--field-time','300','--rise-ps','1000'])
            missing,bad=coupled(d,required)
            complete=solved(d)
            broad=sum(r['broadside_overlaps'] for r in d['rows'])
            peak=max(d['rows'],key=lambda x:max(x['next'],x['fext']))
            status='disagreement' if bad else 'pass' if complete and not missing else 'skipped'
            job.case(kind+' coupling guide',status,
                     f"{len(bad)} of {len(d['rows'])} rows flagged at the 1% guide. "
                     f"Worst victim {peak['net']}, main neighbor {peak['worst_aggressor']}. "
                     f"Summed NEXT {peak['next']:.2%}, FEXT {peak['fext']:.2%}. "
                     f"Critical cross sections without field solution {d['unsolved_critical_cross_sections']}.",
                     rows=d['rows'],field=d['field_solver_run'])
            if missing or not complete:
                job.case(kind+' coverage','skipped',
                         f"Omitted {missing}. Unrefined requests {d['field_solver_run']['not_solved']}.")
            if broad:
                job.case(kind+' broadside','unsupported',f'{broad} adjacent layer overlaps counted only.')
