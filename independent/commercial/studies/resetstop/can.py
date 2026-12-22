#!/usr/bin/env python3
"""What a moteus held in reset does to the CAN bus it shares. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.resetstop.can        (writes can.json)

HAND CALCULATION from data sheets. The processor has a 5.1 k pull-down on PB6 after reset, switched on by a "high level" on PA9
(DS12288 Rev 6 p. 72 note 6). On n1, c1, x1 and r5 PB6 is the CAN transmit line and PA9 is the battery-voltage divider (nets.json).
ST does not publish how high is "high", so whether this happens on a real board is UNKNOWN.
"""
import json
from pathlib import Path
RD = 5100.
# transceiver: (pull-up current at TXD = 0 and 5.5 V: typical, most), time-out min and max, source
CHIP = {'TCAN1057A-Q1 (c1, x1, r5)': (100e-6, 200e-6, 1.2e-3, 4.0e-3, 'SLLSFM8C p. 8-9'), 'TCAN1042HGV (n1)': (25e-6, 100e-6, 1.2e-3, 3.8e-3, 'SLLSES7D p. 9, 12')}


def main():
    out = {'label': 'hand calculation from data sheets; not measured', 'low_means_below_V': .3 * 3.3, 'pa9_V': {f'{v} V battery': v * 4.7 / 104.7 for v in (12, 24, 36, 42, 48, 54)}, 'transmit_line': {}}
    for k, (typ, most, a, b, src) in CHIP.items():
        f = lambda i: 3.3 * RD / (RD + 5.5 / i)       # pull-up treated as a resistor
        out['transmit_line'][k] = dict(V_typical=f(typ), V_worst=f(most), bus_blocked_ms=[1e3 * a, 1e3 * b], source=src)
    out['frames_lost_at_300us_each'] = [int(1.2e-3 // 300e-6), int(-(-4.0e-3 // 300e-6))]
    (Path(__file__).resolve().parent / 'can.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))


if __name__ == '__main__': main()
