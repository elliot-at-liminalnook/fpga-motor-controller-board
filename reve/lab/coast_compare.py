"""Select passive calibration and torque shaping using independent devices."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import gzip
import argparse
import numpy as np

from ..controller import coast,identify
from . import wire,openrotor as p,reciprocity as work
from .records import check,compare,csv_text,EVIDENCE,receipt

LOT='selection'
DEVICES=range(2110,2122)
MOTORS=('M83','N34','MJ','GBM','P')
VOLTAGE=('divider','local','fine')
SENSOR=('core','OA','poll')
CASES=('plain',)
INPUTS=[*work.INPUTS,__file__]

BLANKS='p_est sign_est encoder_est K_est skew_us time_error_us identity actual_scale_error_pct angle_rms_deg angle_peak_deg credible peak_shift peak_gain pattern changing rms_deg peak_deg offset_deg'.split()


def measure(dev,turns,mode,lot,i,speed,spin=False):
    try:
        f=coast.review(turns[:4],turns[4:],dev.case,mode)
    except identify.Refusal as e:
        missing={k:'' for k in BLANKS}
        return None,dict(fit=0,issued=0,wrong=0,success=0,why=str(e),**missing)
    w=f.warning(dev.case)
    fit=f.model
    result=p.score(dev,fit)
    freq=p.spinning(dev,fit,lot,i,speed,causal=spin)
    ok=bool(result['credible'])
    stats=dict(fit=1,issued=int(not w),wrong=int(not w and not ok),success=int(not w and ok),
        why=w,**result,peak_shift=f.peak_shift,peak_gain=f.peak_gain,pattern=f.check_pattern,
        changing=f.changing,**freq)
    check(list(stats)[5:]==BLANKS,'model results')
    return fit,stats


def reference(key):
    return 12. if key=='BW' else 144.


def trial(fn,lot,i,key,reader,sensor,kind,modes,causal=False,rate=p.FREQ):
    dev=p.setup(key,reader,sensor,lot,i,kind)
    turns=p.observations(fn,dev,lot,i,kind,rate=rate)
    speed=reference(key)
    fixed=dict(index=i,motor=key,rotor=reader,voltmeter=sensor,condition=kind,
               pairs=dev.machine.pairs,K=dev.machine.K,direction=dev.machine.order,
               enc_sign=dev.sensor.sign,age_us=dev.mean_age()*1.e6,
               volts=max(np.max(abs(x.line)) for x in turns),
               valid=int(all(x.valid for x in turns)),spin=speed,causal=int(causal))
    return dev,[(fit,dict(**fixed,mode=mode,**score)) for mode in modes
               for fit,score in [measure(dev,turns,mode,lot,i,speed,causal)]]


def compare_torque(dev,fit,key):
    if fit is None:return []
    summaries=[]
    for name,count in work.STRATEGIES:
        stats=work.physical(dev,fit,name,count)
        summaries.append(dict(**key,strategy=name+str(count),**stats,
                              match=int(stats['within'] and key['success'])))
    return summaries


def group(rows,fields):
    groups={}
    for r in rows:groups.setdefault(tuple(r[k] for k in fields),[]).append(r)
    for a,L in groups.items():yield dict(zip(fields,a,strict=True)),L


def quantile(rows,key,q=.95,absolute=True):
    if not rows:return ''
    values=np.asarray([r[key] for r in rows],float)
    return round(float(np.quantile(np.abs(values) if absolute else values,q)),7)


def summarize(rows,fields):
    out=[]
    for key,grouped in group(rows,fields):
        chosen=[r for r in grouped if r['issued']]
        failed=[r for r in grouped if not r['issued']]
        ok=sum(r['success'] for r in chosen)
        out.append(dict(**key,attempts=len(grouped),proposals=len(chosen),
            good=ok,wrong=len(chosen)-ok,declined_no_fit=sum(not r['fit'] for r in failed),
            declined_good=sum(bool(r['credible']) for r in failed),
            declined_bad=sum(r['fit'] and not r['credible'] for r in failed),
            id_error=sum(not r['identity'] for r in chosen),
            rms_p95=quantile(chosen,'angle_rms_deg'),peak_p95=quantile(chosen,'angle_peak_deg'),
            gain_p95=quantile(chosen,'actual_scale_error_pct'),time_p95=quantile(chosen,'time_error_us'),
            moving_p95=quantile(chosen,'rms_deg'),worst=quantile(chosen,'peak_deg',1.)))
    return out


def outcomes(torque,fields,attempts):
    result=[]
    for key,rows in group(torque,fields):
        # Conditions are shared by mapping variants and readers.
        chosen=[r for r in rows if r['issued']]
        upper=[r for r in rows if r['success']]
        result.append(dict(**key,attempts=attempts,fit=len(rows),
                    proposals=len(chosen),good=len(upper),successful=sum(r['match'] for r in rows),
                    rms_med=quantile(chosen,'rms_pct',.5),rms_p95=quantile(chosen,'rms_pct'),
                    worst=quantile(chosen,'worst_pct',1.),peak_p95=quantile(chosen,'peak_ratio'),
                    extra_heat_p95=quantile(chosen,'cu_pct',absolute=False),
                    transverse_p95=quantile(chosen,'transverse_pct')))
    return result


def batch(args):
    fn,i=args
    trials=[]
    torque=[]
    for key,reader,sensor,condition in product(MOTORS,SENSOR,VOLTAGE,CASES):
        dev,rows=trial(fn,LOT,i,key,reader,sensor,condition,coast.MODES)
        work.differential(dev.machine)
        for fit,item in rows:
            trials.append(item)
            torque.extend(compare_torque(dev,fit,item))
    return trials,torque


def write(name,sources,record):
    output=[]
    for suffix,data,compressed in sources:
        path=EVIDENCE/(name+'-'+suffix+'.csv'+('.gz' if compressed else ''))
        body=csv_text(data)
        if compressed:body=gzip.compress(body.encode(),compresslevel=6,mtime=0)
        compare(path,body,record)
        output.append(path)
    return output


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    lib,flags=wire.library()
    fn=wire.connect(lib)
    trials=[]
    torque=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for a,b in pool.map(batch,product([fn],DEVICES)):
            trials+=a
            torque+=b
            print(a[0]['index'],len(trials),len(torque),flush=True)
    attempts=len(DEVICES)*len(MOTORS)*len(SENSOR)*len(VOLTAGE)
    check(len(trials)==attempts*len(coast.MODES) and
          sum(x['fit'] for x in trials)*len(work.STRATEGIES)==len(torque),'selection coverage')
    capture=summarize(trials,['mode'])
    detail=summarize(trials,['rotor','voltmeter','mode'])
    shapes=outcomes(torque,['mode','strategy'],attempts)
    outputs=write('coast',[('models',capture,False),('options',detail,False),
        ('method',shapes,False),('trials',trials,True),('waveforms',torque,True)],record)
    # Keep torque separate. Simpler waveform when equally successful.
    selected=min((r for r in capture if r['good']>0),
                 key=lambda r:(r['wrong'],-r['good'],r['moving_p95']))
    policies=[r for r in shapes if r['mode']==selected['mode']]
    strategy=min(policies,key=lambda r:(-r['successful'],r['transverse_p95'],r['rms_p95']))
    print(selected,strategy)
    receipt('coast',INPUTS,dict(build=flags,selection=selected,waveform=strategy,lot=LOT,
            devices=list(DEVICES),attempts=attempts,motors=MOTORS,observers=SENSOR,
            voltage=VOLTAGE),record,outputs)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
