"""What bought wiring delivers, what it costs, and what the robot feels through it.

independent/commercial/bin/light python3 -B -m independent.commercial.studies.fleet.arch PART --record
"""
import argparse, json, math
import numpy as np
from .bus import *
from .robot import run, GRASP, LEGS, IDEAL_HOST, REAL, FRICTION, internal, grasp_error, Blowup
from .need import SOFT, STIFF, GOOD, r3
OUT=HERE/'results/arch.json'; MARGIN=.8
EUR=1.17                                                   # USD per EUR, assumption for adding prices only
def validate():
    rows=[]
    for i,n in enumerate(MEASURED['devices']):
        m=flat_out_hz(n); rows.append(dict(drives=n,maker_measured_hz=MEASURED['mjcanfd_new'][i],model_hz=round(m),error_pct=round(100*(m/MEASURED['mjcanfd_new'][i]-1),1),peak_usb_measured_hz=MEASURED['peak_usb'][i]))
    return dict(source='https://blog.mjbots.com/2025/09/25/improved-performance-for-mjcanfd-usb-1x/',label='published measurement by the maker against our simulation',fitted='points 1 and 10',rows=rows)
def capacity():
    """Most drives per bus whose slowest of 1,500 cycles still ends within 80 % of the period."""
    rows=[]
    for host in ('mjcanfd','pcie'):
        for pay in ('compact','full'):
            for pat in ('wait','pipeline','sync','react'):
                q=dict(adapter=host,payload=pay,pattern=pat)
                for rate in (100,250,500,1000,2000):
                    best=0
                    for n in range(1,17):
                        r=simulate(n,1,min(rate,200),pat,host,payload=pay,cycles=500); done=np.nanmax(np.maximum(r['back'],r['effect'] if pat=='react' else 0))
                        if done>MARGIN*1e6/rate: break
                        best=n
                    q[str(rate)]=best if best<16 else '16+'
                rows.append(q)
    q=dict(adapter='pi3hat, drives per whole board',payload='compact',pattern='sync')
    for rate in (100,250,500,1000,2000):
        best=0
        for n in range(1,13):
            r=simulate(n,5,min(rate,100),'sync','pi3hat',cycles=150)
            if np.nanmax(r['back'])>MARGIN*1e6/rate: break
            best=5*n
        q[str(rate)]=best
    rows.append(q); q=dict(adapter='CANopen CiA 402 at 1 Mbit/s with SYNC',payload='8+8 bytes',pattern='sync')
    for rate in (100,250,500,1000,2000): q[str(rate)]=canopen_capacity(rate/MARGIN)
    rows.append(q); return rows
def bit_rate_8():
    """5 Mbit/s is written into the firmware (fw/moteus.cc:230-242). What would 8 buy?"""
    o=[]
    for kind in ('compact','full'):
        p=payloads(kind); a=[sum(time_us(p[k],extended=False,data=f) for k in ('command','reply')) for f in (5e6,8e6)]; o.append(dict(payload=kind,pair_us_5M=round(a[0],1),pair_us_8M=round(a[1],1),saving_pct=round(100*(1-a[1]/a[0]),1)))
    o.append(dict(payload='48+48 bytes',pair_us_5M=round(2*time_us(48,extended=False),1),pair_us_8M=round(2*time_us(48,extended=False,data=8e6),1),saving_pct=round(100*(1-time_us(48,extended=False,data=8e6)/time_us(48,extended=False)),1)))
    return dict(rows=o,divider_note='85 MHz / 8 Mbit/s = 10.6 is not whole, so stock clocking cannot make 8 Mbit/s exactly')
CASES=[('24 axes, 4 USB adapters, 6 drives each, 250 Hz','mjcanfd',6,4,250,'sync'),('24 axes, 4 USB adapters, 6 drives each, 500 Hz','mjcanfd',6,4,500,'sync'),
 ('24 axes, 2 USB adapters, 12 drives each, 250 Hz','mjcanfd',12,2,250,'sync'),('24 axes, 8 PCIe ports, 3 drives each, 1 kHz','pcie',3,8,1000,'sync'),
 ('24 axes, 4 PCIe ports, 6 drives each, 500 Hz','pcie',6,4,500,'sync'),('24 axes, 4 USB adapters, simplest library use, 200 Hz','mjcanfd',6,4,200,'wait'),
 ('24 axes, 4 USB adapters, 6 drives each, answer in same cycle, 400 Hz','mjcanfd',6,4,400,'react'),
 ('48 axes, 8 USB adapters, 6 drives each, 250 Hz','mjcanfd',6,8,250,'sync'),('48 axes, 8 USB adapters, 6 drives each, 500 Hz','mjcanfd',6,8,500,'sync'),
 ('48 axes, 4 USB adapters, 12 drives each, 250 Hz','mjcanfd',12,4,250,'sync'),('48 axes, 8 PCIe ports, 6 drives each, 500 Hz','pcie',6,8,500,'sync'),('48 axes, 16 PCIe ports, 3 drives each, 1 kHz','pcie',3,16,1000,'sync')]
def comm_cost(host,buses,axes):
    if host=='mjcanfd': return dict(items=f'{buses} x mjcanfd-usb-1x at USD 39',usd=39*buses)
    n=math.ceil(buses/4); return dict(items=f'{n} x PEAK PCAN-M.2 four channel at EUR 392',usd=round(392*EUR*n))
def feel(apply,rate,L,seed=0,corrected=True,aim=None):
    """Extra force error in the grasp caused by this link alone, and in total with real joints."""
    o={}
    for jn,j in dict(soft=SOFT,stiff=STIFF).items():
        b=dict(L=L,**j); ref=run(GRASP,**b,**IDEAL_HOST); k=dict(rate=rate,lead=2 if corrected else 0)
        o[jn]=dict(link_alone=r3(grasp_error(run(GRASP,apply=apply,aim=aim,**b,**k),ref)))
        for q,d in dict(planetary=REAL,cable=GOOD).items():
            a=grasp_error(run(GRASP,**b,**IDEAL_HOST,**d),ref); c=grasp_error(run(GRASP,apply=apply,aim=aim,**b,**k,**d),ref); o[jn][q]=dict(joints_only_rms_n=float(f"{a['rms_n']:.3g}"),with_link_rms_n=float(f"{c['rms_n']:.3g}"))
    return o
def cases():
    rows=[]
    for name,host,n,b,rate,pat in CASES:
        r=simulate(n,b,rate,pat,host,cycles=1200); s=summary(r,pat); ap=r['effect'][5:-5]*1e-6; 
        x=dict(name=name,axes=n*b,rate=rate,pattern=pat,cost=comm_cost(host,b,n*b),**s,feel=feel(ap,rate,b*n//6),feel_uncorrected=feel(ap,rate,b*n//6,corrected=False)); rows.append(x)
    for axes in (24,48):                                   # hardware-synchronised references
        L=axes//6; z=np.zeros((1,axes)); f=lambda sk:np.tile(np.where(np.arange(axes)//6%2==1,sk,0.),(1,1))
        rows.append(dict(name=f'{axes} axes, EtherCAT with synchronised clocks, 1 kHz',**ethercat(axes,1000),command_skew_us='<0.1 documented for the clocks',feel=feel(f(1e-7),1000,L)))
        rows.append(dict(name=f'{axes} axes, Revision E target, 1 kHz, 5 us',axes=axes,rate=1000,command_skew_us=5,feel=feel(f(5e-6),1000,L)))
    return rows
def errors():
    """Bit errors on the wire, 6 drives per bus, 500 Hz."""
    rows=[]
    for ber in (0,1e-7,1e-6,1e-5,1e-4):
        r=simulate(6,4,500,'sync','mjcanfd',ber=ber,cycles=4000); s=summary(r,'sync'); rows.append(dict(bit_error_rate=ber,**{k:s[k] for k in ('cycle_done_us','missed_cycles','command_skew_left_after_host_correction_us','one_drive_jitter_rms_us','retries')}))
    # A node that destroys every frame: transmit error count rises 8 per failure, off the bus at 256 (Bosch CAN 2.0 fault confinement)
    p=payloads('compact'); one=time_us(p['command'],extended=False)+23
    back=128*11/1e3                                        # 128 runs of 11 idle bits at 1 Mbit/s before a node may rejoin
    return dict(rows=rows,sick_drive=dict(leaves_the_bus_after_ms=round(32*one/1e3,1),rejoins_after_ms=round(back,2),bus_jammed_share=round(32*one/1e3/(32*one/1e3+back),2),
        hand='32 failures x (frame + 23 us error frame and gap); then 128 x 11 bit times',why='moteus firmware restarts its CAN peripheral as soon as it sees bus-off: vendor/moteus/fw/fdcan_micro_server.h:90, fdcan.cc:363'),
        stuck_transmit_pin=dict(released_after_ms='1.2-3.8',source='TI TCAN334 datasheet SLLSEQ7F Rev F, t_TXD_DTO; part named in vendor/moteus/hw/controller/controller.sch (r4.11). c1 and n1 use other TI parts, not read'),
        unpowered_drive='bus pins high impedance, no load: same datasheet, features list',undervoltage='moteus stops with a fault below 4.0 V: vendor/moteus/fw/bldc_servo_control.h:1790')
def boards():
    return [dict(board=b,**{k:v for k,v in summary(simulate(6,4,500,'sync','mjcanfd',board=b,cycles=2500),'sync').items() if 'us' in k}) for b in ('c1','n1','x1')]
def legs():
    """Trunk balanced by the host through the real link; push and landing."""
    rows=[]
    for name,host,n,b,rate,pat in CASES:
        if n*b!=24 or pat=='wait': continue
        r=simulate(n,b,rate,pat,host,cycles=1200); T=1/rate; e=r['effect'][5:-5]*1e-6+(0 if pat=='react' else T); col=[l*6+j for l in range(4) for j in range(2)]; x=dict(name=name,measurement_to_action_us=summary(r,pat)['measurement_to_action_us'])
        for tn,t in dict(push=dict(push_n=60.,push_t0=.3,push_dt=.1),landing=dict(drop_h=.2)).items():
            for jn,j in dict(ideal_joint={},planetary_joint=REAL).items():
                for ln,cl in dict(springs_in_drive=2,all_in_host=1).items():
                    try: q=run(LEGS,apply=e[:,col],closed=cl,rate=rate,**t,**j); v=r3(dict(x_mm=abs(q['body'][:,0]).max()*1e3,tilt_deg=np.degrees(abs(q['body'][:,2]).max()),peak_leg_n=q['f'][:,:,1].max()))
                    except Blowup: v=dict(fell=True)
                    x[f'{tn}_{jn}_{ln}']=v
        rows.append(x)
    for tn,t in dict(push=dict(push_n=60.,push_t0=.3,push_dt=.1),landing=dict(drop_h=.2)).items():
        for jn,j in dict(ideal_joint={},planetary_joint=REAL).items():
            q=run(LEGS,closed=2,**IDEAL_HOST,**t,**j); rows.append(dict(name=f'perfect link, {tn}, {jn}',**r3(dict(x_mm=abs(q['body'][:,0]).max()*1e3,tilt_deg=np.degrees(abs(q['body'][:,2]).max()),peak_leg_n=q['f'][:,:,1].max()))))
    return rows
def costs():
    m={x['name']:x['cells'] for x in json.loads((BASE/'market/market.json').read_text())}; pr=lambda n:m[n]['price1']['value']
    o=[]
    for axes in (24,48):
        o+= [dict(axes=axes,what='moteus-r4.11 drives (10-99 price)',usd=86*axes),dict(axes=axes,what='USB adapters, one per six drives',usd=39*axes//6),dict(axes=axes,what='PEAK M.2 four-port cards, one port per six drives',usd=round(392*EUR*math.ceil(axes/24))),
             dict(axes=axes,what='EtherCAT drives, cheapest priced: Novanta Denali NET, 5 A',usd=round(479.33*axes)),dict(axes=axes,what='EtherCAT drives, Novanta Capitan NET, 10 A',usd=round(577.10*axes)),
             dict(axes=axes,what='CANopen SYNC drives with torque-off input, Nanotec N6',usd=round(316*EUR*axes))]
    return dict(rows=o,quotes={n:pr(n) for n in ('mjbots mjcanfd-usb-1x','PEAK PCAN-M.2 FD four channel','mjbots moteus-r4.11','Novanta Denali NET','Novanta Capitan NET','Nanotec N6-2-2-1-S','mjbots pi3hat r4.5')},eur_usd=EUR,source='market/market.json',missing='cables, connectors, hub, computer, tax, shipping. moteus and USB adapter prices came from a search index, not a live page')
PARTS=dict(validate=validate,capacity=capacity,bit_rate_8=bit_rate_8,cases=cases,errors=errors,boards=boards,legs=legs,costs=costs)
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('part',choices=PARTS); a.add_argument('--record',action='store_true'); z=a.parse_args(); d=PARTS[z.part]()
    if z.record:
        o=json.loads(OUT.read_text()) if OUT.exists() else dict(label='our simulation unless a row says otherwise'); o[z.part]=d; OUT.write_text(json.dumps(o,indent=1)+'\n')
    for x in (d if isinstance(d,list) else [d]): print(json.dumps(x))
