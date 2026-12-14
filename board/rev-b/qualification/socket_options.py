"""Compare five added current-sharing resistors on the module input.

Hypothetical only. No change to layout, contacts or rail budget. Compare
5 and 90 mΩ contact examples at each of five supply terminals. Ground
and the three bank pairs have 90 mΩ contacts. Evaluate both all seated
and one open supply contact and identify the worst pin and voltage.
"""
from itertools import product
from pathlib import Path
import numpy as np

from inventory import BOARD,OUT,ROOT,DESIGN,digest,table,write
from part_evidence import read,need,verify_sha
from socket_power import initial,actual,calculate,contacts,grouping,states,balance,LIMIT

TRIMS=(0.,47.,82.,100.,120.,130.,150.,180.,220.,270.,330.,390.)
MODULE=(0.,20.,50.)
MINIMUM=4750.


def patterns(failed):
    for c in product('LH' if not failed else 'LHX',repeat=5):
        if c.count('X')==int(failed):
            yield ''.join(c)


def peers(label,added,module):
    if len(label)!=5 or any(c not in 'LHX' for c in label) or label.count('X')>1 or min(added,module)<0:
        raise ValueError('Invalid contact combination')
    series={'L':.98*added,'H':1.02*added,'X':0.}
    parts={'L':5.,'H':90.,'X':np.inf}
    resist=np.array([series[c] for c in label])
    return np.array([parts[c] for c in label])+resist+module,resist


def setup(ops,system,module,cfg):
    names=contacts('5V')
    z=system['5V']['r_mOhm']
    m=grouping('5V')
    b=initial(ops[0].case=='high')['5V']
    v=lambda op:np.array([op.pin['5V'][k] for k in names])
    raw=v(ops[0])
    # Ground redistribution is independent of how the module's constant
    # 5 V current divides. Only the common-mode voltage of this rail varies.
    vv=[]
    for op in ops:
        np.testing.assert_allclose(v(op)-v(op)[0],raw-raw[0],rtol=0.,atol=1.e-8)
        a,_=calculate(op,system,('equal',None,90.,90.,module),cfg)
        vv.append((a['core_low_mV'],op.name))
    i,u=balance(z,raw,b,m,np.full(len(b),90.+module))
    floor,event=min(vv)
    return z,raw,b,m,floor-u[0],event


def compare(ops,system,module,h):
    names=contacts('5V')
    z,v,b,m,offset,event=setup(ops,system,module,actual())
    for fail in (False,True):
        for trim in TRIMS:
            points=[]
            for label in patterns(fail):
                r,parts=peers(label,trim,module)
                i,u=balance(z,v,b,m,r)
                loss=parts*i*i
                k=int(np.argmax(abs(i)))
                points.append((abs(i[k]),u[0]+offset,label,names[k],loss.max(),loss.sum()))
            peak=max(points)
            lowest=min(points,key=lambda q:q[1])
            largest=max(q[4] for q in points)
            total=max(q[5] for q in points)
            yield dict(h_mm=h,case=ops[0].case,current_A=b.sum(),module_mOhm=module,one_open=fail,
                    added_mOhm=trim,patterns=len(points),max_A=peak[0],hot_pin=peak[3],hot_pattern=peak[2],
                    min_mV=lowest[1],event=event,low_pattern=lowest[2],
                    largest_mW=largest,total_mW=total,contact_screen=peak[0]<=LIMIT,
                    voltage_screen=lowest[1]>=MINIMUM,
                    both=lowest[1]>=MINIMUM and peak[0]<=LIMIT)


def run(folder):
    path=folder/'socket-power.json'
    raw=read(path)
    need(digest(BOARD)==raw['board_sha256'] and raw['limit_per_pin_A']==LIMIT,'Stale socket report')
    for k,v in raw['inputs'].items():
        verify_sha(DESIGN/k,v)
    paths=[path,Path(__file__).resolve(),Path(__file__).with_name('socket_power.py').resolve()]
    hashes={str(p.relative_to(ROOT)):digest(p) for p in paths}
    results=[]
    for h in (.07,.05):
        ops=list(states(OUT/'probe'/'dc'/f'{h:g}'/'rails',digest(BOARD),True))
        system=raw['transfer'][str(h)]
        for case in ('study','high'):
            cases=[op for op in ops if op.case==case]
            need(len(cases)==19,'Not all board states')
            for module in MODULE:
                results.extend(compare(cases,system,module,h))
    n=len(results)//2
    need(n==2*len(MODULE)*len(TRIMS)*2,'Missing combinations')
    pairs=list(zip(results[:n],results[n:],strict=True))
    delta={k:max(abs(a[k]-b[k]) for a,b in pairs) for k in ('max_A','min_mV','total_mW')}
    change=sum(int(a['both']!=b['both']) for a,b in pairs)
    print('Refinement',delta,change)
    for f in (False,True):
        for trim in TRIMS:
            g=[q for q in results[n:] if q['added_mOhm']==trim and q['one_open']==f and q['case']=='high']
            print('Open' if f else 'Seated',int(trim),round(max(v['max_A'] for v in g),4),
                  round(min(v['min_mV'] for v in g),3),round(max(v['total_mW'] for v in g),3),
                  all(v['both'] for v in g))
    need(hashes=={str(p.relative_to(ROOT)):digest(p) for p in paths},'Inputs changed')
    path=folder/'socket-options.csv'
    table(path,results)
    write(folder/'socket-options.json',dict(board_sha256=digest(BOARD),proposed=True,
        inputs=hashes,files={path.name:digest(path)},maximum_change=delta,classification_changes=change))


if __name__=='__main__':
    run(OUT/'live')
