"""Add documented delays to the motion model. Run: ../../bin/light python3 -B chain.py  (writes chain.json)
delay = documented maximum from input low to transistors off + our winding-current tail."""
import json,math
from pathlib import Path
from model import *
J=joints();tail={'P':.26e-3,'arm':.13e-3,'H':.04e-3}
N='https://drives.novantamotion.com/'
S=[('Everest NET STO',4.8,N+'eve-net/safe-torque-off-sto','page says certification pending'),
('Capitan NET STO',5.1,N+'cap-net/safe-torque-off-sto','page records STO certification approval'),
('Everest XCR STO',6.3,N+'eve-xcr/safe-torque-off-sto','SIL3/PLe, TUV per Novanta news'),
('Synapticon Circulo SMM, fast input to STO',7,'https://doc.synapticon.com/circulo_safe_motion/technical_specs/circulo_safety_specs.html','SIL3/PLe'),
('Synapticon Node Safety STO/SBC',10,'https://doc.synapticon.com/node/hw/node_safety/node_safety_specs.html','SIL3/PLe'),
('Denali Safe NET functions',25,N+'den-safe-net/product-description','certification pending'),
('PNOZ s4 relay (20 max) + Everest XCR',26.3,'Pilz 1001742-EN-05 PDF p.9','relay PL e')]
out=[]
def limit(k,I,rule,w0):
    j=J[k];return runaway(j,I,w0,rule)[0]*1e3
for k,j in J.items():
    I=j['peak'];d=math.radians(1)
    L={'1 deg':limit(k,I,lambda t,w,x:x>=d,0.),'double KE from rated speed':limit(k,I,lambda t,w,x:w>=2**.5*j['speed'],j['speed'])}
    if k=='P':
        L['35 N, 5 N/mm contact']=limit(k,I,lambda t,w,x:w>=22.136,j['speed']);L['35 N, rigid contact']=limit(k,I,lambda t,w,x:w>=4.244,j['speed'])
    for n,ms,u,c in S:
        t=ms/1e3+tail[k];_,w,x=runaway(j,I,j['speed'],lambda a,b,y:a>=t);_,wr,xr=runaway(j,I,0.,lambda a,b,y:a>=t)
        r=dict(joint=j['name'],chain=n,total_ms=t*1e3,source=u,status=c,left_for_detection_ms={a:round(b-t*1e3,2) for a,b in L.items()},
          speed_from_rest=wr,excess_deg_from_rest=math.degrees(xr),speed_from_rated=w,KE_J=.5*j['inertia']*w*w)
        out.append(r);print(j['name'],n,round(t*1e3,2),r['left_for_detection_ms'],round(wr,2),round(math.degrees(xr),2),round(w,2),round(r['KE_J'],3))
for pp in(4,7,14):
    a,q=short_iq({**J['H'],'pp':pp},12.);print('leg short, pole pairs',pp,round(a,1),'A',round(q*.08*8,1),'N m')
Path(__file__).with_name('chain.json').write_text(json.dumps(out,indent=1)+'\n')
