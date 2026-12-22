import json,math,collections,sys
rows=json.load(open(sys.argv[1])); ref={(r['way'],r['unit']):r for r in rows if r['share'] is None}
own=lambda r:r['own'] is not None and r['why'] in('fault wire','drive reported a fault') and r['own']<=(r['ended'] or 1e9)
early=[r for r in rows if r['own'] is not None and r['own']<0]; print('early',{(r['way'],r['unit']) for r in early})
for w in dict.fromkeys(r['way'] for r in rows):
  for nm,lo,hi in (('.12-.5',.119,.51),('all',0,9)):
    z=[r for r in rows if r['way']==w and r['share'] and lo<=abs(r['share'])<=hi]; R=lambda r:ref[r['way'],r['unit']]
    tr=lambda r:400*math.radians(r['travel']-R(r)['travel'])
    ow=sorted(r['own'] for r in z if own(r)); m=max(z,key=tr)
    print(w,nm,'own',len(ow),'/',len(z),'slowest %.2f >2ms %d'%(ow[-1],sum(x>2 for x in ow)),'past %.0f extra %.1f travel extra %.1f'%(max(r['past'] for r in z),max(r['past']-R(r)['past'] for r in z),tr(m)),(m['unit'],m['ratio'],m['motion'],m['share'],m['own']),'machines>10',len({r['unit'] for r in z if tr(r)>10}))
