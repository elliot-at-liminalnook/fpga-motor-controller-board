"""Trace the owner's requirements, proposed tests and historical risks into C evidence.

A matched evidence index is a documentation check. No row can grant permission
to build, program or operate a motor.
"""
import argparse
import csv
from collections import Counter
from dataclasses import asdict, dataclass
import json
import re

from .held import HERE, ROOT, EVIDENCE, need, digest, canonical
from .baseline import save


DOCS = ROOT / 'docs/rev-c'
AUDIT = ROOT / 'docs/rev-b/AUDIT.md'
TITLES = {'O': 'Owner', 'E': 'Derived', 'G': 'Objective', 'F': 'Deferred'}


@dataclass(frozen=True)
class Assessment:
    key: str
    state: str
    question: str
    observation: str
    missing: str
    reports: str
    records: str


# A counterexample refers to a particular modeled configuration or failure.
# Never turn an absence of evidence in competing designs into a favorable score.
ITEMS = (
    Assessment('SAF1', 'Counterexample', 'Start and restart',
        'The queue rejected 16,724 invalid starts. Four complete rollbacks restored an old command.',
        'Establish trusted restart state and a physical stop test. Check removal of each fault without a restart.',
        'PERMISSION COMMISSION RELOCK', 'permission commission formal-relock'),
    Assessment('SAF2', 'Counterexample', 'Stop independently',
        'A modeled 1 µs veto stopped 476 excursions in 7,200 clock freezes. In a separate angle fault test, an earlier current trip reduced the worst peak from 72.85 to 70.65 A. Its calculated margin was only 27 mA.',
        'Bound the independent trip with shorted switches, lost rails and a frozen writer. Check a wrong pulse repeated every cycle.',
        'CLOCK REPEAT DAMPING BUYER-INTERFACE CURRENT WATCH TRIP-PAIR ARM-TRIP', 'stall formal-guard repeat trade-verify buyer-interface trip watch trip-pair arm-trip'),
    Assessment('SAF3', 'Counterexample', 'Hold without power',
        'On a 40 cm arm, the hand traveled 33.53 mm with fast brake engagement and up to 228.67 mm in 300 ms with slow coils. One separated-shaft case failed the 1 mm numerical check.',
        'Require load-side support and verify its load path after a break. Establish travel, force and holding duration through rest.',
        'TRANSFER SUPPORT CONTAINMENT LOAD-PATH COAST-ROOM BRAKE-INTERFACE CATCH-PATH BALANCE-ARM ARM-LOSS CUT-SCAN', 'transfer support containment load-path coast-room brake-interface catch-path balance-arm arm-loss cut-scan horizon'),
    Assessment('SAF4', 'Partial', 'Lose one command',
        'With the first missed renewal at 90 ms, A expired at 94.5 ms. B still received updates.',
        'Prove the selected coast, stop or support policy per task under simultaneous feedback and supply failures.',
        'COMMANDS HOLD-POSITION RESERVATIONS', 'route hold-position allowance'),
    Assessment('ELE1', 'Counterexample', 'Sustain 30 A and reach 60 A',
        'The heavy processor trial averaged 60.078 A at speed and peaked at 61.77 A in one winding. A warm x1 model reduced a stationary 60 A request.',
        'Declare burst length and repetition. Test both axes at thermal equilibrium, hot restart and loss of cooling. Preserve the 60 A target when comparing a 40 A gear option.',
        'PROCESSOR BUYER-RATES INSTALLED-POWER CONTACT-HEAT REPEAT-HEAT BUYER-MOTION FULL-OUTPUT', 'm4drive buyer-rates installed-power contact-heat repeat-heat buyer-motion full-output'),
    Assessment('ELE2', 'Partial', 'Choose a source window',
        'In the revised 24-motor, nine-cell case with other heavy drives moving at 20 A, two 40 A requests reserve 138.75 A. Two 60 A requests reserve 168.5 A, beyond the 142.5 A budget.',
        'Bound source voltage under load, wiring drop and disconnect overshoot for each motor and brake combination.',
        'RAIL-CHOICE RAIL-POWER SOURCE-WINDOW INSTALLED-SUPPORT WORK-MIX FULL-OUTPUT ROUTED-ARM OPERATING-AUDIT', 'rail-choice rail-power cell-curves source-window installed-support work-mix full-output routed-arm operating-audit'),
    Assessment('ELE3', 'Counterexample', 'Handle returned energy',
        'An eight-cell disconnect reached 52.30 V without a veto. In a separate nine-cell test, the motor returned 180 W with switches off at 30 rad/s.',
        'Demonstrate fuse coordination, precharge, a separate source indication and bounded energy when a sink or upstream path fails.',
        'REJECTION ISLAND DISTRIBUTION CUTOFF-ROOM VOLTAGE-VETO FEED-STOP SPEED-LIMIT', 'reject island distribution cutoff-room voltage-veto feed-stop speed-limit'),
    Assessment('ELE4', 'Counterexample', 'Measure power and allocate it',
        'The grant protocol retains old capacity until release is confirmed. Two sets of 24 drives can reserve the same total of 282 A while overloading one supply by 26 A.',
        'Verify signed battery and branch measurements including delay, saturation and lost returns. Test real enforcement of each grant.',
        'METER RESERVATIONS ALLOCATION INSTALLED-CHOICE', 'phase-power formal-allowances grant-budget installed-choice'),
    Assessment('SEN1', 'Counterexample', 'Know the joint angle',
        'The rotor count caught a full electrical turn of disagreement. One mechanical turn of error at startup escaped and moved the hand 136 mm off target.',
        'Check lead order and the installed ratio independently. Prove differential levels, absolute position, stationary cable loss and clock alignment.',
        'BOUNDARY ORIENTATION GEARBOX ARM-WITNESS SHAFT-WORD', 'article orientation formal-ratio gearbox arm-witness shaft-word'),
    Assessment('SEN2', 'Counterexample', 'Know what the joint applies',
        'A silent force sensor allowed 70.79 N. Tracking joint progress reduced this peak to 21.26 N but stopped two unobstructed slow moves.',
        'Validate a tip force reference, bandwidth, drift, saturation fallback, winding temperature and power telemetry together.',
        'INTERACTION FORCE GEARBOX CONTACT-STOP APPROACH PROGRESS', 'interaction stiffness gearbox contact-stop approach progress'),
    Assessment('SEN3', 'Counterexample', 'Sample all phases',
        'With current-dependent hot switch delays, 27 of 48 small commands missed the error target. Moving the sample in the model restored all 48.',
        'Measure the mounted shunt and amplifier response, converter alignment, drift, clipping and independent trip delay.',
        'TRIGGER EXTREMA STILL WINDING-CYCLE CYCLE-MEAN ZERO-CODES SAMPLE-WINDOW ARM-CAPTURE SAMPLE-TIME HOT-PATH', 'phase extrema still winding-cycle cycle-mean zero-codes sample-window arm-capture sample-time hot-path'),
    Assessment('CTL1', 'Counterexample', 'Control motion and interaction',
        'Two FPGA-driven joints moved and reversed. A separate emulated processor pair achieved 1.33 mm peak hand error on the 97 ms lift. Both paths missed the tiny 50 Hz change in fingertip torque.',
        'Compare independent torque, position and velocity references across modes, with the selected processor, time delays and mechanical load.',
        'MOTION RESPONSE PROCESSOR TURN-VOLTAGE PULSE-CARRY COUNT-DRIVE ARM-TRIAL SPEED-LIMIT FLEX-ARM ROUTED-ARM SHORTLIST DYNO', 'motion response m4drive turn-voltage pulse-carry count-drive arm-trial speed-limit flex-arm routed-arm shortlist dyno-arm dyno-fpga'),
    Assessment('CTL2', 'Counterexample', 'Schedule a motion',
        'The first millisecond of a normal lift cannot pass the independent torque ramp check. A scheduled round trip took 2.05–3.00 ms to start changing the reference.',
        'Check fast local correction and independent authority together. Include contact, a corrupted sign, braking, interpolation bounds and communication loss.',
        'COMMAND-FIT REACTION REQUEST-REPORT TWO-COMMANDS COMMANDS INTERACTION', 'command-fit link-latency request-report dual-input route interaction'),
    Assessment('CTL3', 'Counterexample', 'Identify and calibrate',
        'Individual voltage references kept 1,440 simulated resistance estimates within 1.67%. Sharing a calibration table missed by up to 17.26%.',
        'Demonstrate permission, motion bounds, interruption, rollback protection and diagnosis of wrong winding or sensor identity.',
        'IDENTIFICATION TUNED ORIENTATION', 'identification tuned orientation'),
    Assessment('COM1', 'Partial', 'Move 24 or 48 axes together',
        'Staggered six- and seven-group sampling kept updates within 4.004 µs at 24 axes and 3.974 µs at 48 over one million epochs each. The arm uses two six-group drives.',
        'Demonstrate timestamp acquisition, delivery, group commit, discovery and recovery on real links with independent clock references.',
        'SYNCHRONY FLEET PACED', 'synchrony fleet paced'),
    Assessment('REC1', 'Partial', 'Retain a fault recording',
        'A 100 ms event held 150 records before the trigger and 50 after it. One blocked stream dropped 216 reports while retaining the event.',
        'Demonstrate asynchronous triggers, loss accounting, corrupt chunks, persistent event identity and capture of all three switching cycles.',
        'RECORDER REPLAY', 'flight forensics'),
    Assessment('REC2', 'Partial', 'Keep logging independent',
        'Matched simulated runs kept the same tested switch times with the reader disabled, blocked or failed.',
        'Bound bus contention and memory arbitration in the final implementation. Prove that the failure recorder cannot stall control or shutdown.',
        'REPLAY RECORDER', 'forensics flight'),
    Assessment('EXT1', 'Partial', 'Identify hardware and leave room',
        'The reassigned STM32G474VET6 example fits 37 roles after separating motor counts from network time.',
        'Keep identity and calibration independent. Budget memory, input power, expansion, analog references and worst-case processing time together.',
        'COMBINED-PINS COMMISSION COMPUTE', 'combined-fit commission compute'),
    Assessment('FAB1', 'Partial', 'Compare installed systems',
        'With equal cable routes, the 24-drive electrical installation costs an estimated $9,913 for nearby cards or $11,591 purchased. Brake bodies and sensors cost extra.',
        'Quote the actual interfaces, assembly, cooling, harness, service and test process. Recheck volume, sourcing and development cost.',
        'ECONOMICS CONTAINMENT WIRING BUYER-INTERFACE ROBOT-BILL LIMB-BUDGET ROUTE-BUDGET ROUTED-ARM INSTALLED-CHOICE', 'economics containment wire buyer-interface robot-bill limb-budget route-budget routed-arm installed-choice'),
    Assessment('REP1', 'Partial', 'Reproduce the evidence',
        'The review compares original samples and source digests. Independent motor integration, circuit solvers, block proofs and fault mutations cover distinct questions.',
        'Require a complete replay log, pin dependencies and account for each omitted or inconclusive case. Keep the frozen baselines unchanged.',
        'REVIEW FINDINGS PARTNER RELOCK GATE-RANGE INFLUENCE', 'review studio reconcile partner formal-relock gate-choices clock-mutations influence'),
    Assessment('FUT1', 'Deferred', 'Optional later features',
        'The first design does not require learned limits, a neural processor or a general programming environment.',
        'Reopen only with a concrete task, resource budget and evidence that extension code cannot bypass protection.',
        'TRIALS', ''),
)

# These are prerequisites for release. Earlier simulation work only narrows them.
GATES = {
    'V1': 'Demonstrate the independent stop chain through unpowered logic, reset, held restart and failed output hardware.',
    'V2': 'Validate actual switching voltage and current, gate and driver limits and independent trip paths against component variation and measurement error.',
    'V3': 'Establish steady temperature, peak duration, repetition, fan loss and derating with the selected motor, mounting and wiring.',
    'V4': 'Account for every joule through a supply interruption. Bound the joint motion through rest and prove holding with power absent.',
    'V5': 'Check motor identity, direction, absolute angle and load sensing against independent physical references, including silent cable failures.',
    'V6': 'Measure bidirectional small changes, stability, delay and force under load across noise, production variation and temperature.',
    'V7': 'Demonstrate bounded scheduling and safe link loss with actual clocks, cables, queue failures and simultaneous diagnostic traffic.',
    'V8': 'Prove non-interference using the integrated memory and interrupt schedule. Show loss reporting and replay through fault and recovery.',
    'V9': 'Close all timing and resource margins together. A schematic, PCB, qualified parts and checked assembly would require a later engineering phase.',
    'V10': 'Reproduce the dated suite and explain every omission. Preserve historical counterexamples and keep physical work gated separately.'
}


def register(requirements, verification, audit):
    # Require both directions of the mapping. A duplicated or unassigned row
    # must not disappear when constructing a dictionary.
    rows = {}
    for row in requirements.split('## Trace register\n', 1)[1].split('\n## ', 1)[0].splitlines():
        if not row.startswith('|') or row.startswith(('| ID ', '|---')):
            continue
        fields = [s.strip() for s in row.strip('|').split('|')]
        need(len(fields) == 5 and re.fullmatch(r'[A-Z]+\d+', fields[0]), 'Unknown register row')
        k, kind, behavior, cost, assigned = fields
        need(k not in rows and kind in TITLES and behavior and cost, 'Missing or reused requirement '+k)
        rows[k] = dict(kind=kind, behavior=behavior, boundary=cost, gates=assigned.split(', '))
    sheets = {}
    blocks = re.split(r'^### ', verification, flags=re.M)
    for block in blocks:
        title = block.splitlines()[0]
        if not re.match(r'V\d+ · ',title):
            continue
        k, name = title.split(' · ', 1)
        need(k not in sheets and k in GATES, 'Unknown or repeated gate '+k)
        items = re.findall(r'\b[A-Z]+\d+\b', block.split('\n\n',1)[1].split('.',1)[0])
        expected = [i for i, row in rows.items() if k in row['gates']]
        need(items and sorted(items) == sorted(expected), 'Gate and requirement disagree '+k)
        sheets[k] = dict(name=name, items=items, state='Open', needed=GATES[k])
    need(len(rows)==21 and set(sheets)==set(GATES), 'Incomplete trace register')
    history = {}
    for row in audit.splitlines():
        if not re.match(r'^\| R\d+ P[01] ',row):
            continue
        k, rank, title = row.split('|')[1].strip().split(' ',2)
        linked = row.split('|')[-2].strip().split('.',1)[0].split(', ')
        need(k not in history and set(linked)<=set(GATES), 'Unmapped audit entry '+k)
        history[k] = dict(rank=rank, name=title, gates=linked)
    need(set(history)=={f'R{k:02d}' for k in range(1,12)}, 'Incomplete risk history')
    return rows, sheets, history


def annotate(items, rows, gates):
    seen=set()
    for item in items:
        k = item.key
        need(k in rows and k not in seen, 'Unassigned or repeated assessment '+k)
        seen.add(k)
        deferred = rows[k]['kind']=='F'
        need(item.state in (('Deferred',) if deferred else ('Partial','Counterexample')),
             'Invalid claim '+k)
        need(item.missing and item.observation and item.question and item.reports, 'Incomplete evidence '+k)
        linked = rows[k]['gates']
        need(linked and set(linked)<=set(gates) and len(linked)==len(set(linked)), 'Invalid gate '+k)
        reports = item.reports.split()
        records = item.records.split()
        need(deferred or records, 'Missing data '+k)
        need(len(set(reports)) == len(reports) and len(set(records)) == len(records),
             'Repeated evidence '+k)
        paths = [DOCS/(name+'.md') for name in reports]+[EVIDENCE/(name+'.json') for name in records]
        for p in paths:
            need(p.is_file() and p.resolve().parent in (DOCS,EVIDENCE), 'Missing or unexpected path '+str(p))
        row = asdict(item)
        row['reports'],row['records']=reports,records
        row['identities']={p.relative_to(ROOT).as_posix():digest(p) for p in paths}
        rows[k].update(row)
    need(seen==set(rows), 'Missing requirement assessment')


def link(name):
    caption=name.replace('-',' ').lower().capitalize()
    return f'[{caption}]({name}.md)'


def format_report(doc):
    rows = doc['requirements']
    gates = doc['gates']
    failures = sum(v['state']=='Counterexample' for v in rows.values())
    partial = sum(v['state']=='Partial' for v in rows.values())
    out = [
        '# Ten release gates remain open',
        '',
        f'**No candidate has demonstrated every required behavior.** Of the 21 [requirements](../../REQUIREMENTS.md#trace-register), {failures} have a recorded counterexample in at least one configuration, {partial} have partial evidence and one is deferred. These counts describe the available experiments. They cannot rank the safety of a product.',
        '',
        'A counterexample can come from an injected fault or a superseded design. It shows why the test belongs in the next design. Partial means that the evidence covers part of a requirement. The distinction applies to this selected evidence and does not clear any [release gate](../../VERIFICATION.md).',
        '',
        'Read the [test boundaries](BOUNDARIES.md) before carrying a result to another controller. Compare the [arm and wiring study](decision.html) with the [FPGA trials](review.html). None is a physical measurement.',
    ]
    for title, entries in [
        ('Protection and energy have priority', ('SAF1','SAF2','SAF3','SAF4','ELE1','ELE2','ELE3','ELE4')),
        ('A joint must do what was requested', ('SEN1','SEN2','SEN3','CTL1','CTL2','CTL3')),
        ('A fleet must remain predictable and diagnosable', ('COM1','REC1','REC2','EXT1','FAB1','REP1','FUT1')),
    ]:
        out += ['', '## '+title, '', '| Requirement and evidence | What the experiment established | What still needs evidence |',
                '|---|---|---|']
        for key in entries:
            item=rows[key]
            refs=' · '.join(link(n) for n in item['reports'])
            flags=', '.join(item['gates'])
            out.append(f"| **{key} · {item['question']}**<br>{TITLES[item['kind']]} · {flags}<br>{refs} | **{item['state']}**<br>{item['observation']} | {item['missing']} |")
    out += ['', '## Each gate still requires an independent decision', '',
            'The [original audit](../rev-b/AUDIT.md) identifies 11 inherited risks. This cross-reference keeps their original gate assignments. Preserving a test gives a new design no automatic credit.', '',
            '| Gate | Requirements | Earlier risks | Most important missing demonstration |','|---|---|---|---|']
    for k, sheet in gates.items():
        risks = ', '.join(n for n,r in doc['history'].items() if k in r['gates']) or 'None mapped'
        members = ', '.join(sheet['items'])
        out.append(f"| **{k} · {sheet['name']}** | {members} | {risks} | {sheet['needed']} |")
    out += ['', '## Verify the mapping separately from the experiments', '',
            'Run `python3 -B -m revc.assessment` from the repository root. The [machine-readable index](../../revc/evidence/assessment.json) stores the claimed results, links to the original manifests and hashes of the supporting reports. The [checker](../../revc/assessment.py) checks requirement and gate assignments in both directions and rejects missing evidence or a release claim. The technical interpretation is a human-readable engineering assessment. Run [the serial suite](../../revc/README.md) separately to reproduce the underlying results.']
    return '\n'.join(out)+'\n'


def defect_check(events, arithmetic, control, mutants):
    # Recheck physical effects from the exported rows, independently of
    # the run's text labels. Detection offline need not imply a drive trip.
    e = {v['test']:v for v in events}
    need(len(events)==len(e) and {'step','swap','sign','encoder','pin','delay','stuck'}<=set(e),
         'Incomplete motion defects')
    def x(case, key):
        return float(e[case][key])
    need(x('step','A_last_mean_A')>9 and x('step','A_start_disagreement_A')<.1 and
         x('step','final_live')==3, 'Missing healthy control')
    need(x('swap','A_last_mean_A')<0<x('swap','A_last_RTL_A') and
         x('swap','A_end_speed')<0 and x('swap','final_live')==3, 'Motor lead escape')
    for case in ('sign','pin'):
        need(x(case,'A_peak_phase_A')>64 and x(case,'final_permission')==0 and
             1400<x(case,'first_no_grant_us')<1450, case+' shutdown')
    need(x('encoder','final_live')==2 and 13000<x('encoder','A_last_switch_end_us')<14000,
         'Encoder direction')
    need(x('delay','final_live')==3 and x('delay','A_start_disagreement_A')>2 and
         x('stuck','final_live')==3, 'Undetected stale feedback')
    vectors=[(v['variant'],int(float(v['out_of_tolerance']))) for v in arithmetic
             if float(v['A'])==60. and float(v['tests'])==2048]
    need(sorted(vectors)==[('s16',900),('s17',0)],'Subtraction regression')
    matched=[v for v in control if v['case']=='rotate1' and v['variant'] in ('s16','m2')]
    need(sorted((v['variant'],v['axis']) for v in matched)==
         [(k,a) for k in ('m2','s16') for a in ('A','B')], 'Missing signed control')
    for v in matched:
        need(v['kHz']=='40' and abs(float(v['target_A']))==60 and float(v['V'])==33.6,
             'Different motion conditions')
        if v['variant']=='m2':
            need(not v['first_trip_us'] and abs(float(v['q_A'])-float(v['target_A']))<.01,
                 'Wide path failure')
        else:
            need(5100<float(v['first_trip_us'])<5200, 'Damaged path changed')
    need(len({v['selector'] for v in mutants})==256 and
         Counter(v['status'] for v in mutants)==dict(NORMAL=151,HAZARD=28,BOUNDARY=50,
                                                      ORIGINAL=1,SURVIVED=26),'Mutation coverage')


def read_csv(filename):
    with (EVIDENCE/filename).open() as f:
        return list(csv.DictReader(f))


CASES=('events.csv','clarke.csv','sweep.csv','clock-mutations.csv')


def verify(record=False):
    rows,gates,history=register((ROOT/'REQUIREMENTS.md').read_text(),
                                (ROOT/'VERIFICATION.md').read_text(),AUDIT.read_text())
    annotate(ITEMS, rows, gates)
    defect_check(*(read_csv(name) for name in CASES))
    doc=dict(requirements=rows,gates=gates,history=history,script=digest(HERE/'assessment.py'),
             checks={k:digest(EVIDENCE/k) for k in CASES},boundaries=digest(DOCS/'BOUNDARIES.md'))
    save(EVIDENCE/'assessment.json',canonical(doc),record)
    save(DOCS/'COVERAGE.md',format_report(doc),record)
    print('Reconciled',len(rows),'requirements,',len(gates),'open gates,',len(history),'earlier risks')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
