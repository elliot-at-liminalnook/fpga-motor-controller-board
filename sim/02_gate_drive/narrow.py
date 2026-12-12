"""One accepted gate command. Charge, partial conduction and ringing sensitivity."""
import argparse
import csv
import numpy as np
from pathlib import Path
import subprocess
import tempfile
import dual as d
from extracted import read_cases


def simulate(rl,clocks,current,source,sink,cap,step,save=None):
    h,r,l=rl
    start=10e-9
    width=clocks/36e6
    stop=start+width+2.8e-6
    bus=60.3
    gd,ds=(d.HI_CGD,d.HI_CDS) if cap=='small' else (d.M_CGD,d.M_CDS)
    deck=d.NETLIST.format(name='edge',ip=source,in_=sink,vbus=bus,iload=current,vdrv=d.VGSH_TYP,
         ton=start,toff=start+width,lstray=l*1e-9,cgs=d.M_CGS,cgd=gd,cds=ds,rg=d.RG_TYP,
         vth=d.VTH_TYP,kp=d.M_KP,dis=d.M_IS,istrong=d.ISTRONG,step=step,tstop=stop)
    deck=deck.replace('Lstr  bus  d1',f'Rcu bus x {r*1e-3}\nLstr  x  d1')
    deck=deck.replace('Roff1 gh ph 150k','Roff1 gh ph 150k\nRbleed1 gh ph 100k')
    deck=deck.replace('Roff2 gl 0 150k','Roff2 gl 0 150k\nRbleed2 gl 0 100k')
    deck=deck.replace('wrdata edge.dat','set wr_singlescale\nwrdata edge.dat')
    if cap in ('curve','gear','iterate'):
        from charge_curve import replace
        deck=replace(deck).replace("set wr_singlescale","set numdgt=16\nset wr_singlescale")
    if cap=='iterate':
        deck=deck.replace('.options abstol=1n','.options abstol=1n itl4=200')
    if cap=='gear':
        deck=deck.replace('.options abstol=1n','.options abstol=1n method=gear maxord=2')
    if save: save.write_text(deck)
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp,'edge.cir').write_text(deck)
        p=subprocess.run(['ngspice','-b','edge.cir'],cwd=tmp,text=True,capture_output=True,timeout=45)
        if p.returncode or 'aborted' in (p.stderr+p.stdout).lower():
            raise RuntimeError(p.stderr[-500:]+p.stdout[-300:])
        t,v,drain,gate,off,amps=np.loadtxt(Path(tmp,'edge.dat'),unpack=True)
    if t[-1]<=.999*stop or np.any(np.diff(t)<=0) or not np.isfinite([t,v,drain,gate,off,amps]).all():
        raise RuntimeError(f"invalid trace: stop {t[-1]:.16g} vs {stop:.16g}, minimum step {np.diff(t).min():g}")
    if save and clocks in (1,24) and source==.55 and current==60:
        np.savetxt(save.with_suffix('.csv'),np.c_[t-start,v,drain-v,gate-v,off][::5],
                   fmt='%.8g',delimiter=',',header='relative_s,phase_V,high_VDS_V,gate_V,low_gate_V',comments='')
    peak=(gate-v).max()
    half=v>.5*bus
    high=np.trapezoid(half.astype(float),t)*1e9
    return dict(clocks=clocks,current_A=current,source_A=source,sink_A=sink,cap=cap,
        h_mm=h,R_mOhm=r,L_nH=l,step_ns=step*1e9,command_ns=width*1e9,
        peak_gate_V=peak,gate_min_V=(gate-v).min(),low_gate_V=off.max(),high_time_ns=high,
        phase_min_V=v.min(),phase_during_command_V=v[t<start+width].max(),
        half_crossings=np.count_nonzero(half[1:]!=half[:-1]),phase_peak_V=v.max(),
        peak_VDS_V=(drain-v).max(),channel_uJ=np.trapezoid(np.maximum(0,amps*(drain-v)),t)*1e6,
        end_gate_V=gate[-1]-v[-1])


def run(folder,method):
    digest,rows=read_cases([folder/'full-set.csv'])
    key=max(rows,key=lambda k:rows[k][-1])
    rl=rows[key]
    print('Longest loop',key,rl)
    assert d.IDRIVEP[2:5]==[100,150,300]
    out=folder/subdir(method)
    out.mkdir(exist_ok=True)
    failures=[]
    with (out/'width.csv').open('w') as f:
        writer=None
        for cap in ((method,) if method else ('charge','small')):
            for current in (5,60):
                for source,sink in ((.55,.1),(.44,.08),(.66,.12),(.1,.1),(.15,.1),(.3,.1)):
                    if source<.4 and current!=60:
                        continue
                    for clocks in ((24,48) if source<.4 else (1,4,12,24,48)):
                        args=(rl,clocks,current,source,sink,cap)
                        try:
                            coarse=simulate(*args,.2e-9)
                            fine=simulate(*args,.1e-9,out/f'{cap}-{current}-{source}-{clocks}.cir')
                        except (RuntimeError,subprocess.TimeoutExpired) as error:
                            failures.append((args,str(error)))
                            continue
                        fine.update(loop=key[0],sha256=digest,
                          time_error_ns=abs(fine['high_time_ns']-coarse['high_time_ns']),
                          phase_error_V=abs(fine['phase_peak_V']-coarse['phase_peak_V']),
                          vds_error_V=abs(fine['peak_VDS_V']-coarse['peak_VDS_V']),
                          same_crossings=fine['half_crossings']==coarse['half_crossings'])
                        if writer is None:
                            writer=csv.DictWriter(f,fieldnames=list(fine))
                            writer.writeheader()
                        writer.writerow(fine)
                        f.flush()
                        print(clocks,current,source,cap,round(fine['peak_gate_V'],2),
                              round(fine['high_time_ns'],1),round(fine['peak_VDS_V'],2),flush=True)

    if failures:
        for case,error in failures:
            print("Unresolved",case,error)
        raise SystemExit(1)
    if method:
        compare(folder,method)
    else:
        plot(out)


def subdir(method):
    return {'curve':'nonlinear','gear':'nonlinear-gear','iterate':'nonlinear-iterate'}.get(method,'narrow')


def compare(folder,method):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,1,figsize=(10,6),sharex=True)
    for model,color in [('charge','#116875'),('small','#aa5227'),(method,'#3b4fbe')]:
        where=folder/subdir(model)
        t,v,high,g,off=np.loadtxt(where/f'{model}-60-0.55-24.csv',delimiter=',',skiprows=1,unpack=True)
        for ax,y in zip(axes,(v,high)):
            ax.plot(t*1e6,y,c=color,lw=1,label=model)
    for ax,name in zip(axes,('Low','High')):
        ax.set_ylabel(name+' switch VDS (V)')
        ax.axhline(100,c='#823c3c',ls=':',label='100 V rating')
        ax.axvspan(0,24/36,color='#8299a3',alpha=.2)
        ax.grid(alpha=.2)
        ax.set_xlim(-.01,2.2)
    axes[0].legend(ncol=4,fontsize=8)
    axes[1].set_xlabel('Time from command (µs)')
    fig.suptitle('Rev A   /   M2B   •   60 A at 60.3 V   /   24 clocks   /   unclamped')
    fig.tight_layout()
    fig.savefig(folder/subdir(method)/'compare.png',dpi=160)


def plot(out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,2,figsize=(11,6),sharex='col',sharey='row')
    for col,count in enumerate((1,24)):
        for model,color in [('charge','#116875'),('small','#aa5227')]:
            t,v,high,g,off=np.loadtxt(out/f'{model}-60-0.55-{count}.csv',delimiter=',',skiprows=1,unpack=True)
            axes[0,col].plot(t*1e6,v,c=color,lw=1,label=model)
            axes[1,col].plot(t*1e6,g,c=color,lw=1,label=model)
        axes[0,col].set_title(f'{count} × 27.78 ns')
        axes[0,col].axhline(100,c='#823c3c',ls=':',label='100 V rating')
        axes[1,col].set_xlabel('Time relative to command (µs)')
        for ax in axes[:,col]:
            ax.axvspan(0,count/36,color='#8299a3',alpha=.2)
            ax.grid(alpha=.2)
            ax.set_xlim(-.01,.6 if count==1 else 2.2)
    axes[0,0].set_ylabel('Low-side VDS (V)')
    axes[1,0].set_ylabel('High-side gate to source (V)')
    axes[0,0].legend(fontsize=8)
    fig.suptitle('Rev A   /   60 A at 60.3 V   •   Unclamped half bridge   /   shaded command')
    fig.tight_layout()
    fig.savefig(out/'width.png',dpi=160)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    methods=cli.add_mutually_exclusive_group()
    methods.add_argument('--curve',dest='method',action='store_const',const='curve')
    methods.add_argument('--iterate',dest='method',action='store_const',const='iterate')
    methods.add_argument('--gear',dest='method',action='store_const',const='gear',help='nonlinear charge with Gear order at most two')
    args=cli.parse_args()
    run(args.folder,args.method)
