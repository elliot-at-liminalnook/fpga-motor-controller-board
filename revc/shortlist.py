"""Read back load torque for the two controller paths and test installed price reversals."""
import argparse
import cmath
import json
import math
from collections import defaultdict
from .baseline import rounded,tab,save
from .held import HERE,ROOT,WORK,EVIDENCE,digest,data_hash,canonical,need
from .reconcile import read,keyed,close

N=400  # one 50 Hz cycle at 20 kHz
AXIS=('arm','fpga')
WAVE=[cmath.exp(1j*math.tau*(k+.5)/N) for k in range(N)]


def unpack(lines):
    tail=defaultdict(list)
    count=defaultdict(int)
    for line in lines:
        # Stand reaction is the eleventh field in plant/dynamometer.hpp.
        fields=line.split(None,11)
        need(len(fields)==12,'Short dynamometer record')
        k=fields[0],int(fields[1])
        frame=int(fields[2])
        need(k[1] in (0,1) and frame==count[k] and frame<8*N,'Frame sequence or axis')
        count[k]+=1
        if frame>=4*N:
            target,y=float(fields[3]),float(fields[10])
            need(math.isfinite(target) and math.isfinite(y),'Non-finite load')
            tail[k].append((target,y))
    need(count and all(x==8*N for x in count.values()),'Truncated load record')
    return tail


def recover(tail,base,amplitude):
    need(len(tail)==4*N and amplitude!=0,'Torque interval')
    squared=[]
    for j,(command,load) in enumerate(tail):
        k=j%N
        close(command,base+amplitude*math.sin(math.tau*(k-k%10)/N),1.e-9,'Held trajectory')
        squared.append(((load-base)-amplitude*WAVE[k].imag)**2)
    # Average the four periods at equal phase. Project with a complex exponential.
    response=[math.fsum(tail[j][1]-base for j in range(k,4*N,N))/4 for k in range(N)]
    coefficient=2j*sum(v*z.conjugate() for v,z in zip(response,WAVE,strict=True))/(N*amplitude)
    rms=math.sqrt(math.fsum(squared)/len(squared))
    offset=math.fsum(response)/N
    residual=math.fsum((x-base-offset-amplitude*(coefficient*WAVE[j%N]).imag)**2
                       for j,(_,x) in enumerate(tail))/(4*N)
    wave_error=abs(coefficient-1)
    close(rms**2,offset**2+.5*(amplitude*wave_error)**2+residual,2.e-10,'Error decomposition')
    return dict(mean_offset_Nm=offset,gain=abs(coefficient),angle_deg=math.degrees(cmath.phase(coefficient)),
                rms_Nm=rms,residual_Nm=math.sqrt(residual),tone_error_pct=wave_error*100,
                tracking_error_pct=100*rms*math.sqrt(2)/abs(amplitude)),response


def dynamometer(inputs):
    profile=ROOT/'revb/profiles.json'
    jobs=json.loads(profile.read_text())
    inputs['profile']=digest(profile)
    proto=None
    scores={}
    observations={}
    for engine in AXIS:
        tag='dyno-'+engine
        manifest=EVIDENCE/(tag+'.json')
        source=WORK/(tag+'.txt')
        need(source.is_file(),'Replay revc.dyno first')
        evidence=json.loads(manifest.read_text())
        need(digest(source)==evidence['raw' if engine=='arm' else 'observed'],'Changed frame evidence')
        inputs[tag+'_raw']=digest(source)
        inputs[tag+'_manifest']=digest(manifest)
        if proto is None:proto=evidence['protocol']
        need(proto==evidence['protocol'] and len(proto)==17,'Unmatched force stimulus')
        scores[engine]=keyed(read(tag,inputs),'case','axis')
        need(evidence['report']==inputs[tag]['sha256'],'Edited score table')
        with source.open() as f:observations[engine]=unpack(f)
    keys={(c['motor']+'_'+c['label'],a) for c in proto for a in range(2)}
    need(len(keys)==34 and all(set(x[t])==keys for t in AXIS for x in (observations,scores)),
         'Missing matched trial')
    summary,signals=[],[]
    for c in proto:
        need(c['frames']==8*N and c['hz']==50,'Different experiment time')
        name=c['motor']+'_'+c['label']
        spec=jobs[c['motor']]
        rating=math.prod(spec[k] for k in ('continuous','kt','gear','eff'))
        for a in range(2):
            sign=1-2*a
            base=sign*rating*c['weight']
            amplitude=sign*rating*c['amplitude']
            record=dict(case=name,axis=a,gear=spec['gear'],supply_V=spec['bus'],
                        target_Nm=base,amplitude_Nm=amplitude,comparable=True)
            pair={}
            for engine in AXIS:
                old=scores[engine][name,a]
                new,values=recover(observations[engine][name,a],base,amplitude)
                for k,other,tol in [('mean_offset_Nm','error_Nm',1.e-6),('rms_Nm','rms_Nm',1.e-6),
                                    ('residual_Nm','other_Nm',1.e-6),('gain','gain',1.e-6),
                                    ('angle_deg','angle_deg',1.e-5)]:
                    close(new[k],old[other],tol,engine+' '+name+' '+k)
                close(old['target_Nm'],base,1.e-8,'Preload')
                close(old['amplitude_Nm'],abs(amplitude),1.e-8,'Torque amplitude')
                if old['result']!='running' or old['input']!='ok':record['comparable']=False
                record[engine+'_state']=old['result']
                record.update({engine+'_'+key:value for key,value in new.items()})
                pair[engine]=values
            if c['event']!='ok':record['comparable']=False  # also exclude its healthy partner
            summary.append(rounded(record))
            if not a and record['comparable'] and c['refinement']==1:
                signals.extend(rounded(dict(case=name,ms=(k+.5)/20,
                    goal_Nm=amplitude*z.imag,arm_Nm=pair['arm'][k],fpga_Nm=pair['fpga'][k]))
                    for k,z in enumerate(WAVE))
    need(sum(x['comparable'] for x in summary)==22 and len(signals)==10*N,'Unexpected case coverage')
    return summary,signals


def cost(orders):
    table=keyed(orders,'custom','alternative','axes','robots')
    result=[]
    for axes in (24,48):
        rows=[table['region','buy',axes,n] for n in range(1,101)]
        for n,motor in enumerate(rows,1):
            paired=table['pair','buy',axes,n]
            split=table['region-star','buy',axes,n]
            need(all(x['nonrecurring_USD']==100000. and x['buy_USD']==motor['buy_USD']
                     for x in (paired,split,motor)),'Changed purchase or development input')
            budget=motor['buy_USD']-motor['custom_USD']-100000/n
            close(budget*n,motor['program_net_USD'],.11,'Cost threshold')
            result.append(rounded(dict(robots=n,axes=axes,
                 spare_per_motor_USD=budget/axes,spare_order_USD=budget*n,
                 extra_separate_feeds_USD=(split['custom_USD']-motor['custom_USD'])/axes,
                 extra_paired_USD=(paired['custom_USD']-motor['custom_USD'])/axes)))
    return result


def thresholds(prices):
    out=[]
    for axes in (24,48):
        candidates=[x for x in prices if x['axes']==axes]
        need([x['robots'] for x in candidates]==list(range(1,101)),'Missing volume tier')
        for penalty in (0,.5,5,10,15,20,25,30,32,35,40):
            viable=[x['robots'] for x in candidates if x['spare_per_motor_USD']>=penalty]
            out.append(dict(axes=axes,custom_extra_per_motor_USD=penalty,winning_orders=len(viable),
                       first=viable[0] if viable else '',last=viable[-1] if viable else ''))
    return out


def verify(record=False):
    inputs={}
    summary,signals=dynamometer(inputs)
    prices=cost(read('installed-choice-programs',inputs))
    cuts=thresholds(prices)
    receipt=dict(program=digest(HERE/'shortlist.py'),helpers=digest(HERE/'reconcile.py'),
                 sources=inputs,outputs={},frames=8*N*len(summary)*2)
    for name,rows in [('force',summary),('cycles',signals),('prices',prices),('thresholds',cuts)]:
        text=tab(rows)
        receipt['outputs'][name]=dict(sha256=data_hash(text.encode()),rows=len(rows))
        save(EVIDENCE/('shortlist-'+name+'.csv'),text,record)
    save(EVIDENCE/'shortlist.json',canonical(receipt),record)
    print(receipt['frames'],'frame records, 22 paired comparisons and 200 volume checks. Estimates only.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
