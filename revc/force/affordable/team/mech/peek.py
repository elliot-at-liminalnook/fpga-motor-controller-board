from revc.force.affordable.team import common as c
from revc.force.affordable.team.mech.sweep import evaluate, reference_card
cases=c.devices("development",8); ref=reference_card(8)
for b in (0.09,0.9,3.0):
    alt,_=evaluate(lambda cs:c.cheap(cs).modify(world=dict(guide_k=100.,guide_b=b),law=dict(guide=100.)),cases)
    fam,m=c.retention(ref,alt); print("guide_k 100 guide_b",b,round(m,3),{k:v['alt_successes'] for k,v in fam.items()})
