"""Challenge decision timing and arm faults in a new synthetic sensor population."""
import argparse
from . import reaction as r

INPUTS=[*r.INPUTS,r.__file__,'docs/rev-e/REACTION-TEST.md',r.EVIDENCE/'reaction.json']


def cases():
    for i in range(7050,7053):
        for label,extra in [('air_shared_fake_2790_1',4000),('slow_36',0),('slow_loaded',0),('fast_24',5200)]:
            for m in (0,2,4):
                yield label,m,i,'test',extra
    for i in range(7053,7056):
        for label,change in [('slow_loaded','unknown'),('region_fast','delay25'),
                 ('region_fast','worse'),('region_touch','reserve'),('wall_both_blind_2790_1','reserve')]:
            for m in (0,2,4):yield label,m,i,change,0


if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--record',action='store_true')
    q.add_argument('--workers',type=int,default=1)
    r.study('react_hold',list(cases()),INPUTS,**vars(q.parse_args()))
