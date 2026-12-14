"""First excursion after an input-to-switch short on a logic regulator.

Keep the upstream supply at its initial delivered current into the faulty
stage, or make the source stiff. Solve charge transfer at constant effective
capacitance. Repeat selected cases using the maker's C(V) and a numerical ODE.
Do not extrapolate these results to component survival or time to damage.
"""
from dataclasses import dataclass
import itertools
import json
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from inventory import OUT,BOARD,digest,table,write,rows
from devices import INDUCTORS
from rail_caps import bank,net,stages
from logic_supply import topology
from inductor_curves import evaluate as inductance_chart


@dataclass(frozen=True)
class Fault:
    # V, A, Ω, µH, µF. All times are in microseconds.
    inlet:float
    output:float
    source:float
    load:float
    resistance:float
    inductance:float
    cin:float
    cout:float

    def equation(self):
        """Analytic transfer in µC. q=Cout (Vo-Vo0), iL=load+dq/dt.

        L q'' + R q' + q/Ceq = Vi0 - Vo0 - R load + (source-load)t/Cin.
        Infinite Cin fixes the inlet. Retain the initial inductor current.
        """
        l,r=self.inductance,self.resistance
        ce=1./(1./self.cin+1./self.cout)
        alpha=.5*r/l
        omega=math.sqrt(1./(l*ce)-alpha**2)
        slope=ce*(self.source-self.load)/self.cin
        shift=ce*(self.inlet-self.output-r*self.load-r*slope)
        u=-shift
        w=(alpha*u-slope)/omega
        def value(t):
            c,s=math.cos(omega*t),math.sin(omega*t)
            z=math.exp(-alpha*t)
            y=u*c+w*s
            charge=shift+slope*t+z*y
            i=self.load+slope+z*(omega*(w*c-u*s)-alpha*y)
            a=self.inlet+((self.source-self.load)*t-charge)/self.cin
            b=self.output+charge/self.cout
            return a,b,i
        return math.pi/omega,value

    def rise(self):
        period,value=self.equation()
        # Stop at the first crest. Some events do not reach every threshold.
        end=period
        if value(end)[2]<self.load-1.e-9:
            end=brentq(lambda t:value(t)[2]-self.load,period*.25,period)
        return end,value


def crossing(value,end,column,level):
    def limit(t):
        return value(t)[column]-level
    if limit(0.)*limit(end)>0:
        return None
    return brentq(limit,0.,end)


def evaluate(f,value,high,low,operating,absolute,isat):
    end,solve=f.rise()
    alarm=crossing(solve,end,1,high)
    inlet=crossing(solve,end,0,low)
    earliest=min((q for q in (alarm,inlet) if q is not None),default=None)
    op=crossing(solve,end,1,operating)
    danger=crossing(solve,end,1,absolute)
    # Isat is a stated inductance reduction, not a destructive current.
    peak=brentq(lambda t:solve(t)[0]-solve(t)[1]-solve(t)[2]*f.resistance,0.,end)
    sat=crossing(solve,peak,2,isat)
    return dict(source=value,initial_inlet_V=f.inlet,initial_output_V=f.output,
        source_A=f.source,load_A=f.load,series_ohm=f.resistance,L_uH=f.inductance,
        Cin_uF=f.cin if math.isfinite(f.cin) else 'stiff',Cout_uF=f.cout,trip_V=high,
        upstream_trip_V=low,operating_limit_V=operating,absolute_V=absolute,Isat_A=isat,
        operating_us=op,output_trip_us=alarm,input_trip_us=inlet,first_threshold_us=earliest,
        absolute_us=danger,saturation_us=sat,inductor_at_absolute_A=None if danger is None else solve(danger)[2],
        available_us=None if danger is None or earliest is None else danger-earliest,
        extrapolated_at_absolute=danger is not None and sat is not None and sat<danger)


def ode(f,cin,cout,stop,level):
    def rhs(t,y):
        a,b,i=y
        return [(f.source-i)/cin(a),(i-f.load)/cout(b),(a-b-f.resistance*i)/f.inductance]
    def event(t,y):
        return y[1]-level
    event.terminal=True
    event.direction=1.
    ans=solve_ivp(rhs,(0.,stop),(f.inlet,f.output,f.load),method='DOP853',
                  events=[event],max_step=stop/125,rtol=1.e-9,atol=1.e-10)
    if not ans.success:
        raise ValueError(ans.message)
    return float(ans.t_events[0][0]) if len(ans.t_events[0]) else None


def chart(info,board,sheets,curves):
    """Use the independent manufacturer capacitance curves at actual voltage."""
    caps={}
    for name in info['refs'].split():
        code=board[name]['mpn']
        caps[code]=caps.get(code,0.)+1.e6*sheets[code]['nominal']
    selected=[(size,curves[code]['x_V'],curves[code]['fraction']) for code,size in caps.items()]
    def value(v):
        if not all(x[0]<=v<=x[-1] for _,x,_ in selected):
            raise ValueError('Outside maker data')
        return sum(size*np.interp(v,x,y) for size,x,y in selected)
    assert math.isclose(value(info['volts']),info['final_uF'])
    return value


def trace(f,cin,cout,inductor,bound,low,trip,operating,absolute,stop,steps=96):
    """Integrate only to the end of the chart or the absolute rating.

    Cap trial steps at the last known slope for event detection. The
    report stops at the first exit, including during the step itself.
    """
    def rhs(t,y):
        a,b,i=y
        return [(f.source-i)/cin(a),(i-f.load)/cout(b),
                (a-b-f.resistance*i)/inductor(min(i,bound))]
    def event(k,level,terminate=False):
        def crossed(t,y):
            return y[k]-level
        crossed.terminal=terminate
        crossed.direction=-1. if k==0 else 1.
        return crossed
    events=[event(0,low),event(1,trip),event(1,operating),event(1,absolute,True),event(2,bound,True)]
    ans=solve_ivp(rhs,(0.,stop),(f.inlet,f.output,f.load),method='DOP853',events=events,
                  max_step=stop/steps,rtol=1.e-9,atol=1.e-10)
    if not ans.success:
        raise ValueError(ans.message)
    times=[float(x[0]) if len(x) else None for x in ans.t_events]
    inlet,alarm,normal,danger,outside=times
    cell=min((t for t in [inlet,alarm] if t is not None),default=None)
    if outside is not None and danger is not None:
        raise ValueError('Ambiguous event order')
    return dict(input_trip_us=inlet,output_trip_us=alarm,operating_us=normal,
                first_threshold_us=cell,absolute_us=danger,axis_exit_us=outside,
                available_us=danger-cell if danger is not None and cell is not None else None,
                last_us=ans.t[-1],input_V=ans.y[0,-1],last_V=ans.y[1,-1],last_A=ans.y[2,-1],
                status='beyond chart' if outside is not None else 'ceiling' if danger is not None else 'time')


def run(folder):
    from metal import FOLDER
    sha=digest(BOARD)
    def read(key):
        return json.loads((folder/(key+'.json')).read_text())
    assert read('reconciliation')['board_sha256']==read('alarm-gap')['sha256']==sha
    board=read('board')
    topology(board)
    curves=read('bias-curves')
    sheets=read('chip-sources')
    budgets={(r['Load'],r['Rail']):r for r in rows(FOLDER/'rail-budget.csv')}
    alarms={r['Net']:r for r in rows(FOLDER/'monitor-window.csv') if r['Option']=='board'}
    screen=[]
    check=[]
    cut=[]
    magnetics={}
    nonlinear=[]
    rails=rows(folder/'local-rails.csv')
    for rail,ref,coil,operating,absolute in [('3V3','U902','L902',3.465,3.75),('5V','U901','L901',5.5,6.)]:
        code=board[coil]['mpn']
        device=board[ref]['mpn']
        if rail=='5V':
            assert code=='SRP7028A-6R8M' and device=='TPS62933DRLR'
            assert [q['net'] for q in sorted(board[coil]['pads'],key=lambda q:q['pin'])]==['DC_SW','5V']
            assert {p['pin']:p['net'] for p in board[ref]['pads'] if p['pin'] in ('3','4','5')}=={
                '3':'DRV15','4':'GND','5':'DC_SW'}
        l,_,tol,r,_,isat,_,_=INDUCTORS[code]
        actual_l,meta=inductance_chart(code,l,isat)
        magnetics[code]=meta
        feed=stages[rail].input
        inlet,output=(stages[k].volts for k in (feed,rail))
        before,after=(bank(board,curves,sheets,[net(k)],stages[k].volts) for k in (feed,rail))
        for load,source,h,z,plus in itertools.product(('study','high'),('finite','stiff'),
                (1.-tol*.01,1.,1.+tol*.01),(.90,1.,1.10),(0.,.02,.07)):
            current=budgets[load,rail]
            assert math.isclose(float(current['Voltage_V']),output)
            start=Fault(inlet,output,float(current['Input_A']),float(current['Output_A']),
                        r+plus,h*l,z*before['final_uF'] if source=='finite' else math.inf,z*after['final_uF'])
            result=evaluate(start,source,float(alarms[rail]['HighMax_mV'])*.001,
                       float(alarms[feed]['LowMin_mV'])*.001,operating,absolute,isat)
            screen.append(dict(rail=rail,part=ref,mpn=device,coil=coil,coil_code=code,load=load,
                               cap_scale=z,**result))
            high=max(float(i['normal_max_V']) for i in rails if i['rail']==rail)
            # Optimistic lower limit on the latest rising threshold. Set
            # the earliest possible trip right at normal maximum voltage,
            # neglect external divider spread, pin current and noise margin.
            # Compare the time available to each switch's published typical
            # delay. No credit for current trip or inductive clamping.
            for switch,least,most,delay in [('TPS25981',1.176,1.224,1.2),
                                    ('TPS25947',1.183,1.223,1.2),
                                    ('TPS25963',1.17,1.22,1.3),
                                    ('hypothetical',.995,1.005,.25)]:
                trip=high*most/least
                span,solve=start.rise()
                event=crossing(solve,span,1,trip)
                t=result['absolute_us']
                if t is None or event is None:
                    raise ValueError('Revise interruption comparison')
                cut.append(dict(rail=rail,example=switch,scenario=len(screen),source=source,
                      normal_high_V=high,ideal_late_V=trip,crossing_us=event,delay_us=delay,
                      spare_us=t-event-delay,after_saturation=result['extrapolated_at_absolute']))
            if h==z==1.:
                cv_in=chart(before,board,sheets,curves) if source=='finite' else lambda v:math.inf
                cv_out=chart(after,board,sheets,curves)
                for model,func,limit in [('plot',actual_l,meta['axis_A']),
                                         ('table_linear',lambda i:l*(1.-.2*i/isat),isat)]:
                    args=(start,cv_in,cv_out,func,limit,result['upstream_trip_V'],result['trip_V'],
                          operating,absolute,1.15*result['absolute_us'])
                    coarse=trace(*args,steps=24)
                    fine=trace(*args)
                    delta=abs(fine['last_us']-coarse['last_us'])
                    if fine['status']!=coarse['status'] or delta>.001:
                        raise ValueError('Refine nonlinear event calculation')
                    nonlinear.append(dict(rail=rail,source=source,load=load,scenario=len(screen),
                             model=model,code=code,series_ohm=start.resistance,refinement_us=delta,**fine))
            if h==z==1. and plus==.02:
                end=start.rise()[0]
                fixed=ode(start,lambda v:start.cin,lambda v:start.cout,end,absolute)
                shaped=ode(start,chart(before,board,sheets,curves) if source=='finite' else lambda v:math.inf,
                           chart(after,board,sheets,curves),end,absolute)
                assert abs(fixed-result['absolute_us'])<1.e-6
                check.append(dict(rail=rail,source=source,load=load,analytic_us=result['absolute_us'],
                                  fixed_us=fixed,varying_us=shaped,saturation_us=result['saturation_us']))
    table(folder/'supply-short.csv',screen)
    table(folder/'supply-short-check.csv',check)
    table(folder/'cutoff-study.csv',cut)
    table(folder/'supply-nonlinear.csv',nonlinear)
    for rail in ('3V3','5V'):
        part=[q for q in nonlinear if q['rail']==rail]
        print(rail,'reached ceiling within chart',sum(q['status']=='ceiling' for q in part),
              'of',len(part),'max step refinement µs',max(q['refinement_us'] for q in part))
    write(folder/'supply-short.json',dict(sha256=sha,cases=len(screen),validation=check,
          nonlinear=len(nonlinear),magnetics=magnetics,
          inputs={p.name:digest(p) for p in [FOLDER/'rail-budget.csv',FOLDER/'monitor-window.csv',
              folder/'board.json',folder/'bias-curves.json',folder/'chip-sources.json',folder/'alarm-gap.json',folder/'local-rails.csv']}))
    for r in check:
        print(r['rail'],r['load'],r['source'],'analytic, C(V), Isat in µs',
            *[round(a,4) if a is not None else 'unreached' for a in
              (r['analytic_us'],r['varying_us'],r['saturation_us'])])
    for netname in ('3V3','5V'):
        group=[r for r in screen if r['rail']==netname]
        reach=[r['absolute_us'] for r in group if r['absolute_us'] is not None]
        print(netname,len(group),'cases',len(reach),'reach ceiling',min(reach),max(reach),
              'µs before saturation',sum(r['absolute_us'] is not None and not r['extrapolated_at_absolute'] for r in group))
    for k in sorted({(q['rail'],q['example']) for q in cut}):
        group=[q for q in cut if (q['rail'],q['example'])==k]
        print(*k,'lowest spare µs',round(min(r['spare_us'] for r in group),4),
              'late at typical',sum(r['spare_us']<0. for r in group),
              'before saturation',sum(r['spare_us']<0. and not r['after_saturation'] for r in group))
    return screen


if __name__=='__main__':
    run(OUT/'live')
