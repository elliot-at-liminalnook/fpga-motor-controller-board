"""Integrate two opposite switching events with matching current and physical terminals."""
from dataclasses import replace,asdict
from . import driven as d
from .held import need
from .baseline import rounded

PARTS='upper lower driver gate_resistor snub feed input supply'.split()


def combine(test,opening,closing):
    # The upward edge starts on the lower transistor. The downward edge
    # starts on the upper transistor. Each simulation has duration T.
    # Together they replace T of each steady operating point. The energies
    # include delay and reverse conduction between drive commands.
    up,down=opening,closing
    def centered(name):
        return sum(r[name+'_uJ']-test.end*.001*r[name+'_W'] for r in (up,down))
    part={name+'_uJ':centered(name) for name in PARTS}
    output=sum(part[k+'_uJ'] for k in PARTS[:6])
    input_power=part['input_uJ']+part['supply_uJ']
    remaining=sum(x['magnetic_uJ']+x['snub_cap_uJ']+x['pad_uJ'] for x in (up,down))
    debt=input_power-output-remaining
    need(abs(debt+.001*(up['balance_nJ']+down['balance_nJ']))<.00001,'Pair balance')
    def greatest(key):return max(x[key] for x in (up,down))
    def least(key):return min(x[key] for x in (up,down))
    def positive(label):return sum(r[label] for r in (up,down))
    worst=max(abs(up['end_W']-down['start_W']),abs(down['end_W']-up['start_W']))
    return {**part,
         'excess_uJ':output,'external_uJ':input_power,'bridge_uJ':output-part['feed_uJ'],
         'input_check_nJ':debt*1e3,'residual_storage_nJ':remaining*1e3,
         'endpoint_W':worst,'up_edge_ns':up['edge_ns'],'down_edge_ns':down['edge_ns'],
         'up_start_ns':up['begin_ns'],'down_start_ns':down['begin_ns'],
         'min_phase_V':least('phase_min_V'),'gmin_V':least('gmin_V'),'pin_min_V':least('pin_min_V'),
         'up_hb_nC':up['high_supply_nC'],'down_hb_nC':down['high_supply_nC'],
         'upper_gate_nC':positive('high_supply_nC'),'lower_gate_nC':positive('low_supply_nC'),
         'overlap_nC':positive('shared_nC'),
         'above100_ns':max(positive('high_100_ns'),positive('low_100_ns')),
         'above120_ns':max(positive('high_120_ns'),positive('low_120_ns')),
         'pin_excess_ns':max(positive('high_pin_ns'),positive('low_pin_ns')),
         'first_shared_A':up['shared_peak_A'],'second_shared_A':down['shared_peak_A'],
         'first_pin_V':up['pin_min_V'],'second_pin_V':down['pin_min_V'],
         **{k:greatest(k) for k in ('drain_V','upper_V','lower_V','gmax_V','pin_above_V',
              'phase_max_V','shared_peak_A','both_gate_V','rebound_V','peak_bus_A',
              'gate_A','peak_channel_A','snub_peak_A','slope_V_ns','half_ns_V_ns',
              'balance_A','span_last_V','span_last_A')},
         **{state+'_'+k+'_W':row[k+'_W'] for state,row in [('lo',up),('hi',down)] for k in PARTS}}


def pair(task,keep=False):
    ends=[]
    logs=[]
    traces=[]
    for direction in (True,False):
        edge=replace(task,up=direction)
        z,meta=d.run(edge)
        rows=d.report(edge,z)
        ends.append(rows)
        logs.append(meta)
        if keep:traces.append(z)
    y=combine(task,*ends)
    condition=asdict(task)
    del condition['up']
    data=dict(**condition,**y,warning_count=sum(len(m['warnings']) for m in logs),
              up_hash=logs[0]['sha256'],down_hash=logs[1]['sha256'])
    return rounded(data),logs,traces


def watts(row,hz,duty):
    need(0.<=duty<=1. and hz>0. and 1.e9*min(duty,1.-duty)/hz>
         row['gap']+row['slew']+row['before']+row['after'],'Edges overlap')
    return {part:row['lo_'+part+'_W']*(1.-duty)+row['hi_'+part+'_W']*duty+
            row[part+'_uJ']*hz*1.e-6 for part in PARTS}


def stress(row):
    # These are component screens, not a protection design. The 100 V
    # level separates results requiring a transient-duty review. No
    # argument about <1% transient duty is credited here.
    return tuple(k for k,v in (
        ('pin',row['pin_min_V']<-.5 or row['pin_above_V']>.5),
        ('gate',row['gmax_V']>6. or row['gmin_V']< -4.),
        ('voltage',row['drain_V']>=100.),
        ('transient',row['drain_V']>=120.),
        ('slope',row['slope_V_ns']>300.)) if v)
