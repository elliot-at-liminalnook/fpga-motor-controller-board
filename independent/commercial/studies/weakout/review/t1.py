import sys,json,time
sys.path.insert(0,sys.argv[1])
from independent.commercial.studies.weakout import joint as J
print(J.WORK, J.L.build())
ref=json.load(open(J.HERE/'results/faults.json'))['rows']
for w,u,m,g,s in [('moteus, check and voltage rule',31000,None,'8:1',-.12),('Revision E newest, monitor',32003,None,'15:1',.3),('Revision E early, monitor',31001,None,'8:1',-.3)]:
    q=[r for r in ref if r['way']==w and r['unit']==u and r['share']==s and not r.get('belief')][0]
    a=time.time(); r=J.one(w,u,q['motion'],q['t'],s,ratio=g); print(time.time()-a); print(q); print(r)
