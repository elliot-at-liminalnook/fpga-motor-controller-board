"""Compare two active coupled controllers to the reference, then perturb only the partner."""
from math import sqrt
from statistics import fmean
from . import coupled
from .trials import Runner, EVIDENCE, HERE, canonical, digest, need
from .baseline import save,tab,rounded

CASE=dict(periods=200,event='reverse',alter_us=6000)


def verify(record=False):
    native=Runner().run('turnaround',**CASE)
    rows=[]
    deviation=[]
    models=[]
    checks=[]
    for ticks,load in [(36,0.),(18,0.),(9,0.),(36,2.)]:
        case,info=coupled.run(ticks,f'turn_{ticks}_{int(load)}',load,**CASE)
        result=info.pop('result')
        if not models:
            programs=info
        models.append(info['program'])
        need(case.cycles[-1]['live']==3,'Unexpected interruption')
        peak=max(max(a[:3]) for a in result['max_predictor_error'])
        if not load:
            deviation.append(peak)
        for k,axis in enumerate('ab'):
            v=case.metrics(axis,8.)
            u=native.metrics(axis,8.)
            column=axis+'_mean_q_A'
            mismatch=sqrt(fmean((a[column]-b[column])**2
                     for a,b in zip(case.cycles,native.cycles)))
            if not load or k==1:
                need(mismatch<.1,'More than 1% of command cycle RMS difference')
                need(abs(v['mean_q_A']-u['mean_q_A'])<.02,'Final 2 ms partner mean differs by 20 mA')
                need(abs(v['final_rad_s']-u['final_rad_s'])<.001,'Joint speed comparison')
            rows.append(rounded(dict(exchange_ticks=ticks,extra_Nm=load,axis=axis,
                exchanges=result['count'],max_correction_A=max(result['max_predictor_error'][k][:3]),
                cycles_rms_diff_A=mismatch,mean_final_A=v['mean_q_A'],native_final_A=u['mean_q_A'],
                final_rad_s=v['final_rad_s'],native_rad_s=u['final_rad_s'],
                residual_J=v['balance_J'],electrical_closure=result['max_electrical_angle_closure'][k])))
        checks.append((result['versions'],result['count']))
        print('coupled',ticks,load,result['count'],f'max phase correction {peak:.5g} A',flush=True)
    need(deviation[0]<.001 and deviation[1]<.4*deviation[0] and deviation[2]<.4*deviation[1],
         'Review coupling convergence')
    # A 2 Nm extra load for 4 ms against a 0.2 kg m² joint changes speed
    # by -0.04 rad/s before accounting for the closed loop.
    expected=-2*.004/.2
    observed=rows[-2]['final_rad_s']-rows[0]['final_rad_s']
    need(abs(observed-expected)<.001,'No response to partner-only load')
    need(abs(rows[-1]['final_rad_s']-rows[1]['final_rad_s'])<.001,'Disturbance crossed channels')
    save(EVIDENCE/'partner.csv',tab(rows),record)
    report=dict(provenance={k:v for k,v in programs.items() if k!='program'},checks=checks,
                case=CASE,models=models[:3],source=digest(HERE/'partner_check.py'),
                runner=digest(HERE/'coupled.py'),predicted_change_rad_s=expected,
                actual_change_rad_s=observed)
    save(EVIDENCE/'partner.json',canonical(report),record)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
