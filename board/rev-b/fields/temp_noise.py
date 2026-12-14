"""Loaded follow-up to the AU_TEMP crosstalk screen. One aggressor only.

The analogue circuit is a linear perturbation around its operating point.
Ideal rails and common ground exclude common impedance interference. No
comparator behavioral model or damage inference. See TEMP-NOISE.md.
"""
from dataclasses import asdict,dataclass,replace
import itertools
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np

from coupled_line import Paths,DATA,SENSOR,LEAD,MAX_GAP,modes,isolated,Strip
from metal import CACHE,BOARD,FOLDER,digest
from thermistor import ntc
from adc_edges import response
from microstrip import plate

HERE=Path(__file__).resolve().parent
DESIGN=HERE.parent
ROOT=DESIGN.parents[1]
sys.path.insert(0,str(DESIGN/'qualification'))
from inventory import table,rows,write
from part_evidence import LIVE,read,need

RESULT=FOLDER/'sensor-noise'
VDD=3.30
STOP=30.


@dataclass(frozen=True)
class Trial:
    name:str
    drive:float=35.
    load:float=5.
    rise:float=1.
    temp:float=100.
    cap_nf:float=100.
    esl:float=1.
    esr:float=.05
    pin:float=4.
    loss:float=2.
    via:float=1.
    inner:float=1.
    series:float=33.
    extra_pf:float=0.
    extra_esr:float=1.
    disable:bool=False
    pitch_mm:float=5.
    step_ps:float=5.
    method:str='trap'


def confirm(parts):
    """Pin the actual loads, rather than accepting guessed reference numbers."""
    exact={'R121':('33R','RC0603FR-0733RL',[LEAD,DATA]),
           'TH101':('10K NTC','B57330V2103F260',[SENSOR,'GND']),
           'R1406':('10K','RT0603BRD0710KL',['3V3',SENSOR]),
           'C1403':('100n 50V','CC0603KRX7R9BB104',[SENSOR,'GND']),
           'R1920':('590K','RT0603BRD07590KL',[SENSOR,'SENSA_TF0'])}
    for ref,(value,mpn,nets) in exact.items():
        s=parts[ref]
        pins={p['pin']:p['net'] for p in s['pads']}
        need(not s['dnp'] and (s['value'],s['mpn'],[pins['1'],pins['2']])==(value,mpn,nets),
             'Signal path changed '+ref)
    for ref,mpn,expected in [('U105','AMC1306M05DWVR',{6:LEAD}),
          ('U1401','LM2901BIPWR',{4:'TH_LO',5:SENSOR,6:SENSOR,7:'TH_HI',1:'HOT_OK',2:'HOT_OK'}),
          ('J2501','DF40C-60DS-0.4V(51)',{10:DATA})]:
        s=parts[ref]
        pins={p['pin']:p['net'] for p in s['pads']}
        need(not s['dnp'] and s['mpn']==mpn and all(pins[str(i)]==n for i,n in expected.items()),
             'Unexpected terminal '+ref)


def line_model(paths,mesh=(2.5,1.25)):
    """Cross-check the odd solution against the existing strip model."""
    plate()
    rows=[]
    curves=[]
    for step in mesh:
        sect={k:isolated(*k,step=step) for k in sorted(paths.single)}
        near={}
        for g in sorted(set(q.gap for q in paths.near)):
            v=modes(g,step)
            z,d=v.line(-1)
            other=Strip(160.,g*1000.).evaluate(step=step)
            need(abs(z*2-other[-2])<1.e-7 and abs(d-other[-1])<1.e-7,'Odd solution mismatch')
            near[g]=v
            rows.append(dict(mesh_um=step,gap_mm=g,L_nH_mm=v.l,M_nH_mm=v.lm,C_pF_mm=v.c,
                      Cm_pF_mm=v.cm,odd_ohm=z,even_ohm=v.line(1)[0],odd_ps_mm=d,
                      even_ps_mm=v.line(1)[1]))
        curves.append((sect,near))
    return rows,curves


def solve(lines,observe,step_ps,method,stop=STOP):
    with tempfile.TemporaryDirectory() as t:
        work=Path(t)
        command=['Routed coupling check V ns pF nH',*lines,
                 f'.options method={method} maxord=2 reltol=2e-5 abstol=1e-12 vntol=1e-8',
                 '.control','set noaskquit','set wr_singlescale','set numdgt=12',
                 f'tran {step_ps}p {stop}n 0 {step_ps}p',
                 'wrdata readings.dat '+' '.join('v('+i+')' for i in observe),'quit','.endc','.end']
        deck=work/'test.cir'
        deck.write_text('\n'.join(command)+'\n')
        proc=subprocess.run(['ngspice','-n','-b',deck.name],cwd=work,stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT,timeout=90,text=True)
        path=work/'readings.dat'
        need(proc.returncode==0 and path.is_file() and not any(w in proc.stdout.lower() for w in
             ['error:', 'warning:', 'singular matrix','aborted','timestep too small','interrupted']),
             'ngspice did not complete '+proc.stdout[-500:])
        data=np.loadtxt(path)
        need(data.shape[1]==len(observe)+1 and np.isfinite(data).all() and
             data[-1,0]>=stop*1.e-9*.99999 and (np.diff(data[:,0])>0).all(),'Incomplete trace')
        return data[:,0]*1.e9,{k:v for k,v in zip(observe,data[:,1:].T,strict=True)}


def deck(paths,curves,t):
    lines=paths.netlist(*curves,t.pitch_mm,loss=t.loss,via=t.via,inner=t.inner,disable=t.disable)
    lines.extend([f'vsource input 0 pulse(0 {VDD} 1n {t.rise}n {t.rise}n 40n 80n)',
                 f'rdriver input dout {t.drive}',f'r121 src tx {t.series}',
                 f'cinput rx 0 {t.load}p','r1406 pull 0 10k','r1920 adc 0 590k',
                 f'rth101 sensor 0 {ntc(t.temp)*1000.}','cth sensor 0 .5p','cend adc 0 .3p',
                 f'cpin1 hot 0 {t.pin}p',f'cpin2 openwire 0 {t.pin}p'])
    if t.cap_nf:
        lines.extend([f'lfilter filter f1 {t.esl}n',f'rfilter f1 f2 {t.esr}',f'c1403 f2 0 {t.cap_nf}n'])
    if t.extra_pf:
        lines.extend(['llocal hot a1 1n',f'rlocal a1 a2 {t.extra_esr}',f'clocal a2 0 {t.extra_pf}p'])
    return lines


def duration(ns,x,level):
    # Integrate positive/negative intervals using linear slices, including
    # steps that cross both thresholds in one sample interval.
    tally=0.
    for v in (x,-x):
        active=v>level
        weight=(active[:-1]&active[1:]).astype(float)
        change=active[:-1]!=active[1:]
        weight[change]=(np.maximum(v[1:],v[:-1])[change]-level)/np.abs(np.diff(v)[change])
        tally+=np.diff(ns)@weight
    return tally


def metrics(ns,d):
    rx=d['rx']
    crossing=np.flatnonzero(np.diff((rx>=.7*VDD).astype(int)))
    need(len(crossing)>0 and rx[-1]>.7*VDD,'No stable logic high')
    m=dict(rx_peak_V=float(max(rx)),rx_stable_ns=float(ns[crossing[-1]+1]-1.),
           crossings=len(crossing),driver_peak_V=float(max(d['dout'])))
    for node in ['hot','openwire','sensor','filter','adc']:
        v=d[node]*1.e3
        m.update({node+'_peak_mV':float(max(abs(v))),node+'_pos_mV':float(max(v)),
                  node+'_neg_mV':float(min(v)),node+'_tail_mV':float(max(abs(v[ns>25.])))})
    for k in ('hot','openwire'):
        v=d[k]*1.e3
        m.update({k+'_over5_ns':float(duration(ns,v,5.)),k+'_over37_ns':float(duration(ns,v,37.69))})
    return m


def simulate(paths,curves,t):
    lines=deck(paths,curves,t)
    ns,d=solve(lines,['rx','dout','hot','openwire','sensor','filter','adc'],t.step_ps,t.method)
    return dict(**asdict(t),**metrics(ns,d)),ns,d


def match(meshes=(5.,2.5,1.25)):
    """Compare a uniform ladder against delayed analytic reflection equations."""
    wire=isolated(5,.16,1.25)
    z,delay=wire.line()
    total=225.
    t=total*delay*.001
    dt,v=response(np.array([z]),t,5.,68.,1.,stop=18.,sub=800)
    rows=[]
    for pitch in meshes:
        lines=['vsource input 0 pulse(0 3.3 1n 1n 1n 40n 80n)','rs input p0 68']
        n=math.ceil(total/pitch)
        cap=wire.c*total/n
        for i in range(n):
            lines.extend([f'll{i} p{i} p{i+1} {wire.l*total/n}n',
                          f'cx{i} p{i} 0 {cap/2}p',f'cy{i} p{i+1} 0 {cap/2}p'])
        end='p'+str(n)
        lines.append(f'cend {end} 0 5p')
        ns,d=solve(lines,[end],2.5,'trap',stop=18.)
        target=np.interp(ns-1.,np.arange(len(v))*dt[0],v[:,0])
        error=abs(target-d[end])
        rows.append(dict(pitch_mm=pitch,peak_V=float(max(d[end])),max_error_mV=float(max(error)*1000.),
                         rms_error_mV=float(np.sqrt(np.mean(error**2))*1000.)))
    return rows


def primary_sources(paths):
    from part_evidence import observe
    sys.path.insert(0,str(DESIGN/'independent'))
    from evidence import latest
    si=latest('si')
    rev,_=observe(LIVE)
    need(si['status'] in ('pass','disagreement') and si['board_sha256']==rev,'Missing or stale coupled-line result')
    analog,=[ROOT/k for k in si['files'] if k.endswith('/analog.json')]
    profile=read(analog)
    signal,=[r for r in profile['rows'] if r['net']==SENSOR]
    need(math.isclose(profile['rise_ps'],1000.,abs_tol=.01) and not signal['unsolved_cross_sections'] and
         signal['worst_aggressor']==DATA,'Reassess selected wire and edge')
    parts=LIVE/'board.json'
    confirm(read(parts))
    material=LIVE/'bias.csv'
    row,=[r for r in rows(material) if r['ref']=='C1403']
    need(row['mpn']=='CC0603KRX7R9BB104' and float(row['nominal_uF'])==.1,'Wrong filter capacitor')
    path=DESIGN/'out/physical/modulator-lines.csv'
    control,=[r for r in rows(path) if (r['Phase'],r['Line'],r['Case'])==('AU','data','0')]
    need(abs(float(control['Trace_mm'])-paths.lengths[DATA])<1.e-5 and
         abs(float(control['DriverLead_mm'])-paths.lengths[LEAD])<1.e-5,'Data path mismatch')
    files=[BOARD,CACHE,parts,material,path,DESIGN/'out/physical/edge-study.csv',
           DESIGN/'out/electrical/modulator-drive.csv',DESIGN/'out/independent/results/si.json',
           analog,HERE/'coupled_line.py',Path(__file__).resolve(),HERE/'metal.py',HERE/'thermistor.py',
           DESIGN/'microstrip.py',DESIGN/'adc_edges.py',DESIGN/'adc_lines.py']
    return {str(f.relative_to(ROOT)):digest(f) for f in files},signal,si['pin']


def tests():
    yield Trial('isolated',disable=True)
    yield Trial('nominal')
    for r,v,t in itertools.product([22.,35.,61.],[5.,12.],[.4,1.,2.,4.375]):
        if (r,v,t)!=(35.,5.,1.):
            yield Trial(f'drive_{r:g}_{v:g}_{t:g}',drive=r,load=v,rise=t)
    for name,params in [
         ('no_cap',dict(cap_nf=0.)),('low_cap',dict(cap_nf=70.)),('large_cap',dict(cap_nf=110.)),
         ('low_esl',dict(esl=.4,esr=.02)),('high_esl',dict(esl=3.,esr=.12)),
         ('fast_via',dict(via=.5)),('slow_via',dict(via=2.)),('inner_low',dict(inner=.7)),
         ('inner_high',dict(inner=1.4)),('low_loss',dict(loss=1.)),('high_loss',dict(loss=8.)),
         ('small_input',dict(pin=2.)),('large_input',dict(pin=10.)),('cold',dict(temp=-40.)),
         ('room',dict(temp=25.)),('far_hot',dict(temp=110.)),('outer',dict(drive=8.,rise=.4))]:
        yield Trial(name,**params)
    for drive in [22.,35.]:
        for cap in [100.,470.,1000.]:
            for damp in [1.,22.]:
                yield Trial(f'trial_{drive:g}_{cap:g}_{damp:g}',drive=drive,rise=.4 if drive==22. else 1.,
                            extra_pf=cap,extra_esr=damp)


def series(row,ns,data):
    t=np.linspace(0.,STOP,int(STOP*50)+1)
    vectors={k:np.interp(t,ns,d) for k,d in data.items()}
    return [dict(name=row['name'],time_ns=t[i],**{k+'_V':v[i] for k,v in vectors.items()}) for i in range(len(t))]


def run():
    parts=Paths()
    inputs,guide,pin=primary_sources(parts)
    executable=Path(shutil.which('ngspice')).resolve()
    solver=subprocess.check_output([executable,'--version'],text=True)
    RESULT.mkdir(parents=True,exist_ok=True)
    sections,curves=line_model(parts)
    uniform=match()
    need(uniform[-1]['max_error_mV']<2. and uniform[-1]['rms_error_mV']<.15,
         'Uniform ladder not converged')
    coverage=list(parts.coverage())
    results=[]
    trace=[]
    sequence=list(tests())
    for test in sequence:
        rec,ns,data=simulate(parts,curves[-1],test)
        print(test.name,'mV',round(rec['hot_peak_mV'],5),round(rec['openwire_peak_mV'],5),
              'ns',round(rec['hot_over5_ns'],3),'rx V',round(rec['rx_peak_V'],5),flush=True)
        results.append(rec)
        if test.name in ('nominal','drive_22_5_0.4','no_cap','trial_22_470_22'):
            trace.extend(series(rec,ns,data))
    need(results[0]['name']=='isolated' and results[0]['hot_peak_mV']<1.e-6,'Uncoupled control')
    extreme=max((r for r in results if r['name'].startswith('drive_')),key=lambda x:x['hot_peak_mV'])
    selected={'nominal',extreme['name'],'no_cap','trial_22_470_22'}
    refine=[]
    for t in sequence:
        if t.name not in selected:
            continue
        base,=[v for v in results if v['name']==t.name]
        for name,detail,fields in [('field',t,curves[0]),
              ('time',replace(t,step_ps=2.5),curves[1]),
              ('space',replace(t,pitch_mm=2.5,step_ps=2.5),curves[1]),
              ('fine',replace(t,pitch_mm=1.25,step_ps=1.25),curves[1]),
              ('gear',replace(t,pitch_mm=2.5,step_ps=2.5,method='gear'),curves[1])]:
            detail_row,ns,data=simulate(parts,fields,detail)
            print('refine',name,t.name,round(detail_row['hot_peak_mV'],6),flush=True)
            refine.append(dict(choice=name,**detail_row,
                          delta_mV=detail_row['hot_peak_mV']-base['hot_peak_mV']))
    tabs={'noise':results,'refinement':refine,'uniform':uniform,'sections':sections,
          'coverage':coverage,'trace':trace}
    for slug,t in tabs.items():
        table(RESULT/(slug+'.csv'),t)
    use=curves[-1][1]
    mutual=sum(g.length*use[g.gap].cm for g in parts.near)
    report=dict(board_sha256=digest(),inputs=inputs,files={k+'.csv':digest(RESULT/(k+'.csv')) for k in tabs},
              total_cm_pF=mutual,quasistatic_uV=VDD*mutual/100000*1.e6,
              paths_mm=parts.lengths,max_gap_mm=MAX_GAP,considered_mm=sum(g.length for g in parts.near),
              ngspice_sha256=digest(executable),version=solver,secondary=guide,pin=pin,
              note='One neighbor. Ideal rails, approximate via, connector, capacitor and input. No guaranteed comparator response.')
    write(RESULT/'study.json',report)
    print('cm pF',mutual,'charge-only µV',report['quasistatic_uV'])


if __name__=='__main__':
    run()
