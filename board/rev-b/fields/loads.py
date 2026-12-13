"""DC current snapshots for RevB-H. Each dictionary injects A into the named pads."""
from functools import lru_cache
from metal import LEGS
from design import circuit


@lru_cache(None)
def model():
    return circuit()


def ref(key,n=1):
    return model().parts[key].ref+'.'+str(n)


def src(key):
    return [ref(key,n) for n in range(2,9)]


def links(net):
    if net=='FEED':
        return dict(pair=[ref('IN.PL1'),ref('IN.PL2')],shunt=[ref('IN.SH')])
    if net=='LINK':
        return {'branch':[ref('IN.SH',2)],**{k:[ref(k+'.QH',9)] for k in LEGS},
                **{k:[ref(k+'.RP')] for k in ('D1','D2')}}
    if net=='GND':
        return {'branch':[ref('IN.RT1'),ref('IN.RT2')],**{k:src(k+'.QL') for k in LEGS},
                **{k:src(k+'.Q') for k in ('D1','D2')}}
    if net in ('D1_SW','D2_SW'):
        k=net[:2]
        # Gate of the spare transistor is shorted to its source. The
        # drain-source body diode carries recirculation during release.
        return dict(negative=[ref(k+'.RN')],fet=[ref(k+'.Q',9)],diode=src(k+'.CLAMP'))
    k=net[:2]
    assert k in LEGS
    if net==k+'_SW':
        return dict(upper=src(k+'.QH'),lower=[ref(k+'.QL',9)],shunt=[ref(k+'.SH')])
    if net==k+'_MOTOR':
        return dict(shunt=[ref(k+'.SH',2)],lead=[ref(k+'.MOTOR')])
    raise ValueError(net)


def power_nets():
    return ['FEED','LINK','GND','D1_SW','D2_SW']+[k+t for k in LEGS for t in ('_SW','_MOTOR')]


def loads(net):
    if net=='FEED':
        return {k:dict(pair=a,shunt=-a) for k,a in [('branch40',40.),('branch60',60.),('branch80',80.)]}
    if net in ('LINK','GND'):
        # In the forward direction, different windings source and sink
        # in each motor. Swap them to test the extreme return distance.
        far,other,near,mid=[('AW','BU'),('AV','BV'),('AU','BW'),('AV','BV')]
        if net=='GND':
            far,other,near,mid=other,far,mid,near
        def feed(pair,a):
            return {'branch':2*a,pair[0]:-a,pair[1]:-a}
        def regen(pair,a):
            return {'D1':-a,'D2':-a,pair[0]:a,pair[1]:a}
        seq={'far40':feed(far,20.),'far60':feed(far,30.),'far80':feed(far,40.),
             'swap60':feed(other,30.),'near60':feed(near,30.),'other60':feed(mid,30.),
             'single60':{'branch':60.,far[0]:-60.},'return60':regen(far,30.),
             'return120':regen(far,60.),'swap120':regen(other,60.),
             'cross60':{'D2':-60.,far[0]:60.}}
        if net=='GND':
            seq={k:{p:-i for p,i in a.items()} for k,a in seq.items()}
        return seq
    if net.startswith('D'):
        return {'dump':dict(negative=60.,fet=-60.),'release':dict(negative=60.,diode=-60.)}
    if net.endswith('_SW'):
        return {'upper':dict(upper=60.,shunt=-60.),'lower':dict(lower=-60.,shunt=60.),
                'exchange':dict(upper=60.,lower=-60.)}
    return {'wire':dict(shunt=60.,lead=-60.)}


def geometry(m):
    """Intervals in the direction of through-flow without active pads inside.

    Keep the comparison on the same longitudinal slice of the same net.
    Include all layers and the whole possible transverse span. Broad planes
    on either side of the motor area can give optimistic lower bounds.
    """
    net=m.net
    if net in ('LINK','GND'):
        return {key:(0,54.,80.) for key in ['far60','near60','return120']}
    if net=='FEED':
        return {'branch60':(0,21.5,24.)}
    if net.startswith('D'):
        return {}
    k=net[:2]
    if net.endswith('_MOTOR'):
        sh=m.pads[ref(k+'.SH',2)].bounds
        land=m.pads[ref(k+'.MOTOR')].bounds
        return {'wire':(0,*sorted([sh[0] if k[0]=='A' else sh[2],land[2] if k[0]=='A' else land[0]]))}
    sh=m.pads[ref(k+'.SH')].bounds
    upper=m.pads[ref(k+'.QH',8)].bounds
    lower=m.pads[ref(k+'.QL',9)].bounds
    y=sorted([upper[1],sh[3]] if k[0]=='A' else [upper[3],sh[1]])
    x=sorted([upper[0],lower[2]] if k[0]=='A' else [upper[2],lower[0]])
    return {'upper':(1,*y),'lower':(1,*y),'exchange':(0,*x)}
