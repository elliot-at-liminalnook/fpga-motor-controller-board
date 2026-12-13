"""Exercise KiCad Thermal Sim on the actual PCB. Only for isolate.launch."""
import argparse
import gc
import hashlib
import json
from pathlib import Path
import sys
import time
import numpy as np
import pcbnew as k

sys.path.insert(0,'/')
from tool import native_core as native, geometry_mapper as g, thermal_solver as t, simulation_core as sc

ROOT=Path('/work')
PCB=Path('/input/RevB-H.kicad_pcb')
HEAT=Path('/loads')
AMBIENT=45.
NAMES=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
GAPS=[.00010,.00040,.00039,.00040,.00010]


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def settings(rth):
    return dict(area_mode='full',via_plating_um=25.,via_fill='plated',environment_mode='open_air',
                h_conv=7.,h_conv_bottom=7.,use_heatsink=True,pad_sink_mode='heatsink',pad_th=1.,
                pad_k=3.,pad_contact_factor=.5,heatsink_rth_kw=rth,heatsink_mass_g=200.,
                heatsink_material='aluminium')


def grid(q,h):
    rows,cols=round(242/h),round(294/h)
    if h < .5:
        n=round(.5/h)
        assert n*h==.5
        data=np.repeat(np.repeat(q,n,axis=1),n,axis=2)/(n*n)
    else:
        n=round(h/.5)
        assert n*.5==h
        data=q.reshape(6,rows,n,cols,n).sum((2,4))
    assert np.isclose(data.sum(),q.sum(),rtol=1.e-10) and data.shape==(6,rows,cols)
    y,x=np.mgrid[:rows,:cols]+.5
    x*=h
    y*=h
    mask=(x>=64)&(x<282)&(((y>=32)&(y<64))|((y>=178)&(y<210)))
    assert mask.sum()*h*h==13952.
    return data,mask


def simulate(cu, via, mask, h, source, cfg, sec=0, *, steps=60, primary=None):
    """Use upstream PCG with its own mapper, or a common-link numerical control."""
    layer,rows,cols=source.shape
    dx=h*.001
    tc=np.full(layer,35.e-6)
    te=sc.effective_fr4_control_volume_thicknesses(GAPS,.0016,layer)
    params=layer,rows,cols,cu,tc,te,390.,.30,dx,dx,via,GAPS,mask,cfg,AMBIENT
    if primary is None:
        K=t.build_compact_structured_operator(*params)
        hs=K.build_heatsink_model(cfg,AMBIENT)
        C=b=hA=None
    else:
        K,b,hA,boundary=t.build_structured_operator(*params)
        # Numerical control only. Replace the links with the ones exported
        # by the primary finite volume grid and recompute the diagonal.
        diagonal=boundary.reshape(source.shape).copy()
        for name,axis in (('gx',2),('gy',1),('gz',0)):
            bonds=primary[name].copy()
            for start,end in ((1,None),(None,-1)):
                index=[slice(None)]*3
                index[axis]=slice(start,end)
                diagonal[tuple(index)]+=bonds
            setattr(K,name,bonds)
        K.stiffness_diag=diagonal.ravel()
        C=primary['cap'].ravel().copy()
        hs=t.build_heatsink_model(layer,rows,cols,dx,dx,mask,cfg,AMBIENT)
    assert hs.capacity_j_k==179.4
    duration=float(sec) if sec else 1.
    config=t.SolverConfig(duration,AMBIENT,duration/steps,steps,steady_state=not sec,
              snapshots_enabled=bool(sec),snap_times=([float(sec)] if sec else []),
              time_stepping='uniform',early_stop=False)
    answer=t.run_simulation_matrix_free(config,K,C,source.ravel().copy(),b,hA,heatsink_model=hs)
    a=answer.k_norm_info
    assert not answer.aborted and np.isfinite(answer.T).all()
    v=answer.T.reshape(layer,rows,cols).astype(float)
    i,j,kp=[int(x) for x in np.unravel_index(v.argmax(),v.shape)]
    result=dict(peak_C=float(v.max()),layer=NAMES[i],xy_mm=[(kp+.5)*h,(j+.5)*h],sink_C=a['heatsink_temp_c'],
                banks_C=[float(v[:,:round(80/h)].max()),float(v[:,-round(80/h):].max())],
                engine=a['backend'],residual=a.get('pcg_relative_residual_max'),steps=answer.step_counter,
                input_W=a['pin_w'],power_to_air_W=a['pcb_convection_power_w'],body_power_W=a['heatsink_power_w'])
    if sec:
        result['balance']=answer.snapshot_stats[-1]
        assert abs(result['balance']['t']-sec)<1.e-6
        assert result['balance']['eps_rel']<.005, result['balance']
    else:
        result['steady_fraction']=a['steady_rel_diff']
        assert abs(result['steady_fraction'])<1.e-4
    print('Solved',h,cfg['heatsink_rth_kw'],sec,'s',result,flush=True)
    return v,result


def exercise(board,h,raw,modes,paths,transient=False,amp=30):
    start=time.monotonic()
    source,pad=grid(raw,h)
    ids=[board.GetLayerID(name) for name in NAMES]
    assert len(set(ids))==6 and board.GetCopperLayerCount()==6
    nx,ny=source.shape[2],source.shape[1]
    geom=g.build_geometry_state(board,ids,ny,nx,0.,0.,h,settings(1.))
    via=geom.via_map if geom.via_map_3d is None else geom.via_map_3d
    copper=geom.copper_mask
    assert via.shape==(ny,nx) and copper.shape==source.shape
    area=copper.sum((1,2))*h**2
    print('Geometry',h,area.tolist(),float(via.max()),round(time.monotonic()-start,1),'s')
    outputs=dict(pitch_mm=h,contact_mm2=pad.sum()*h**2,copper_mm2=area.tolist(),
                 nodes=int(copper.size),heat_W=source.sum(),cases={})
    for mode in modes:
        primary=None
        if mode=='same_links':
            with np.load(HEAT/f'primary_{h:g}.npz') as f:
                assert str(f['pcb'])==sha(PCB)
                primary={k:f[k] for k in ('gx','gy','gz','cap')}
        elif mode!='native':
            raise ValueError(mode)
        for label in paths:
            cfg=settings({'frame':2.,'sink':1.}[label])
            for sec in ((0,1,10,60) if transient else (0,)):
                key=f'{mode}_{label}_{sec}'
                T,data=simulate(copper,via,pad,h,source,cfg,sec,steps=60,primary=primary)
                outputs['cases'][key]=data
                np.savez_compressed(ROOT/f'{amp}_{h:g}_{key}.npz',T=T)
                del T
                gc.collect()
    return outputs


def check_columns():
    """One hundred identical columns, no lateral flow and no convection."""
    foil=np.ones((6,10,10),bool)
    full=np.ones((10,10),bool)
    q=np.zeros((6,10,10))
    q[0]=.02
    cfg=settings(2.)
    cfg.update(h_conv=0.,h_conv_bottom=0.)
    # 2 W through 1.39 mm of 0.3 W/(m K) laminate across 100 cm²,
    # then a 1500 W/(m² K) film and the 2 K/W body.
    expected=AMBIENT+2*(.00139/(.30*.01)+1/(1500*.01)+2.)
    v,result=simulate(foil,np.ones((10,10)),full,10.,q,cfg)
    assert abs(v[0].mean()-expected)<.001 and np.ptp(v[0])<.001
    assert abs(result['sink_C']-49.)<.001
    return dict(expected_C=expected,measured_C=float(v[0].mean()),body_C=result['sink_C'])


def run(args):
    assert native.HAS_NATIVE_CORE and native.HAS_NATIVE_COMPACT and native.HAS_NATIVE_MG
    metadata=json.loads((HEAT/'loss.json').read_text())
    assert sha(PCB)==metadata['pcb'] and sha(HEAT/'load.npz')==metadata['file_sha256']
    board=k.LoadBoard(str(PCB))
    raw=np.load(HEAT/'load.npz')['heat'+str(args.amp)]
    out=dict(board=metadata['pcb'],heat=metadata['file_sha256'],kicad=k.GetBuildVersion(),
             native=sha(Path(native.NATIVE_CORE.path)),numpy=np.__version__,settings=settings(1.),
             layers=NAMES,grid=[],control=check_columns())
    for pitch in args.h:
        out['grid'].append(exercise(board,pitch,raw,args.mode,args.cool,args.transient,args.amp))
    (ROOT/f'{args.out}.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--h',type=float,nargs='+',default=[1.])
    p.add_argument('--amp',type=int,default=30,choices=(30,60))
    p.add_argument('--mode',nargs='+',choices=('native','same_links'),default=['native'])
    p.add_argument('--cool',nargs='+',choices=('frame','sink'),default=['frame','sink'])
    p.add_argument('--transient',action='store_true')
    p.add_argument('--out',default='thermal')
    run(p.parse_args())
