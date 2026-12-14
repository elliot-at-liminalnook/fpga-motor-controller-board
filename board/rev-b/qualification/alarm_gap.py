"""Can a different divider guarantee protection at both module connectors?

For each alarm edge, intersect the values that avoid a trip under regulation
with the values that trip inside the selected socket range. Work in mV and
kΩ. No switching transients, module internals, comparator delay or turnoff
time. A negative interval is a static contradiction before allowing delay.
"""
from dataclasses import dataclass
import json
import math
from inventory import OUT,BOARD,table,write,digest
from supply_points import pairs,states,actual,window,shifted,stages
from guard_screen import RT,WINDOW


@dataclass(frozen=True)
class Cut:
    rail:str
    edge:str
    contact:str
    load:str
    target:float
    normal:float
    # Threshold at a socket is b + slope * upper resistor (kΩ).
    bmin:float
    bmax:float
    smin:float
    smax:float
    # At a hypothetical dedicated supervisor beside the sense divider.
    offset:float


def limits(cuts,edge,*,accuracy=None,move=0.):
    """Lower and upper setting bounds and the observations that determine them."""
    if edge not in 'LH' or len(edge)!=1 or not cuts:
        raise ValueError('Specify low or high edge with socket probes')
    lower=[]
    upper=[]
    for t in cuts:
        if t.edge!=edge or t.rail!=cuts[0].rail:
            raise ValueError('Mixed rails or direction')
        lo,hi=(t.target,t.normal+move) if edge=='L' else (t.normal+move,t.target)
        if accuracy is None:
            need=(lo-t.bmin)/t.smin
            allow=(hi-t.bmax)/t.smax
        else:
            if not 0.<=accuracy<1.:
                raise ValueError('Invalid trip error')
            need=(lo-t.offset)/(1.-accuracy)
            allow=(hi-t.offset)/(1.+accuracy)
        lower.append((need,t))
        upper.append((allow,t))
    return max(lower,key=lambda r:r[0]),min(upper,key=lambda r:r[0])


def threshold(db,kind,cfg,items,net,edge,*,tol=RT,setting=None):
    st=stages[net]
    letter,lo,hi=WINDOW[net]
    label='LIMIT.'+letter+edge
    fixed=(cfg.under,cfg.over) if net=='3V3' else (lo,hi)
    chosen=fixed[int(edge=='H')]
    for op in db:
        sense=op.get(net,label+'0')
        ground=op.gnd(label+'R',2)
        reference=op.gnd('LIMIT.REF',2)
        tap=op.get(net,st.top)
        sign=1 if edge=='H' else -1
        if setting is None:
            normal=shifted(op,cfg,net,sign)
        else:
            upper,lower,band,mode=setting
            if net!='3V3' or mode not in ('auto','forced'):
                raise ValueError('Unsupported candidate')
            voltage=495. if sign<0 else (505. if mode=='forced' else 510.)
            vg=op.gnd(st.control,st.ctl_pin)
            vret=op.gnd(st.low,2)
            ifb=sign*.070+(voltage+vg-vret)/(lower*(1.-sign*band))
            normal=voltage+vg+ifb*upper*(1.+sign*band)-tap
        # Compare the independently rearranged socket equations with
        # the production alarm calculation at the fitted value.
        corners=[]
        for side in (-1,1):
            b=2500.+side*(cfg.span+5.5)+reference
            slope=(1.+side*tol)*((b-ground)/(10.*(1.-side*tol))+side*cfg.bias_uA)
            v=b-sense+slope*chosen
            if tol==RT and not math.isclose(window(cfg,net,edge,side,op)-tap,v,abs_tol=1.e-7):
                raise ValueError('Threshold equation mismatch')
            corners.append((b-sense,slope))
        for r,k,m,n,p,g,lim in items:
            if n!=net or not k.startswith('SOM.'):
                continue
            local=op.get(net,k,p)-op.gnd(k,g)
            target=1000.*(lim.low if edge=='L' else lim.high)
            (a,d),(b,e)=corners
            yield Cut(n,edge,f'{r}.{p}-{g}',f'{kind} {op.case} {op.name}',target,local+normal,
                      a+local,b+local,d,e,ground-sense+local)


def search(cuts,edge):
    """Maximum symmetric relative error at a separate supervisor on the same taps."""
    a,b=limits(cuts,edge,accuracy=0.)
    if a[0]>=b[0]:
        return None
    # The low limit grows and high limit shrinks monotonically.
    # For positive input voltage their ratio determines the exact crossing.
    return (b[0]-a[0])/(b[0]+a[0])


def study(cuts,cfg):
    rail=cuts[0].rail
    edge=cuts[0].edge
    _,lo,hi=WINDOW[rail]
    installed=((cfg.under,cfg.over) if rail=='3V3' else (lo,hi))[int(edge=='H')]
    (need,n),(allow,m)=limits(cuts,edge)
    low=min(t.bmin+t.smin*installed for t in cuts)
    high=max(t.bmax+t.smax*installed for t in cuts)
    worst=min((t.normal-t.bmax-t.smax*installed) if edge=='L'
              else (t.bmin+t.smin*installed-t.normal) for t in cuts)
    guard=(low-cuts[0].target) if edge=='L' else (cuts[0].target-high)
    (a,_),(b,_)=limits(cuts,edge,accuracy=.005)
    eps=search(cuts,edge)
    return dict(rail=rail,edge=edge,probes=len(cuts),target_mV=cuts[0].target,
             installed_kohm=installed,min_trip_mV=low,max_trip_mV=high,no_trip_margin_mV=worst,
             fault_margin_mV=guard,required_min_kohm=need,required_max_kohm=allow,
             fits=need<allow,limiting_min=n.contact+' '+n.load,limiting_max=m.contact+' '+m.load,
             separate_max_error_pct=None if eps is None else 100.*eps,
             separate_half_pct_low_mV=a,separate_half_pct_high_mV=b,
             separate_half_pct_fits=a<b)


def run(folder):
    report=json.loads((folder/'local-rails.json').read_text())
    sha=digest(BOARD)
    assert report['sha256']==sha
    cfg=actual()
    items=list(pairs(json.loads((folder/'board.json').read_text())))
    solved={}
    setup=report['settings'][-1]
    for model in ('sample','probe'):
        path=OUT/model/'dc'/f"{setup['h_mm']:g}"/'rails'
        for name,key in setup['files'].items():
            if name.startswith(model+'/') and digest(path/name.split('/')[1])!=key:
                raise ValueError('Rail inputs changed')
        solved[model]=list(states(path,sha,True))
    results=[]
    moved=[]
    for net in ('3V3','5V'):
        bands={}
        for edge in 'LH':
            cuts=[r for label,db in solved.items() for r in threshold(db,label,cfg,items,net,edge)]
            assert len(cuts)==2*38*(52 if net=='3V3' else 40)
            bands[edge]=cuts
            s=study(cuts,cfg)
            results.append(s)
            print(net,edge,'early and late margin mV',round(s['no_trip_margin_mV'],3),
                  round(s['fault_margin_mV'],3),'requires kΩ ≥',round(s['required_min_kohm'],6),
                  'and ≤',round(s['required_max_kohm'],6),'trip error limit %',round(s['separate_max_error_pct'],4))
        # An ideal uniform shift changes the nominal output without any new
        # error. Is there even one shift that could fit both thresholds?
        # For L, first leave the minimum setting that trips on time. For H,
        # use the largest permissible setting. Both must avoid normal trips.
        (rl,_),_=limits(bands['L'],'L')
        _,(rh,_)=limits(bands['H'],'H')
        up=max(t.bmax+t.smax*rl-t.normal for t in bands['L'])
        dn=min(t.bmin+t.smin*rh-t.normal for t in bands['H'])
        moved.append(dict(rail=net,shift_min_mV=up,shift_max_mV=dn,possible=up<dn))
        print(net,'permissible ideal set point shift mV',round(up,4),round(dn,4))
    table(folder/'alarm-gap.csv',results)
    write(folder/'alarm-gap.json',dict(sha256=sha,local_rails_sha256=digest(folder/'local-rails.json'),
              input_shift=moved,windows=results))
    return results


if __name__=='__main__':
    run(OUT/'live')
