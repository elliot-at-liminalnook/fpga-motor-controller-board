"""Serial clock tree sensitivity. Distributed pi sections and implicit trapezoidal integration."""
import argparse
import csv
import json
import math
from pathlib import Path
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu

# Units ns, nH, nF, V, A. The delay and impedance choices are sensitivities.
# Ideal return. Both board faces use the same line model.
def ladder(tree,pitch,z0,delay,load,via_l=1.,via_c=.0003):
    ids={pad:i for i,pad in enumerate(tree['pads'])}
    cap=[load if p!=tree['source'] else .003 for p in tree['pads']]
    def idx(name):
        if name not in ids:
            ids[name]=len(ids)
            cap.append(0.)
        return ids[name]
    branches=[]
    for j,(a,b,layer,length,width) in enumerate(tree['edges']):
        via=layer=='via'
        count=1 if via else math.ceil(length/pitch)
        u=idx(a)
        for k in range(count):
            v=idx(b if k==count-1 else (j,k))
            if via:
                l,c,r=via_l,via_c,.001
            else:
                tau=length*delay/count
                l,c=tau*z0,tau/z0
                r=.000022*length/(count*width*.07)
            cap[u]+=c/2
            cap[v]+=c/2
            branches.append((u,v,l,r))
            u=v
    assert len(ids)==len(branches)+1
    return np.array(cap),branches,ids[tree['source']]


def solve(cap,branches,source,drive,dt,resistance,termination=None):
    n,m=len(cap),len(branches)
    # C dV/dt = -G V - A I + U/R, L dI/dt = A' V - R I.
    g=np.zeros(n)
    g[source]=1/resistance
    if termination:
        dest,rload=termination
        g[dest]+=1/rload
    a=sp.lil_matrix((n,m))
    for k,(u,v,l,r) in enumerate(branches):
        a[u,k]=1
        a[v,k]=-1
    l=np.array([b[2] for b in branches])
    r=np.array([b[3] for b in branches])
    storage=np.r_[cap,l]
    assert min(storage)>0
    k=sp.bmat([[sp.diags(g),a],[-a.T,sp.diags(r)]],format='csc')
    scale=storage/dt
    step=splu((sp.diags(scale)+.5*k).tocsc())
    state=np.zeros(n+m)
    wave=np.empty((len(drive),min(n,4)))
    wave[0]=0
    # Solve directly for the midpoint. Integrate source energy and
    # dissipated power independently and check the energy left at the end.
    power=0.
    loss=np.r_[g,r]
    for i,value in enumerate((drive[1:]+drive[:-1])/(2*resistance),1):
        rhs=scale*state
        rhs[source]+=value/2
        mid=step.solve(rhs)
        power+=value*mid[source]-np.dot(loss,mid*mid)
        state=2*mid-state
        wave[i]=state[:wave.shape[1]]
    residual=abs(dt*power-.5*np.dot(storage,state*state))
    assert np.isfinite(wave).all() and residual<1e-8
    return wave,residual


def crossing(t,x,threshold):
    index=np.flatnonzero((x[:-1]<threshold)!=(x[1:]<threshold))
    return t[index]+(t[1]-t[0])*(threshold-x[index])/(x[index+1]-x[index])


def retrace(x):
    # Exact interval union for a piecewise-linear sampled waveform.
    # Between 30 and 70% a threshold sees extra edges iff the downward
    # or upward traversals cover it more than once (full clock cycle).
    a,b=np.clip(x,0.99,2.31)[:-1],np.clip(x,0.99,2.31)[1:]
    lo=np.minimum(a,b)
    hi=np.maximum(a,b)
    points=np.unique(np.r_[lo,hi])
    if len(points)<2:
        return 0.
    changes=np.bincount(np.searchsorted(points,lo),minlength=len(points))
    changes-=np.bincount(np.searchsorted(points,hi),minlength=len(points))
    return float(np.diff(points)[np.cumsum(changes)[:-1]>2].sum())


def analyze(tree,pitch,dt,z0,delay,rise,driver,series,load):
    cap,branches,src=ladder(tree,pitch,z0,delay,load)
    period=1000/9
    t=np.arange(0,period,dt)
    drive=3.3*(np.clip(t/rise,0,1)-np.clip((t-period/2)/rise,0,1))
    wave,residual=solve(cap,branches,src,drive,dt,driver+series)
    for i,pad in enumerate(tree['pads']):
        if i==src: continue
        x=wave[:,i]
        hits=crossing(t,x,1.65)
        assert len(hits)>=2 and len(hits)%2==0
        yield dict(net=tree['net'],pad=pad,pitch_mm=pitch,dt_ps=dt*1000,Z_ohm=z0,
                   delay_ps_mm=delay*1000,drive_ohm=driver,series_ohm=series,rise_ns=rise,
                   load_pF=load*1000,shunt_pF=cap.sum()*1000,min_V=x.min(),max_V=x.max(),
                   first_ns=hits[0],midlevel_edges=len(hits),edges_at_30pct=len(crossing(t,x,.99)),
                   edges_at_70pct=len(crossing(t,x,2.31)),retrace_mV=1000*retrace(x),
                   energy_residual_nJ=residual),t,x


def study(source,folder):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,2,figsize=(11,6),sharex=True,sharey=True)
    data=json.loads(source.read_text())
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/'clock-edge.csv').open('w') as f:
        writer=None
        for i,tree in enumerate(data['nets']):
            for model in [(65,.0065,2,25,.005),(85,.0075,.8,15,.003),(45,.0055,5,40,.010)]:
                z0,delay,rise,driver,load=model
                for series in (0,22,39,43,47,51,56,68):
                    for pitch,step in ((4.,.02),(2.,.01),(1.,.005)):
                        for row,t,x in analyze(tree,pitch,step,z0,delay,rise,driver,series,load):
                            row['sha256']=data['sha256']
                            if writer is None:
                                writer=csv.DictWriter(f,fieldnames=list(row))
                                writer.writeheader()
                            writer.writerow(row)
                            if pitch==1 and z0==65 and series in (0,47):
                                ax=axes[i,int(series!=0)]
                                ax.plot(t,x,label=row['pad'],lw=1.35)
                                ax.set_title(f"{tree['net']}   /   {series} Ω added")
                        print(tree['net'],model,series,pitch,flush=True)
                        f.flush()
    for ax in axes.flat:
        ax.set_xlim(0,30)
        ax.axhspan(0,3.3,color='#718da3',alpha=.08)
        ax.axhline(1.65,ls=':',c='grey')
        ax.grid(alpha=.18)
        ax.legend(ncol=3,fontsize=8,loc='lower right')
    fig.suptitle('Rev A   •   SCLK first edge   /   65 Ω, 6.5 ps/mm, 25 Ω source, 2 ns rise, 5 pF per receiver')
    fig.supxlabel('Time from source transition (ns)')
    fig.supylabel('Unclamped receiver voltage (V)')
    fig.tight_layout()
    fig.savefig(folder/'clock-edge.png',dpi=150)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('folder',type=Path)
    args=cli.parse_args()
    study(args.source,args.folder)
