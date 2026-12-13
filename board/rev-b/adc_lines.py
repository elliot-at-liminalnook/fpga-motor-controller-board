"""Trace-based length and load estimates for six 18 MHz modulator channels."""
import csv
import math
import argparse
from collections import Counter,defaultdict

from design import CAD,OUT,BASE,circuit,table,LEGS
from layout import xy,TOP,BOT,k


def stack():
    with (OUT/'physical/impedance.csv').open() as f:
        rows=[x for x in csv.DictReader(f) if int(x['Gap_um'])==0]
    nominal=min((x for x in rows if x['Test']=='mesh'),key=lambda a:float(a['Grid_um']))
    cases=[nominal]+[x for x in rows if x['Test']=='sensitivity']
    assert len(cases)==3
    for row in cases:
        # For a lossless TEM equivalent, delay per unit length = Z0 C'.
        assert math.isclose(float(row['Z_ohm'])*float(row['Loaded_pF_m'])/1000,
                            float(row['Delay_ps_mm']),rel_tol=1e-9)
    return [(float(r['Z_ohm']),float(r['Delay_ps_mm'])/1000,float(r['Loaded_pF_m'])/1000) for r in cases]


def links(b):
    lengths=Counter()
    vias=Counter()
    layers=defaultdict(set)
    for t in b.GetTracks():
        n=t.GetNetname()
        if isinstance(t,k.PCB_VIA):
            vias[n]+=1
        else:
            lengths[n]+=t.GetLength()/1e6
            layers[n].add(b.GetLayerName(t.GetLayer()))
    fp={f.GetReference():f for f in b.GetFootprints()}
    c=circuit()
    for ix,leg in enumerate(LEGS):
        for role,tag,signal,pre in [('clock','CLK.LINE'+str(ix),'MCLK','CLK_DRV'),
                                    ('data',leg+'.SD','SD','DOUT')]:
            p=c.parts[tag]
            assert p.value==('33R' if role=='data' else '40R2')
            assert p.net(1)==leg+'_'+pre and p.net(2)==leg+'_'+signal
            points=[xy(fp[p.ref].FindPadByNumber(str(i)).GetPosition()) for i in (1,2)]
            gap=math.dist(*points)
            assert 1.3<gap<1.9
            n=p.net(2)
            assert layers[n]<={TOP,BOT} and layers[p.net(1)]=={TOP} and not vias[p.net(1)]
            assert lengths[n]>0. and lengths[p.net(1)]>0.
            yield leg,role,lengths[p.net(1)],gap,lengths[n],vias[n]


def screen(b,d):
    rows=[]
    geom=list(links(b))
    assert len(geom)==12
    for i,(z,t,c) in enumerate(stack()):
        for leg,role,lead,gap,length,count in geom:
            vspan=1.6*count
            # Time includes the series part pitch. The capacitance column
            # estimates trace metal only, omitting pads, pins and module.
            flight=(lead+gap+length+vspan)*t
            load=(lead+length)*c
            rows.append([leg,role,i,round(z,4),round(lead,5),round(gap,5),round(length,5),
                        count,round(flight,4),round(load,4)])
    table(d/'modulator-lines.csv','Phase Line Case Z_ohm DriverLead_mm R_pitch_mm Trace_mm Vias Flight_ns Trace_pF',rows)
    nominal=[row for row in rows if row[2]==0]
    for role in ('clock','data'):
        p=[a for a in nominal if a[1]==role]
        print(role,'nominal one-way ns',min(a[-2] for a in p),max(a[-2] for a in p),
              'capacitance without terminations pF',min(a[-1] for a in p),max(a[-1] for a in p))
    return rows


if __name__=='__main__':
    q=argparse.ArgumentParser()
    q.add_argument('name',nargs='?',default='physical')
    a=q.parse_args()
    f=CAD if a.name=='physical' else OUT/a.name
    b=k.LoadBoard(str(f/(BASE+'.kicad_pcb')))
    screen(b,OUT/a.name)
