"""Check published moteus control and gate connections against the pinned source snapshot."""
import argparse
from collections import defaultdict
from hashlib import sha1, sha256
import json
from pathlib import Path
import re

from .held import HERE, ROOT, EVIDENCE, need, digest, canonical
from .tools.reference import LOC, REV, TREE

BOARDS = {'x1': 'hw/x1/r1/moteus_x1.kicad_pcb',
          'c1': 'hw/c1/r1.2/moteus_c1.kicad_pcb'}
FW = ('bldc_servo.cc', 'drv8323.h', 'drv8323.cc', 'moteus_hw.cc', 'math.h', 'bldc_servo_position.h')
LEGACY = ('moteus_hw.h', 'bldc_servo_structs.h', 'bldc_servo_control.h')
OUTPUT = EVIDENCE / 'buyer-interface.json'
SHEETS = {'drv8323': '1f0e4231093b6bc299f814b345c3aa51d705a9518b296b138b90d2649735f484',
          'drv8353': '8bb3a1d29ec9ea079d0ef452a2a0c614511f37575756b11a03646d8a82ed758c'}


def inputs(folder=LOC):
    reg = folder / 'moteus-tree.json'
    need(digest(reg) == TREE, 'Unexpected tree')
    tree = json.loads(reg.read_text())
    need(tree['sha'] == REV and not tree['truncated'], 'Incomplete snapshot')
    index = {r['path']: r for r in tree['tree'] if r['type'] == 'blob'}
    paths = list(BOARDS.values()) + ['hw/n1/DESIGN.md'] + ['fw/' + n for n in FW + LEGACY]
    files = {}
    for name in paths:
        path = (folder / ('mj-' + name[3:]) if name[3:] in LEGACY else folder / 'pinned' / name)
        raw = path.read_bytes()
        row = index[name]
        need(len(raw) == row['size'] and
             sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest() == row['sha'],
             'Git blob mismatch ' + name)
        files[name] = raw.decode()
    for device, name in BOARDS.items():
        alias = f'hw/{device}/moteus_{device}.kicad_pcb'
        need(index[name]['sha'] == index[alias]['sha'], 'New unversioned board ' + device)
    need(not any(s.startswith('hw/n1/') and s.endswith('.kicad_pcb') for s in index),
         'Inspect newly available n1 board')
    return files


def parts(src):
    """Parse top-level KiCad footprint lists only. Ignore tracks and filled polygons."""
    token = re.compile(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+')
    stack = []
    for match in token.finditer(src):
        t = match.group()
        if t == '(':
            stack.append([])
        elif t == ')':
            need(stack, 'Unmatched close')
            block = stack.pop()
            if len(stack) == 1 and block[:1] == ['footprint']:
                yield block
            elif len(stack) >= 2:
                stack[-1].append(block)
            elif not stack:
                need(block[:1] == ['kicad_pcb'], 'Not a board')
        elif stack:
            stack[-1].append(t[1:-1] if t.startswith('"') else t)
        else:
            need(False, 'Unexpected text outside board')
    need(not stack, 'Incomplete KiCad source')


def rows(expr, key):
    return [b for b in expr if isinstance(b, list) and b[:1] == [key]]


def copper(src):
    """Read net membership at pads. These are design assignments, not verified tracks."""
    values = {}
    traces = defaultdict(list)
    for fp in parts(src):
        tags = {k[1].lower(): k[2] for group in ('fp_text', 'property') for k in rows(fp, group)}
        ref = tags['reference']
        if ref in values:
            need(not rows(fp, 'pad'), 'Duplicate electrical reference ' + ref)
        values[ref] = tags['value'], tags.get('mpn', '')
        for pad in rows(fp, 'pad'):
            net = rows(pad, 'net')
            if not net:
                continue
            need(len(net) == 1, 'Ambiguous pad ' + ref)
            fun = rows(pad, 'pinfunction')
            traces[net[0][2]].append((ref, pad[1], fun[0][1] if fun else ''))
    need(traces, 'No electrical pads found')
    return values, dict(traces)


def wiring(model, values, nets):
    """Check all members of each enable, phase command and observation net."""
    need(model in BOARDS, 'No matching board')
    x = model == 'x1'
    mcu, drv, driver, shunt, code = (('U4', 'U5', 'DRV8353SRTAR', '0.5mOhm', 'WSLF2512L5000FEA')
                                   if x else
                                   ('U3', 'U4', 'DRV8323SRTAR', '2mOhm', 'CSSH0805FT2L00'))
    need(values[drv] == (driver, driver) and values[mcu][1] == 'STM32G474CEU6', 'Driver or processor')
    endpoints = {}
    for name, pins in nets.items():
        for ref, pad, _ in pins:
            key = (ref, pad)
            need(endpoints.setdefault(key, name) == name, f'Contact on separate nets {key}')

    def check(name, want):
        need(sorted(nets[name]) == sorted(want), 'Unexpected contacts on ' + name)

    def pin(ref, n, function):
        return (ref, str(n), function)

    gate = '/Gate Driver/'
    obs = '/Current Sense/'
    enable, control, fail = (31, 32, 26) if x else (30, 34, 25)
    check(gate + 'MOTOR_ENABLE', [pin(mcu, 3, 'PC14-OSC32_IN'), pin(drv, enable, 'ENABLE')])
    check(gate + 'MOTOR_HIZ', [pin(mcu, 4, 'PC15-OSC32_OUT')] +
          [pin(drv, control + i * 2 + 1, 'INL' + phase) for i, phase in enumerate('ABC')])
    fault = 'R13' if x else 'R3'
    check(gate + 'DRV8323_FAULT', [pin(mcu, 26, 'PB13'), pin(drv, fail, 'FAULT_N'),
                                   pin(fault, 2, '')])
    need(values[fault][0] == '2k' and endpoints[fault, '1'] == '+3V', 'Fault pullup')
    result = {}
    for i, phase in enumerate('ABC'):
        check(gate + 'MOTOR' + str(i + 1), [pin(mcu, 8 + i, 'PA' + str(i)),
                                               pin(drv, control + 2 * i, 'INH' + phase)])
        path = f'/H Bridge {phase}/'
        switch = path + 'OUTX'
        source = path + 'SPX_Q'
        resistor = 'R' + str((14 + i) if x else (6 + 3 * i))
        need(values[resistor] == (shunt, code) and endpoints[resistor, '1'] == source
             and endpoints[resistor, '2'] == 'GNDPWR', 'Shunt ' + phase)
        need(endpoints['X' + str(i + 1), '1'] == switch and
             pin(drv, (7, 14, 17)[i], 'SH' + phase) in nets[switch], 'Phase ' + phase)
        for j, gate_level in enumerate('HL'):
            q = 'Q' + str(1 + i * 2 + j)
            func = 'G' + gate_level + phase
            attached = nets[gate + func]
            num = [(6, 8), (15, 13), (16, 18)][i][j]
            need(pin(drv, num, func) in attached and
                 pin(q, 1 if x else 4, 'G' if x else 'GATE') in attached, 'Gate ' + func)
            for p, side in ((2 if x else 1, (switch, source)[j]), (3 if x else 5, ('V+', switch)[j])):
                need(endpoints[q, str(p)] == side, 'Channel endpoints ' + q)
        for j, pol in enumerate('PN'):
            tie = 'NT' + str(2 + i * 2 + j)
            num = [(9, 10), (12, 11), (19, 20)][i][j]
            check(path + 'SXX_' + pol, [pin(tie, 1, '1'), pin(drv, num, 'S' + pol + phase)])
            need(values[tie][0] == 'NetTie_2' and endpoints[tie, '2'] == (source, 'GNDPWR')[j],
                 'Sense polarity ' + phase)
        adc = 3 - i
        rc = 'R' + str((16 if x else 12) + adc)
        cap = 'C' + str((26 if x else 22) + adc)
        pad, port = [(18, 'PB1'), (14, 'PA6'), (11, 'PA3')][i]
        check(obs + 'CUR' + str(adc), [pin(drv, 23 - i, 'SO' + phase), pin(rc, 1, '')])
        check(obs + 'FCUR' + str(adc), [pin(mcu, pad, port), pin(rc, 2, ''), pin(cap, 1, '')])
        need(values[rc][0] == '22' and values[cap][0] == '1000pF' and endpoints[cap, '2'] == 'GND',
             'Output filter ' + phase)
        result[phase] = dict(terminal='X' + str(i + 1), command=f'PA{i}', shunt=resistor, code=code,
                             observation=port, adc=adc, filter_ns=22)
    return dict(pcb=BOARDS[model], driver=driver, processor=mcu, phases=result,
                stop_and_fault={n: sorted(nets[gate + n]) for n in ('MOTOR_ENABLE', 'MOTOR_HIZ',
                                                                    'DRV8323_FAULT')},
                direct_external_driver_control=False)


# Nominal published reset configuration and gain-dependent timing. Never extrapolate a gain.
FAMILY = {'n1': (1, 20000, .0005, 100), 'c1': (2, 30000, .002, 20), 'x1': (3, 15000, .0005, 120)}
SETTLE_US = {5: .75, 10: 1., 20: 1.5, 40: 2.5}


def limit(model, hz=None, gain=20):
    need(model in FAMILY and gain in SETTLE_US, 'Unreviewed hardware or gain')
    _, default, shunt, current = FAMILY[model]
    hz = default if hz is None else hz
    need(15000 <= hz <= 60000 and hz % 2 == 0, 'Use a supported even PWM frequency')
    us = max(.60, SETTLE_US[gain])
    duty = 2.e-6 * us * hz
    util = 1. - 2. * duty
    need(0. < util < 1., 'No modulation interval left')
    return dict(model=model, rate_Hz=hz, interrupt_Hz=hz // (1 + (hz > 30000)), gain=gain,
                settle_us=us, min_duty=duty, fraction=util, phase_V_per_bus_V=util * 1.1547 / 2,
                mA_per_code=3300. / (4096. * gain * shunt),
                sense_ceiling_A=.95 * 1.4 / (gain * shunt), configured_A=current,
                max_A=min(current, .95 * 1.4 / (gain * shunt)), shunt_mohm=shunt * 1000.,
                example_sense_mV_72A=72000. * shunt)


def firmware(files):
    """Check the assumptions of the hand reduction at this one commit. Never run vendor code."""
    def body(name):
        s = files['fw/' + name]
        return re.sub(r'\s+', '', re.sub(r'//[^\n]*', '', s))

    h = body('drv8323.h')
    need('csa_gain=20;' in h and 'pwm_mode=PwmMode::k3x;' in h and
         'ocp_mode=OcpMode::kLatchedFault;' in h and 'sen_lvl_mv=500;' in h and
         'ocp_deg_us=4;' in h and 'dis_sen=false;' in h, 'Revisit driver defaults')
    for g, t in SETTLE_US.items():
        value = re.search(fr'case{g}:return([0-9.]+)e-6f;', h)
        need(value and float(value[1]) == t, 'Revisit amplifier timing')
    a = body('bldc_servo.cc')
    b = body('bldc_servo_control.h')
    need('std::max(kIsrSampleTime,motor_driver_->csa_settling_time())' in a and
         'kIsrSampleTime=0.60e-6f;' in b and
         'min_pwm=current_sample_time/(0.5f/static_cast<float>(pwm_rate_hz));' in b and
         'max_pwm=1.0f-min_pwm;' in b and 'max_voltage_ratio=((max_pwm-0.5f)*2.0f);' in b and
         'kSvpwmRatio=1.1547f;' in body('math.h'), 'Revisit circular voltage limit')
    need('structFieldWeakeningConfig{boolenable=false;' in body('bldc_servo_structs.h')
         and '0.57735f*60.0f/self().motor_.Kv;' in b
         and 'self().rate_config_.max_voltage_ratio*0.5f/v_per_hz_' in b
         and 'returnself().status_.motor_base_velocity;' in b
         and 'status->control_velocity=status->motor_max_velocity;' in body('bldc_servo_position.h'),
         'Revisit position velocity limit')
    need('adc_scale_=3.3f/(4096.0f*config_.current_sense_ohm*motor_driver_->i_gain());' in a
         and 'kSensableCurrentMargin=0.95f;' in a and
         '0.5f*(3.3f-0.5f)/static_cast<float>(config_.csa_gain)' in body('drv8323.cc'),
         'Revisit current conversion')
    hw = body('moteus_hw.cc').split('elseif(fv.family==1||')[1]
    for role, pin in [('drv8323_enable', 'PC_14'), ('drv8323_hiz', 'PC_15'),
                      ('drv8323_fault', 'PB_13'), ('current1', 'PA_3'), ('current2', 'PA_6'),
                      ('current3', 'PB_1_ALT0')]:
        need(f'result.{role}={pin};' in hw, 'Wrong MCU port ' + role)
    for i in range(3):
        need(f'pwm{i+1}=PA_{i}_ALT0;' in body('moteus_hw.h') and
             f'adc_cur{i+1}_raw=ADC{3-i}->DR;' in a.split('elseif(family2or3or4_){')[-1],
             'Mismatch in phase or ADC order')
    s = body('bldc_servo_structs.h').split('structBldcServoConfig{')[1]
    need('current_sense_ohm=(g_measured_hw_family==2?0.002f:0.0005f);' in s and
         'g_measured_hw_family==1?20000:g_measured_hw_family==3?15000:' in s and
         '?20000:30000;' in s and
         '100.0f:g_measured_hw_family==2?20.0f:g_measured_hw_family==3?120.0f:' in s,
         'Revisit family parameters')
    need('PC14 - MOTOR_ENABLE' in files['hw/n1/DESIGN.md'] and
         'PC15 - MOTOR_HIZ' in files['hw/n1/DESIGN.md'], 'Check n1 pin notes')


def verify(folder=LOC, record=False):
    files = inputs(folder)
    for driver, expected in SHEETS.items():
        need(digest(ROOT / 'docs/datasheets/revc' / (driver + '.pdf')) == expected, 'Changed TI sheet')
    firmware(files)
    info = dict(project='mjbots Robotic Systems, LLC and contributors',
                source='https://github.com/mjbots/moteus', license='Apache-2.0',
                analysis='Read-only design data and reset defaults. No vendor code executed.',
                commit=REV, tree=TREE, datasheets=SHEETS, script=digest(Path(__file__)),
                inputs={n: sha256(s.encode()).hexdigest() for n, s in files.items()},
                boards={d: wiring(d, *copper(files[p])) for d, p in BOARDS.items()},
                n1='pin notes only, no PCB in snapshot',
                defaults=[limit(m) for m in FAMILY],
                gain_examples=[limit(m, gain=g) for m in FAMILY for g in SETTLE_US])
    if record:
        OUTPUT.write_text(canonical(info))
    else:
        need(OUTPUT.read_text() == canonical(info), 'Review changed board connections or settings')
    print('Matched two board pad maps and three family defaults. No external driver input on c1 or x1. '
          'n1 board unavailable. Hardware behavior unverified.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local', action='store_true', required=True, help='Require original files')
    parser.add_argument('--folder', type=Path, default=LOC)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    verify(args.folder, args.record)
