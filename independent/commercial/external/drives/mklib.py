#!/usr/bin/env python3
"""Every measurement or report used, one row each. SPDX-License-Identifier: MIT
    bin/light python3 -I external/drives/mklib.py    # writes external/drives/library.json
Classes: MV measured by the vendor with instruments shown or named; VS vendor statement, method not shown;
MI measured by an independent group; AN anecdote (one user's report, not checked by anyone)."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
B, N, X = 'CC BY-NC-SA 1.0 (blog footer)', 'none stated', 'arXiv non-exclusive (no reuse right)'
A = 'Apache-2.0 (repository)'
R = []


def add(i, cls, drive, topic, value, how, who, date, saved, lic):
    R.append(dict(id=i, cls=cls, drive=drive, topic=topic, value=value, conditions=how, author=who, date=date, saved=saved, licence=lic))


JP = 'J. Pieper (mjbots)'
m = lambda s: 'mjbots/' + s + '.html'
# ---- moteus, vendor
add('n1-noise', 'MV', 'moteus n1, r4.11', 'current noise', 'n1 about 1.9 to 2.2 codes RMS per phase away from mid-scale; one channel 4.2 to 4.7 codes at zero motor current', 'converter log at 30 kHz, one board each, firmware of June 2023', JP, '2023-07-24', m('2023-07-24-stm32g4-adc-performance-part-2'), B)
add('n1-yield', 'VS', 'moteus', 'current noise', 'about 2% of boards failed the end-of-line test on current noise before the June 2023 fix', 'production test, no data shown', JP, '2023-07-24', m('2023-07-24-stm32g4-adc-performance-part-2'), B)
add('x1-noise', 'MV', 'moteus x1', 'current noise', 'sum of three phases 0.62 A RMS, so 0.36 A RMS per phase', 'bench rig named as x1, 18 V, mj5208, gain 20, sample time 1.5 us or more; raw data not published', JP, '2026-05-07', 'git/moteus@7174925', A)
add('amp-skip', 'MV', 'moteus r4.8+, n1, x1, r5', 'zero-current error', 'on some units the amplifier skipped a region around zero current; most visible on n1 since firmware 1.1.0', 'fixed after release 1.2.0; amount not stated', JP, '2026-11-19', 'git/moteus@3881a71', A)
add('gate', 'MV', 'moteus n1', 'field failure', 'wrong gate-drive table made transistor damage more likely; vendor says it likely damaged many deployed boards', 'mostly 36 V and up with poor solder on phase wires; found by audit and issue 114', JP, '2026-08-20', m('2026-08-20-moteus-n1-gate-drive-strength-fix'), B)
add('dead', 'MV', 'moteus prototype', 'dead time', 'below about 2.2% duty almost no current flows; vendor removed its compensation because it made noise worse', 'mj5208, plotted raw data', JP, '2025-04-03', m('2025-04-03-rethinking-dead-time-compensation-in-moteus'), B)
add('ripple', 'MV', 'moteus r4 family', 'torque ripple', 'about 0.007 N m standard deviation and 0.035 N m peak-to-peak, powered or not', 'torque transducer, 0.01 Hz, 0 to 0.2 N m', JP, '2020-08-26', m('2020-08-26-measuring-torque-ripple'), B)
add('cal', 'MV', 'moteus r4.11, n1, c1', 'calibration', 'Kv error 7% average, 40% worst; resistance worst 53% leaving out one c1 case near 55%', '5 motors, 4 repeats, lab supply, LCR meter and scope as truth', JP, '2025-04-24', m('2025-04-24-improving-motor-constant-calibration-in-moteus'), B)
add('qdd', 'MV', 'mjbots qdd100', 'torque accuracy', 'torque per amp falls at high current; peak 12.5 to 15 N m between units', '1 m arm and scale', JP, '2020-03-25', m('2020-03-25-ground-truth-torque-testing-for-qdd100'), B)
add('qddheat', 'MV', 'mjbots qdd100', 'thermal', 'time to limit at 20 C: 12.5 N m under 5 s, 10 for 30 s, 6 for 300 s, 2.5 without limit', 'bench', JP, '2020-08-07', m('2020-08-07-up-rating-the-qdd100-beta-thermal-bounds'), B)
add('ratings', 'MV', 'moteus c1, n1, x1', 'thermal', 'peak-phase amps bare / best cooling at 24 V: c1 5/15, n1 9/26, x1 25/62', 'dynamometer', JP, '2025-09-11', m('2025-09-11-updated-moteus-output-specifications'), B)
add('rate', 'MV', 'moteus', 'command rate', 'one drive about 800 Hz by USB adapter, 2200 Hz by Raspberry Pi adapter; falls with more drives', 'timed round trips', JP, '2024-05-16', m('2024-05-16-optimizing-moteus-command-rate'), B)
# ---- moteus, independent
add('open-actuator', 'MI', 'moteus r4.5', 'current bandwidth', '102 +/- 1 Hz half-power; rise time 2.65 +/- 1.88 ms', "drive's own current reading at 2.7 kHz; 50 steps of 1 to 6 A; current loop hand-tuned by the authors", 'Urs, Adu, Rouse, Moore', '2022-02-24', 'papers/2202.12395.pdf', 'CC BY 4.0')
add('open-life', 'MI', 'moteus r4.5', 'durability', 'two actuators ran 57 h with no failure', '3D-printed gears', 'Urs, Adu, Rouse, Moore', '2022-02-24', 'papers/2202.12395.pdf', 'CC BY 4.0')
add('wrist', 'MI', 'moteus n1', 'arm task', '10.15 +/- 1.34 Hz torque bandwidth at 3.75 N m; friction felt when pushed 0.33 N m; torque read from one actuator while the other drives, with 0.044 N m unexplained', '13:1 robot wrist, 16 V, force sensor at 70 mm, known masses', 'Peticco, Ulloa and others', '2025-07-01', 'papers/2507.01008.pdf', X)
add('shunt', 'MI', 'moteus n1', 'current noise', 'authors replaced the 0.5 mohm shunts with 10 mohm to sense small torques', 'tensegrity robot', 'Mi, Tong, Ma, Huang', '2024', 'papers/2409.05751.pdf', 'not checked')
# ---- ODrive
add('s1-noise', 'VS', 'ODrive S1', 'current noise', 'about 100 mA at three sigma, so about 33 mA RMS; Micro 10 to 100 times lower', 'staff engineer on forum, no data', 'solomondg (ODrive staff)', '2025-08-27', 'forum/odrive-13354.json', N)
add('v3-noise', 'VS', 'ODrive v3', 'current noise', '50 to 100 mA RMS with the 0.5 mohm shunts', 'maker on forum, no data', 'madcowswe (ODrive creator)', '2018-10-05', 'forum/odrive-1227.json', N)
add('m8325', 'AN', 'ODrive S1 + M8325s', 'current noise', 'constant buzzing at zero torque; staff blames current-sensor noise; second owner calls it a dealbreaker', "Revision E's own motor", 'two users and staff', '2026-02-03', 'forum/odrive-13934.json', N)
add('hall', 'AN', 'ODrive S1', 'torque accuracy', '18.26 N m measured where 29.68 was asked, with current reading correct; before that 3 to 5% error at 20 N m; cured by a better angle sensor', '27:1, torque sensor at output, Hall sensors at first', 'Ashiq112', '2025-10-02', 'forum/odrive-13539.json', N)
add('kv', 'AN', 'ODrive', 'torque accuracy', "torque well below the formula; seller's Kv was wrong", 'load cell and fish scale', 'Cython', '2022-07-11', 'forum/odrive-9362.json', N)
add('regen', 'AN', 'ODrive v3', 'field failure', 'board died while the motor was turned by hand at zero torque command, no overvoltage error shown', '48 V supply, 2 ohm brake resistor, modified firmware', 'jbombastor', '2022-01-21', 'forum/odrive-8564.json', N)
add('hub', 'AN', 'ODrive v3.6', 'field failure', 'several boards with dead gate drivers; replacing the chip fixed them', 'rover pushed while unpowered is suspected', 'vgeorgiev', '2025-06-06', 'forum/odrive-13093.json', N)
add('spin', 'AN', 'ODrive v3.2', 'runaway', 'motor spun to full speed after a restart with index calibration', 'flywheel, 8192-count encoder', 'Capo01', '2018-09-01', 'gh/c-ODrive-232.json', N)
add('m0', 'AN', 'ODrive v3.6', 'current noise', '1.7 A peak-to-peak at zero command on one axis, much less on the other', 'isolated current probe; staff first suspects an over-tuned loop', 'EMHacker-alt', '2020-08-03', 'gh/c-ODrive-444.json', N)
add('doggo', 'MI', 'ODrive v3', 'thermal', 'continuous output torque 1.51 N m, peak 4.8 N m', 'Stanford Doggo leg drive, lever and scale, motor at 125 C', 'arXiv 1905.04254 authors', '2019', 'papers/1905.04254.pdf', 'not checked')
# ---- VESC
add('vesc-stuck', 'AN', 'Flipsky VESC 6.6', 'runaway', 'stuck near 85% duty and ignored the CAN setpoint until messages stopped', 'firmware 5.2, MN5208', 'thomaseliot', '2021-10-23', 'gh/c-bldc-366.json', N)
add('vesc-timeout', 'AN', 'Spintend Ubox', 'runaway', 'command timeout never expires, so the last current stays on; a second user confirms', 'firmware 6.05 and 7.00, tested by the reporter', 'Healthy-Systems, SmartMobilityConnected', '2026-11-02', 'gh/c-bldc-974.json', N)
add('vesc-iq', 'AN', 'VESC 4.10 and 6 boards', 'torque accuracy', 'reported current far from ammeter and sometimes negative; slower input filter helped greatly', 'no-load speed sweep, low-inductance motors', 'flytrex-vadim', '2022-08-29', 'gh/c-bldc-519.json', N)
add('vesc-burn', 'AN', 'Flipsky 75100', 'field failure', 'board burned; log shows current past the 80 A limit while back-driven', 'handbrake mode', 'NikitaLipovich', '2025-06-08', 'gh/c-bldc-829.json', N)
add('vesc-ov', 'AN', 'STR500', 'field failure', 'false overvoltage trips from counting one voltage sample many times', 'source analysis and own board', 'ddosoff', '2026-11-04', 'gh/c-bldc-976.json', N)
# ---- others
add('sf-hand', 'MI', 'SimpleFOC on ESP32 + DRV8302', 'finger task', 'commanded fingertip stiffness 1.00, measured slope 1.02; up to 8.2 N', 'two-finger hand on a digital scale; no noise or repeatability figure', 'Best, Fakhari', '2023-08-21', 'papers/2308.10409.pdf', X)
add('sf-noise', 'AN', 'SimpleFOC on B-G431B-ESC1', 'current noise', "average correct but 'very noisy'; maker's own firmware on the same board was better", 'multimeter only', 'Larock1234', '2022-05-14', 'forum/simplefoc-2044.json', N)
add('ak-md80', 'MI', 'CubeMars AK10-9, AK80-9, AK60-6 with MAB MD80', 'torque accuracy', 'torque per amp 0.135, 0.074, 0.097 N m/A, below the maker figures', 'dynamometer; original boards had been replaced', 'Perera, Yu and others', '2024-04-07', 'papers/2404.05039.pdf', 'CC BY 4.0')
add('cqdd', 'MI', 'CubeMars Driver Board V2.1', 'torque bandwidth', '34.3 Hz at 5 N m; peak 89.9 N m against 120 expected, limited by the driver', 'external torque sensor, custom cycloidal gear', 'Zhu, Tanaka and others', '2024-10-22', 'papers/2410.16591.pdf', X)
add('ak-dephy', 'MI', 'T-Motor AK80-9 with Dephy driver', 'torque accuracy', '95% of errors under 0.39 N m; friction 0.37 N m plus 8.8% of the calculated motor-side torque (current x constant x ratio), not of the load', 'dynamometer; not the stock driver', 'Nesler, Gregg and others', '2022', 'papers/2110.01562.pdf', 'not checked')
add('damiao', 'MI', 'Damiao DM-8009P, 4340P, 6006, 4310', 'friction', 'dry friction 0.395, 0.302, 0.066, 0.074 N m', 'dynamometer with in-line torque sensor; torque-scale results not printed', 'Shen, Salinas and others', '2026-11-23', 'papers/2611.29868.pdf', X)
add('xl330', 'MI', 'Dynamixel XL330', 'arm task', 'needs 1.4 +/- 0.7 N to start moving; pushing 100 to 200 g on a scale, average error 0.6 to 6.8%', '7-joint small arm; reference is another robot and a scale', 'Kosanovic, Vaz', '2026-11-18', 'papers/2611.24554.pdf', 'CC BY 4.0')
add('pupper', 'MI', 'DJI C610', 'torque accuracy', 'within 1% while turning, up to 28% error at standstill', 'dynamometer, 36:1, friction model fitted', 'N. Kau', '2021-10-02', 'papers/2110.00736.pdf', 'CC BY-NC-SA 4.0')
add('copley', 'MI', 'Copley Nano NES', 'torque accuracy', 'measured 0.0989 N m/A against 0.115 nominal; straight line fits R2 0.997', 'load cell, locked rotor, 2741 samples', 'Morgan, Xie and others', '2026-09-15', 'papers/2609.19194.pdf', 'CC BY 4.0')
add('bhl', 'MI', 'B-G431B-ESC1, own firmware', 'torque accuracy', 'within 0.5 N m over 20 N m', 'two load cells, printed cycloidal gear', 'Chi, Liao and others', '2025-04-24', 'papers/2504.17249.pdf', X)
add('tiny', 'AN', 'Tinymovr R5.2', 'field failure', 'one unit drew high current and burned a motor; cause not found', '24 V battery, Hall sensors, very high encoder bandwidth', 'norsechurros', '2024-04-06', 'gh/c-Tinymovr-334.json', N)

rec = json.loads((H / 'receipts.json').read_text())
for r in R:
    s = r['saved']
    r['url'] = f"https://github.com/mjbots/moteus/commit/{s.split('@')[1]}" if s.startswith('git/') else rec[s]['url']
    r['sha256'] = None if s.startswith('git/') else rec[s]['sha256']
(H / 'library.json').write_text('[\n ' + ',\n '.join(json.dumps(r) for r in R) + '\n]\n')
print(len(R), {c: sum(r['cls'] == c for r in R) for c in ('MV', 'VS', 'MI', 'AN')})
