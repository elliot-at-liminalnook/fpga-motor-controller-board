"""Interpolate reciprocal matrices to screen local bypass current resonances."""
from pathlib import Path
import argparse
import csv
import numpy as np


def matrix(row,field,units):
    return np.array([[float(row[f'{field}{max(i,j)}{min(i,j)}_{units}'])
                      for j in (1,2,3)] for i in (1,2,3)])


def scan(f,knots,r,l,c,esr):
    # Convex interpolation of R and L preserves positive definiteness at
    # each frequency. It does not constitute a causal broadband fit.
    k=np.searchsorted(knots,f).clip(1,len(knots)-1)
    frac=(np.log(f/knots[k-1])/np.log(knots[k]/knots[k-1]))[:,None,None]
    assert frac.min()>=-1e-10 and frac.max()<=1+1e-10
    def interp(x):
        assert np.linalg.eigvalsh(x).min()>0
        return (1-frac)*x[k-1]+frac*x[k]
    w=2*np.pi*f[:,None,None]
    z=interp(r)+1j*w*interp(l)
    n=len(c)
    z+=np.eye(n)*(esr-1000j/(w*c))
    v=np.linalg.solve(z,np.ones((len(f),n,1),complex))
    port=1/v.sum(axis=1,keepdims=True)
    a=v*port
    assert np.allclose(a.sum(axis=1),1) and np.allclose(z@a,port)
    assert port.real.min()>0
    return a[:,:,0],port[:,0,0]


def verify():
    # Two branches with identical series loss. At reactance cancellation
    # the total current is 1 A and the imaginary parts are equal/opposite.
    f=np.array([1.,2.,4.])
    L=np.diag([1.,3.])
    c=np.array([1.,3.])*1000/(2*np.pi*2)**2/3
    a,p=scan(f,f,np.array([np.eye(2)]*3),np.array([L]*3),c,1.)
    # At 2 MHz each impedance is 2 +/- j*8*pi milliohm.
    assert np.allclose(a[1],[.5+2j*np.pi,.5-2j*np.pi])
    assert np.isclose(p[1],1+16*np.pi**2)
    print('PASS two-branch cancellation and circulating current')


def study(rows):
    digest,={x['sha256'] for x in rows}
    assert {x['loop'] for x in rows}=={'M2B'}
    for pitch,model in sorted({(x['h_mm'],x['model']) for x in rows}):
        series=sorted([r for r in rows if (r['h_mm'],r['model'])==(pitch,model)],
                      key=lambda r:float(r['f_MHz']))
        knots=np.array([float(x['f_MHz']) for x in series])
        assert np.array_equal(knots,[.02,.2,1.,2.,5.,10.,20.])
        r=np.array([matrix(x,'R','mOhm') for x in series])
        l=np.array([matrix(x,'L','nH') for x in series])
        first=series[0]
        c=np.array([float(first[f'C{i}_uF']) for i in (1,2,3)])
        esr=float(first['ESR_mOhm'])
        args=knots,r,l,c,esr
        known=np.array([[float(x[f'I{i}_A']) for i in (1,2,3)] for x in series])
        assert np.allclose(abs(scan(knots,*args)[0]),known)
        previous=None
        for n in (4096,8192,16384):
            f=np.unique(np.r_[knots,np.geomspace(.02,20.,n+1)])
            amps,port=scan(f,*args)
            peak=abs(amps).max()
            if previous is not None:
                err=abs(peak-previous)/peak
            previous=peak
        assert err<.001,err
        k,j=np.unravel_index(abs(amps).argmax(),amps.shape)
        result=dict(sha256=digest,h_mm=pitch,model=model,peak_MHz=f[k],
                    component=first[f'cap{j+1}'],peak_A=peak,sampled_A=known.max(),
                    step_change=err,port_R_mOhm=port.real[k],port_X_mOhm=port.imag[k])
        for i,value in enumerate(amps[k],1):
            ref=first[f'cap{i}']
            result[ref+'_A']=abs(value)
            result[ref+'_deg']=np.angle(value,deg=True)
        yield result


def plot(rows,dest):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(10,4),sharey=True)
    f=np.geomspace(.1,20.,3000)
    for ax,model,title in zip(axes,['equal_0.75','high_2'],['Equal • 0.75 µF each','Unequal • C63 at 1.50, others 0.30 µF']):
        series=sorted([r for r in rows if r['model']==model and float(r['h_mm'])==.2],
                      key=lambda r:float(r['f_MHz']))
        first=series[0]
        knots=np.array([float(r['f_MHz']) for r in series])
        r=np.array([matrix(x,'R','mOhm') for x in series])
        l=np.array([matrix(x,'L','nH') for x in series])
        c=np.array([float(first[f'C{i}_uF']) for i in (1,2,3)])
        a,_=scan(f,knots,r,l,c,float(first['ESR_mOhm']))
        for i,color in enumerate(['#1d6289','#b44124','#17826a'],1):
            ax.semilogx(f,abs(a[:,i-1]),c=color,label=first[f'cap{i}'])
            ax.scatter(knots[1:],[float(x[f'I{i}_A']) for x in series[1:]],s=17,c=color)
        ax.axhline(1,color='#42454b',ls='--',lw=.8)
        ax.set(xlim=(.1,20),ylim=(0,None),xlabel='Frequency (MHz)',title=title)
        ax.grid(alpha=.2)
    axes[0].set_ylabel('Branch magnitude (A) per 1 A input')
    axes[0].legend()
    fig.suptitle('R   /   M2B bypass sharing   /   0.20 mm grid   /   dots show field samples')
    fig.tight_layout()
    fig.savefig(dest,dpi=160)
    plt.close(fig)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--plot',type=Path)
    a=cli.parse_args()
    verify()
    with a.source.open() as stream:
        rows=list(csv.DictReader(stream))
    results=list(study(rows))
    with a.out.open('w') as stream:
        writer=csv.DictWriter(stream,fieldnames=results[0])
        writer.writeheader()
        writer.writerows(results)
    if a.plot:
        plot(rows,a.plot)
    for x in results:
        print(x['h_mm'],x['model'],x['component'],round(x['peak_MHz'],4),round(x['peak_A'],3))
