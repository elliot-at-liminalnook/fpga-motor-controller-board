import csv
from revc.force.affordable.team import common as c
from revc.force.affordable.team.mech import handcalc as h
rows=list(csv.DictReader(open('revc/out/affordable/team/mech/series_gm28_n8_rows.csv')))
sim={(r['variant'],int(r['device'])):float(r['travel_mm']) for r in rows if r['family']=='3'}
for cs in c.devices("development",8):
    for lab,k in (("lin1500",1500.),("lin4000",4000.),("lin12000",12000.),("prog600",None)):
        kk=cs.world["series"]*(k/600.) if k else cs.world["series"]
        cu=0. if k else cs.world["curve"]
        hand=1e3*(cs.gap+h.object_deflection(cs.world,4.5)+0.5e-3+h.spring_stretch(kk,cu,4.5))
        print(cs.index,lab,round(cs.gap*1e3,2),round(hand,2),sim[(lab,cs.index)],round(sim[(lab,cs.index)]/hand-1,3))
