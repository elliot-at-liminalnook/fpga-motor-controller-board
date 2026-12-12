"""Compare hypothetical gate networks on the longest extracted bridge loop.
No device or circuit in this study is approved, routed or fitted.
"""
import argparse
import csv
import itertools
from pathlib import Path

import numpy as np

import dual as d
from extracted import read_cases


def network(kind, pf, resistance, lead, knee):
    if kind=="as_drawn":
        return ""
    lines=[]
    if kind=="clamp":
        # Matched anti-series junctions, combined terminal capacitance.
        # Linear slope to the SMBJ64A 5.8 A endpoint. Subtract the
        # second junction drop from BV at the 1 mA test current.
        lines.append(f".model Dcl D(is=1e-12 bv={knee-.536} ibv=1m)")
    for k,(drain,gate,source) in enumerate((("d1","gh","ph"),("ph","gl","0"))):
        a,b={"gs":(gate,source),"gd":(gate,drain),"clamp":(gate,drain),
             "ds":(drain,source)}[kind]
        lines.extend([f"Rtrial{k} {a} x{k} {resistance}",
                      f"Ltrial{k} x{k} y{k} {lead}n",f"Ctrial{k} y{k} {b} {pf}p"])
        if kind=="clamp":
            lines.extend([f"Dtrial{k}a y{k} z{k} Dcl",f"Dtrial{k}b {b} z{k} Dcl"])
    return "\n".join(lines)


def pulse(case, edge, bus, load, gate, rl, step, path=None):
    h,r,l=rl
    spike = edge=="off"
    # Keep the existing on-edge comparison (average capacitances,
    # ideal loop). Spike runs use differential C at high voltage.
    z=network(*case)
    p=d.simulate("trial",.55,gate,bus,load,spike,l*1e-9,r*1e-3 if spike else 0,
                 step,path,trial=z,settle=1.6)
    t=p["t"]
    start=p["toff" if spike else "ton"]
    keep=(t>=start)&(t<(t[-1] if spike else p["toff"]))
    x=t[keep]-start
    gate_v=p["vgs"][keep]
    v=p["vds"][keep]
    cross=np.flatnonzero(v>bus/2 if spike else v<bus/2)
    assert len(cross)>0 and np.all(np.diff(x)>0)
    # A gate voltage screen, not an SOA or cross-conduction model.
    active=np.flatnonzero(gate_v>=d.VTH_MIN_HOT[125])
    assert len(active)>0
    energy=np.trapezoid(p["power"][keep],x)
    return dict(kind=case[0],pF=case[1],ohm=case[2],lead_nH=case[3],knee_V=case[4],
                edge=edge,bus_V=bus,load_A=load,source_A=.55,sink_A=gate,
                h_mm=h if spike else 0,L_nH=l if spike else 0,R_mOhm=r if spike else 0,
                step=step,peak_V=max(v),minimum_phase_V=min(p["ph"][keep]),
                other_gate_V=max(p["gli"][keep]),min_gate_V=min(gate_v),max_gate_V=max(gate_v),
                midpoint_ns=x[cross[0]]*1e9,active_ns=x[active[-1 if spike else 0]]*1e9,
                channel_uJ=energy*1e6)


def networks():
    yield ("as_drawn",0,0,0,0)
    for pf,r in itertools.product((100,220,470),(2.2,10)):
        yield ("gd",pf,r,7,0)
    for pf in (1000,2200,4700):
        yield ("gs",pf,1,3,0)
    for pf,r in itertools.product((4700,15000,33000),(1,2.2)):
        yield ("ds",pf,r,12,0)
    for pf,knee in itertools.product((50,200,500),(71.1,78.6,78.6*1.105)):
        yield ("clamp",pf,(103-min(knee,78.6))/5.8,10,knee)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out",type=Path)
    cli.add_argument("tables",type=Path,nargs="+")
    args=cli.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    digest,cases=read_cases(args.tables)
    key=max(cases,key=lambda k:cases[k][2])
    rl=cases[key]
    print("Unfitted trial networks on",key,"R/L",rl)
    with (args.out/"alternatives.csv").open("w",newline="") as f:
        w=None
        for i,case in enumerate(networks()):
            results=[]
            test=[("off",60.3,150,.12),("off",50.4,60,.08),("on",50.4,60,.08)]
            for j,condition in enumerate(test):
                for factor in ((4,2) if j==0 else (4,)):
                    path=args.out/f"candidate{i:02d}.cir" if j==0 and factor==2 else None
                    row=pulse(case,*condition,rl,factor,path)
                    row.update(sha256=digest,loop=key[0],candidate=i)
                    if w is None:
                        w=csv.DictWriter(f,fieldnames=row)
                        w.writeheader()
                    w.writerow(row)
                    results.append(row)
                    f.flush()
            coarse,fine,off,on=results
            delta=abs(coarse["peak_V"]-fine["peak_V"])
            print(i,case[0],"short %.2f V, refinement %.3f V, normal edge pair %.0f uJ, last active %.0f ns, kick %.3f V"%
                  (fine["peak_V"],delta,off["channel_uJ"]+on["channel_uJ"],
                   off["active_ns"],on["other_gate_V"]))
            if delta>.2:
                print("HOLD unresolved integration step",i)
    print("HOLD: no fitted modification. No SOA, layout, cross-conduction or thermal qualification.")


if __name__=="__main__":
    main()
