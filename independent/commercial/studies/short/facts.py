"""Every number the short-circuit study uses, with its page or the word ESTIMATE. SPDX-License-Identifier: MIT"""
T0, LEAD_R = 1e-6, 5e-3        # the short closes at T0. 5 mohm of wire and contact: ESTIMATE
# Transistors. kp: ESTIMATE (c1: from 14.7 mohm typical and the 28 against 19 mohm limits at 6 and 10 V; x1: from 116 S at 36 A, page 2).
# TPN19008QM: Toshiba product page read 2026-12-22 (80 V, threshold 2.5-3.5 V, 19 mohm max at 10 V, 28 at 6 V, 1020 pF, 16 nC, 57 W); 14.7 mohm typical and 5.5 nC
# switching charge: the maker's note, vendor/moteus/fw/moteus_hw.cc:509-511. Its pulsed current and breakdown energy could NOT be read (data sheet refused).
# FDMT80080DC: onsemi FDMT80080DC/D Rev 3, pages 1-2 and 5.
def fet(ron, vth, kp, rg, cgs, cgdmax, cgdmin, cjo, bv, r_jc, parallel=1):
    rest = ron - 1 / kp / (10 - vth); return dict(vth=vth, kp=kp, rd=.8 * rest, rs=.2 * rest, rb=.3 * ron, rg=rg, cgs=cgs, cgdmax=cgdmax, cgdmin=cgdmin, cjo=cjo, bv=bv, r_jc=r_jc, parallel=parallel)
FET = dict(c1=fet(14.7e-3, 3., 30., 1., 1.0e-9, 1.2e-9, 15e-12, 1.2e-9, 88., 150 / 57), x1=fet(1.06e-3, 3.1, 187., 1.8, 14.7e-9, 6e-9, 60e-12, 9e-9, 88., .8),
           reve=fet(10e-3, 3., 44., 1., 1.5e-9, 1.8e-9, 22e-12, 1.8e-9, 88., 150 / 57 / 1.47))        # Revision E names only "fet 0.010" ohm (revb/profiles.json at e77d0b5): a c1 part scaled up
# c1: 12 x 4.7 uF, SMBJ48 surge diode, DRV8323S (vendor/moteus/hw/c1). x1: 36 x 4.7 uF, SMBJ51, DRV8353S (hw/x1). Half (24 V) and 40 % (37.8 V) of marked capacitance: ESTIMATE.
# Gate currents: fw/drv8323.h:246-290 (c1 60 up, 20 down; x1 50 up). After a trip the chip uses its lowest sink current: c1 20 mA (SLVSDJ3D p. 16, 49), x1 100 mA (SLVSDY6A p. 14, 52).
# After 1 us it holds with 50 mA (c1, p. 16) or 100 mA (x1, p. 14). Inductances and supply resistance: ESTIMATE.
# Phase pin SHx and lower gate pin GLx, below ground. DRV8323: SHx -5 V, -7 V for 200 ns; GLx -0.5 V, -1.5 V for 200 ns (SLVSDJ3D p. 12; note 2 on p. 13: -5 V holds for supplies up to 60 V).
# DRV8353: SHx -5 V, -10 V for 200 ns; GLx -1 V, -5 V (SLVSDY6A p. 10). Above the supply both allow 5 V. Revision E has chosen no driver: DRV8323 limits used for comparison.
COMMON = dict(sh_s=5., sh_t=7., gl_s=.5, gl_t=1.5, esr=2e-3, c_esl=1e-9, l_loop=5e-9, esl=.5e-9, l_src=1e-6, fail_r=3e-3, iso=0)
BOARD = dict(c1=dict(COMMON, v=24., fet='c1', c=12 * 4.7e-6 * .5, r_src=.05, tvs_v=56., tvs_r=.6, isrc=.06, isoft_h=.02, isoft_l=.02, ihold=.05, pin_s=1., pin_t=3.),
             x1=dict(COMMON, v=37.8, fet='x1', c=36 * 4.7e-6 * .4, r_src=.03, tvs_v=59., tvs_r=.6, isrc=.05, isoft_h=.1, isoft_l=.1, ihold=.1, pin_s=1., pin_t=5., sh_t=10., gl_s=1., gl_t=5.),
             # Revision E small stage, 24 V, 5 mohm. Low side: same chip and pins as the c1. Inline: resistor in the motor lead, INA296A (+-30 V across its inputs, SBOSA04D p. 4)
             reve_low=dict(COMMON, v=24., fet='reve', c=12 * 4.7e-6 * .5, r_src=.05, tvs_v=56., tvs_r=.6, isrc=.06, isoft_h=.02, isoft_l=.02, ihold=.05, pin_s=1., pin_t=3.),
             reve_in=dict(COMMON, v=24., fet='reve', c=12 * 4.7e-6 * .5, r_src=.05, tvs_v=56., tvs_r=.6, isrc=.06, isoft_h=.12, isoft_l=.12, ihold=.12, pin_s=30., pin_t=30., inline=True))
# Trip settings. DRV8323S p. 17-18 (typical values only), DRV8353S p. 16. prop: input to gate 150 ns (p. 15) and 200 ns (p. 14); that the trip path is as fast is an ESTIMATE.
# late: DRV8323S has no published limits, so level +20 % and delay +30 % are OUR GUESS, as in RESETSTOP. DRV8353S level +10 % is published, delay +30 % is our guess.
SET = dict(c1_sold=dict(vds=.94, sen=.5, deg=4e-6, prop=.15e-6), c1_best=dict(vds=.26, sen=.25, deg=2e-6, prop=.15e-6),
           x1_sold=dict(vds=.7, sen=.5, deg=4e-6, prop=.2e-6), x1_pack=dict(vds=.2, sen=.5, deg=4e-6, prop=.2e-6), x1_best=dict(vds=.2, sen=.25, deg=2e-6, prop=.2e-6),
           # Revision E: comparator at 8 A, just above its 5 A peak and inside the +-9.2 A range (READOUT.md); 500 ns sensor and comparator plus 120 ns to the gates (TRIP-PAIR.md). OUR combination.
           reve_fast=dict(amps=8., deg=.5e-6, prop=.12e-6))
def late(name): s = SET[name]; k = 1.1 if name.startswith('x1') else 1.2; return {**{q: s[q] * k for q in ('vds', 'sen', 'amps') if q in s}, 'deg': s['deg'] * 1.3, 'prop': s['prop'] * 1.3}
# Pin diodes: MBR1H100SFT3G, onsemi MBR1H100SF/D p. 2-3, fitted by eye to the MAXIMUM forward curve at 25 C: 0.56 V at 0.1 A, 0.76 V at 1 A. Capacitance: ESTIMATE.
# Power diode: Vishay V10P10, doc 89006, p. 2-3. Finger currents: 1.75 A is full scale at 20 mohm and gain 40, 3.5 A at gain 20, 5 A is Revision E's peak.
