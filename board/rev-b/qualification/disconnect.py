"""Open one routed item at a time on each hardware permission bus.

Adjacency here is specific to the three logic nets without zone fills.
An open via removes vertical conduction but retains each annulus.
Removing a routed segment drops that whole piece, including a possible tee.
Boolean replays use the schematic netlist only after the geometry test.
"""
from collections import defaultdict,Counter
from itertools import product
import json
import shapely as sh
from inventory import OUT,table,digest,write
from rail_caps import stages  # select the same board and field imports as the supply study
from metal import BOARD,Cache
from layout import k
from permission import G,V,Unit,PWM,LEGS,parse,extract

LINES={'DRIVER_EN':('R1519','UCC21750DWR',{14},0),
       'ALLOW_A':('R1615','SN74HCS08PWR',{2,10},0),
       'BLOCK_B':('R1715','SN74HCS32PWR',{5,13},1)}
VIA={.22:.50,.25:.55}


def reaches(adj,start,dead):
    if start in dead:
        return set()
    seen={start}
    todo=[start]
    while todo:
        k=todo.pop()
        for v in adj[k]:
            if v not in seen and v not in dead:
                todo.append(v)
                seen.add(v)
    return seen


def connected(copper):
    """Separate annuli are attached to a shared barrel node."""
    adj=defaultdict(set)
    events={}
    items=defaultdict(list)
    def link(a,b):
        adj[a].add(b)
        adj[b].add(a)
    for name,pad in copper.pads.items():
        items[0].append((name,pad))
    for k,(layer,w,x1,y1,x2,y2) in enumerate(copper.tracks):
        name='trace'+str(k)
        line=sh.LineString(((x1,y1),(x2,y2))).buffer(.5*w,quad_segs=24)
        items[layer].append((name,line))
        events[name]=dict(type='segment',layer=layer,x=x1,y=y1,to_x=x2,to_y=y2)
    for j,(x,y,d,ref,layers) in enumerate(copper.barrels):
        assert not ref and d in VIA and layers==list(range(6))
        name='barrel'+str(j)
        ring=sh.Point(x,y).buffer(VIA[d]/2,quad_segs=32)
        for layer in layers:
            key=name+'@'+str(layer)
            items[layer].append((key,ring))
            link(key,name)
        events[name]=dict(type='via',layer='all',x=x,y=y,to_x=x,to_y=y)
    for layer,things in items.items():
        labels,shapes=zip(*things)
        tree=sh.STRtree(shapes)
        for i,j in tree.query(shapes,predicate='intersects').T:
            if i<j and shapes[i].intersection(shapes[j]).area>1.e-9:
                link(labels[i],labels[j])
    if set(adj)!=set(copper.pads)|set(events)|{k for q in items.values() for k,g in q}:
        raise ValueError('Detached conductor')
    return adj,events


def cuts(net,board,copper):
    res,receiver,pins,safe=LINES[net]
    root=res+'.2'
    pulls=set()
    sinks=set()
    for key in copper.pads:
        r,p=key.split('.')
        item=board[r]
        nets={q['pin']:q['net'] for q in item['pads'] if q['pin'].isdigit()}
        assert nets[p]==net
        if key==root:
            assert item['mpn']=='RC0805FR-0733RL'
        elif r.startswith('R'):
            assert item['mpn']=='RC0603FR-0747KL' and p=='1' and nets['2']==(V if safe else G)
            pulls.add(key)
        else:
            assert item['mpn']==receiver and int(p) in pins
            sinks.add(key)
    if len(pulls)!=6 or len(sinks)!=12 or root not in copper.pads:
        raise ValueError('Check distribution contract')
    adj,events=connected(copper)
    ok=reaches(adj,root,set())
    if ok!=set(adj):
        raise ValueError('Check physical reconstruction '+str(set(adj)-ok))
    # A missing series part leaves all local resistors in place.
    events['part']=dict(type='series part',layer=0,x=board[res]['x'],y=board[res]['y'],to_x='',to_y='')
    for key,where in events.items():
        fed=reaches(adj,root,{key}) if key!='part' else set()
        detached=sinks-fed
        unheld=set()
        if net!='DRIVER_EN':
            unheld={p for p in detached if not pulls&reaches(adj,p,{key})}
        yield dict(net=net,source=res,item=key,**where,
                   isolated=len(detached),floating=len(unheld),
                   affected=' '.join(sorted(detached)),unbiased=' '.join(sorted(unheld)))


def replay(parts,board,net,affected,unheld,assume):
    """A broken conductor can isolate any subset of individual pins."""
    safe=LINES[net][-1]
    shifted={k:(m,p.copy()) for k,(m,p) in parts.items()}
    for key in affected:
        r,p=key.split('.')
        m,pads=shifted[board[r]['function']]
        assert pads[int(p)]==net
        pads[int(p)]=V if (assume[key] if key in unheld else safe) else G
    model=extract(shifted)
    missing=set()
    stops=0
    for side in 'HL':
        u=Unit(model)
        u.run()
        level={p:int(p.endswith(side)) for p in PWM}
        u.step(**level)
        expected={l+'.DRV'+side for l in LEGS}
        actual=set(u.gates())
        if not actual<=expected:
            raise ValueError('Unexpected drive command')
        if not (u.w['GRANTED'] and u.w['A_REL_INT'] and u.w['B_REL_INT']):
            raise ValueError('Check grant assumptions')
        missing.update(expected-actual)
        for trip in ('A_STOP','B_STOP','HOT_OK','CURRENT_OK','ARM_REQ','A_EXTERNAL','B_EXTERNAL'):
            test=Unit(model)
            test.run()
            test.step(**level)
            test.step(**{trip:0})
            test.off((net,side,trip))
            test.step(**{trip:1})
            test.off((net,side,'blind restart'))
            stops+=1
    return sorted(missing),stops


def check_artwork():
    # Avoid using a nominal flash diameter when the PCB defines another.
    src=k.LoadBoard(str(BOARD))
    for z in src.Zones():
        if z.GetNetname() in LINES and not z.GetIsRuleArea():
            raise ValueError('Permission copper zone requires an explicit cut model')
    for v in src.GetTracks():
        if v.GetNetname() in LINES and isinstance(v,k.PCB_VIA):
            d=v.GetDrillValue()/1.e6
            if d not in VIA or v.GetWidth(k.F_Cu)/1.e6!=VIA[d]:
                raise ValueError('Changed permission via dimensions')
    return True


def run(folder,strict=True):
    check_artwork()
    c=Cache()
    meta=json.loads((folder/'reconciliation.json').read_text())
    assert meta['board_sha256']==digest(BOARD)==c.header['sha256'] and not meta['mismatches']
    board=json.loads((folder/'board.json').read_text())
    parts=parse(folder/'fresh.xml')
    rows=[]
    scenarios={}
    for net in LINES:
        events=list(cuts(net,board,c.read(net)))
        for r in events:
            key=net,r['affected'],r['unbiased']
            if key not in scenarios:
                r1=key[1].split()
                r2=key[2].split()
                outcomes=[]
                if len(r2)>8:
                    raise ValueError('Too many uncontrolled receiver levels for exhaustive replay')
                for state in product((0,1),repeat=len(r2)):
                    absent,n=replay(parts,board,net,r1,r2,dict(zip(r2,state,strict=True)))
                    outcomes.append(dict(net=net,affected=key[1],unbiased=key[2],
                                 float_trial=' '.join(map(str,state)),missed=' '.join(absent),grant=1,
                                 stopped_and_latched=n))
                scenarios[key]=outcomes
            r['lost_drive_while_granted']=any(o['missed'] for o in scenarios[key])
        print(net,len(events),'single opens',sum(r['isolated']>0 for r in events),
             'isolate receivers,',sum(r['floating']>0 for r in events),'leave inputs floating')
        rows.extend(events)
    replays=[r for group in scenarios.values() for r in group]
    table(folder/'permission-cuts.csv',rows)
    table(folder/'permission-replay.csv',replays)
    result=dict(board_sha256=digest(BOARD),netlist_sha256=digest(folder/'fresh.xml'),
                counts=dict(Counter(r['type'] for r in rows)),scenarios=len(scenarios),
                cases=len(replays),stops=sum(q['stopped_and_latched'] for q in replays),
                isolated=sum(r['isolated']>0 for r in rows),floating=sum(r['floating']>0 for r in rows),
                grant_without_full_drive=sum(r['lost_drive_while_granted'] for r in rows))
    print(result)
    write(folder/'permission-cuts.json',result)
    if strict and result['floating']:
        raise ValueError('A single missing item can leave a mask input floating')
    return result


if __name__=='__main__':
    run(OUT/'live')
