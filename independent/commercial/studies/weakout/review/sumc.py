import json,math
rows=json.load(open('c.json')); ref={(r['way'],r['unit']):r for r in rows if r['share'] is None}
for mo in ('lower','lift','hold',None):
 for w in dict.fromkeys(r['way'] for r in rows):
  z=[r for r in rows if r['way']==w and r['share'] and (mo is None or r['motion']==mo)]
  if not z: continue
  own=[r for r in z if r['own'] is not None and (r['ended'] is None or r['own']<=r['ended'])]; m=max(z,key=lambda r:r['apart']); n2=[r for r in z if abs(r['share'])>=.12]
  ex=lambda r:r['past']-ref[w,r['unit']]['past']
  print(mo,w,'machines',len({r['unit'] for r in z}),'own',len(own),'/',len(z),'>2ms',sum(r['own']>2 for r in own),'slowest %.1f'%max(r['own'] for r in own),'apart %.0f'%m['apart'],(m['unit'],m['ratio'],m['share'],m['own'],m['why'],m['mon']),'>=12%%: apart %.0f past extra %.0f'%(max(r['apart'] for r in n2),max(map(ex,n2))),'all past extra %.0f'%max(map(ex,z)),'machines apart>10 any share',len({r['unit'] for r in z if r['apart']>10}),'>=12%',len({r['unit'] for r in n2 if r['apart']>10}))
