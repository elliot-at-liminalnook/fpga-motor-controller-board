"""Vectorized screening equations. Use the pinned SALib only inside the isolated worker."""
import itertools
import json
import math
from pathlib import Path
import sys

if __name__=='__main__':
    sys.path[:0]=['/tool/src',f'/deps/usr/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages']
import numpy as np


def require(test,what):
    if not test:
        raise ValueError(what)


def loaded(c,x):
    drawn=c['capacity_Ah']*x['removed']
    change=x['reserve_A']/c['p']
    i,j=c['amps']
    f=(change-i)/(j-i)
    grid,u,v=np.array(c['lines'])
    require(np.all((0.<=f)&(f<=1.)&(drawn>=grid[0])&(drawn<=grid[-1])),'Beyond plotted cell data')
    a=np.interp(drawn,grid,u)
    b=np.interp(drawn,grid,v)
    cell=a+f*(b-a)-x['sag_V']+x['plot_V']
    return c['s']*cell-x['reserve_A']*x['path_mohm']*.001-c['floor_V']


def disconnected(c,x):
    a=x['phase_A']
    dv=x['delay_us']*a/(x['remaining']*c['nominal_uF'])
    turn=x['trip_V']+dv
    emf=2./math.sqrt(3.)*x['kt']*c['gear']*x['rad_s']
    require(np.all(x['trip_V']-dv>emf),'Motor can drive the open circuit. The isolated bound is invalid.')
    flux=a**2*(x['winding_uH']+1.)/(x['remaining']*c['nominal_uF'])
    drop=2./math.sqrt(3.)*a*x['esr_mohm']*.001/c['count']
    return c['max_V']-emf-np.sqrt((turn-emf)**2+2*flux)-drop


def moving(c,x):
    drive=c['gear']*c['peak_A']*x['available']*x['kt']*x['efficiency']
    inertia=x['load_J']+x['rotor_J']*c['gear']**2
    return drive-inertia*c['accel']-x['gravity_Nm']-x['drag_Nm']


def stationary(c,x):
    # For a fixed current and shaft position, duty has a linear correction
    # in series resistance. The temperature-dependent on loss is nonlinear
    # through the active choice of the warmer of two thermal estimates.
    board=x['ambient_C']+c['board_W']*x['board_K_W']*x['loss_factor']
    path=x['path_mohm'][:,None]
    fixed=c['fixed']+path*c['fixed_k']
    sq=c['sq']+path*c['sq_k']
    base=board[:,None]
    gain=np.array(c['gain'])
    t=base
    for _ in range(48):
        watts=fixed+sq*x['on_mohm'][:,None]*.001*(1.+c['alpha']*(np.clip(t,-55.,200.)-25.))
        rise=np.maximum(watts@gain[0].T,watts@gain[1].T)
        tn=base+x['local_factor'][:,None]*np.maximum(0.,rise)
        if np.max(abs(t-tn))<1e-8:
            return c['max_C']-tn.max(axis=1)
        t=tn
    raise ValueError('Thermal iteration')


def ishigami(c,x):
    return np.sin(x['a'])*(1.+.1*x['c']**4)+7.*np.sin(x['b'])**2


MODELS={'source':loaded,'island':disconnected,'joint':moving,'hot':stationary,'control':ishigami}


def margins(c,values):
    x={k:values[:,j] for j,k in enumerate(c['ranges'])}
    y=MODELS[c['kind']](c,x)
    require(y.shape==(len(values),) and np.all(np.isfinite(y)),'Invalid output')
    return y


def extremes(c):
    return np.asarray(list(itertools.product(*c['ranges'].values())))


def evaluate(c,seed,n,resamples):
    from SALib.sample import sobol as sample
    from SALib.analyze import sobol as analyze
    d=len(c['ranges'])
    problem=dict(num_vars=d,names=list(c['ranges']),bounds=list(c['ranges'].values()))
    values=sample.sample(problem,n,calc_second_order=False,scramble=True,seed=seed)
    require(values.shape==(n*(d+2),d),'Saltelli design shape')
    y=margins(c,values)
    require(np.std(y)>1.e-10,'Degenerate model')
    out={}
    for size in [n//4,n]:
        result=analyze.analyze(problem,y[:size*(d+2)],calc_second_order=False,
                num_resamples=resamples,parallel=False,seed=seed+13,conf_level=.95)
        out[str(size)]={k:result[k].tolist() for k in ('S1','S1_conf','ST','ST_conf')}
    # Output percentiles refer to the unmodified first sequence only.
    y0=y[::d+2]
    corner=extremes(c)
    z=margins(c,corner)
    return dict(indices=out,quantiles=np.quantile(y0,[.05,.5,.95]).tolist(),
        minima=float(np.min(z)),maxima=float(np.max(z)),
        min_values=corner[z.argmin()].tolist(),count=len(values))


if __name__=='__main__':
    import scipy
    import SALib
    require(Path(SALib.__file__).resolve().is_relative_to('/tool/src'),'Unexpected SALib')
    args=json.loads(Path('input.json').read_text())
    data={k:evaluate(c,args['seed'],args['N'],args['resamples']) for k,c in args['jobs'].items()}
    report=dict(results=data,python='.'.join(map(str,sys.version_info[:3])),numpy=np.__version__,scipy=scipy.__version__)
    Path('response.json').write_text(json.dumps(report,allow_nan=False))
