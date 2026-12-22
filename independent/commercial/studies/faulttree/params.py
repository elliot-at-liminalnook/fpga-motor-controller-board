"""Inputs: (low, likely, high, what it is, label, source). 'ours' = our judgment, order of magnitude only.

Rates in failures per 1e9 h are for one part. 'per 500 h' means one novice year of powered use.
Where two published ends exist, likely is their geometric middle.
"""
REN = 'Renesas APR-22-H0282 p.3: 5 or less at 55 C, 60% confidence, 0 failures (40-60 V P-channel family)'
MIL = 'MIL-HDBK-217F formula and factors as tabulated in arXiv 1910.03555 Table 3: 0.012e-6 x 2.005 x 8 x 8 x 1 = 1540. Handbook itself not opened'
DRV = 'TI SLVAEV7 p.4 (DRV8703-Q1): 20 by IEC TR 62380, 25 by SN 29500-2; TI SFFS056A p.5. Three-phase DRV83xx not published'
EOS = 'Handbook rates leave this out: TI SLVAEV7 p.4 "EOS FIT rate assumed: 0 FIT". No survey of hobby drives found, forum reports only'
HEP = 'Human error 0.003 for a checked procedure step (HEART type F, via Wikipedia), up to x17 when unfamiliar (IChemE Hazards 26 paper 59, p.1)'
P = {
 # random part failures, per 1e9 h
 'fet':        (5, 88, 1540, 'One power transistor fails, per 1e9 h (six per drive)', 'published prediction', REN + '; ' + MIL),
 'gatedrv':    (20, 25, 250, 'Gate driver chip fails, per 1e9 h', 'documented by vendor (similar part), high end ours', DRV),
 'cpu':        (10, 25, 250, 'Processor chip fails, per 1e9 h', 'ours', 'Same SN 29500-2 class (25) as quoted by TI for mixed-signal chips. No figure read for the actual part'),
 'encchip':    (10, 25, 250, 'Position sensor chip fails, per 1e9 h', 'documented by vendor (similar part), high end ours', 'TI SFFS363 p.3 (TMAG5123-Q1 magnetic switch): 10 and 25'),
 # abuse, wiring, setup: per joint in 500 h unless stated
 'overstress': (.001, .01, .1, 'Builder or load destroys a drive (static, slipped probe, shorted lead, heat), per joint in 500 h', 'ours', EOS),
 'wire':       (.001, .01, .1, 'Connector or moving cable fails, per joint in 500 h', 'ours', 'Field robots fail every 6-20 h from all causes (Carlson, USF thesis 980); ATLAS "hours or, at most, days" (Atkeson et al., What Happened at the DRC, sec 2.2)'),
 'hang':       (1e-5, 3e-4, 1e-2, 'Processor stops or loops, per joint in 500 h, proven firmware', 'ours', 'none found'),
 'surge':      (.01, .1, .5, 'Returned energy meets a battery path that is open or cannot absorb, per branch in 500 h', 'ours', '250 W into 470 uF passes 54 V in 0.35 ms (docs/rev-e/INTERLOCK.md at e77d0b5). Frequency not published'),
 'settings':   (5, 10, 15, 'Safety-relevant settings per joint: signs, offset, phase order, pole pairs, scales, limits, timeout, ratio', 'ours', 'count from moteus configuration'),
 'hep':        (.003, .012, .051, 'Chance of getting one setting wrong', 'published method', HEP),
 'sessions':   (50, 100, 300, 'Powered sessions with someone near, per robot in 500 h', 'ours', ''),
 'slip':       (.003, .012, .051, 'Chance of one wrong or mistimed command per session', 'published method', HEP),
 'slip_harm':  (.002, .01, .05, 'Share of those that command dangerous motion', 'ours', 'Top six DRC teams all had major operator errors (Atkeson et al. sec 2.1)'),
 # shared design faults, per robot in 500 h
 'bug_vendor': (.001, .01, .05, 'Dangerous bug shows up in proven firmware', 'ours', ''),
 'kloc':       (1.6, 7, 20, 'Thousand lines of new control firmware', 'ours, low end counted', '1,609 lines of C headers in reve/controller at e77d0b5. Its 1,990 lines of Python run on a computer and are not counted. Drivers, network and setup still to come'),
 'defects':    (.1, 1, 2.5, 'Defects left per thousand lines', 'published estimate', 'Ganssle, latent defects: 0.1 best, 1 disciplined, 2.5 average embedded. Read through a search summary'),
 'bug_harm':   (.003, .01, .03, 'Share of defects that can drive the motor wrongly within 500 h', 'ours', ''),
 'flaw_bought':(.001, .005, .02, 'Dangerous hardware design flaw shows up in a sold drive', 'ours', ''),
 'flaw_custom':(.03, .15, .5, 'The same in a first custom power board after bring-up', 'ours', 'An average board project needs 2.9 respins (Lifecycle Insights, quoted by I-Connect007 article 125926)'),
 # what a fault does
 'short':      (.5, .75, .95, 'Failed or overstressed transistor ends up shorted', 'ours', 'Infineon states it does not confirm either mode (community forum). Common handbook table could not be opened'),
 'second':     (.1, .3, .6, 'Short spreads to a second path across the battery', 'ours', ''),
 'gate_on':    (.28, .41, .5, 'Driver failure that turns a gate on wrongly', 'documented by vendor (similar part)', 'TI SLVAEV7 Table 3-1: 20.5% + 20.5%. TI SFFS056A: 14% + 14%'),
 'run_enc':    (.05, .2, .5, 'Position fault that makes the joint run away rather than jam or limp', 'ours', 'Emulator: slipped 180 deg runs away, frozen jams, 90 deg drags (emulator/README.md)'),
 'run_wire':   (.01, .05, .2, 'Wiring fault that makes the joint run away', 'ours', 'Connector failures: open 61%, intermittent 23%, short 16% (NAVSEA SD-18 connector page, search summary)'),
 'run_set':    (.05, .2, .5, 'Wrong setting that makes the joint run away', 'ours', ''),
 'run_flaw':   (.05, .15, .4, 'Hardware flaw that makes the joint run away', 'ours', ''),
 'surge_kill': (.1, .3, .7, 'Uncontained surge destroys the drive', 'ours', ''),
 # what catches it
 'defaults':   (.05, .3, .8, 'Builder leaves the encoder-fault settings at their defaults', 'ours', 'Two moteus limits are off as shipped (emulator/README.md)'),
 'self_enc':   (.5, .85, .97, 'Drive notices a runaway position fault with those settings on', 'our simulation, small sample', 'Position mode only: all moving cases caught, none at rest. In current mode the drive never checks these limits, so use 0 there (emulator/README.md)'),
 'self_set':   (.3, .6, .9, 'Automatic set-up refuses the wrong setting', 'ours', ''),
 'self_surge': (.2, .5, .8, 'Drive firmware contains the surge itself', 'ours', ''),
 'human':      (.001, .03, .2, 'Person stops a runaway inside 10 degrees', 'ours', '10 degrees takes 38 ms at full torque with gravity helping, 47 ms on a level joint (bridge.json)'),
 'watch':      (.7, .9, .98, 'Separate watcher with its own output sensor sees a runaway in time', 'ours', ''),
 'watch_op':   (.1, .4, .7, 'Watcher sees a wrong but valid operator command', 'ours', ''),
 'same_hand':  (.02, .1, .3, 'Builder makes the same mistake in the watcher as in the drive', 'ours', 'Project check missed 32 of 32 matched reversals (docs/rev-e/POLARITY.md at e77d0b5)'),
 'card_dead':  (.02, .1, .3, 'Home-made stop path does not work when needed, before any test', 'ours', ''),
 'veto_dead':  (.03, .12, .4, 'Custom board gate stop does not work when needed, before any test', 'ours', ''),
 'shared_board': (.01, .05, .2, 'Fault or flaw in the custom board also defeats its own gate stop', 'ours', 'Shorted regulator reaches the FPGA despite the stop (board/rev-b/qualification/CUTOFF.md at e77d0b5)'),
 'sto_dead':   (.003, .02, .1, 'Certified input wired or used wrongly', 'ours', 'The certified part itself is 4.4e-12 per h (Novanta Everest S STO page) to 1.2e-8 per h (Nanotec N6 STO manual, Table 2)'),
 'test_finds': (.5, .8, .95, 'Test at every start finds a dead stop path or watcher', 'ours', ''),
 'fuse':       (.8, .95, .99, 'Fuse clears a battery short before a fire', 'ours', ''),
 'clamp_dead': (.01, .05, .2, 'Clamp fails to hold the surge', 'ours', ''),
 'brake_dead': (.001, .01, .1, 'Brake does not hold when power goes', 'ours', 'No quote or test for a joint brake exists'),
 'watch_part': (.3, .5, .7, 'Share of dead home-made stop paths that are the watcher, not the switch', 'ours', ''),
 'proc_set':   (.1, .25, .6, 'Setup mistakes left after a stand, low limits and a written test of every sign and limit', 'ours', ''),
 'proc_op':    (.3, .5, .8, 'Operator slips left after the same', 'ours', ''),
 'human_stop': (.02, .1, .3, 'Person stops a runaway in time with a button in hand', 'ours', ''),
 'contactor_ok': (.2, .5, .9, 'Runaways that a 52 ms contactor stop still ends inside 10 degrees', 'ours', 'From rest, stays inside 10 degrees below these wrong torques, out of 34.6 N.m: 0 to 8 with gravity helping, 14 to 28 level, all of them with gravity opposing. The range is how the brake is fed (bridge.json)'),
 'nuisance':   (.1, 1, 10, 'False stops from a home-made watcher, per branch in 500 h', 'ours', ''),
 # added after review. Keep new inputs last: earlier ones then keep their random draws
 'run_freeze': (.05, .3, .8, 'Processor freeze in which the load later passes what the frozen current holds, so the joint slips', 'ours', 'bridge.json frozen_while_holding: slips once the load rises about 11%'),
 'kloc_port':  (.3, 1, 4, 'Thousand lines written or changed to run open firmware on a custom board', 'ours', ''),
 'flaw_card':  (.02, .1, .3, 'First-build flaw in a home-made supply cut or watcher board stops or damages what it feeds', 'ours', 'Same reasoning as flaw_custom, set a little lower because it has no motor power stage'),
 'reset_dead': (.03, .12, .5, 'Reset lead does not stop the drive when needed, before any test', 'ours', 'Path read from drawings only, never tried on a board (VETO.md, topics/MINCUSTOM.md)'),
}
HOURS = 500.
# USD for one loaded joint or one branch: low, likely, high, source. Prices are 2026-12-21, from architecture/prices.csv unless marked.
COST = {
 'drive':     (187, 197, 215, 'moteus-x1 with fan'),
 'certified': (645.22, 797.90, 900, 'Novanta Everest'),
 'watch_joint': (15, 24, 40, 'Output position sensor for the watcher'),
 'card':      (67.5, 133.9, 259.7, 'Supervisor card plus resistor, per branch (supervisor_bom.csv, prices.csv)'),
 'modules':   (180, 244.3, 400, 'Contactor, clamp, Teensy, relays, per branch (supervisor.json); ends ours'),
 'processor': (26.49, 31.5, 45, 'Teensy 4.1 as a watcher for the certified drive'),
 'clamp':     (15.98, 89, 145, 'Pololu 33 V, ODrive clamp (sold out), maxon at EUR 1.17'),
 'estop':     (70, 95, 150, 'GV21 contactor 63.84 plus button and wiring, ours'),
 'brake':     (175, 350, 525, 'Power-off brake on the heavy joint. No quote'),
 'reset_set': (146, 283, 390, 'One watcher board, eight reset leads and eight sensor leads. studies/mincustom/designs.json: 283 at 5 sets, 146 at 50; high end ours'),
 'procedure': (0, 60, 200, 'Stand, hard stops, current-limited supply, written checklist. Ours'),
 'custom_card': (240, 300, 450, 'Lean heavy card 177 plus about 123 per motor for its own protection (audit.json, ARCHITECTURE.md table), x0.8 to x1.5'),
 'proto_custom': (15000, 50000, 140000, 'Prototypes, respins and tester. Leaves out all labour'),
 'proto_reset': (1000, 3000, 8000, 'Prototypes for the watcher and reset leads. Ours. Leaves out all labour'),
 'proto_card': (2000, 6000, 15000, 'Prototypes and tester for the supervisor card. Leaves out all labour'),
}
