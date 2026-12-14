"""Check a smaller external load at fixed motor current during joint backdrive.

The earlier stop study sets target joint torque from the motoring map.
Here the torque request fixes rotor current. Power runs from joint to rotor.
"""
import math
from dataclasses import replace
from pathlib import Path
from bank_cycle import Scenario,OUT,N
from bank_motion import H,source,motion
from inventory import digest,BOARD,table,write,ROOT

REG=58.05
RATED=54.


def backdrive(speed,amps,loss,*,eff=.90,load=9.,nodes=1):
    """Both joints per node, equal current, gravity aids the incoming motion.

    eff is mechanical backdrive efficiency. A lossless reducer would give
    the same resisting effort at the joint as scaled rotor torque. A lossy
    reducer consumes some joint work before it reaches the motor.
    """
    if not all(math.isfinite(x) for x in (speed,amps,eff,load,nodes)) or min(speed,amps,nodes,eff)<=0 or eff>1 or int(nodes)!=nodes:
        raise ValueError('Invalid backdrive condition')
    effort=H['kt']*H['gear']*amps
    reaction=effort/eff
    if reaction<=load:
        raise ValueError('The two joints cannot stop under this load')
    stop=H['inertia']*speed/(reaction-load)
    count=2*nodes
    rotor=count*effort*speed
    drops=count*(1.5*amps**2*(H['R']+H['fet']+H['shunt'])+1.+.05*amps) if loss else 0.
    peak=rotor-drops
    if peak<=0:
        raise ValueError('No positive regeneration interval')
    width=stop*peak/rotor
    travel=speed*width*(1-.5*width/stop)
    remaining=speed*(1-width/stop)
    work=count*(.5*H['inertia']*(speed**2-remaining**2)+load*travel)
    output=work*eff-drops*width
    if abs(output-.5*width*peak)>1.e-7:
        raise ValueError('Energy not conserved')
    return peak,width,output,stop


def compare(speed,amps,loss,eff,nodes,resistance,available):
    if not (math.isfinite(resistance) and resistance>0 and available in (1,2)):
        raise ValueError('Check external resistance and remaining paths')
    pulse=backdrive(speed,amps,loss,eff=eff,nodes=nodes)
    # Capacity evaluated at 54 V and at the earliest previous trip screen.
    # Assume +10% load and fixed 10 milliohm switch. No lead loss credit.
    peak,width,work,stop=pulse
    worst=resistance*1.1+.01
    cap=RATED**2/worst
    high=REG**2/worst
    excess=max(0.,peak-available*high)
    # Integral above the full-on capacity at REG, with zero turn-on delay.
    # An ideal capacitor bank with zero wiring loss can only store dE.
    reserve=.5*N*100.e-6*(REG**2-50.4**2)
    extra=excess**2*width/(2.*peak)
    return dict(nodes=nodes,phase_A=amps,speed_rad_s=speed,model_loss=loss,eff=eff,
                nominal_ohm=resistance,paths=available,peak_W=peak,positive_ms=1000.*width,
                energy_J=work,stop_ms=1000.*stop,one_path_54_W=cap,one_path_58_W=high,
                full_on_54_headroom_W=available*cap-peak,
                full_on_58_headroom_W=available*high-peak,excess_J=extra,
                ideal_bank_to_trip_J=reserve,over_storage=extra>reserve,
                parallel_banks_to_trip_J=nodes*reserve,over_parallel_storage=extra>nodes*reserve,
                sections_54_plus_spare=math.ceil(peak/cap)+1)


def run(folder):
    from itertools import product
    rev=digest(BOARD)
    values=[compare(*k) for k in product([12.,24.,36.],[30.,60.],[False,True],[.90,1.],
                [1,2,12,24],[.9,1.5,2.2,2.7,3.],[1,2])]
    # Transient tests are short screens of the voltage trajectory near
    # onset. Stop at the first comparison crossing for interpretation.
    result=[]
    for ohm,v,loss,motors,failure in [
            (3.,12.,False,1,1),(3.,12.,False,1,2),(3.,24.,False,1,0),
            (3.,24.,False,1,1),(3.,24.,True,1,1),(3.,12.,False,2,1),
            (2.7,12.,False,1,1),(2.2,24.,False,1,1),(1.5,24.,False,1,1),
            (.9,24.,False,1,1),(.9,36.,False,1,1),(.9,36.,False,2,0)]:
        evals=[]
        for dt in [.1,.05]:
            demand=backdrive(v,60.,loss,eff=1.,nodes=motors)
            cfg=replace(Scenario(),load=ohm*1.10)
            q=motion(cfg,60.,9.,loss,dt=dt,failed=failure,demand=demand,limit_ms=2)[0]
            result.append(dict(nominal_ohm=ohm,applied_ohm=cfg.load,rad_s=v,nodes=motors,
                               model_loss=loss,missing=failure,dt_us=dt,**q))
            evals.append(q)
        a,b=evals
        dt=abs((a['first58_ms'] or 0)-(b['first58_ms'] or 0))
        if ((a['first58_ms'] is None)!=(b['first58_ms'] is None) or
            dt>.01 or abs(a['branch_V']-b['branch_V'])>.025):
            raise ValueError(f'Unstable crossing at {ohm} Ω, {v} rad/s')
        print(ohm,v,loss,motors,failure,'P, V, crossing ms',
              *(b[k] for k in ['peak_W','branch_V','first58_ms']),flush=True)
    if rev!=digest(BOARD):
        raise ValueError('Board changed')
    files={'brake-options.csv':values,'brake-onset.csv':result}
    for k,rows in files.items():
        table(folder/k,rows)
    scripts=[Path(__file__).with_name(k+'.py') for k in ('brake_margin','bank_motion','bank_ripple','bank_ports','bank_cycle')]
    files_in=scripts+[ROOT/'revb'/'profiles.json',folder/'bank-LINK-0.07.json',folder/'bank-GND-0.07.json']
    write(folder/'brake-options.json',dict(board_sha256=rev,estimates=len(values),onset=len(result),
          sources={k.name:digest(k) for k in files_in},files={k:digest(folder/k) for k in files}))


if __name__=='__main__':
    run(OUT/'live')
