"""Find the cheapest provisional package under explicit access and performance screens."""
from collections import Counter
from .basket import JLC,PARTS,DRIVES,quote,study
from .. import study as T


def access(q):
    # Do not promote unknown stock to coverage. These are offers, not maker counts.
    demand=Counter()
    for x in q['lines']:
        if x['key'] in PARTS:
            demand[x['key']]+=x['buy']
    known={k:PARTS[k]['stock']/v for k,v in demand.items() if PARTS[k]['stock'] is not None}
    absent=[k for k in demand if k not in known]
    return dict(unknown=absent,known=known,offer_count=len(demand),
                makers=sorted({PARTS[k]['maker'] for k in demand}),
                minimum_cover=min(known.values()),pooled_demand=demand)


def search(n,shock,robust=True):
    # Evaluate service and electrical alternatives without using the manipulation test outcomes.
    possible=[]
    for design in DRIVES:
        if design=='ideal':continue
        if shock=='weak' and design!='robust':continue
        q=quote(n,design,shock)
        part=DRIVES[design]
        motor=next(m for m in study()['selection']['motors']
            if m['part']==('g100' if part=='kit' else part) and m['motor']!='drum100')
        if design in ('match50','match75'):
            from .gears import pick
            g=int(design[5:])
            revised=pick(g)
            scale=revised['radius_mm']/(4. if g==50 else 5.9)
            motor=dict(motor,weak_N=revised['weak_N'],moving_N=revised['weak_N']/.8,
                       angle_step_um=motor['angle_step_um']*scale)
        cpr=12 if part=='kit' else 16384
        reasons=q['blocks'][:]
        if robust and motor['weak_N']<6.55:reasons.append('force margin')
        # Screen the optional precision path at 1 gf over 7,750 N/m, before pad compliance.
        step=motor['angle_step_um']*16384/cpr
        if robust and step>9806.65/7750:reasons.append('angle step')
        if motor['moving_N']<6.55:reasons.append('nominal force')
        coverage=access(q)
        if robust and coverage['minimum_cover']<2.:reasons.append('under two batches in observed stock')
        possible.append(dict(design=design,price=q['installed'],step_um=step,
                        held=reasons,stock=coverage))
    ranked=sorted(possible,key=lambda x:(x['price'],x['design']))
    best=next((p['design'] for p in ranked if not p['held']),None)
    return dict(provisional=best,ranked=ranked,qualified=None)


def report():
    return {f'{n}.{k}.{mode}':search(n,k,mode=='precision') for n in (8,48,96)
           for k in ('base','motor_out','encoder_out','min100','amp_2x','no_US','steel_out',
                     'no_bus','original','no_shunt','stock99') for mode in ('nominal','precision')}


if __name__=='__main__':
    import sys
    r=report()
    T.check_or_save(T.EVIDENCE/'market_supply.json',T.pack(r),sys.argv[1:]==['--record'])
    for k,v in r.items():
        if k.startswith('8.'):print(k,v['provisional'])
