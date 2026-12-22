"""Healthy joints with and without a 30 N push, real drive code: how close each check comes to its limit. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.guard.healthy moteus|reve FIRST LAST      printed to results/healthy_*_dev0.txt
"""
import sys, json, numpy as np
from independent.commercial.studies.guard import sim as S
who=sys.argv[1]
for kind in ('heavy','arm'):
    for i in range(int(sys.argv[2]), int(sys.argv[3])):
        u=S.unit('development', i, kind)
        for mo in ('lift','lower','hold'):
          for push in (None, dict(t=.45,dur=.15,n=30,angle=-1.2)):
            c=S.case(kind, who, 'f', u, S.PLANS[kind][mo], .9, armed=False, checks=dict(S.CHECK,emf=1e9,sum=1e9), push=push)
            r=S.run(c, trace=0)
            if r.err: print(kind, i, mo, r.err); continue
            print(kind,i,mo,'push' if push else '    ',' '.join(f"{k}={np.round(r['m_'+k],4).tolist()}" for k in ('track','fast','over','cross','law')),'emf/56',np.round(np.array(r['dc_emf'])/56,2).tolist(),'sum',np.round(r['dc_sum'],2).tolist(), r['drive_fault'], flush=True)
