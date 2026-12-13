"""Separate seven device leads to bound how an assumed package changes sharing."""
import argparse
import numpy as np
from metal import Cache,FOLDER,BOARD,table
from loads import links
from sheets import Network,Process


def lead_split(R,amps,series):
    """Feed a passive reciprocal terminal network from one common electrode."""
    matrix=R+np.eye(len(R))*series
    w=np.linalg.solve(matrix,np.ones(len(R)))
    i=w*(amps/w.sum())
    assert np.ptp(matrix@i)<1.e-7 and abs(i.sum()-amps)<1.e-8
    return i


def unequal():
    # A 0.5 and a 1.5 mΩ strip receive 3:1. Adding 0.5 mΩ per
    # connection changes this to exactly 2:1, by Kirchhoff's law.
    R=np.diag([.5,1.5])
    a=lead_split(R,12.,0.)
    b=lead_split(R,12.,.5)
    assert np.max(abs(a-[9.,3.]))<1.e-9 and np.max(abs(b-[8.,4.]))<1.e-9


def sweep(m,source,sink,h,amps=60.):
    together=links(m.net)
    pins=together.pop(source)
    assert len(pins)==7
    for p in pins:
        together[p]=[p]
    tech=Process()
    n=Network(m,together,h)
    mat=n.compile(tech)
    # Transfer resistances relative to a common sink, with 1 A into
    # one pin at a time. The remaining same-net parts float.
    T=np.zeros((7,7))
    for i,p in enumerate(pins):
        v=mat.solve({p:1.,sink:-1.}).port
        T[:,i]=[v[q]-v[sink] for q in pins]
    assert np.max(abs(T-T.T))<1.e-7 and np.linalg.eigvalsh(T).min()>0.
    for r in [0.,.05,.1,.25,.5,1.]:
        i=lead_split(T,amps,r)
        sol=mat.solve({**dict(zip(pins,i)),sink:-amps})
        s=sol.summary()
        assert abs(i@T@i*.001-sol.watts)<1.e-7
        if not r:
            tied=Network(m,links(m.net),h).compile(tech).solve({source:amps,sink:-amps})
            st=tied.summary()
            assert abs(tied.watts-sol.watts)<1.e-7
            assert max(abs(st['pin_A'][p]-a) for p,a in zip(pins,i))<1.e-5
        via=np.abs(sol.barrel[n.diam<1]).max()
        yield [m.net,source,sink,amps,r,*i,i.max(),max(i)/(amps/7),sol.watts,via,
               float(i@i)*r*.001]


def run(c,h,out,keys):
    unequal()
    rows=[]
    for name in keys:
        m=c.read(name)
        cases=[('upper','shunt'),('upper','lower')] if name[0]!='D' else [('diode','negative')]
        for source,sink in cases:
            for row in sweep(m,source,sink,h):
                print(name,source,sink,row[4],np.round(row[5:12],3),'max',round(row[12],3),
                      'W',round(row[14],4),flush=True)
                rows.append(row)
    table(out/'pin-sharing.csv','Net Source Sink Total_A Series_mOhm P2_A P3_A P4_A P5_A P6_A P7_A P8_A '
          'Maximum_A RatioToEqual Board_W WorstVia_A AssumedLeads_W',rows)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--board',type=type(BOARD),default=BOARD)
    p.add_argument('--folder',type=type(BOARD),default=FOLDER)
    p.add_argument('--h',type=float,default=.07)
    p.add_argument('--nets',nargs='+',default=['AU_SW','BU_SW','D1_SW','D2_SW'])
    a=p.parse_args()
    run(Cache(a.folder/'metal.zip',a.board),a.h,a.folder,a.nets)
