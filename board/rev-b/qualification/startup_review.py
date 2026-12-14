"""Reconcile power-on reset and strap evidence before displaying it."""
from collections import defaultdict

from part_evidence import read,rows,need
import startup as s


def inspect(e):
    summary=read(e.folder/'startup.json')
    need(summary['board_sha256']==e.rev and tuple(summary['grids'])==s.GRIDS,
         'Startup revision and mesh')
    # Repeat the comparisons from the independently read copper probe results.
    source,_,files=s.files_and_board()
    need(source==e.rev and files==summary['inputs'],'Startup inputs')
    cases=[s.results(e.board,list(s.states(s.BASE/s.paths(h),source,True)),h) for h in s.GRIDS]
    for slug in cases[0]:
        stored=rows(e.folder/(slug+'.csv'))
        actual=[row for pair in zip(*(q[slug] for q in cases),strict=True) for row in pair]
        for row,entry in zip(actual,stored,strict=True):
            need({k:'' if v is None else str(v) for k,v in row.items()}==entry,'Stale '+slug)
    data=cases[-1]
    e.startup=defaultdict(str)
    active,=[x for x in data['startup-dividers'] if x['installed']]
    need((active['upper_kohm'],active['lower_kohm'])==(56.2,10.2),'Change the logic-divider review')
    e.startup_margin=active
    e.startup_flags=set()
    for ref in ('U1501','U902','R903','R904'):
        e.startup[ref]+=(f" U1501 rising threshold trial at the actual sense pin. The least idle margin is "
            f"{active['idle_release_mV']:.2f} mV. Once running, the least falling threshold margin is "
            f"{active['running_hold_mV']:.2f} mV. Starting with the later motor load imposed would leave "
            f"{active['running_restart_mV']:.2f} mV. Measure the idle ramp and repeated reset release.")
        e.startup_flags.add(ref)
    cfg=[r for r in data['startup-reset'] if r['module']=='configuration']
    need(len(cfg)==38,'Reset sink cases')
    load=max(r['at_400_uA'] for r in cfg)
    for ref in ('R1501','R2618','U1501','U2401','U1503','U1504','U1604','U1704','J2502'):
        e.startup[ref]+=(f" At a 0.40 V reset output the modeled maximum load is {load:.1f} µA. "
                        "Check reset drive during early ramp and keep the module readback as an input.")
    for ref in ('U2401','FB2401','Y2401','U1501','U902'):
        ramp=min(q['clock_setup_margin_us'] for q in data['startup-ramp'])
        e.startup[ref]+=(f" The linear ramp trial leaves {ramp/1000.:.2f} ms beyond the Ethernet clock setup time. "
                      "Confirm digital and analog supply order and wait for both reset and power stabilization.")
    for n in s.inputs(e.board):
        q=[r for r in data['startup-pulls'] if r['ref']==n.ref]
        need(len(q)==4*38,'Pull-down coverage')
        def high(mode,key='pin_mV'):
            return max(t[key] for t in q if t['mode']==mode)
        normal=high('configuration')
        problem=high('strong_error')
        alone=high('configuration','external_only_mV')
        target=s.MARGIN[n.family]
        e.startup[n.ref]+=(f" {n.net} can reach {normal:.1f} mV during configuration. "
                    f"Compare {target:.0f} mV in the powered trial. "
                    f"With an erroneous strong pull the trial reaches {problem:.1f} mV.")
        if n.int_pd:
            e.startup[n.ref]+=f" With only the external return, the normal value is {alone:.1f} mV."
        if n.family=='PWM':
            e.startup[n.ref]+=" The logic reference is at 2 V. Obtain the limit at the actual supply."
        if normal>=target or alone>=target:
            e.startup_flags.add(n.ref)
    e.startup['U2401']+=' Confirm all six strap levels. MDC relies on the internal pull-down at the configuration corner.'
    e.startup['J2502']+=' Verify configuration pulls against the 26 external biases. Keep high drive off while resetting.'
    e.startup_flags.update(('U2401','J2502','Y2401','FB2401','R1501','R2618'))
    need(set(e.startup)<=set(e.parts),'Unknown startup part')
