"""Read decision evidence independently of the simulation and viewer code."""
import argparse
import csv
from collections import defaultdict
import cmath
import io
import math

from .held import HERE,EVIDENCE,need,canonical,data_hash
from .baseline import tab,save


def close(a,b,limit,label):
    need(math.isfinite(a) and math.isfinite(b) and abs(a-b)<=limit,
         f'{label} differs, {a} vs {b}, tolerance {limit}')


def read(name,inputs):
    def numeric(t):
        need(t is not None,'Short row')
        if not t:return None
        try:v=float(t)
        except ValueError:return t
        need(math.isfinite(v),'Non-finite entry')
        return v
    data=(EVIDENCE/(name+'.csv')).read_bytes()
    reader=csv.DictReader(io.StringIO(data.decode('utf-8')))
    need(reader.fieldnames and len(reader.fieldnames)==len(set(reader.fieldnames)),'Headers '+name)
    rows=[]
    for row in reader:
        need(None not in row,'Extra field '+name)
        rows.append({k:numeric(v) for k,v in row.items()})
    need(rows,'Empty '+name)
    inputs[name]={'sha256':data_hash(data),'rows':len(rows)}
    return rows


def keyed(rows,*fields):
    result={}
    for row in rows:
        key=tuple(row[k] for k in fields)
        if len(key)==1:key=key[0]
        need(key not in result,'Duplicate record '+str(key))
        result[key]=row
    return result


def split(rows):
    groups=defaultdict(list)
    for row in rows:groups[row['case']].append(row)
    for name,trace in groups.items():
        need(trace[0]['ms']==.05 and all(.04999<=b['ms']-a['ms']<=.25001 for a,b in
             zip(trace,trace[1:])),'Recording interval '+name)
    return groups


def pose(row,quantity='q'):
    # Complex rotation of each link, in mm. The elbow angle is relative.
    a=cmath.rect(240.,row['H_'+quantity])
    return a+cmath.rect(160.,row['H_'+quantity]+row['arm_'+quantity])


def drive_state(row,axis):
    return bool(row[axis+'_active'])


def power_integral(samples):
    # Each current is a mean over the previous 50 us. Place it at the midpoint.
    # Use adjacent-time quadrature and extend the two ends by half a frame.
    power=[26.1*(q['H_dc']+q['arm_dc']) for q in samples]
    widths=[(b['ms']-a['ms'])*.001 for a,b in zip(samples,samples[1:])]
    return math.fsum(dt*(a+b)/2 for a,b,dt in zip(power,power[1:],widths)) + \
        .000025*(power[0]+power[-1])


def motion(results,traces):
    index=keyed(results,'case')
    groups=split(traces)
    need(set(groups)=={f'{l}_{t}' for t in ('normal','fast','brake','touch')
                       for l in ('central-mcu','region','local')},'Motion inventory')
    audit=[]
    for label,g in groups.items():
        r=index[label]
        need(r['supply_V']==26.1 and r['fingers']==4,'Different fixture')
        close(g[-1]['ms'],r['frames']*.05,1.e-7,'Duration')
        gap=max(abs(pose(s).imag-s['z_mm']) for s in g)
        close(gap,0.,.00005,'End position')
        for axis in ('H','arm'):
            first=next((q['ms'] for q in g if q[axis+'_stop']),0.)
            close(first,.05*(r[axis+'_stop']+1),1.e-7,'Stop time')
            if first:
                # active is latched at frame start. stop controls the NEXT
                # pulse group. An active final frame is allowed at first.
                later=[q for q in g if q['ms']>first+1.e-6]
                need(later and all(not drive_state(q,axis) and q[axis+'_stop'] for q in later),
                     'Restart '+label)
        # Brake rows intentionally depart from the command after power loss.
        if r['test'] in ('normal','fast'):
            error=[abs(pose(q)-pose(q,'target')) for q in g]
            close(max(error),r['tip_peak_mm'],.001,'Peak path error')
            close(error[-1],r['tip_end_mm'],.0001,'End error')
        amount=power_integral(g)
        close(r['net_J'],r['in_J']-r['back_J'],.000003,'Net input')
        pct=100.*(amount/r['net_J']-1.)
        # A 1% independent resampling screen is smaller than the energy
        # difference between the two closest placements on the ordinary lift.
        close(pct,0.,1.,'Decimated energy '+label)
        audit.append(dict(case=label,rows=len(g),full_J=r['net_J'],
            integrated_J=round(amount,7),difference_pct=round(pct,6),
            position_discrepancy_mm=round(gap,8)))
    local=index['local_normal']
    base=index['region_normal']
    alternate=index['central-mcu_normal']
    need(base['net_J']<alternate['net_J']<local['net_J'],'Energy ranking changed')
    fast=index['local_fast']
    need(fast['arm_stop']==-1 and fast['H_stop']>=0 and fast['tip_end_mm']>100,'Fast failure')
    return audit,dict(nearby_J=base['net_J'],cabinet_J=alternate['net_J'],motor_J=local['net_J'],
           extra_moving_g=round(1000.*(local['moving_kg']-base['moving_kg']),3),
           saving_pct=round(100.*(1.-base['net_J']/local['net_J']),4),
           stop_ms=round(.05*(fast['H_stop']+1),3),end_error_mm=fast['tip_end_mm'])


def reconstruct(a,b,height,stiffness):
    # Fit z and z' between retained endpoints with a cubic. Reconstruct
    # the maximum contact force in only the final 50 us of this interval.
    dt=(b['ms']-a['ms'])*.001
    z=a['z_mm']*.001
    diff=(b['z_mm']-a['z_mm'])*.001/dt
    v,w=a['velocity'],b['velocity']
    quadratic=(3*diff-2*v-w)/dt
    cubic=(v+w-2*diff)/(dt*dt)
    def at(t):
        penetration=z-height*.001+t*(v+t*(quadratic+t*cubic))
        closing=v+t*(2*quadratic+3*t*cubic)
        return 0. if penetration<=0 else stiffness*penetration+18.*max(0.,closing)
    return at(dt),max(at(dt-50.e-6*j/12) for j in range(13))


def contacts(results,traces):
    index=keyed(results,'case')
    groups=split(traces)
    peaks=[]
    for label,g in groups.items():
        r=index[label]
        stiffness=r.get('stiffness_N_m',r.get('wall_N_m'))
        for key,field in [('contact','force_N'),('latch','latch')]:
            first=next((s['ms'] for s in g if s[field]>=0 and (field=='latch' or s[field]>0)),0.)
            close(first,.05*(r[key]+1),1.e-6,'Contact chronology '+label)
        close(g[-1]['ms'],.05*r['frames'],1.e-6,'Contact duration')
        close(max(t['force_N'] for t in g),r['force_N'],1.e-6,'Contact peak')
        if r['gain']==0:need(all(q['seen_N']==0 for q in g),'Silent sensor reading')
        for a,b in zip(g,g[1:]):
            end,peak=reconstruct(a,b,r['wall_mm'],stiffness)
            close(peak,b['force_N'],.005,'Frame force '+label)
            peaks.append((abs(end-b['force_N']),abs(peak-b['force_N']),label,b['ms']))
    worst=max(peaks)
    return dict(cases=len(groups),intervals=len(peaks),endpoint_N=round(worst[0],7),
              endpoint_case=worst[2],endpoint_ms=worst[3],frame_N=round(max(x[1] for x in peaks),7))


def trips(rows):
    outcomes={}
    for stage in ('old','high','late','lower'):
        group=[x for x in rows if x['case'].startswith(stage+'_') and
               x['fault']=='backward' and x['steps']==1.]
        need(len(group)==10 and len(keyed(group,'volts','uH','inject'))==10 and
             all(r['guard']=='off' and r['divider']==stage for r in group),'Mixed trip conditions')
        bounds=set()
        for x in group:
            if stage!='old':
                latest=max(x['pos_A'],x['neg_A'])
                bound=latest+x['delay_ns']*.001*x['growth_A_us']
                close(bound,x['bound_A'],.000003,'Trip growth '+stage)
                bounds.add(round(bound,6))
        need(len(bounds)==int(stage!='old'),'Inconsistent cutoff')
        outcomes[stage]=dict(worst_A=max(x['H_peak_A'] for x in group),
                          bound_A=next(iter(bounds),None),stops=sum(x['H_trip']>=0 for x in group))
    need(outcomes['old']['worst_A']>72>outcomes['high']['bound_A']>
         outcomes['high']['worst_A'] and outcomes['late']['bound_A']>72>outcomes['late']['worst_A'],
         'Simulated peak and conditional bound must remain distinct')
    return outcomes


def precision(raw,pairs):
    actual=keyed(raw,'case')
    counts={}
    base={}
    for group in ('hot','tuned'):
        subset=[r for r in pairs if r['set']=='small' and r['method']==group]
        keyed(subset,'before')
        need(len(subset)==48,'Precision inventory')
        passed=wrong=0
        peak=0.
        for row in subset:
            v=actual[row['after']]
            need(v['group']==group and v['target_A']==row['target'] and
                 v['target_A'] in (-.05,0.,.05) and v['supply_V']==row['supply'] and
                 v['speed']==row['speed'] and v['L_uH']==row['L'],'Precision case alignment')
            identity=tuple(v[k] for k in ('supply_V','L_uH','target_A','speed','gear','scored'))
            need(identity==base.setdefault(row['before'],identity),'Unmatched retiming')
            allowed=20.+5.*abs(v['target_A'])
            err=1000.*(v['mean_A']-v['target_A'])
            close(err,row['new_mA'],.00001,'Current error')
            close(allowed,v['limit_mA'],.00001,'Precision target')
            inside=abs(err)<=allowed and v['first_stop']<0
            need(inside==(row['new_grade']=='inside'),'Precision disposition')
            passed+=int(inside)
            wrong+=int(v['target_A']*v['mean_A']<0)
            peak=max(peak,abs(err))
        counts[group]=dict(inside=passed,wrong_sign=wrong,max_error_mA=round(peak,6))
    need(len(base)==48,'Mismatched precision sets')
    return counts


def braking(grid,peaks,replay,refinement):
    summary=keyed(peaks,'case','metric')
    groups=defaultdict(dict)
    for row in grid:
        name=row['case']
        tick=round((row['at_ms']-12.05)*4)
        close(tick*.25+12.05,row['at_ms'],1.e-7,'Cut epoch')
        need(0<=tick<1068 and tick not in groups[name] and row['window_ms']==120.,
             'Duplicate or invalid interruption')
        need(row['hand_motion_mm']+1.e-5>=max(row['hand_drop_mm'],row['hand_rise_mm']),
             'Vertical displacement exceeds total motion')
        groups[name][tick]=row
    need(len(groups)==14 and len(summary)==196,'Interruption inventory')
    fields=('hand_motion_mm hand_drop_mm hand_rise_mm H_motion_deg arm_motion_deg work_J '
            'speed_fraction work_fraction balance_J late_rad_s mainH_Nm mainE_Nm backH_Nm backE_Nm').split()
    out={}
    for name,block in groups.items():
        need(len(block)==1068,'Missing epoch')
        for metric in fields:
            expected=summary[name,metric]
            k=round((expected['time_ms']-12.05)*4)
            close(expected['time_ms'],block[k]['at_ms'],1.e-7,'Wrong cut time')
            close(max(x[metric] for x in block.values()),expected['maximum'],1.e-7,'Maximum '+metric)
            close(block[k][metric],expected['maximum'],1.e-7,'Wrong cutoff at peak '+metric)
        out[name]={k:summary[name,k]['maximum'] for k in ('hand_motion_mm','arm_motion_deg')}
    need(len(keyed(replay,'case'))==58,'Exact starting states')
    max_error=0.
    for x in replay:
        error=abs(x['hand_motion_mm']-x['coarse_hand_motion_mm'])
        close(error,x['error_mm'],.000005,'Separate starting state')
        close(error,0.,1.,'Replay starting discrepancy')
        max_error=max(max_error,error)
    open_cases=[]
    for x in refinement:
        worse=max(abs(x['coarse_mm']-x['fine_mm']),abs(x['fine_mm']-x['finer_mm']))
        need((worse>1.)==(x['uncertainty']=='unresolved'),'Resolution classification')
        if worse>1.:open_cases.append(x['case'])
    need(open_cases==['light_broken'],'Preserve numerical failure')
    return dict(groups=out,max_restart_error_mm=round(max_error,6),
                unresolved=open_cases,epochs=len(grid),extrema=len(summary))


def supplies(loads,split_rows):
    base=[x for x in loads if x['layout']=='region' and x['run_m']==.70 and
          x['series']==9 and x['axes']==24 and x['contact_scale']==1. and x['wire_cooling_W_m2K']==8.]
    tests=keyed(base,'work','base_H_A','pulse_H_A','count')
    need(len(tests)==45,'Five duties at nine demands')
    for r in base:
        close(r['limit_A'],150*.95,1.e-7,'Operating budget')
        close(r['available_V'],26.1*.95,1.e-7,'Minimum allowed voltage')
        close(r['hub_W']/26.1,r['actual_A'],.00002,'Current at source')
        close(r['grant_A']+r['spare_A'],r['limit_A'],1.e-7,'Reserved headroom')
        ok=r['grant_A']<=142.5 and r['required_V']<=24.795
        need(ok==bool(r['admissible']),'Operating classification')
    requests=[tests['run',20,60,i] for i in range(3)]
    combinations=keyed(split_rows,'demand_left','demand_right')
    need(set(combinations)=={(a,b) for a in range(3) for b in range(3)},'Split budget cases')
    hidden=[]
    for pair,r in combinations.items():
        for axis,count in zip(('left','right'),pair):
            q=requests[int(count)]
            close(r[axis+'_A'],q['grant_A'],1.e-6,'Per-side reservation')
            close(r['calculated_'+axis+'_A'],q['actual_A'],1.e-5,'Per-side solution')
        total=r['left_A']+r['right_A']
        close(total,r['total_A'],1.e-6,'Combined reservation')
        both=max(r['left_A'],r['right_A'])<=142.5
        need(both==bool(r['each_below_142_5']) and (total<=285.)==bool(r['total_below_285']),
             'Shared vs independent sources')
        if total<=285. and not both:hidden.append(pair)
    need(set(hidden)=={(0,2),(2,0)},'Masked branch overload')
    return dict(two_40_A=tests['run',20,40,2]['grant_A'],
           one_60_A=requests[1]['grant_A'],two_60_A=requests[2]['grant_A'],
           two_60_solved_A=requests[2]['actual_A'],two_60_holding_A=tests['hold',30,60,2]['grant_A'],
           all_30_A=tests['run',30,60,0]['grant_A'],all_30_solved_A=tests['run',30,60,0]['actual_A'],
           hidden_overloads=len(hidden))


def costs(designs,wiring,orders):
    prices=keyed(designs,'layout','units')
    need(len(prices)==39 and len({k[0] for k in prices})==13,'Matched installation set')
    for d in designs:
        close(d['drive_USD'],d['excluding_adapters_USD']+d['adapter_USD'],.002,'Adapter count')
        close(d['output_W'],1791.36,.00001,'Power match')
        close(d['joint_efficiency_pct'],100.*d['output_W']/d['steady_W'],.00001,'Joint efficiency')
        close(d['budget_A']-d['reserved_A'],d['spare_A'],.00001,'Allowance')
    for r in wiring:
        d=prices[r['layout'],1]
        for k,k2 in [('drive_USD','drive_USD'),('drive_kg','drive_kg'),('partial_kg','subtotal_kg'),
                     ('reserved_A','reserve_A'),('steady_W','move_W')]:
            close(d[k],r[k2],.00001,'Cross-study '+k)
        close(d['partial_kg']*1000.,r['branch_g']+r['shared_g'],.001,'Partial mass')
        for job,distance in [('H',0.),('arm',.24),('P',.4)]:
            trunk=.85 if r['layout'] in ('region','local') else 0.
            close(trunk+r[job+'_feed_m']+r[job+'_phase_m'],1.1+distance,1.e-8,'Unequal cable run')
    programs=keyed(orders,'custom','alternative','axes','robots')
    need(len(programs)==1800,'Price combinations')
    first={}
    for r in orders:
        n,axes=r['robots'],r['axes']
        mult=axes/24
        local,bought=r['custom_USD'],r['buy_USD']
        allowance=r['nonrecurring_USD']
        need(allowance==100000. and 1<=n<=100 and n.is_integer() and axes in (24,48),'Order assumptions')
        if n*mult in (1,10,100):
            a,b=[prices[r[k],n*mult] for k in ('custom','alternative')]
            close(local,a['drive_USD']*mult,.002,'Custom order')
            close(bought,b['drive_USD']*mult,.002,'Commercial order')
            close(r['market_adapter_USD'],b['adapter_USD']/24,.00002,'Adapter allocation')
        # Price of all purchased hardware without the open interface.
        other=bought-r['market_adapter_USD']*axes
        close((local-other)/axes,r['recurring_tie_USD'],.0001,'Tie at equal recurring cost')
        close((local+allowance/n-other)/axes,r['program_tie_USD'],.0001,'Tie with development')
        net=bought*n-(local*n+allowance)
        close(net,r['program_net_USD'],.11,'Whole order difference')
        close(bought-local,r['saving_USD'],.0011,'Per robot difference')
    for a in ('region','region-star','pair'):
        for b in ('buy','buy-near','buy-n1'):
            for axes in (24,48):
                order=[programs[a,b,axes,k] for k in range(1,101)]
                first[f'{a}/{b}/{axes}']=next((k for k,z in enumerate(order,1)
                    if z['buy_USD']*k>=z['custom_USD']*k+100000.),None)
    single=prices['region',1]
    alternative=prices['buy',1]
    recovery=first['region/buy/24']
    need(recovery and recovery>1,'Order recovery')
    return dict(nearby_USD=single['drive_USD'],purchased_USD=alternative['drive_USD'],
           saving_USD=round(alternative['drive_USD']-single['drive_USD'],2),
           interface_tie_USD=round((single['drive_USD']-alternative['excluding_adapters_USD'])/24,4),
           partial_kg=single['partial_kg'],partial_USD=single['priced_USD'],
           crossing_USD=[programs['region','buy',24,i]['program_net_USD'] for i in (recovery-1,recovery)],
           recovery=first)


def verify(record=False):
    inputs={}
    def data(*tags):
        return tuple(read(k,inputs) for k in tags)
    table,arm=motion(*data('routed-arm-results','routed-arm-traces'))
    fields=dict(
        motion=arm,
        approach=contacts(*data('approach-results','approach-traces')),
        progress=contacts(*data('progress-results','progress-traces')),
        trip=trips(*data('arm-trip')),
        precision=precision(*data('hot-path-trials','hot-path-pairs')),
        braking=braking(*data('cut-scan-grid','cut-scan-peaks','cut-scan-agreement','arm-loss-refinement')),
        supplies=supplies(*data('full-output-loads','installed-choice-balances')),
        budgets=costs(*data('installed-choice-designs','routed-arm-inventory','installed-choice-programs')))
    body=tab(table)
    note=dict(inputs=inputs,source=data_hash((HERE/'reconcile.py').read_bytes()),
              motion_table=data_hash(body.encode()),checks=fields)
    save(EVIDENCE/'reconcile-motion.csv',body,record)
    save(EVIDENCE/'reconcile.json',canonical(note),record)
    print(len(inputs),'source tables,',sum(x['rows'] for x in inputs.values()),
          'records. Reproduced discrepancies remain on hold.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(**vars(ap.parse_args()))
