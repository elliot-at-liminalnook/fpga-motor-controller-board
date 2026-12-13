"""V2. Isolated driver sensitivity with explicit square-law channels and nonlinear charge."""
import csv,sys,subprocess,tempfile
from pathlib import Path
import numpy as np
from stress import CONFIGS,models
from rail_damping import alternate
from cases import check

def normalized(net,scale=1):
    """Express charge in nC on a 1 nF integrator. Mirror dq/dt across the terminals."""
    out=[]
    n=0
    for line in net.splitlines():
        if " Q=" not in line:
            out.append(line)
            continue
        name,a,b,q=line.split()
        check(q.startswith("Q='1e-9*") and q.endswith("'"),'charge units')
        volts=q.split('*',1)[1][:-1]
        out.extend([f'B{name} q{name} 0 V=({volts})/{scale}',f'V{name} q{name} x{name} 0',
                    f'{name} x{name} 0 {scale}n',f'F{name} {a} {b} V{name} 1'])
        n+=1
    check(n==4,'charge elements')
    return '\n'.join(out)

def source_paths(net,nh,kelvin,common=0):
    """Add one power inductance per source. The Kelvin reference is idealized."""
    check(nh>0 and (not common or (not kelvin and 0<common<nh)),'source split')
    out=[]
    for line in net.splitlines():
        label=line.split()[0]
        for k,pin,i in [('h','ph','1'),('l','0','2')]:
            src='s'+k
            driver=label in ('Vcmd'+k,'Rbleed'+k,'Rcl'+k)
            if label in ('Cgs'+k,'B'+k,'D'+k,'Cds'+i) or ((kelvin or common) and driver):
                parts=line.split(' ',3)
                j=1 if label=='D'+k else 2
                check(parts[j]==pin,label)
                parts[j]='tap'+k if common and driver else src
                if label=='B'+k:
                    parts[3]=parts[3].replace(f'v(g{k},{pin})',f'v(g{k},{src})')
                if label=='Cds'+i:
                    old,new=('v(d1,ph)','v(d1,sh)') if k=='h' else ('v(ph)','v(ph,sl)')
                    check(old in parts[3],label)
                    parts[3]=parts[3].replace(old,new)
                line=' '.join(parts)
        out.append(line)
    if common:
        for k,pin in [('h','ph'),('l','0')]:
            out.extend([f'Ls{k} s{k} tap{k} {common}n',f'Lt{k} tap{k} {pin} {nh-common}n'])
        return '\n'.join(out)
    return '\n'.join(out+[f'Lsh sh ph {nh}n',f'Lsl sl 0 {nh}n'])

def deck(config,amps,bus,gate,clamp,step,method,bias=12,scale=1,pull=2,clamp_nH=1,
         source_nh=0,kelvin=False,common=0):
    _,(_,r,l),device,(cap,rs,ls)=config
    _,_,m=list(models())[device]
    # Vectors are relative to each switch's own source. Outputs aligned to driven device.
    high=amps>0
    # Freewheel diode at the default 27 C operating point. Constrain only at DC.
    drop=.025865*np.log1p(abs(amps)/m.M_IS)
    v=['v(link,ph)','v(ph)','v(gh,ph)','v(gl)','i(Vh)','i(Vl)']
    lines=['* B offline half-bridge','Vbus bus 0 '+str(bus),f'Rloop bus x {r}m',
           f'Lloop x link {l}n',f'Iload ph 0 {amps}',f'Llocal link y {ls}n',
           f'Rlocal y z {rs}',f'Clocal z 0 {cap}n',f'.model body D(Is={m.M_IS})',
           f'.func sat(t) {{max(t-{m.VTH_TYP},0)*max(t-{m.VTH_TYP},0)}}']
    for i,(k,d,s) in enumerate([('h','link','ph'),('l','ph','0')],1):
        on=(i==1)==high
        drive=f'PULSE(0 {bias} 10n 4n 4n 666.666667n 20u)' if on else '0'
        rg=gate+(pull if on else .55)
        lines.extend([f'Vcmd{k} u{k} {s} {drive}',f'Rout{k} u{k} pad{k} {rg}',
                      f'Rbleed{k} pad{k} {s} 10k',f'Rg{k} pad{k} g{k} {m.RG_TYP}',
                      f'Cgs{k} g{k} {s} {m.M_CGS}',f'Cgd{i} g{k} {d} 1p',f'Cds{i} {d} {s} 1p',
                      f'D{k} {s} {d} body',f'V{k} {d} a{k} 0',
                      f'B{k} a{k} {s} I={m.M_KP/2}*(sat(v(g{k},{s}))-sat(v(g{k},{d})))'])
        if not on and clamp:
            lines.extend([f'Lcl{k} pad{k} cl{k} {clamp_nH}n',f'Rcl{k} cl{k} {s} {clamp}'])
    if cap==0:
        lines=[s for s in lines if not s.startswith(('Llocal','Rlocal','Clocal'))]
    # Alternate() expects original node names. Preserve capacitor polarity and knee.
    net='\n'.join(lines).replace('link','d1')
    net=alternate(net,.75 if device==3 else 1,30).replace('ghi','gh').replace('gli','gl')
    if source_nh:
        net=source_paths(net,source_nh,kelvin,common)
        v[:4]=['v(d1,sh)','v(ph,sl)','v(gh,sh)','v(gl,sl)']
        v.extend(['v(sh,ph)','v(sl)','i(Lsh)','i(Lsl)'])
        if common:v.extend(['v(taph,ph)','v(tapl)','i(Lth)','i(Ltl)'])
    vectors=' '.join(v+['i(Lloop)']+(['i(Llocal)','v(z)'] if cap else [])).replace('link','d1')
    return (normalized(net,scale) if scale else net)+'\n'+f'''.options method={method} maxord=2 itl4=200 abstol=1n
{"" if high else f".ic v(gh)={bus-amps*r*.001+drop}"}
.tran {step}n 3.5u 0 {step}n
.control
run
set numdgt=14
set wr_singlescale
wrdata data {vectors}
.endc
.end
'''

def simulate(config,amps,bus,gate,clamp,step,method,bias=12,scale=1,pull=2,clamp_nH=1):
    text=deck(config,amps,bus,gate,clamp,step,method,bias,scale,pull,clamp_nH)
    return measure(text,config,amps,bus,bias)

def transient(text):
    with tempfile.TemporaryDirectory() as td:
        Path(td,'b.cir').write_text(text)
        p=subprocess.run(['ngspice','-b','b.cir'],cwd=td,text=True,capture_output=True,timeout=35)
        if p.returncode or 'aborted' in p.stderr.lower() or not Path(td,'data').exists():
            raise RuntimeError(p.stderr[:240])
        return np.loadtxt(Path(td,'data'))
def measure(text,config,amps,bus,bias,observe=None,aux=0,source_nh=0,common=0,idle_bias=0,drive_low=0):
    values=transient(text)
    t,h,l,gh,gl,ih,il,*tails=values.T
    vh=vl=0
    if source_nh:vh,vl,ish,isl,*tails=tails
    if common:vth,vtl,ith,itl,*tails=tails
    i,*extra=tails
    diagnostics=extra[-aux:] if aux else []
    if aux:extra=extra[:-aux]
    j,vc=extra if extra else (np.zeros_like(t),np.zeros_like(t))
    check(np.isfinite(values).all() and t[-1]-t[0]>=3.499e-6 and np.all(np.diff(t)>0),'waveform')
    _,(_,r,ind),_,(cap,rs,_)=config
    def error(x,y):
        q=np.cumsum(np.diff(t)*(x[1:]+x[:-1])*.5)
        return float(max(abs(q-(y[1:]-y[0])))/max(abs(y-y[0])))
    flux=error(bus-h-l-vh-vl-i*r*.001,ind*1e-9*i)
    charge=error(j,cap*1e-9*vc) if cap else None
    expected_h,expected_l=(drive_low,idle_bias) if amps>0 else (idle_bias,drive_low)
    check(max(abs(gh[0]-expected_h),abs(gl[0]-expected_l))<.01
          and abs(i[0]-min(amps,0))<.01,"initial bias")
    if amps<0:h,l,gh,gl,ih,il=l,h,gl,gh,il,ih
    check(max(gh)>bias*.7 and max(ih)>abs(amps)*.8,"missing switching edge")
    result=dict(driven_V=max(h),opposite_V=max(l),off_V=max(gl),off_min_V=min(gl),idle_A=max(il),
                gate_end_V=gh[-1],gate_max_V=max(gh),gate_min_V=min(gh),
                heat_uJ=np.trapezoid(np.maximum(h*ih,0),t)*1e6,
                damp_uJ=rs*np.trapezoid(j*j,t)*1e6,flux=flux,charge=charge)

    if source_nh:
        result.update(bounce_V=max(max(abs(vh)),max(abs(vl))),
                      source_flux=max(error(vh,source_nh*1e-9*ish),error(vl,source_nh*1e-9*isl)))
    if common:
        outer=(source_nh-common)*1e-9
        inner=common*1e-9
        result.update(source_flux=max(error(vh-vth,inner*ish),error(vl-vtl,inner*isl),
                                      error(vth,outer*ith),error(vtl,outer*itl)))
    if observe:result.update(observe(t,h,l,gh,gl,ih,il,*diagnostics))
    return result

def run(path,scale=1,reference=False):
    with open(path,'w') as f:
        w=None
        for config in CONFIGS[2:4]:
            if reference:config=(*config[:3],(0,0,0))
            for gate,clamp in ([(22,0)] if reference else [(22,0),(22,.4),(10,.4),(4.7,.4)]):
                for bus,amps in [(50.4,30),(50.4,60),(60.3,60),(60.3,-60)]:
                    for method,step in [('trap',.2),('trap',.1),('gear',.1)]:
                        row=dict(geometry=config[0],gate=gate,clamp=clamp,bus=bus,amps=amps,method=method,step=step)
                        try:
                            row.update(simulate(config,amps,bus,gate,clamp,step,method,scale=scale))
                        except (RuntimeError,AssertionError,subprocess.TimeoutExpired) as e:
                            print(row,e,flush=True)
                            row['error']=type(e).__name__
                        if w is None:
                            w=csv.DictWriter(f,fieldnames='geometry gate clamp bus amps method step driven_V opposite_V off_V off_min_V idle_A gate_end_V gate_max_V gate_min_V heat_uJ damp_uJ flux charge error'.split(),lineterminator='\n')
                            w.writeheader()
                        w.writerow(row)
                        f.flush()

if __name__=='__main__':
    path=Path(sys.argv[1])
    path.mkdir(exist_ok=True,parents=True)
    run(path/'native-charge.csv',0)
    run(path/'commutation.csv')
    run(path/'scale10.csv',10)
    run(path/'bare.csv',10,True)
    run(path/'reference.csv',1,True)
