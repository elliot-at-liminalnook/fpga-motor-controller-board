#!/usr/bin/env python3
"""How long from an outside wire going low to all six transistors being told to turn off. ESTIMATE, not measured.

    ../../bin/light python3 -B timing.py         (writes timing.json)

Data-sheet values carry a page. Anything marked "assumed" is ours. Capacitances and the outside switch are assumed.
"""
import json
from math import log
from pathlib import Path

VDD = 3.3


def fall(r, c, v0, v1):
    """Seconds for a capacitor c to fall from v0 to v1 through r to ground."""
    return r * c * log(v0 / v1)


def par(*r):
    return 1 / sum(1 / x for x in r)


# Reset pin. STM32G474 DS12288 p.133: low = 0.3 VDD, pulses over 350 ns always seen. STM32F405 DS8626 p.121: 300 ns.
SWITCH_OHM = 100.0        # assumed: outside transistor plus a small series resistor
RESET_F = 100e-9          # 0.1 uF on every reset net traced
STRAY_F = 100e-12         # assumed for boards whose copper we did not measure. The STM32 pin alone is 5 pF typ. (DS12288 p.128)
MOTEUS_STRAY_F = 30e-12   # traced copper plus pins, as in studies/resetstop/electrical.py. The first version used 100 pF here too and gave 18 us
TRANSISTOR_S = 1e-6       # assumed: time for the power transistors themselves to turn off
RESET_S = fall(SWITCH_OHM, RESET_F, VDD, .3 * VDD)


def moteus():
    # DRV8353 SLVSDY6A p.12 / DRV8323 SLVSDJ3D p.14: 100 k typ. to ground on each input, low = 0.8 V, 200 / 150 ns delay.
    off = fall(par(1e5, 1e5, 1e5), MOTEUS_STRAY_F, VDD, .8)
    en = fall(1e5, MOTEUS_STRAY_F, VDD, .8)
    return dict(reset_pin_s=RESET_S, reset_filter_s=350e-9, all_off_line_s=off, enable_line_s=en, driver_s=200e-9,
                transistor_s=TRANSISTOR_S, total_s=RESET_S + 350e-9 + off + 200e-9 + TRANSISTOR_S)


def vesc6():
    # DRV8301 SLOS719F p.8: 100 k pull-down, low = 0.8 V. p.20: drives shut "immediately" on EN_GATE low, no number given.
    en = fall(par(1e4, 1e5), STRAY_F, VDD, .8)
    return dict(reset_pin_s=RESET_S, reset_filter_s=300e-9, enable_line_s=en, driver_s=200e-9, transistor_s=TRANSISTOR_S,
                total_s=RESET_S + 300e-9 + en + 200e-9 + TRANSISTOR_S)


def st_esc():
    # L6387E DocID13990 Rev 4 p.7: 50 uA typ. at 15 V, so about 300 k; low = 1.5 V. p.6: 105 ns. 100 pF fitted on each input.
    line = fall(15 / 50e-6, 100e-12 + STRAY_F, VDD, 1.5)
    return dict(reset_pin_s=RESET_S, reset_filter_s=350e-9, input_line_s=line, driver_s=105e-9, transistor_s=TRANSISTOR_S,
                total_s=RESET_S + 350e-9 + line + 105e-9 + TRANSISTOR_S)


def series_resistor(rs=4700.0, inputs=3, pulldown=1e5):
    """Maker's change: a resistor between processor and driver so an outside switch always wins."""
    rp = pulldown / inputs
    return dict(high_V=VDD * rp / (rp + rs), fight_mA=1e3 * VDD / rs, needs_V=1.5)


# Heavy example joint, drive stuck at 60 A while gravity helps: (34.56 + 17.28 N.m) / 0.2 kg.m2. Same as fault() in architecture/supervisor.py.
# The first version left gravity out and used 175.
ACCEL = (.08 * 60 * 8 * .9 + 17.28) / .2
CERTIFIED_S = 6.3e-3      # Everest XCR, the certified drive priced in ARCHITECTURE.md. Maker's figure


def main():
    out = dict(label='estimate; outside switch, stray capacitance and transistor time are assumed',
               moteus=moteus(), vesc6_mk5=vesc6(), st_b_g431b_esc1=st_esc(),
               # DRV832x SLVSDJ3D p.51: enable low alone keeps following inputs 50 us, then floats the gates up to 400 us
               enable_low_alone_DRV832x_s=[50e-6, 400e-6],
               enable_low_alone_DRV835x_max_s=1e-3,        # SLVSDY6A p.12, time to sleep
               series_resistor_all_off=series_resistor(), series_resistor_enable=series_resistor(inputs=1),
               speed_added_rad_s=dict(moteus_reset=ACCEL * moteus()['total_s'], enable_low_alone_400us=ACCEL * 400e-6, certified_6_3ms=ACCEL * CERTIFIED_S,
                                      supply_cut_8ms=ACCEL * 8e-3))
    (Path(__file__).resolve().parent / 'timing.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
