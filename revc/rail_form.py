"""Eliminate one ideal voltage constraint without changing its current measurement."""
import argparse
from dataclasses import replace,asdict
from . import edge_trade as et, edge_map as em, driven as drv,edge_check as ec, edge_dc
from .baseline import rounded,tab,save
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need


def eliminate(body,boost):
    # Only one non-sensing branch can draw from the ideal floating rail.
    # The equivalent current source uses (bias minus local pin voltage).
    needle=f'Vdch hrail sw {boost:.12g}'
    sense='V(hrail,hpin)'
    pull='Bpullh hrail hpin '
    users=[s for s in body.splitlines() if 'hrail' in s.lower()]
    need(len(users)==2 and users[0]==needle and users[1].startswith(pull)
          and users[1].count(sense)>0,'Unexpected load on the floating source')
    other=body.replace(needle,'Vdch hrail sw 0').replace(sense,f'({boost:.12g}-V(hpin,sw))')
    need(other.lower().count('hrail')==2,'Unconverted floating references')
    return other


class Probe(drv.Driven):
    def body(self):return eliminate(super().body(),self.boost)


class SeededProbe(edge_dc.Alternative):
    def body(self):return eliminate(super().body(),self.boost)


class Translation(em.Mode):
    def task(self,i):
        original=super().task(i)
        return (SeededProbe if self.name in et.HOT else Probe)(**asdict(original))


def modified(m):
    return Translation(**vars(m))


def examples():
    for m in et.designs():
        if m.name in ('hot47','only_length','hotRC','hot2200','damped','largeRC'):
            for i in (-30.,30.):
                yield edge_dc.seeded(m) if m.name in et.HOT else m,i


def verify(record=False,local=False):
    if not em.transistor.device_model.MODEL.is_file():
        need(not local and not record,'Local model required')
        print('SKIP equivalent voltage source')
        return
    rows=[]
    failures=[]
    for m,i in examples():
        results={}
        # The unchanged Xyce simulation is the comparison point.
        for method,use in (('xyce',False),('ngspice',False),('ngspice',True)):
            t=modified(m) if use else m
            try:
                row,_=em.capture(t,i,solver=method,tail=395.)
                results[method,use]=row
            except (ValueError,RuntimeError) as err:
                loss=dict(profile=m.name,current=i,solver=method,adjusted=use,kind=type(err).__name__)
                if 'timestep =' in str(err):loss.update(diagnostic='step collapse')
                failures.append(loss)
                print('Unsolved',loss,flush=True)
        ref=results.get(('xyce',False))
        for (method,use),point in results.items():
            v=dict(profile=m.name,amp=i,solver=method,changed=int(use),quality=point['quality'],
                up=point['up_hash'],down=point['down_hash'],pin=point['pin_min_V'],
                peak=point['drain_V'],bridge=point['bridge_uJ'])
            for key in (*ec.LIMIT,'snub_peak_A','snub_uJ','upper_gate_nC','peak_channel_A'):
                v[key+'_difference']=point[key]-ref[key] if ref else ''
            rows.append(rounded(v))
        print(m.name,i,len(results),flush=True)
    need(len(rows)+len(failures)==36,'Unaccounted rail conversions')
    meta=em.gate_grid.info()
    meta.update(code=digest(HERE/'rail_form.py'),inputs=digest(EVIDENCE/'trade-grid.json'),
        failed=failures,table=data_hash(tab(rows).encode()))
    save(EVIDENCE/'rail-form.csv',tab(rows),record)
    save(EVIDENCE/'rail-form.json',canonical(meta),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    args=ap.parse_args()
    verify(args.record,args.local)
