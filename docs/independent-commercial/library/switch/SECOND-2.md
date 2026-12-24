# Second review 2 of 3, area "switch": physics and engineering

*2026-12-23. Hand sums, data sheets and program text only. Nothing was built, run or measured. Currents and times are estimates unless marked.*

**The main advice holds: do not fit 24 switches because of our fall counts.** Four points need correcting before anything is built.

1. **"Leave the branch on" is safe only after a reset that worked.** [WHOLELEG](../../topics/WHOLELEG.md) names one fault that does need the cut. So: brake, reset, let the robot stand, and keep a later cut. Do not remove the cut.
2. **Card A does not decide whether joint switches pay.** Our planned branch switch already trips on a shorted drive and takes its neighbours with it, however far the supply falls.
3. **Precharge by voltage can stall.** The drives draw power while they charge. It needs a time limit and a smaller resistor.
4. **The latch need not be inside the chip.** That removes the main objection to the TPS4800.

## Verdicts

| No. | Change | Verdict | My evidence in one line |
|---|---|---|---|
| 1 | No switch per joint on the fall counts | **Uphold** | A drive with all transistors off cannot exchange current below about 26 rad/s, so its supply does not matter |
| 1 | Normal stop: brake, reset, leave the branch on | **Uphold with correction** | Holds only if the reset worked. Keep a delayed cut |
| 2 | Rule 4 must not be a current test alone | **Uphold with correction** | The fault that needs the cut draws about 0.3 to 1.1 A. The planned sensor may be wrong by 0.8 A and serves two joints. Health pulses do not prove a reset either |
| 3 | A joint switch must conduct backwards | **Uphold** | 704 W and 1.3 ms repeat. Clamp path ends at 42 to 43 V, 5 V below the drive's trip |
| 4 | Run card A first, it decides the one job left | **Not upheld as the deciding test** | Useful sum, wrong question. See below |
| 5 | Specify the latch before the driver chip | **Uphold with correction** | Specify the latch, but allow it outside the chip |
| 6 | Size a heavy joint for 41 to 43 A, a pair for 82 A | **Uphold** | 40.8 A and 42.3 A by my sum. The 140 A trip still has 1.7 times room |
| 7 | End precharge by measured voltage | **Uphold with correction** | 64% and 320 A repeat. Voltage alone may never arrive |
| 8 | Two bought switches are candidates only | **Could not check** | I did not open the vendor pages. It changes nothing we build first |
| 9 | No relay per joint | **Uphold** | 24 × 0.14 kg = 3.4 kg and 24 × 5 W = 120 W. A relay also blocks the way back to the clamp |
| 10 | No robot found with a tested switch per joint | **Could not check** | A search result, not physics. No design change follows |
| Table | Clamp sums at 15:1 | **Uphold** | 1.13 and 0.58 Ω repeat. 1.0 and 0.5 Ω pass by 13 and 16% |
| Table | "The drag stays: 24, then 26 N·m" | **Uphold with correction** | True that a cut does not end it. The number belongs to another motor and an 8:1 gear |

## Details

### 1. Leaving the branch on

- **Program text.** The bad drive is off at 3.5 or 12 ms. The cut at 13 or 21 ms gives new orders only to *other* joints on the branch (`plant.cpp` lines 18, 21, 22, 31, 32).
- **Physics agrees.** Phase voltage is 0.083 / 1.5 = 0.0553 V per rad/s. Between two leads that is × 1.73 = 0.0958. Then 37.8 / 0.0958 = 394 rad/s at the motor, or 26 rad/s at the joint. Our job speed is 12.
- **The limit falls with the battery.** At 24.8 V it is 17 rad/s. That is still above 12, but below 1.5 times job speed.
- **What the report leaves out.** WHOLELEG has a fault where the output stage ignores "off" and the reset lead is broken. Without a cut the knee motor kept pushing its closed brake with 17 A in the middle case and 33 A at worst (our simulation).
- **How bad is that?** 33 A × 0.083 × 15 = 41 N·m, against a brake of 4 × 15 = 60 N·m. The brake wins. The heat is up to 42 W and does not end.
- **Correction.** Cut late instead of never. WHOLELEG waited 1 s: with a frozen knee drive 10 of 12 legs stood, against 2 of 12 with today's early cut.

Confidence: high for the physics, medium for the leg counts (12 legs).

### 2. What should order the cut

- **Holding current repeats.** 17.28 / 15 = 1.152 N·m. Divided by 0.083 that is 13.9 A. 1.5 × 13.9² × 0.0271 = 7.9 W, or 0.21 A at 37.8 V. At 50 °C it is about 0.23 A.
- **The fault we care about is also small.** WHOLELEG's 12 W middle and 42 W worst are 0.32 and 1.1 A.
- **The planned sensor is worse than the report says.** The heavy branch has 0.25 mΩ, not 0.5. An offset of 200 µV is then ±0.8 A. TI states it for 6 to 30 mV, which is 24 to 120 A here ([SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), current sense table). Nothing is promised near 1 A.
- **It also reads two joints at once.** The healthy neighbour hides the bad one.
- **Health pulses do not settle it.** A frozen drive has already stopped pulsing. Silence after a reset then proves nothing.
- **A readback at our end of the reset lead misses a broken wire.** It must come back from the drive's end.
- **"Still moving" becomes useful later.** After 9 ms a falling joint has gained about 17.3 / 0.308 × 0.009 = 0.5 rad/s, so rule 4 always fires. After the brake grips, at 32 ms or later, motion means a real problem.

**Proposed rule, untested:** cut at once only if the joint still moves after the brake should have gripped. Otherwise cut after the robot stands. Add a current sensor per drive if that wait is to be shortened.

### 3. The way back to the clamp

- **Power.** 4.72 × 180 = 850 W, less 1.5 × 60² × 0.0271 = 146 W, leaves 704 W or 18.6 A.
- **Time.** ½ × 1.27 mF × (54² − 37.8²) = 0.94 J. Divided by 704 W that is 1.3 ms.
- **Clamp voltage.** At most 41.2 V switch-on, 1 V of diode, and 18.6 A × 30 mΩ = 0.6 V of wiring: 42.8 V.
- **The 1 Ω clamp has the power:** 40.8² / 1 = 1,665 W against 704 W for one joint.
- **Heat in the diode:** about 18 W for 57 ms, or 1 J. That is fine for a stop, not for endless lowering.

This is a bound. Gear friction lowers it. Confidence: high.

### 4. Card A asks the wrong question first

- **The sum repeats.** 37.8 × 14 / 34 = 15.6 V.
- **The answer is only the split.** With 34 mΩ in all, the shared point falls below 10 V when more than 25 mΩ is shared.
- **Our own pages disagree on the split.** SHORT uses 45 mΩ in all for battery and wiring. If all of that is shared and 14 mΩ follows, the point is 37.8 × 14 / 59 = 9.0 V.
- **But the branch switch acts first.** With 2 µH, current rises at about 19 A/µs. It passes 160 A after some 8 µs. The branch opens, and every drive on it loses its supply at any voltage.
- **Other branches hardly notice.** About 500 A for 5 µs is 2.5 mC. Taken from 6 mF that is 0.4 V.
- **Where card A does matter:** if the fast branch switch is dropped and only fuses remain, or for a joint switch that must open before the branch switch.

**What really decides the job:** how often a drive shorts the battery, and how many legs' joints share one switch. The planned heavy branch has two joints, not six. That case has no fall count yet. I would score it before buying any joint switch.

### 5. Latch and chip

- **Checked in TI's sheets.** TPS48111: 60 V/µs limit, 1.6 µs. TPS4800: 4 µs with the timer pin open, and a latch made from 100 kΩ across the timer capacitor ([SLUSEZ1B](https://www.ti.com/lit/ds/symlink/tps4800-q1.pdf), pp. 7, 18, 19).
- **13.8 µs per nF repeats:** 1 nF × 1.1 V / 80 µA.
- **1,150 A is a stiff-battery number.** It needs about 12.5 mΩ in all: 3,024 − 2,926 × e^(−0.445) = 1,149 A. With 34 mΩ I get about 810 A, still at the limit of two transistors.
- **1 nF is a choice.** 100 pF would add 1.4 µs. TI's text gives no smallest value that I found.
- **A third way.** Leave the timer open for speed. Let the chip's fault output set a small logic latch that holds the input off. The fault output answers in at most 15 µs. By TI's formula, 10 pF of stray capacitance retries after about 0.2 ms. That leaves time for logic, not for a processor program.

So the report's "4 µs only without a latch" is not a real either-or. This idea is untested. The slew question stays open for every chip.

### 6. Peak current

- (4.504 × 180 + 151.5) / 0.95 / 24.8 = 40.8 A. At 60 A: (850 + 146) / 0.95 / 24.8 = 42.3 A.
- **The motor can reach it.** It needs about 11.8 V per phase, and 24.8 V offers 14.3 V.
- The change from 77 to 82 A alters no part. ARCHITECTURE's 60 A branch target was already too low.

### 7. Precharge

- **Charge.** 15 Ω × 7.2 mF = 108 ms, so 110 ms gives 64% and leaves 13.7 V.
- **Surge.** With 30 mΩ and 2 µH that is about 23.6 A per missing volt, or 323 A.
- **What the report misses: the drives draw power as they wake.** The resistor can pass at most 37.8² / (4 × 15) = 23.8 W in all.

| Assumed draw per drive | Six drives | Voltage settles at | Surge when the switch closes |
|---:|---:|---:|---:|
| 0 W | 0 W | 37.8 V | none |
| 1 W | 6 W | 35.2 V | about 60 A |
| 2 W | 12 W | 32.2 V | about 130 A, near the 140 A trip |

The draw per drive is an assumption. I found no idle figure in the maker's hardware page.

**Correction:** end by voltage, stop with a fault after a time limit, and size the resistor for the number of drives. About 5 Ω gives six drives the same 110 ms. Its pulse energy is 6 × 0.86 = 5.2 J.

### Table rows

- **Clamp.** PACKAGE's rows contain about 59 W for the arm joints. 40.8² / (2 × 704 + 59) = 1.13 Ω. 40.8² / (4 × 704 + 59) = 0.58 Ω.
- **Cut leg.** 6 × 0.6 mF × (37.8² − 8²) = 4.9 J. At 60 W that lasts 0.08 s, not 0.2 s. It still covers 45 ms.
- **Drag of a shorted transistor.** The current circulates inside the bridge, so a cut cannot end it. For our motor with *all three* leads shorted, the most is 11.6 N·m at the motor, or 174 N·m at the joint near 9 rad/s. One shorted transistor gives less, by an amount I did not work out. Do not plan with 24 N·m.

## New experiment cards

| Question | Why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Falls with two joints per branch, early cut against 1 s wait | This is the branch we plan | Robot stop study with that wiring | Fewer falls than 9 of 39 | As many as a whole leg: joint switches gain a reason | heavy, 1 |
| Drag of one shorted transistor in *our* motor at 15:1 | May load the gear more than the brake does | Bridge model, 0 to 18 rad/s | Between 24 and 174 N·m | Over 100 N·m, the gear flange size | light, 1 |
| Does precharge reach its end voltage with drives awake? | Restart may never finish | Circuit model with 1 and 2 W per drive | 35.2 and 32.2 V | Within 1 V of the battery | light, 2 |

## What I did not check

The vendor pages for the bought switches, the relay sheet, the eFuse sheets, and the search for other robots. I did not read the other second reviews.
