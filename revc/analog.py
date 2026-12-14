"""Reduce the sealed B evidence for use as one C benchmark. No board regeneration."""
import math
from .held import (EVIDENCE,HERE,ROOT,LEGS,PCB,OUTER,canonical,checkpoint,data_hash,digest,
                   need,table)

DEVICE=ROOT/'board/rev-b/fields/device.py'
GEN=HERE/'plant/sites.hpp'
INFO=EVIDENCE/'analog.json'
# Parameters of the held charge curve. The equation below is evaluated
# independently of the board simulation. Never import the held solver.
CURVES=((.018291,.303042,29.94838,.228199,.93623,0.,0.),
        (.583990,1.904685,30.38279,.497471,.97333,.01601332,112.88126))


def q_nC(x):
    return sum(a*x+b*c*(1.-math.exp(-x/c))+d*e*(1.-math.exp(-x/e))+
               s*(t*min(x,t)-.5*min(x,t)**2) for a,b,c,d,e,s,t in CURVES)


def unique(rows,**test):
    group=[row for row in rows if all(row[k]==value for k,value in test.items())]
    need(len(group)==1,f'Expected one result for {test}, got {len(group)}')
    return group[0]


def generate():
    need(digest(DEVICE)=='c0c369e7ef4834f1bb8302b610c3395d684c6fa440d232e270c057805ca3ac19',
         'Review the inherited output charge model')
    need(abs(q_nC(100.)/226.-1)<.001,'Nominal 100 V output charge')
    names=['site-events','phase-limits','shunt-gain']
    with checkpoint() as archive:
        data={n:archive.read('qualification/evidence/'+n+'.csv') for n in names}
    event,limits,sense=(table(data[n]) for n in names)
    info=dict(board=PCB,checkpoint=OUTER,device=digest(DEVICE),input={k:data_hash(v)
                for k,v in data.items()},curves=CURVES,
              pole_pF={str(v):2000*q_nC(v)/v for v in [24,36,48,50.4,100]},sites={})
    code=['#pragma once','// Derived by revc.analog from '+PCB,'namespace bench {',
          'struct Site {',
          '    double on[3],off[3],excess_uJ[3]; // 15, 30, 60 A. ns except energy',
          '    double cold_uOhm,hot_uOhm,trim_uOhm;',
          '    double into_A[3],from_A[3]; // earliest, nominal, latest',
          '};','constexpr Site sites[6][2]={']
    def nums(seq):
        return ','.join(f'{x:.12g}' for x in seq)
    for leg in LEGS:
        code.append('    { // '+leg)
        info['sites'][leg]={}
        for path,axis,s in [('lower','L',-1),('upper','H',1)]:
            vv=[unique(event,leg=leg,phase_A=str(float(s*cur)),active=axis,
                       bus_V='50.4',mode='routine' if cur<=30 else 'boost',selected='True')
                for cur in [15,30,60]]
            need(all(row['mesh']=='fine' and not row['omitted'] for row in vv),
                 'Use selected nominal assembled geometry')
            fields=['on10_ns','to1V_ns','stepExcess_uJ']
            values={k:[float(q[k]) for q in vv] for k in fields}
            rows=[unique(sense,key=leg,path=path,trial=temp) for temp in ('cold','reference')]
            gains=[float(q['effective_uOhm']) for q in rows]+[float(rows[1]['trim_uOhm'])]
            values['sense_uOhm']=gains
            for direction in ('into_motor','from_motor'):
                q=unique(limits,leg=leg,fitted='True',trial='reference',path=path,direction=direction)
                need(abs(500+float(q['added_uOhm'])-gains[1])<1.e-6,'shunt geometry')
                values[direction+'_A']=[abs(float(q[k+'_A'])) for k in ['earliest','nominal','latest']]
                need(sorted(values[direction+'_A'])==values[direction+'_A'],'Trip threshold order')
            code.append('        {'+','.join(nums(v) if k=='sense_uOhm' else '{'+nums(v)+'}'
                        for k,v in values.items())+'},')
            info['sites'][leg][path]=dict(values,events=[q['event'] for q in vv])
        code.append('    },')
    code.extend(['};',f'constexpr double pole_C={info["pole_pF"]["48"]*1e-12:.14g};',
                 '} // namespace bench',''])
    return '\n'.join(code),canonical(info)


def verify(record=False):
    for path,s in zip((GEN,INFO),generate()):
        if record:
            path.write_text(s)
        else:
            need(path.read_text()==s,'Analog evidence changed '+path.name)


if __name__=='__main__':
    import sys
    need(sys.argv[1:] in ([],['--record']),'Use optional --record only')
    verify(bool(sys.argv[1:]))
    print('12 switches, 36 simulated operating points and both shunt paths')
