"""Exercise real exported pin numbers as a Boolean circuit, independently of the RTL.

Time here orders edges. No statement about minimum pulse width, metastability, or
analog components. A separate delayed pass represents each intentional RC clock.
"""
from xml.etree import ElementTree as ET
from collections import defaultdict
from itertools import product
import argparse
from design import G,V,OUT,LEGS,table

# Pin numbers from the part data sheets p3, transcribed in output-first order.
DUAL=((6,1,2,4,5),(8,9,10,12,13))
TRIPLE=((6,3,4,5),(8,9,10,11),(12,1,2,13))
QUAD=((3,1,2),(6,4,5),(8,9,10),(11,12,13))
INV=((2,1),(4,3),(6,5),(8,9),(10,11),(12,13))
MAP={'21':(all,DUAL),'11':(all,TRIPLE),'27':(lambda x:not any(x),TRIPLE),
     '08':(all,QUAD),'32':(any,QUAD),'14':(lambda x:not x[0],INV)}
GOOD=['POR_OK','PG33','AUX_OK','PG12','REG_OK','LOGIC_OK','BRAKE_RAIL_OK','VOLT_OK',
      'CURRENT_OK','HOT_OK','MOD_DONE']
for x in 'AB':
    GOOD.extend(x+'_'+s for s in ('AUX_PWR_OK','PH_OK','READY','DRV_OK','WD_OK','EXTERNAL','STOP'))
BAD=[x+'_BIAS_BAD' for x in LEGS]
BEFORE=['A_HELD','B_HELD','D1_PRESENT','D2_PRESENT']
PWM=[leg+'_PWM'+side for leg in LEGS for side in 'HL']


def parse(xml):
    root=ET.parse(xml).getroot()
    nets=defaultdict(dict)
    for net in root.findall('./nets/net'):
        name=net.get('name')
        for item in net.findall('node'):
            k=item.get('pin')
            if k.isdigit():
                nets[item.get('ref')][int(k)]=name
    parts={}
    for comp in root.findall('./components/comp'):
        key=comp.findtext("./fields/field[@name='Function']")
        parts[key]=(comp.findtext("./fields/field[@name='MPN']"),nets[comp.get('ref')])
    return parts


def extract(parts):
    comb,reg,delayed,drivers=[],[],[],[]
    for tag,(mpn,p) in parts.items():
        block,key=tag.split('.',1)
        if block not in ('PROOF','PERMITA','PERMITB','HOLD',*LEGS):
            continue
        if mpn.startswith('SN74HCS'):
            assert (p[7],p[14])==(G,V),tag
            code=mpn[7:9]
            if code=='74':
                for ids in ((5,6,3,2,1,4),(9,8,11,12,13,10)):
                    q,n,clk,d,r,s=map(p.get,ids)
                    assert s==V
                    if r!=G:
                        reg.append((q,n,clk,d,r))
            else:
                fn,sections=MAP[code]
                for dst,*src in sections:
                    comb.append((p[dst],fn,tuple(p[n] for n in src)))
        if key=='FAN' or tag=='PROOF.EN' or key.startswith('RDT'):
            comb.append((p[2],all,(p[1],)))
        if key in ['RARM','RTEST']:
            delayed.append((p[1],p[2]))
        if mpn=='UCC21750DWR':
            assert p[15]==V and p[9]==G
            drivers.append((tag,p[10],p[11],p[14]))
    assert len(drivers)==12 and len(reg)==6 and len(delayed)==4
    sources={o for o,fn,pins in comb} | {q for q,n,clk,d,r in reg} | {n for q,n,clk,d,r in reg} | {o for i,o in delayed}
    inputs=set(GOOD+BAD+BEFORE+PWM+[G,V,'ARM_REQ','A_KEY','B_KEY','A_REL_CMD','B_REL_CMD'])
    used={i for _,_,pins in comb for i in pins}|{i for _,_,clk,d,r in reg for i in (clk,d,r)}|{i for _,*pins in drivers for i in pins}
    assert not used-sources-inputs,used-sources-inputs
    return comb,reg,delayed,drivers


class Unit:
    def __init__(self,model):
        self.comb,self.reg,self.delayed,self.drivers=model
        self.w=defaultdict(int,{x:1 for x in GOOD+BEFORE+[V]})
        self.prev={}
        self.stuck={}
        self.step(POR_OK=0)
        self.step(POR_OK=1)

    def settle(self):
        w=self.w
        for _ in range(64):
            update={}
            for y,fn,pins in self.comb:
                update[y]=int(fn(tuple(w[i] for i in pins)))
            for q,n,clk,d,clr in self.reg:
                rising=w[clk] and not self.prev.get(q,0)
                self.prev[q]=w[clk]
                update[q]=(w[d] if rising else w[q]) if w[clr] else 0
                update[n]=1-update[q]
            update.update(self.stuck)
            if all(w[k]==v for k,v in update.items()):
                return
            w.update(update)
        raise AssertionError('Did not settle')

    def step(self,**changes):
        self.w.update(changes)
        self.settle()
        for src,dst in self.delayed:
            self.w[dst]=self.w[src]
        self.settle()

    def gates(self):
        return sorted(tag for tag,on,off,enable in self.drivers if self.w[on] and not self.w[off] and self.w[enable])

    def off(self,where):
        if self.gates() or self.w['GRANTED'] or self.w['A_REL_INT'] or self.w['B_REL_INT']:
            raise AssertionError((where,self.gates(),self.w['GRANTED']))

    def proof(self):
        self.step(A_STOP=0,B_STOP=0)
        self.step(A_STOP=1)
        self.step(B_STOP=1)

    def push(self):
        self.step(A_KEY=1,B_KEY=1)
        self.step(A_KEY=0,B_KEY=0)

    def run(self):
        self.proof()
        self.push()
        assert self.w['WAITING'] and not self.w['GRANTED']
        self.step(ARM_REQ=1)
        assert self.w['GRANTED'] and not self.w['WAITING']
        self.step(A_HELD=0,B_HELD=0,A_REL_CMD=1,B_REL_CMD=1)
        assert self.w['A_REL_INT'] and self.w['B_REL_INT']


def exercise(model):
    rows=[]
    for high,low in product([0,1],repeat=2):
        u=Unit(model)
        u.run()
        u.step(**{k:(high if k.endswith('H') else low) for k in PWM})
        want=sorted(l+('.DRVH' if high else '.DRVL') for l in LEGS) if high!=low else []
        assert u.gates()==want,(u.gates(),want)
        rows.append(('legal_PWM',f'{high}{low}','none',' '.join(want) or 'all off'))
    for name in ['unproved','one_stop','held_key','held_arm','early_arm','stale_pwm','support','open_dump']:
        u=Unit(model)
        if name=='one_stop':
            u.step(A_STOP=0)
            u.step(A_STOP=1)
        elif name=='held_key':
            u.step(A_KEY=1,B_KEY=1)
            u.proof()
        elif name=='held_arm':
            u.step(ARM_REQ=1)
            u.proof()
        elif name in ['early_arm','stale_pwm','support','open_dump']:
            u.proof()
            k={'early_arm':'ARM_REQ','stale_pwm':'BU_PWMH','support':'A_HELD','open_dump':'D2_PRESENT'}[name]
            u.step(**{k:int(name in ['early_arm','stale_pwm'])})
        u.push()
        u.step(ARM_REQ=1)
        u.step(AU_PWMH=1)
        u.off(name)
        rows.append(('rejected_start',name,'none','all off'))
    # Both stop loops, rails, heartbeat, current and temperature trips. Model a final
    # permissive wire short at the phase cells, independently on each of the two paths.
    for net in GOOD+BAD+['ARM_REQ']:
        for fault,value in [(None,None),('ALLOW_A',1),('BLOCK_B',0)]:
            u=Unit(model)
            u.run()
            u.step(**{p:1 for p in PWM if p.endswith('L')})
            assert len(u.gates())==6
            if fault:
                u.stuck[fault]=value
            level=int(net in BAD)
            u.step(**{net:level})
            u.off((net,'trip',fault))
            u.step(**{net:1-level})
            u.off((net,'recovery',fault))
            u.step(ARM_REQ=0,A_HELD=1,B_HELD=1,A_REL_CMD=0,B_REL_CMD=0,**{p:0 for p in PWM})
            u.push()
            u.step(ARM_REQ=1)
            u.step(AU_PWMH=1)
            u.off((net,'blind retry',fault))
            rows.append(('forced_trip',net,fault or 'none','trip, recovery and blind retry all off'))
    return rows


def negative_controls(parts):
    """Restore the a8f98b8 one-sided authorization. Each bypass must be detected."""
    changed={k:(m,p.copy()) for k,(m,p) in parts.items()}
    for x in 'AB':
        _,p=changed['PERMIT'+x+'.MON4']
        p[2],p[4],p[5]=x+'_WD_OK',x+'_SYS_OK','MOD_DONE'
    model=extract(changed)
    count=0
    for x,mask,level in [('A','ALLOW_A',1),('B','BLOCK_B',0)]:
        for sensor in ['WD_OK','EXTERNAL']:
            u=Unit(model)
            u.run()
            u.stuck[mask]=level
            u.step(AU_PWMH=1)
            u.step(**{x+'_'+sensor:0})
            u.off('mutant during fault')
            u.step(**{x+'_'+sensor:1})
            assert u.gates()==['AU.DRVH'],(x,mask,sensor)
            count+=1
    return count


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--partial',action='store_true')
    args=cli.parse_args()
    where=OUT/('partial' if args.partial else 'electrical')
    parts=parse(where/'netlist.xml')
    model=extract(parts)
    print(negative_controls(parts),'one-sided restart defects reproduced with planted wiring change')
    rows=exercise(model)
    table(where/'logic.csv','Case Input Stuck Outcome',rows)
    print(len(rows),'Boolean cases match, zero gate errors. No timing or physical fault coverage implied.')
