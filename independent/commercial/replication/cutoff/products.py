"""Documented reaction times, with link and hash of the copy read. Run: ../../bin/light python3 -B products.py
Needs the ignored raw copies (fetch.sh). Every time is 'documented by vendor'."""
import hashlib,json
from pathlib import Path
C=Path(__file__).resolve().parents[2];RAW=C/'data/raw';ROOT=C.parents[1]
N='https://drives.novantamotion.com/';S='https://doc.synapticon.com/';T='https://www.ti.com/lit/ds/symlink/'
c='cutoff-replication/';a='architecture/'
rows=[
('Everest NET STO','<4.8 ms, input low to transistors off','Safety Function Reaction Time',N+'eve-net/safe-torque-off-sto',c+'nov-eve-net/source.bin','SIL3/PLe, page says certification pending. Product page: 80 V, 45 A continuous, 60 A peak, 19 uF'),
('Everest XCR STO','<6.3 ms. Internal fault reaction <33 ms','Safety Function Reaction Time',N+'eve-xcr/safe-torque-off-sto',c+'nov-eve-xcr/source.bin','SIL3/PLe. TUV Rheinland per Novanta news dated 2021-01-28. 49 uF'),
('Capitan NET STO','<5.1 ms','Safety Function Reaction Time',N+'cap-net/safe-torque-off-sto',c+'nov-cap-net/source.bin','Revision A issued after STO certification approval. 10 A continuous, 20 A peak, 17 uF'),
('Denali Safe NET','<=25 ms','Safety Function Reaction Time',N+'den-safe-net/product-description',c+'nov-den-safe/source.bin','Certification pending'),
('Synapticon Node Safety STO/SBC','10 ms','Reaction time',S+'node/hw/node_safety/node_safety_specs.html',c+'syn-node/source.bin','SIL 3, PL e cat. 3'),
('Synapticon Circulo safe motion','SDI1 14 ms, SDI2 7 ms, network 10 ms. With brake 16 and 9 ms','Reaction time',S+'circulo_safe_motion/technical_specs/circulo_safety_specs.html',c+'syn-circ/source.bin','SIL 3, PL e'),
('Pilz PNOZ s4','10 ms typical, 20 ms maximum after E-STOP. 80 ms maximum on power failure','1001742-EN-05-2012-03, PDF p. 9','https://www.farnell.com/datasheets/1679412.pdf',c+'pnoz4/source.bin','2012 edition, distributor-hosted copy'),
('TI TPS2663','Shutdown pin to transistor off 1 us typical, 1.5 us maximum','SLVSE94G p. 8',T+'tps2663.pdf',c+'tps2663/source.pdf','60 V, 6 A. No safety certification claimed in the pages read'),
('TI TPS1685','Fast trip 214 ns fixed, 600 ns scalable. Enable de-glitch 12 us','timing table p. 11','https://www.ti.com/lit/gpn/tps1685',c+'tps1685/source.pdf','92 V absolute maximum'),
('TI TPS4811-Q1','Enable off 5 us maximum, overvoltage off 4 us maximum, 47 nF load','SLUSEE5E p. 10',T+'tps4811-q1.pdf',a+'ti-tps4811/source.pdf','Drives external transistors. Copy fetched by another investigator, link inferred'),
('TE EV200','Release 12 ms maximum at 2000 A, includes arcing','p. 1','https://www.farnell.com/datasheets/3435979.pdf',c+'ev200fa/source.bin','Distributor-hosted copy'),
('Sensata GV21','Release 10 ms','p. 2','not recorded with the copy read',a+'gx21/source.pdf','Copy fetched by another investigator'),
('Mayr ROBA-servostop Cobot','DC-side t1 15, 20, 30 ms for sizes 60, 80, 100. AC-side 65, 90, 150 ms. Means, typically +/-20%','B.8981.EN pp. 15, 18','https://new.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf','docs/datasheets/revc/mayr-8981.pdf','Nominal 1.4, 4, 9 N m, stated as likely but not guaranteed'),
('Ogura MCNB-T','Types 3, 10, 30, 40: pull-in 15, 25, 30, 50 ms, release 30, 50, 60, 70 ms','p. 1','https://ogura-clutch.com/files/pdf/MCNB-T%20Spec%2001.pdf',c+'ogura-mcnb/source.bin','Sheet does not say which value is brake engagement. Not used'),
('ODrive Regen Clamp','No response time published','Specifications','ODrive documentation 0.6.12, Regen Clamp Datasheet',a+'od-regen/source.html','Acts 2.35 V typical, 2.50 V maximum above its input. 80 A peak, 800 uF'),
('Vishay SMCJ58A','Clamping voltage 93.6 V at 16.0 A. Response called very fast, no number','p. 2','https://www.vishay.com/docs/88394/smcj.pdf',c+'tvs-vishay/source.bin','')]
out=[]
for part,time,where,url,f,note in rows:
    p=ROOT/f if f.startswith('docs/') else RAW/f
    out.append(dict(part=part,label='documented by vendor',time=time,where=where,url=url,accessed='2026-12-21',copy=f,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),note=note))
Path(__file__).with_name('products.json').write_text(json.dumps(out,indent=1)+'\n');print(len(out),'parts')
