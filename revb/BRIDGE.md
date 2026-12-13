# Single-leg design review · hold

[Generate the KiCad schematic](coupon.py) with `python3 -B revb/coupon.py`. The output is under board/rev-b/out/coupon. Open leg.pdf or leg.kicad_sch. J1 represents ten logical boundaries with no physical connector selection. The circuit is incomplete. Do not build, program or energize.

## Net and pin register

[TI UCC21520DW SLUSCJ9F p.4](https://www.ti.com/lit/ds/symlink/ucc21520.pdf#page=4) defines every U1 pin. [Infineon IPB029N15NM6 p.1](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipb029n15nm6-datasheet-en.pdf#page=1) defines both switch assignments including the drain tab. The design decisions below specify where those pins go. All passive values and external nets are provisional engineering choices. No populated layout exists.

| Pins | Nets | Rationale and open items |
|---|---|---|
| U1 1,2 | PWM_H, PWM_L | Separately inhibited inputs. External permission logic absent. R2 and R3 model inactive defaults. |
| U1 3,8,4 | VCCI, VCCI, DGND | Both primary supply pins connected and bypassed to logic return by C2. Validate startup order and bypass impedance. |
| U1 5 | DIS | High disables. Internal pull-down means floating can enable. R1 provisionally pulls up. Require a separately proven latch, input current margin, startup and stuck-low coverage. |
| U1 6 | DT | R4 to DGND gives nominal 680 ns from the vendor relationship, C1 filters pickup. Compare tolerances against 24 clocks at 36 MHz (667 ns), gate decay, valid pulses and losses. The two intervals must not be blindly summed. |
| U1 7,12,13 | No connection | Explicit no-connect markers. |
| U1 16,14,15 | BIAS_H, PH, DRV_H | C3 across floating supply. Its reference follows the switch node. KiCad warns about VSSA on PH. This is intentional. Verify common-mode transients and an independently powered floating bias through stationary duty. |
| U1 11,9,10 | BIAS_L, NEG, DRV_L | C4 to local low-side source. Both output returns need short independent traces back to their source pads. |
| Q1 1,2,3 | GH, LINK, PH | R5 from DRV_H and R7 to PH. |
| Q2 1,2,3 | GL, PH, NEG | R6 from DRV_L and R8 to NEG. |

R9 and C5 form a local damping path across LINK and NEG. The tight case assumes 220 nF effective, 0.33 Ω and 3 nH connection, with a 10 nH upstream loop. The mounting case assumes 110 nF effective, 7 nH connection and 18 nH upstream. These are sensitivity targets. Place the local return immediately across the pair, separate the floating driver return from the large current loop, and keep the switching node away from measurement references. Reserve a continuous mounting path to the cooling surface. Verify actual geometry and voltage-biased capacitance before selecting parts.

## Why only a coupon

The A driver integrates detection but has a drain slew problem. This isolated-driver alternative separates the channels from logic and removes dependence on that drain pin. It also needs independent short detection, a hardwired disable path, extra bias supplies and supervision. Six legs in a dual controller imply six dual drivers and six floating supply domains. The metal tab on each device follows its drain. A common conducting plate needs an electrically qualified thermal interface, including insulation under mounting pressure.

The [switching study](stress.py) reuses A's controlled gate-current model and nonlinear switch approximations. The 22 Ω trial resistors and the U1 output impedance in this drawing are **not** equivalent to that stimulus. The finite-command [comparison](edge.py) changes only the transition of the driver current request. No claim of driver pin compliance, minimum pulse, reverse recovery, safe operating area, thermal impedance or short survival follows. The hardware still needs verified fault sensing independent of torque estimation. Do not route the full H board until those risks are closed.

The ERC run checks all severities. Logical continuity is compared with the generated pin map using KiCad's XML export. This catches drawing errors but shares the map with the generator. A separate source review remains necessary. Local KiCad power flags model supply boundaries only.
