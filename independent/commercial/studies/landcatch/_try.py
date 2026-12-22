import numpy as np
from . import model as M, study as S
n=0
for j in range(8):
    ps=M.lanes('tune',range(24),1.2,1,'windings + planned brake',None,S.at(j)); o=M.go(ps); vd=M.verdict(o)
    for i in np.flatnonzero(vd=='sinks')[:1]:
        p=ps[i]; oo,r=M.trace(p,250)
        print('moment',j,'i',i,'drift',1e3*oo['O_DRIFT'],'tf',p['TFAULT'],'BF',p['B_F'],'play',1e3*p['PLAY'],'kg',p['KGEAR'])
        for x in r[::8][:40]: print(' t%.0f s%.1f v%.2f g%.0f gear%.0f other%.0f mot%.0f y%.1f'%(1e3*x[0],1e3*x[1],*x[2:7],1e3*x[7]))
        n+=1
    if n>=2: break
