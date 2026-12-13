"""Explore the location of both protective diodes relative to Riso."""
import argparse
from dataclasses import replace
import numpy as np

from desat import ROOT,Detector,corners,analyse,reference,swept,digest,write
from drive_cases import first


def survey():
    data=[]
    profiles=dict(first())
    sha=digest()
    for test,which,sets in [
          ('p_normal_full','L',('study','coupling','cold')),
          ('p_loose_full','L',('coupling','cold')),
          ('p_loose_full','H',('cold','late')),
          ('p_weak_full','H',('early','leak'))]:
        p=profiles[test]
        observed=reference(test,p)
        for placement in ['N','Z','NZ']:
            for r in (1000.,2200.,3300.,4700.):
                label=f'{placement}-{r:.0f}'
                cases={k:replace(corners()[k],remote=placement,series=r) for k in sets}
                rec=list(swept((label+'/'+test,p),observed,which,cases,sha))
                print(label,test[2:-5],which,'pin min/max, max DA V and trip width ns',
                      np.round([min(j['minV'] for j in rec),max(j['maxV'] for j in rec),
                                max(j['anodeMaxV'] for j in rec),max(j['above_ns'] for j in rec)],4),flush=True)
                data.extend(rec)
        write(ROOT/'comparison.csv',data)


if __name__=='__main__':
    survey()
