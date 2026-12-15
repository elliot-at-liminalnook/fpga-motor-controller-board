# Verify the motor's direction and magnetic alignment before trusting its angle

**The current drive assumes seven pole pairs and a fixed sensor zero.** A pole pair is a north and south magnetic pole. Each pair makes the electrical angle go through one turn for every turn of the shaft. Applying the right current at a wrong angle can push a joint the wrong way. In this simulation an accepted sensor with an unknown zero could put the original calculation close to 180° out of phase.

A separate [angle decoder](../../revc/m0/aligned.c) reduced the largest sampled error on good fixtures from 179.66° to 0.086° electrical. It has no authority to arm a drive. The speed calculation in [step.c](../../revc/m4/step.c), the [incremental position path](../../revc/m4/live.cpp), the [existing absolute decoder](../../revc/m4/biss.h) and limits on plausible motion still need coordinated changes. A seven-pair motor with the wrong zero also needs calibration.

## The voltage of a turning motor reveals which phase leads

The [synthetic fixture](../../revc/orient.py) observes one open-circuit turn in each direction. It has a separate shaft reference with a known magnetic origin, a positive travel direction, an output reference, a motor angle sensor and two line-to-line voltage measurements. The model differentiates the magnetic flux of three ideal sinusoidal windings to generate voltage. It omits loading from the bridge, winding harmonics, friction, gear play and external leakage.

The analysis reconstructs the magnetic angle from voltage and signed speed. A Fourier transform counts signed cycles per revolution. The first turn establishes the encoder offset from the average direction of the difference between the two angles. The reverse run checks this fit on separate samples. Inferred motor torque per ampere uses the voltage magnitude and the assumed sinusoidal model. No output torque is measured.

Each turn has 1,024 samples at 2,500 per second, or 409.6 ms at 15.34 radians per second. Simulated noise has standard deviations of 25 microradians at the shaft reference, 10 microradians at the output, one count per 262,144 at the encoder and 1 mV at each voltage measurement. Voltages round to 0.5 mV. Proposed rejection screens include 5° electrical alignment, 0.1° mechanical agreement, 0.5% gear ratio, 5% torque coefficient and 3% relative voltage variation. A real fixture would need its own uncertainty budget.

## A second direction catches slips and stale readings

The [570 trials](../../revc/evidence/orientation.csv) cover the three motor profiles, 4, 7, 8, 14 and 20 pole pairs, two offsets and noise seeds and 19 conditions. The pole counts are synthetic. They make no claim about the availability or construction of real motors.

| Outcome | Trials | Meaning |
|---|---:|---|
| Correct alignment accepted | 60 | Nominal or arbitrary shifted sensor zero. Largest error over all samples was 0.112° electrical. The inferred coefficient differed by at most 0.013%. |
| Bad fixture or sensor rejected | 450 | Includes phase swap, cyclic change of leads, two reversed inputs, incorrect pole count, voltage errors, missing, frozen or delayed readings, mechanical slip, wrong gearing and a sensor warning. |
| Entire reference reversed | 30 | All observations matched the nominal case byte for byte. Physical direction was wrong. Define positive direction independently from the robot mechanism. |
| Inverted current channel | 30 | A passive spin has no winding current in this model. The voltage and position observations cannot establish current polarity. |

The [held-out angle trace](../../revc/evidence/orientation-trace.csv) compares a 14-pair motor to the original seven-pair calculation. The decoder receives the [BiSS differential encoder](BISS.md) message, checks validity, warning, freshness and session, multiplies the mechanical reading by the configured pole count and then adds the electrical offset. It converts the result to 65,536 steps per electrical turn. A separate reference checks rounding and wraparound in both directions.

The host and emulated Arm Cortex-M0+ executions used 30,720 words from every fourth sample of the accepted reverse turns, including the deliberately invisible failures. They also handled 394 boundary probes including every single-bit change to a 48-bit word. The [recorded maximum](../../revc/evidence/orientation.json) was 364 modeled clocks. This is a stand-alone test. Its cost has yet to fit alongside pulse monitoring, sample collection and message checks.

## Current direction needs a separate reference

A [second synthetic comparison](../../revc/evidence/orientation-current.csv) takes the largest stationary [winding response](IDENTIFICATION.md) on each of three motors. It constructs six balanced three-phase reference currents by changing the leading phase and sign. It adds 0.2% gain error, a quarter-code offset, 0.3-code standard deviation noise and rounding. A code is one step of the modeled current converter. The test accepts 2% of amplitude plus two codes.

| Motor | Reference magnitude | Largest error with correct order | Allowed error |
|---|---:|---:|---:|
| P | 0.742 A | 0.006 A | 0.025 A |
| Arm | 3.266 A | 0.036 A | 0.114 A |
| Heavy | 10.207 A | 0.059 A | 0.302 A |

The comparison admitted three correct maps and rejected all 141 incorrect combinations of phase order and sign. It relies on a known external phase identity. A fixture wired to the same wrong labels could defeat the check. The current inputs are generated from a single winding trace. The simulation does not validate the physical current channels, wiring, response under load or safe restraint.

Run `python3 -B -m revc.orient` after identification. Before any implementation decision, bind both independent results to the right motor and sensor in the [commissioning record](COMMISSION.md). Preserve the hidden reversals as negative examples. Never assume passing a checksum proves a correct physical direction.
