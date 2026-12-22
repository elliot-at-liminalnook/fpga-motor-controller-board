# A stationary current limit missed the first movement of the grip

**Qualify the winding and its actual switching current.** A 6 V motor model that peaks at **0.670 A** under a steady 0.6 A demand reached **0.915 A** during an unexpected grip adjustment. Neither the controller's 0.75 A software ceiling nor nominal measurements protected that assumed winding. Keep a compact single-bridge option for small brushed motors. The [pulse-interruption study](CHOP.md) is necessary before assigning any operating envelope.

[Registered electrical test](BRUSH-TEST.md) · [Actual hand trial](GRIP-DRIVE.md) · [Later grip response](CATCH-TEST.md) · [Source manifest](../../reve/evidence/brushed-sources.json) · [Assembly observations](../../reve/evidence/brush-stock.json) · [Catalog references and pages](../../reve/reference/brushed.tsv)

## Current continues changing between readings

Current climbs as the bridge connects the motor to the supply. It can remain high when the winding is shorted between pulses. An ADC (analog-to-digital converter) sees only its sampling window. In a 65 µH, 4 Ω winding at zero motion and 6 V, the [periodic calculation](../../reve/evidence/brush-periodic.csv) gives these peaks at 0.60 A mean. Allow 0.49 Ω additional path for the DRV8833 or 0.37 Ω for the DRV8213 plus any added inductor.

| Driver and added inductance | Switching | Peak | Maximum mean at 0.75 A peak |
|---|---:|---:|---:|
| DRV8833, none | 40 kHz | 0.877 A | 0.479 A |
| DRV8833, none | 80 kHz | 0.743 A | 0.607 A |
| DRV8833, 68 µH | 40 kHz | 0.739 A | 0.611 A |
| DRV8213, 68 µH | 80 kHz | 0.670 A | 0.680 A |

The hardware starting points are the [dual DRV8833PWPR](https://www.ti.com/lit/ds/symlink/drv8833.pdf), [single DRV8213DSGR](https://www.ti.com/lit/ds/symlink/drv8213.pdf) and [Sunlord SWPA series](https://www.sunlordinc.com/uploads/files/20221122/SWPA%20series%20of%20SMD%20Power%20Inductor.pdf). Nominal total series resistance approximates both driven and recirculation paths. Internal current regulation is intentionally excluded from these rows. The 65 µH winding is an unresolved low-inductance substitution test from [Revision D](../rev-d/CURRENT.md). The commercial cartridge does not establish the motor's winding parameters.

The [JLCPCB assembly observations](../../reve/evidence/brush-stock.json) on December 22 listed the bridge packages as extended parts at $1.5709 for the [dual C50506](https://jlcpcb.com/partdetail/TexasInstruments-DRV8833PWPR/C50506) and $1.1916 for the [single C22407186](https://jlcpcb.com/partdetail/TexasInstruments-DRV8213DSGR/C22407186), quantity one before fees. [SWPA8040S680MT, C36418](https://jlcpcb.com/partdetail/Sunlord-SWPA8040S680MT/C36418) listed 10,138 in the returned overseas stock field at $0.1366 each. Its nominal 0.196 Ω adds 70.56 mW at 0.6 A direct current. Size is 8 × 8 mm. The 100 µH SWPA6028 alternative's 0.65 A saturation entry is below the 0.75 A comparison. A listed [INA240A1DR](https://jlcpcb.com/partdetail/TexasInstruments-INA240A1DR/C2060769) alone would cost $4.3009. These observations cannot guarantee assembly or qualify [the amplifier](https://www.ti.com/lit/ds/symlink/ina240.pdf) at the desired timing.

## A fixed pulse ceiling can remove the ability to grip

Derive the longest centered driven interval that can start at the assumed peak after the preceding half of the zero-voltage interval. Propagate through those two intervals and the trailing decay using the first-order resistance and inductance response. Require the end of drive to be within the limit, then round down after allowing extra on time. At zero drive, generated voltage divided by resistance must remain below the limit. The [closed form](../../reve/controller/pulse_dc.py) and [propagated intervals](../../reve/evidence/brush-interval.csv) agree at the boundary. Across 207,360 grid cases all retained endpoints met the screen. This checks stated discrete cases with constant parameters during a pulse.

Under the 0.7 V speed allowance, no extra inductor and 40 kHz, 97 of 1,024 pulse increments remained. A 250 ns earlier start broke that bound. With 2.5 V induced the proposal refused every tested combination. In the [closed grip](../../reve/evidence/brush_trials-summary.csv) both restrictive settings lost all ten quiet controls. Simply reducing software demand to 0.42 A left a 0.724 A simulated maximum and lost one control. More time spent moving raised the largest winding heat to 2.57 J over 2.8 s compared with 1.74 J on the unmodified thin baseline.

## Keep the failures on new objects

The [private replay](../../reve/lab/brush_stack.py) matched [105 earlier records](../../reve/evidence/brush_stack-replay.csv), including 96 low-inductance drives. The new study adds both motors, both control and disturbed grasps, original sensor timing and the entire 2.8 s current history. It leaves the initial calibration on the previous drive. This shortcut cannot confirm a retuned installation.

Among 190 comparisons on ten pairs no option met all manipulation and current conditions on any pair. The preferred single bridge passed the peak before the event on all ten. Its largest value rose from 0.7496 to 0.9148 A after the event. Sampling one frame late raised it to 1.013 A. Four smaller mechanical steps gave 0.9148 A. These changes are large compared with the numerical variation.

The [delayed pressure study](../../reve/evidence/grip_late_selection-summary.csv) selected the original response on nine new pairs. Raising the normal-force ceiling to 7.1 N exceeded 7.5 N on four. Waiting 8 ms to raise it exceeded the limit on six. A wrist bump caused ten false alarms on ten [challenge pairs](../../reve/evidence/grip_late_challenge-summary.csv). All 23 [fresh pairs](../../reve/evidence/grip_late_confirmation-summary.csv) reached excessive peak current, worst 0.928 A. Four completed the physical catch under each contact law before the electrical check. None received credit. The more gradual polymer model changed settling successes from 10 to 13. Preserve both laws, the separate current problem and [the broader manipulation evidence](GRIP.md).
