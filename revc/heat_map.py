"""Integrate signed bridge measurements over a stationary or moving synthetic H job."""
import argparse
from dataclasses import asdict
import math
import numpy as np
import scipy
from scipy.interpolate import PchipInterpolator
from .held import HERE,EVIDENCE,need,digest,canonical,data_hash
from .baseline import save,tab,rounded
from . import stage,edge_map as em,edge_final

FIELDS='lo_upper_W lo_lower_W lo_driver_W lo_gate_resistor_W lo_snub_W hi_upper_W hi_lower_W hi_driver_W hi_gate_resistor_W hi_snub_W upper_uJ lower_uJ driver_uJ gate_resistor_uJ snub_uJ feed_uJ mean_60k_mV up_ns down_ns'.split()
LOSS='upper lower driver gate_resistor snub'.split()
R=.039
L=16.e-6
POLES=7
GEAR=8.
MOTOR=.08
SHUNT=.0005
LEADS=.001
IDLE=(.0003+.00052)*5   # controller in the gate driver only, W per phase


class Axis:
    def __init__(self,rows,fields=FIELDS):
        self.profile=rows[0]['profile']
        self.rail=rows[0]['rail']
        self.fields=fields
        self.ie=np.array([x['current'] for x in rows])
        need(self.ie[0]<0 and self.ie[-1]==-self.ie[0] and np.all(np.diff(self.ie)>0.)
             and all(x['profile']==self.profile and x['rail']==self.rail for x in rows),'Axis points')
        self.array=np.array([[row[k] for k in fields] for row in rows])
        need(np.isfinite(self.array).all(),'Invalid ordinate')
        self.pred=PchipInterpolator(self.ie,self.array,axis=0,extrapolate=False)

    def at(self,i,linear=False):
        i=np.asarray(i)
        need(np.min(i)>=self.ie[0] and np.max(i)<=self.ie[-1],'Outside switching table')
        if linear:
            return {k:np.interp(i,self.ie,self.array[:,j]) for j,k in enumerate(self.fields)}
        return dict(zip(self.fields,np.moveaxis(self.pred(i),-1,0),strict=True))


def approved(data):
    selected=[x for x in data if x['profile'] in em.THERMAL]
    need(len(selected)==len(em.GRID)*len(em.THERMAL) and
         all(x['eligible'] and not x['quality'] for x in selected),'Incomplete thermal map')
    return selected


def read_checked():
    return approved(edge_final.read())


def profiles(data):
    for name in em.THERMAL:
        points=[x for x in data if x['profile']==name]
        need([x['current'] for x in points]==list(em.GRID),'Current sweep incomplete')
        yield Axis(points)


def hold_out(points):
    # Predict alternate interior samples, keeping direct readings at
    # zero, at both limits and at every other level in each direction.
    for m in em.THERMAL:
        p=[x for x in points if x['profile']==m]
        for offset in (0,1):
            keep=[j in (0,len(p)-1) or v['current']==0. or j%2==offset for j,v in enumerate(p)]
            model=Axis([v for j,v in enumerate(p) if keep[j]])
            for j,x in enumerate(p):
                if keep[j]:continue
                parms={}
                for linear in (False,True):
                    loss=model.at(x['current'],linear)
                    tag='linear' if linear else 'cubic'
                    for avg,ex in [('dead_mV',['mean_60k_mV']),('up_ns',['up_ns']),('down_ns',['down_ns']),
                                   ('extra_uJ',[k+'_uJ' for k in LOSS]),
                                   ('steady_W',[a+k+'_W' for k in LOSS for a in ('lo_','hi_')])]:
                        fac=.5 if avg=='steady_W' else 1.
                        parms[tag+'_'+avg]=float(fac*sum(loss[k]-x[k] for k in ex))
                yield rounded(dict(profile=m,amp=x['current'],**parms))


def current_duty(peak,speed,points=1440):
    theta=np.arange(points)*math.tau/points
    angle=theta[:,None]-np.arange(3)*math.tau/3
    i=peak*np.cos(angle)
    if speed is None:return i,np.full_like(i,.5)
    omega=speed*GEAR
    emf=omega*MOTOR/1.5
    v=i*(R+SHUNT+LEADS)+emf*np.cos(angle)-omega*POLES*L*peak*np.sin(angle)
    # Use the centred motor voltages, excluding the additional drop
    # needed at each switch. No claim about command saturation.
    offset=.5*(v.max(axis=1)+v.min(axis=1))
    duty=.5+(v-offset[:,None])/48.
    need(np.min(duty)>=.08 and np.max(duty)<=.92,'Drive saturated')
    return i,duty


def losses(table,hz,peak,speed=None,points=1440,linear=False):
    need(table.rail==48. and peak>=0 and hz>0.,'Power sweep condition')
    i,duty=current_duty(peak,speed,points)
    values=table.at(i,linear)
    steady={k:(1.-duty)*values['lo_'+k+'_W']+duty*values['hi_'+k+'_W'] for k in LOSS}
    switched={k:values[k+'_uJ']*hz*1e-6 for k in LOSS}
    phase=sum(steady.values())+sum(switched.values())+IDLE
    upper=steady['upper']+switched['upper']
    lower=steady['lower']+switched['lower']
    def avg(f):return float(np.mean(np.sum(f,axis=1)))
    mean=avg(phase)
    total=phase.sum(axis=1)
    need(np.min(phase)>=0 and abs(avg(i**2)-1.5*peak**2)<1e-8,'Phase heat')
    return dict(profile=table.profile,kHz=hz/1000.,peak_A=peak,
            job='equal dwell' if speed is None else ('hold' if speed==0. else 'spin'),
            speed_rad_s='' if speed is None else speed,
            steady_W=avg(sum(steady.values())),switch_W=avg(sum(switched.values())),
            driver_idle_W=3.*IDLE,bridge_W=mean,phase_mean_W=mean/3.,
            high_phase_W=float(np.max(phase)),high_device_W=float(max(upper.max(),lower.max())),
            high_total_W=float(np.max(total)),low_total_W=float(np.min(total)),
            control_W=3.*IDLE+avg(steady['driver']+switched['driver']),
            resistor_W=avg(steady['gate_resistor']+switched['gate_resistor']),
            incremental_feed_W=avg(values['feed_uJ'])*hz*1e-6,
            windings_W=avg(i**2)*R,shunt_W=avg(i**2)*SHUNT,wires_W=avg(i**2)*LEADS,
            high_duty=float(duty.max()),low_duty=float(duty.min()))


def cases(tables):
    for table in tables:
        for peak in (0.,.05,2.,10.,30.,45.,60.):
            for hz in (40000.,60000.,100000.):
                analytic=stage.losses(stage.CHOICES['gan36'],48.,hz,peak)
                for speed in (None,0.,12.,-12.):
                    row=losses(table,hz,peak,speed)
                    linear=losses(table,hz,peak,speed,linear=True)
                    check=losses(table,hz,peak,speed,points=360)
                    row.update(first_order_W=analytic['bridge_W'],
                               change_W=row['bridge_W']-analytic['bridge_W'],
                               interpolation_W=linear['bridge_W']-row['bridge_W'],
                               mesh_W=check['bridge_W']-row['bridge_W'])
                    yield rounded(row)

def verify(record=False):
    data=read_checked()
    tables=list(profiles(data))
    rows=list(cases(tables))
    validation=list(hold_out(data))
    need(len(rows)==420 and len(validation)==270,'Heat coverage')
    for k in ('interpolation_W','mesh_W'):
        print(k,max(abs(x[k]) for x in rows))
    for k in ('dead_mV','up_ns','down_ns','extra_uJ','steady_W'):
        print('Alternate points',k,*(max(abs(z[s+'_'+k]) for z in validation)
                                      for s in ('linear','cubic')))
    # Check against independent totals at fixed currents on the
    # stationary waveform. The first phase always sees the peak.
    differences=[]
    for t in tables:
        for amp in (-60.,-30.,0.,30.,60.):
            group=[x for x in data if x['profile']==t.profile]
            for fraction in (.2,.5,.8):
                x,=[x for x in group if x['current']==amp]
                ref=em.ev.watts(x,60000.,fraction)
                v=t.at(amp)
                for k in LOSS:
                    p=(1-fraction)*v['lo_'+k+'_W']+fraction*v['hi_'+k+'_W']+.06*v[k+'_uJ']
                    differences.append(float(abs(p-ref[k])))
    need(len(differences)==375 and max(differences)<.00001,'Unexpected energy loss')
    meta=dict(sources={k:digest(HERE/k) for k in ('stage.py','heat_map.py','edge_final.py','event_pair.py',
             'reference/stage-switches.csv','evidence/edge-map.json','evidence/edge-check.json','evidence/edge-settle.json')},
             numpy=np.__version__,scipy=scipy.__version__,first_order=asdict(stage.CHOICES['gan36']),
             interpolation=data_hash(tab(validation).encode()),sweep=data_hash(tab(rows).encode()),
             comparisons=len(differences),max_delta_W=max(differences))
    save(EVIDENCE/'heat-map.csv',tab(rows),record)
    save(EVIDENCE/'heat-holdout.csv',tab(validation),record)
    save(EVIDENCE/'heat-map.json',canonical(meta),record)


if __name__=='__main__':
    par=argparse.ArgumentParser(description=__doc__)
    par.add_argument('--record',action='store_true')
    verify(par.parse_args().record)
