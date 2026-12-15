"""Follow real controller states into a simulated loss of both drives."""
import argparse
from dataclasses import replace
import math
import numpy as np
from . import flex_arm as f
from .held import HERE,need,digest
from .baseline import rounded

arm=f.arm
STAGES=dict(level=400,lifting=1370,top=2600,lowering=3810)
SELECT=('base_level','base_lifting','base_top','base_lowering','base_broken','light_lowering',
        'light_broken','base_open','base_slow','base_late','light_both_main')


def test(label,cut=3810,period=2400,**changes):
    return f.Run(label,cut=cut,rest=cut+period,**changes)


def cases():
    for tag,p in (('base',f.BASE),('light',f.LIGHT)):
        for stage,frame in STAGES.items():
            yield test(tag+'_'+stage,frame,backup=p)
        for label,changes in (
                ('broken',dict(snapped=3)),('shoulder',dict(snapped=1)),
                ('elbow',dict(snapped=2)),('backup',dict(snapped=12)),
                ('both_main',dict(failed=3)),('both_back',dict(failed=12)),
                ('open',dict(failed=15)),('slow',dict(timing='slow')),
                ('late',dict(feed_delay=11.)),('broken_late',dict(feed_delay=11.,snapped=3)),
                ('more',dict(feed_delay=25.)),
                ('instant',dict(feed_delay=0.)),
                ('weak',dict(brake_hold=.45)),
                ('spring',dict(reserve=12000.)),('loose',dict(reserve_gap=.4)),
                ('extra',dict(load=.25,model_load=0.)),
                ('near',dict(layout='local')),('remote',dict(layout='central-mcu')),
                ('fine',dict(steps=2)),('fine_broken',dict(steps=2,snapped=3))):
            yield test(tag+'_'+label,backup=p,**changes)
    for tag,p in (('base',f.BASE),('light',f.LIGHT)):
        yield test(tag+'_finest',backup=p,steps=4)
        yield test(tag+'_finest_broken',backup=p,steps=4,snapped=3)
    for label,changes in (('missing',dict(failed=15)),('main',dict(snapped=3)),
                          ('fast',dict()),('late',dict(feed_delay=11.))):
        yield test('held_'+label,cut=2600,**changes)
    for at,suffix in ((1370,'up'),(3810,'down')):
        yield test('long_'+suffix,cut=at,period=4000)


def score(item,t,veto,stream,obs,x,u):
    base=f.score(item,t,veto,stream,obs,x,u)
    start=item.cut
    old=start-1
    h,e,hv,ev=[t[col] for col in ('H_q','arm_q','H_w','arm_w')]
    xh,zh=arm.fingertip(h,e,item.body())
    delta=np.hypot(xh-xh[old],zh-zh[old])
    at=start+int(np.argmax(delta[start:]))
    energy=t['H_energy']+t['arm_energy']
    # Include every step through the end. The long cases check for rebound.
    motion=np.stack((h,e,h+e))
    change=np.degrees(motion[:,start:]-motion[:,old:old+1])
    limb_end=(np.abs(motion[:,-100:]-motion[:,[-1]])*180./math.pi).max()
    brake_heat=sum(u[br+'_heat'][-1] for br in f.BRANCHES)
    active=[br for j,br in enumerate(f.BRANCHES) if not(item.snapped & 1<<j)]
    peak_rpm=max(base[br+'_rpm']/f.catch.BRAKES[item.units()[j][0]]['first_rpm']
                    for j,br in enumerate(f.BRANCHES))
    use=max(base[br+'_heat_J']/f.catch.BRAKES[item.units()[j][0]]['work_J']
            for j,br in enumerate(f.BRANCHES))
    during=np.abs(np.stack([u[br+'_w'][-100:] for br in active]))
    shaft_end=float(np.max(during))
    potential_h=arm.lb.model(item.body(),item.backup)
    def gravitational(h,e):
        return ((potential_h['shoulder_Nm']-potential_h['elbow_Nm'])*math.sin(h)
                +potential_h['elbow_Nm']*math.sin(h+e))
    kinetic=float(t['stored'][old])-gravitational(h[old],e[old])
    fall=(zh[old]-zh[start:])*1000.
    smallest=float(np.min(fall))
    actual=max(0.,float(np.max(fall)))
    return rounded(dict(**base,cut_ms=start*.05,window_ms=(item.frames-start)*.05,
                enabled=int(t['H_active'][old] and t['arm_active'][old]),
                h0_rad=float(h[old]),e0_rad=float(e[old]),hv0_rad_s=float(hv[old]),ev0_rad_s=float(ev[old]),
                initial_z_mm=float(zh[old])*1000.,loss_energy_J=kinetic,
                hand_drop_mm=actual,hand_rise_mm=max(0.,-smallest),hand_motion_mm=float(delta[at])*1000.,
                peak_after_ms=(at-old)*.05,H_motion_deg=float(abs(change[0]).max()),
                arm_motion_deg=float(abs(change[1]).max()),link_motion_deg=float(abs(change[2]).max()),
                last5_deg=float(limb_end),last5_rotor_rad_s=shaft_end,
                elapsed_J=float(energy[-1]-energy[old]),
                work_J=float(brake_heat),work_fraction=use,first_band_fraction=peak_rpm,
                crack_J=float(u['removed'][-1]),final_z_mm=float(zh[-1])*1000.))


def check(rows):
    d={r['case']:r for r in rows}
    need(list(d)==[t.label for t in cases()] and len(d)==len(rows),'Drive shutdown coverage')
    for z in d.values():
        need(z['cut']>0 and z['window_ms']>=120. and z['timing'] in ('fast','slow')
             and z['balance_check_J']<2.e-8 and z['force_N']==0. and z['work_J']>=0.,
             'Support inputs')
        if z['failed']==15:need(z['work_J']==0.,'Missing-brake heat')
        if z['separated']==0:need(z['crack_J']==0.,'Unexplained energy removal')
    grid=list(refinement(rows))
    need(len(grid)==4 and any(x['first']=='outside' for x in grid),
         'Missing observed 1 mm refinement failure')


def refinement(rows):
    d={r['case']:r for r in rows}
    for group in ('base','light'):
        for suffix,ref in (('','lowering'),('_broken','broken')):
            a,b,c=[d[group+'_'+k] for k in (ref,'fine'+suffix,'finest'+suffix)]
            need([t['steps'] for t in (a,b,c)]==[1,2,4] and
                 all(t['cut']==3810 and t['separated']==a['separated'] for t in (a,b,c)),
                 'Refinement conditions')
            delta=abs(a['hand_motion_mm']-b['hand_motion_mm'])
            extra=abs(c['hand_motion_mm']-b['hand_motion_mm'])
            yield rounded(dict(case=a['case'],coarse_mm=a['hand_motion_mm'],fine_mm=b['hand_motion_mm'],
                finer_mm=c['hand_motion_mm'],delta_mm=delta,change_mm=extra,
                first='within' if delta<1. else 'outside',second='within' if extra<1. else 'outside',
                uncertainty='unresolved' if max(delta,extra)>=1. else 'within example',
                dv_h=abs(a['hv0_rad_s']-b['hv0_rad_s']),dv_e=abs(a['ev0_rad_s']-b['ev0_rad_s']),
                initial_drop_J=abs(a['loss_energy_J']-b['loss_energy_J'])))


def state(item,t,u):
    start=item.cut-1
    return dict(case=item.label,ms=item.cut*.05,stored_J=t['stored'][start],
                **{m+'_'+key:float(t[m+'_'+key][start]) for m in arm.AXES for key in ('q','w')},
                **{m+'_'+key:float(u[m+'_'+key][start]) for m in f.BRANCHES for key in ('q','w')})


def verify(record=False):
    states=[]
    def retain(item,result,t,veto,stream,obs,x,u):
        states.append(state(item,t,u))
    rows,series,notes=f.execute(list(cases()),SELECT,score,retain)
    notes['inputs']['arm_loss.py']=digest(HERE/'arm_loss.py')
    check(rows)
    convergence=list(refinement(rows))
    for row in convergence:print(row)
    f.write('arm-loss',record,notes,results=rows,traces=series,states=states,refinement=convergence)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
