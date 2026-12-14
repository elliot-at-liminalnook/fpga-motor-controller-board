"""Keep observed successes and escapes separate from the regression pass count."""
import argparse
import csv
from io import StringIO
from .trials import Runner, EVIDENCE, HERE, canonical, digest, need

EARLY={'sign','encoder','swap','pin','delay'}
EVENTS=['step','lost_a','lost_all','crc','clock','stop','external','supply','sign','encoder',
        'swap','pin','delay','stream','stale','stuck','stuck_rotor','stuck_joint','jump','reverse','zero','volts']


def rounded(d):
    return {k:(float(f'{x:.8g}') if isinstance(x,float) else x) for k,x in d.items()}


def tab(rows):
    stream=StringIO()
    w=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return stream.getvalue()


def save(path,s,record):
    if record:
        path.write_text(s)
    else:
        need(path.read_text()==s,'Changed case or outcome '+path.name)


def motion(x,reuse):
    observed=[]
    for ev in EVENTS:
        case=x.run('scan_'+ev,event=ev,alter_us=0 if ev in EARLY else 10000,periods=440,
                   trace_us=0,lag_us=120,reuse=reuse)
        end=case.cycles[-1]
        event=case.params['alter_us']*36
        cut=next((r['tick'] for r in case.events if r['tick']>=event and not r['granted']),None)
        last=case.summary['last_switch_tick'][0]
        coast=(last+1-event)/36 if (last+1)<case.summary['ticks'] else ''
        max_error=max(abs(r['a_mean_q_A']-r['a_observed_q_A']) for r in case.cycles[10:40])
        a=case.metrics('a',15.)
        b=case.metrics('b',15.)
        live=int(end['live'])
        # The simulated hardware, controller state, and testing instrument
        # can disagree. None stands in for either of the others.
        if ev in {'clock','stop','external','supply','lost_all','pin','sign'}:
            need(cut is not None and coast!='',ev+' missed the hardware stop')
            outcome='hardware grant withdrawn'
        elif ev in {'crc','stream','stale','jump','encoder','lost_a','stuck_rotor','stuck_joint'}:
            need(cut is None and live==2 and coast!='',ev+' channel isolation')
            outcome='A stopped, B continued'
        elif ev in {'swap','delay','stuck'}:
            need(cut is None and live==3 and coast=='',ev+' review changed detection')
            outcome='escaped during trial'
        else:
            need(cut is None and live==3,ev+' unintended stop')
            outcome='no trip expected'
        if ev=='step':
            need(9.5<a['mean_q_A']<10.5 and -10.5<b['mean_q_A']<-9.5 and
                 a['final_rad']>0>b['final_rad'] and max_error<.25,'nominal motion')
        if ev=='reverse':
            need(a['final_rad_s']<0<b['final_rad_s'],'direction reversal')
        if ev=='swap':
            need(a['final_rad_s']<0 and a['mean_q_A']<0 and a['rtl_q_A']>0,'miswired phase not observed')
        if ev=='delay':
            need(max_error>1.,'extra 120 us did not fail the independent timing screen')
        if ev=='clock':
            need(live==3 and 95.<coast<150.,'watchdog must remove gates without logic')
        if ev in {'sign','pin'}:
            need(case.summary['first_overcurrent'] and cut is not None,'trip expectation')
        need(a['max_kcl_A']<1.e-7 and b['max_kcl_A']<1.e-7,'phase sum')
        observed.append(rounded(dict(test=ev,outcome=outcome,at_us=int(event/36),
            first_no_grant_us='' if cut is None else (cut-event)/36,
            A_last_switch_end_us=coast,final_live=live,final_permission=int(end['permission']),
            A_peak_phase_A=max(r['a_phase_peak_A'] for r in case.cycles),
            A_start_disagreement_A=max_error,A_last_mean_A=a['mean_q_A'],A_last_RTL_A=a['rtl_q_A'],
            B_last_mean_A=b['mean_q_A'],A_end_rad=a['final_rad'],A_end_speed=a['final_rad_s'],
            B_end_speed=b['final_rad_s'],A_balance_J=a['balance_J'])))
    return observed


def precision(x,reuse):
    rows=[]
    grid={}
    for f in [1,2,4,8]:
        for angle in [0,10,20,30,40,50]:
            r=x.run(f'coherent_{angle}_{f}',A=.05,B=-.05,angle_deg=angle,locked=1,
                    periods=500,refine=f,reuse=reuse)
            need(r.cycles[-1]['live']==3,'unexpected interruption')
            for motor in 'ab':
                outcome=r.metrics(motor,15.)
                key=(angle,motor)
                if f==1:
                    grid[key]=outcome['mean_q_A']
                delta=outcome['mean_q_A']-grid[key]
                rows.append(rounded(dict(refinement=f,axis=motor,electrical_deg=angle,
                    command_A=r.params[motor.upper()],vs_base_A=delta,**outcome)))
    need(len(rows)==48 and max(abs(c['vs_base_A']) for c in rows)<.002,
         'Review sensitivity to integration step')
    return rows


def verify(record=False,reuse=False):
    x=Runner()
    if reuse and not record:
        raise ValueError('Verification requires fresh results')
    report=dict(**x.info,runner=digest(HERE/'trials.py'),score=digest(HERE/'baseline.py'),
        cases=dict(early=sorted(EARLY),events=EVENTS))
    save(EVIDENCE/'baseline.json',canonical(report),record)
    faults=motion(x,reuse)
    save(EVIDENCE/'events.csv',tab(faults),record)
    print('trial events',len(faults),'escapes',[r['test'] for r in faults if 'escaped' in r['outcome']],flush=True)
    near=precision(x,reuse)
    save(EVIDENCE/'small.csv',tab(near),record)
    print('small current',len(near),'max mean change on refinement (A)',
          max(abs(r['vs_base_A']) for r in near))


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--record',action='store_true')
    args.add_argument('--reuse',action='store_true',help='Assemble a first report from checked logs only')
    p=args.parse_args()
    verify(p.record,p.reuse)
