"""Serial, offline checks. Never start a build on a frozen revision."""
from pathlib import Path
import ast
import argparse
from datetime import datetime, timezone
from time import monotonic
import os
import re
import runpy
import subprocess as sp
import sys

from .held import HERE,ROOT,need

COMMANDS=[
    'unittest discover -s revc/test','revc.commercial','revc.actuator','revc.catalog_motor','revc.junction',
    'revc.stage','revc.ring','revc.edge_reference',
    'revc.transistor --local','revc.edge_fit --local','revc.ripple_plot --local',
    'revc.probe_response --local','revc.driver_curve --local','revc.reference_driver --local',
    'revc.gate_grid --local','revc.gate_choices --local','revc.gate_result','revc.refresh --local',
    'revc.edge_map --local','revc.edge_probe --local','revc.edge_check --local','revc.edge_start --local',
    'revc.edge_settle --local','revc.edge_final','revc.edge_boundary --local','revc.heat_map',
    'revc.edge_trade --local','revc.trade_restore --local','revc.rail_form --local',
    'revc.edge_trade_check --local','revc.trade_retry --local','revc.trade_result','revc.trade_mix',
    'revc.harness','revc.dispatch','revc.grants','revc.support','revc.fall',
    'revc.island','revc.coast','revc.coast_spice','revc.native supply','revc.reject',
    'revc.stall','revc.guard','revc.formal_run guard','revc.placement',
    'revc.formal_run allowances','revc.formal_run lane',
    'revc.build acquisition','revc.native permission','revc.model',
    'revc.native motor','revc.native charge','revc.native bridge',
    'revc.baseline','revc.partner_check','revc.rotation','revc.schedule','revc.tracking',
    'revc.clarke','revc.formal_run clarke','revc.frames','revc.sweep','revc.trip',
    'revc.native hall','revc.duty','revc.watch','revc.native flux','revc.saturation','revc.margin','revc.precision',
    'revc.formal_run witness','revc.witness','revc.probe',
    'revc.advance','revc.formal_run window','revc.pulses',
    'revc.formal_run speedmath','revc.integrated','revc.compute','revc.balance',
    'revc.native edges','revc.native pairing','revc.resource_fit','revc.m4run','revc.m4drive','revc.aperture','revc.m4zero','revc.residual',
    'revc.arearun','revc.reversal','revc.accel','revc.native angle_guard','revc.angle_limits','revc.guarded',
    'revc.native curvature','revc.curve_bound','revc.curve_guard',
    'revc.native tracker','revc.ratefit',
    'revc.native biss','revc.readhead','revc.encoder_link',
    'revc.subpulse','revc.timer_room',
    'revc.loop_gain','revc.loop_roots','revc.late_pulse',
    'revc.pulse_marker','revc.marker_limit',
    'revc.width_report',
    'revc.native inline','revc.native effort',
    'revc.effort','revc.delivery','revc.trim','revc.formal_run effort',
    'revc.acquired','revc.service','revc.earlier','revc.dyno',
    'revc.quiet','revc.kelvin','revc.frontend','revc.sensing','revc.phase','revc.joined','revc.reach','revc.extrema',
    'revc.hall_response','revc.magnetic','revc.magnetic_test','revc.still',
    'revc.native banks','revc.banks','revc.referee','revc.sentry','revc.exchange','revc.burst',
    'revc.native packed','revc.alignment','revc.epoch',
    'revc.width_budget','revc.staged','revc.capture_budget','revc.quick_capture','revc.monitor_mux',
    'revc.messages','revc.route','revc.queue_faults','revc.network_clock','revc.bus_time','revc.bus_edge','revc.fleet',
    'revc.intention','revc.batches','revc.intent_budget','revc.native permit','revc.dual_input',
    'revc.request_report','revc.request_budget','revc.combined_fit --local',
    'revc.native discipline','revc.synchrony','revc.clock_paths','revc.paced',
    'revc.capped','revc.observed','revc.repeat_pins --local','revc.repeat','revc.formal_run repeat',
    'revc.repeat_fit','revc.formal_run relock','revc.mutations','revc.flight','revc.forensics','revc.commission','revc.identify','revc.tuned',
    'revc.anticipate','revc.increment','revc.shaped','revc.lead_limits','revc.orient',
    'revc.pack_edges --local','revc.drive_heat','revc.bus_pulses','revc.supply_trace',
    'revc.reservoir','revc.link_filter','revc.sharing','revc.can_model','revc.buyer_rates','revc.installed_power','revc.distribution','revc.economics','revc.rail_choice',
    'revc.stiffness','revc.native servo','revc.native loadcell','revc.native transfer','revc.joint','revc.tactile','revc.transfer',
    'revc.formal_run ratio','revc.gearbox','revc.native friction','revc.hold_position','revc.containment',
    'revc.review --require-traces','revc.view_probe','revc.assessment','revc.cell_curves','revc.source_window','revc.influence','revc.cutoff_room','revc.voltage_veto --local','revc.load_path --local','revc.installed_support','revc.work_mix','revc.contact_heat --local','revc.repeat_heat','revc.winding_cycle','revc.cycle_mean','revc.buyer_interface --local','revc.buyer_motion','revc.coast_room','revc.brake_interface --local',
    'revc.zero_codes --local','revc.sample_window','revc.turn_voltage --local','revc.pulse_carry','revc.robot_bill','revc.feed_stop','revc.trip_pair --local','revc.catch_path --local','revc.limb_budget','revc.balance_arm --local','revc.route_budget','revc.full_output','revc.count_drive','revc.arm_trial','revc.arm_trip','revc.arm_capture','revc.sample_time','revc.arm_witness','revc.hot_path','revc.speed_limit','revc.shaft_word','revc.contact_stop','revc.flex_arm','revc.arm_loss','revc.cut_scan','revc.routed_arm','revc.approach','revc.installed_choice','revc.progress','revc.studio','revc.studio_probe','revc.book','revc.book_probe','revc.reconcile','revc.operating_audit','revc.link_latency','revc.command_fit','revc.shortlist','revc.horizon',
]


def output_names(sources):
    """Detect independent writers sharing a literal file under evidence."""
    owners={}
    for name,text in sources:
        for call in ast.walk(ast.parse(text,filename=str(name))):
            if not isinstance(call,ast.Call) or not call.args:continue
            method=getattr(call.func,'id',getattr(call.func,'attr',None))
            if method!='save':continue
            path=call.args[0]
            if not (isinstance(path,ast.BinOp) and isinstance(path.op,ast.Div)
                    and getattr(path.left,'id',None)=='EVIDENCE'
                    and isinstance(path.right,ast.Constant)):continue
            key=path.right.value
            owner=owners.setdefault(key,name)
            need(name==owner,f'Duplicate evidence file {key} in {name} and {owner}')
    return owners


def documents():
    outputs=output_names((p,p.read_text()) for p in sorted(HERE.glob('*.py')))
    print('Checked',len(outputs),'literal output names for collisions',flush=True)
    runpy.run_path(str(ROOT/'docs/rev-b/check.py'))['documents']()
    parts=[*HERE.glob('*.md'),*(HERE/'reference').rglob('*.md'),*(ROOT/'docs/rev-c').glob('*.md')]
    n=0
    for p in parts:
        s=p.read_text()
        for url in re.findall(r'\]\(([^)]+)\)',s):
            if '://' in url or url.startswith('mailto:'):
                continue
            name,_,fragment=url.partition('#')
            dest=(p.parent/name).resolve() if name else p
            need(dest.is_relative_to(ROOT) and dest.exists(),f'{p} broken link {url}')
            if fragment:
                body=dest.read_text()
                anchors=[re.sub(r'[^\w -]','',h.lower().strip()).replace(' ','-')
                         for h in re.findall(r'^#+ (.+)$',body,re.M)]
                need(fragment in anchors or f'id="{fragment}"' in body,f'{p} missing {url}')
            n+=1
    print('PASS',len(parts),'C documents and',n,'local references',flush=True)


def run(keep_going=False):
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MPLBACKEND='Agg')
    documents()
    need(len(COMMANDS)==len(set(COMMANDS)) and COMMANDS,'Duplicate or absent check')
    failed=[]
    for index,cmd in enumerate(COMMANDS,1):
        wall=datetime.now(timezone.utc).isoformat(timespec='seconds')
        print('>>',cmd,flush=True)
        print('Started',index,'of',len(COMMANDS),wall,flush=True)
        start=monotonic()
        try:
            sp.run([sys.executable,'-B','-m',*cmd.split()],cwd=ROOT,check=True,env=env)
        except sp.CalledProcessError as err:
            failed.append(cmd)
            print('Failed',index,'code',err.returncode,'after',round(monotonic()-start,2),'s',flush=True)
            if not keep_going:raise
        else:
            print('Reproduced',index,'in',round(monotonic()-start,2),'s',flush=True)
    need(not failed,'Checks requiring investigation '+repr(failed))
    print('All recorded outcomes reproduced. Unresolved engineering findings remain on hold.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--keep-going',action='store_true',
                   help='Try all commands serially and fail the run if any check fails.')
    run(p.parse_args().keep_going)
