"""Compare local DC-link damping and an alternative switch on the extracted candidate R loop."""
import argparse
import csv
from pathlib import Path
import subprocess
import tempfile
import numpy as np
import dual as d
import short
import charge_curve as curve
from alternative_fet import models
from extracted import read_cases


def alternate(text, scale, knee):
    # Table 5 C at 75 V, Table 6 integral to 75 V. Allocate the
    # excess charge to a linearly declining capacitance below knee.
    # Miller charge is a sensitivity proxy, not Qrss measured at Vgs=0.
    oss, rss = 2.300*scale, .025*scale
    qoss, qgd = 310*scale, 23*scale
    def cap(name,p,n,base,total):
        slope = 2*(total-75*base)/knee**2
        first = base+slope*knee
        assert first>base>0 and np.isclose(75*base+slope*knee*knee/2,total)
        x = f'v({p},{n})' if n!='0' else f'v({p})'
        u = f'max({x},0)'
        w = f'max({x}-{knee},0)'
        return f"{name} {p} {n} Q='1e-9*({first}*{x}-{.5*slope}*({u}*{u}-{w}*{w}))'"
    for name,p,n in [('Cgd1','d1','ghi'),('Cgd2','ph','gli'),('Cds1','d1','ph'),('Cds2','ph','0')]:
        original,=[line for line in text.splitlines() if line.startswith(name+' ')]
        base,total=(rss,qgd) if 'gd' in name else (oss-rss,qoss-qgd)
        text=text.replace(original,cap(name,p,n,base,total))
    return text


def trial(rl,case,bus,amps,ip,sink,device,knee,network,h,method):
    _,r,l=rl
    item=list(models())[device]
    model,rating,m=item
    if case=='short':
        assert amps==0
        net=short.deck(rl,bus,0,2e-6,1e-6,1.4e-6,sink,h,short.sensing(),device=m)
        end=16e-6
    else:
        end=10e-9+24/36e6+2.8e-6
        net=d.NETLIST.format(name='edge',ip=ip,in_=sink,vbus=bus,iload=amps,vdrv=d.VGSH_TYP,
            ton=10e-9,toff=10e-9+24/36e6,lstray=l*1e-9,cgs=m.M_CGS,cgd=m.HI_CGD,cds=m.HI_CDS,
            rg=m.RG_TYP,vth=m.VTH_TYP,kp=m.M_KP,dis=m.M_IS,istrong=d.ISTRONG,step=h,tstop=end)
        net=net.replace('Lstr  bus  d1',f'Rloop bus x {r*.001}\nLstr  x  d1')
        net=net.replace('.options','Rbleed1 gh ph 100k\nRbleed2 gl 0 100k\n.options')
    net=net.split('.save')[0]
    net=curve.replace(net) if not device else alternate(net,.75 if device==3 else 1.,knee)
    vectors='v(ph) v(d1) v(ghi) v(gli) @m1[id] i(Lstr)'
    c,rs,ls=network
    if c:
        # The charged damping capacitor connects to both local rails,
        # never to a gate or phase. No new parts in the production BOM.
        net+=f'Llocal d1 xr {ls}n\nRlocal xr xc {rs}\nClocal xc 0 {c}n\n'
        vectors+=' i(Llocal) v(xc)'
    if case=='short': vectors+=' v(timer) i(Lcable)'
    net+='.options itl4=200'+(' method=gear maxord=2' if method=='gear' else '')+'\n'
    net+=f'.save {vectors}\n.tran {h} {end} 0 {h}\n.control\nrun\nset numdgt=14\nset wr_singlescale\nwrdata result {vectors}\n.endc\n.end\n'
    with tempfile.TemporaryDirectory() as td:
        Path(td,'run.cir').write_text(net)
        proc=subprocess.run(['ngspice','-b','run.cir'],cwd=td,capture_output=True,text=True,timeout=30)
        if proc.returncode or 'aborted' in (proc.stderr+proc.stdout).lower():
            raise RuntimeError('ngspice aborted')
        t,ph,drain,g,lo,ih,il,*other=np.loadtxt(Path(td,'result')).T
    assert np.all(np.diff(t)>0) and t[-1]>.999*end
    # Check the R-L voltage integral independently at every sample.
    integral=np.cumsum(np.diff(t)*(bus-(drain[1:]+drain[:-1])*.5-r*.0005*(il[1:]+il[:-1])))
    flux=l*1e-9*(il[1:]-il[0])
    error=np.max(abs(integral-flux))/np.max(abs(flux))
    heat,local,deltaq=0.,0.,0.
    if c:
        current,vc=other[:2]
        heat=rs*np.trapezoid(current**2,t)*1e6
        local=max(abs(current))
        charge=np.cumsum(np.diff(t)*(current[1:]+current[:-1])*.5)
        q=c*1e-9*(vc[1:]-vc[0])
        deltaq=max(abs(charge-q))/max(abs(q))
    if case=='short':
        assert other[-2][-1]>1 and max(other[-1])>100
    active=(ph>bus/2)
    result=dict(peak_high_V=max(drain-ph),peak_low_V=max(ph),peak_rail_V=max(drain),
        off_gate_V=max(lo),gate_end_V=(g-ph)[-1],load_peak_A=max(il),local_A=local,
        resistor_uJ=heat,channel_uJ=np.trapezoid(np.maximum(0,(drain-ph)*ih),t)*1e6,
        high_ns=np.trapezoid(active.astype(float),t)*1e9,flux_error=error,charge_error=deltaq)
    assert np.isfinite(list(result.values())).all()
    return result


def run(args):
    digest,loops=read_cases([args.geometry/'full-set.csv'])
    key=max(loops,key=lambda k:loops[k][-1])
    assert key[0]=='M2B'
    rl=loops[key]
    baseline=(0,0,0)
    networks=[baseline,(47,.68,2),(100,.47,5),(220,.33,10)]
    devices=[(0,0),(1,30)]
    events=[('normal',50.4,30,.55,.1),('peak',50.4,60,.55,.1),('raised',60.3,60,.55,.1),
            ('short',60.3,0,.55,.12)]
    if args.network:
        networks=[tuple(map(float,args.network.split(",")))]
    if args.corners:
        networks=[tuple(map(float,args.corners.split(',')))]
        devices=[(0,0),(1,15),(1,45),(3,30)]
        events=[('normal',50.4,5,.55,.1),('peak',50.4,60,.66,.12),('raised',60.3,60,.44,.08),
                ('raised',60.3,60,.66,.12),('short',60.3,0,.55,.12)]
    failed=0
    with args.output.open('w') as f:
        writer=None
        for model,knee in devices:
            for net in networks:
                for event in events:
                    kind,bus,amps,ip,sink=event
                    row=dict(sha256=digest,device=list(models())[model][0],knee_V=knee,case=kind,
                             bus_V=bus,load_A=amps,source_A=ip,sink_A=sink,C_nF=net[0],R_ohm=net[1],L_nH=net[2])
                    for method,step in [('trap',.2),('gear',.15),('trap',.125)]:
                        try:
                            a,b=[trial(rl,*event,model,knee,net,h*1e-9,method) for h in (step,step/2)]
                        except (RuntimeError,subprocess.TimeoutExpired) as exc:
                            print('abort',model,net,event,method,step,str(exc),flush=True)
                            continue
                        dv=max(abs(a[k]-b[k]) for k in ('peak_high_V','peak_low_V','peak_rail_V','off_gate_V'))
                        de=max(abs(a[k]-b[k]) for k in ('channel_uJ','resistor_uJ'))
                        if dv>.2 or de>2 or max(a['flux_error'],b['flux_error'],a['charge_error'],b['charge_error'])>.005:
                            print('numerical disagreement',model,net,event,dv,de,flush=True)
                            continue
                        rating=list(models())[model][1]
                        good=max(b['peak_high_V'],b['peak_low_V'])<rating and abs(b['gate_end_V'])<.5
                        row.update(method=method,step_ns=step/2,delta_V=dv,delta_uJ=de,**b,
                                   status='below_rating' if good else 'HOLD')
                        break
                    else:
                        row.update(status='unresolved')
                    if writer is None:
                        keys=list(row)[:11]+['method','step_ns','delta_V','delta_uJ','peak_high_V','peak_low_V',
                             'peak_rail_V','off_gate_V','gate_end_V','load_peak_A','local_A','resistor_uJ','channel_uJ',
                             'high_ns','flux_error','charge_error','status']
                        writer=csv.DictWriter(f,fieldnames=keys)
                        writer.writeheader()
                    writer.writerow(row)
                    f.flush()
                    failed+=row['status']!='below_rating'
                    print(model,net,event,row['status'],row.get('peak_high_V'),row.get('peak_low_V'),flush=True)
    if failed: raise SystemExit(f'{failed} voltage, turn-off or numerical holds')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('geometry',type=Path)
    p.add_argument('output',type=Path)
    options=p.add_mutually_exclusive_group()
    options.add_argument('--network', help='nominal sweep C_nF,R_ohm,L_nH')
    options.add_argument('--corners',help='one network C_nF,R_ohm,L_nH')
    run(p.parse_args())
