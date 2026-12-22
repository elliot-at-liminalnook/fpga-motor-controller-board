import json,collections
rows=json.load(open('d.json')); ref={(r['way'],r['unit']):r for r in rows if r['form']=='stop'}
for fo in dict.fromkeys(r['form'] for r in rows):
  for w in dict.fromkeys(r['way'] for r in rows):
    z=[r for r in rows if r['form']==fo and r['way']==w and fo!='stop']
    if not z: continue
    own=sorted(r['own'] for r in z if r['own'] is not None and 0<=r['own']<=(r['ended'] if r['ended'] is not None else 1e9))
    print(fo,'|',w[:28],len(z),'own',len(own),'slowest',round(own[-1],2) if own else None,'extra past %.1f'%max(r['past']-ref[w,r['unit']]['past'] for r in z),'apart %.0f'%max(r['apart'] for r in z),dict(collections.Counter(r['why'] for r in z)))
z=[r for r in rows if r['form']=='angle jump' and r['way'].startswith('Revision E newest')]
print(collections.Counter((round(r['share']*7*57.3),r['own'] is not None) for r in z))
