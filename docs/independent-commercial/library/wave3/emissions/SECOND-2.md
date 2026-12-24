# Second review 2: physics and engineering

**Most changes stand, but four need a correction before they reach a drawing.** The brake must stay ventilated. The debug plug is in use on our robot, so a cover alone does not protect it. A twisted supply pair only matters above about 5 MHz. The "first" experiment has mostly been run already.

*2026-12-23. Reading and hand sums only. Nothing was built or measured. I did not read the other second reviews.*

## Verdicts

| Finding | Change | Verdict | Main evidence |
|---:|---|---|---|
| 1, 8 | Limit of use: indoors, dry, clean, 5–35 °C, 30–70 % humidity | **Uphold with correction** | "Dry and clean" is mayr's rule. The humidity numbers are our choices, so label them as advice |
| 8 | Overnight wait after a cold trip | **Uphold** | Dew point 11.1 °C recomputed. My own warm-up estimate is 0.7 to 1.4 h |
| 2 | Shield drives from dirt; shade the n1 | **Uphold** | moteus `mechanical-setup.md` 22–32 says both |
| 1 | Keep fan air off the brake | **Uphold with correction** | Keep dirty or drive-exhaust air off it, but do not box it in. mayr names moving air as a remedy for damp |
| 3 | Cover the debug plug and unused plugs | **Uphold with correction** | The sum is right. On our robot the reset lead sits in that plug, so protect the lead at the stop board too |
| 4 | Study 20 kΩ with about 10 nF | **Uphold** | Better reason than the one given: TI prints the pulse length at 10 nF. At 1 nF we read it off a curve |
| 5 | Do not move from 10 kΩ to 470 Ω yet | **Uphold** | The test counts match. Neither value is proven for us |
| 6 | Short, tied motor wires | **Uphold** | Right direction and free |
| 6 | Leave the gate settings alone | **Uphold** | Slowing costs about 3.4 W in a phase at 30 A |
| 7 | Twisted supply pairs | **Uphold with correction** | Up to 5 MHz the second wire does the work and twisting adds 0.5 dB or less |
| 5 | Leave room for ferrites | **Uphold with correction** | Leave it on the signal and supply cables, not the motor wires |
| 9 | Leave room for a body capacitor | **Uphold with correction** | The x1 already has the place (R8). The 0.37 V sum fails with 10 cm of wire |
| 10 | No 24 V diode on CAN | **Uphold** | It would carry about 4 to 22 A if a CAN wire touched the battery |
| 11 | STOPBOARD 218 must say how to join a shield | **Not upheld as a fault** | That line is about electric pickup, which one joined end does reduce |
| 3 | "Drive ignores reset" is the first experiment | **Not upheld as first** | VIRTUALJOINT already ran a close case |
| – | Add fast temperature changes to `torque.md` 77 | **Uphold** | mayr p. 13 lists it separately from freezing |

## Details

**Finding 1, brake and fan.**
- mayr p. 13 says torque is lost if oil, grease or water reaches the lining. Page 19 asks for clean, enclosed places. Both were read in the saved sheet.
- The same page names forced convection, heating and a drain screw as countermeasures to condensation. A sealed or still pocket works against that.
- The brake also heats itself: 6.7 W while held open (mayr, size 80).
- By hand, with an **assumed** 100 × 40 mm body: 0.028 m² × 10 W/m²K = 0.28 W/K, so about 24 K above the air around it.
- In 35 °C air that is about 59 °C. Above 60 °C mayr takes 10 % off the torque.
- *Correct wording:* "No dusty or drive-exhaust air across the brake. Leave it ventilated, with a low drain path."

**Findings 1 and 8, limits.**
- Dew point at 22 °C and 50 %: γ = −0.693 + 1.462 = 0.769; 243.12 × 0.769 ÷ 16.851 = 11.1 °C. Agrees.
- Wait: τ × ln(17 ÷ 3) = 1.73 τ. For 1 to 3 h that is 1.7 to 5.2 h. Agrees.
- My check on τ, all **assumed**: a 3 kg joint × 500 J/kgK ÷ (0.06 m² × 10 W/m²K) = 2,500 s, or 0.7 h. A 3 kg battery at 1,000 J/kgK gives 1.4 h. Overnight is ample.
- 30 % is not a physical limit for our brake: it comes from another maker's brake. Heated rooms in winter can be drier. Treat it as a static warning, not a ban.
- What physics forbids is any surface below the dew point. That is the rule to enforce.

**Finding 3, debug plug.**
- 2.31 V × 100 nF = 231 nC. ÷ 150 pF = 1.54 kV; ÷ 60 pF = 3.85 kV. Agrees.
- Plug pin 2 goes to the reset net and C11 is 0.1 µF (x1 board file). Reset is low under 0.3 × 3.3 V = 0.99 V, and pulses over 350 ns count (DS12288 p. 133).
- The report fears that the chip's diodes spoil the sum. Mostly they do not. The capacitor only has to fall to +0.99 V, and a diode to ground conducts below 0 V.
- They act only on the first spike: about 5.6 A for roughly 1 ns is about 6 nC of the 231 nC.
- **But our stop board plugs into this connector.** STOPBOARD's wire table puts the reset lead on pin 2 and the 3.3 V lead on pin 6. The exposed point becomes that cable and its far end.
- *Correct change:* cover the mated plug, and put the planned low-voltage diode where the reset lead enters the stop board.
- The result is a reset with 24 to 32 ms of free joint, the same as any reset stop. It is not a new kind of accident.

**Finding 4, health timer.**
- The sums agree: 162 kΩ and 308 kΩ for false stops, 432 kΩ for blindness at a factor of 1.15.
- TI prints 100 to 110 µs for 10 kΩ with 10 nF at 3.3 V (SN74LVC1G123 sections 5.8 and 5.9). That is a factor of 1.0 to 1.1.
- So 20 kΩ with 10 nF should give 200 to 220 µs. That is about twice the 103 µs healthy gap, and inside the present 0.17 to 0.29 ms.
- With factors of 1.0 to 1.1 the blinding leak at 200 kΩ is 344 to 401 kΩ, so "about 430" is the high end.
- A film wets both neighbours of the timing pin: the supply pin and the capacitor pin. If both leaks are equal they partly cancel, and blindness needs about 143 to 231 kΩ.
- The timer is blind only if nobody else looks. The processor times the same pulses, so this needs wet **and** a second fault. The change is worth making because it costs two part values, not because the danger is large.

**Findings 5 and 9, frame resistor and body capacitor.**
- I opened Chin tests 18, 20 and 21. The table is copied correctly. The report leaves out test 21, where 4.7 MΩ passed 10 of 10. That also weakens any ranking.
- Slow charging does not separate the two values. An assumed 1 µA makes 10 mV across 10 kΩ.
- A fast spark does not separate them clearly either. With 100 pF assumed they settle in 47 ns and 1 µs, both far slower than a spark's rise of about 1 ns.
- 37.8² ÷ 470 = 3.04 W. Agrees.
- Body swing: 37.8 × 1 ÷ 101 = 0.37 V holds only for a very short path. Charge flow is 0.9 A within 42 ns. If it rises in half that time, 100 nH (about 10 cm) adds 100 nH × 0.9 A ÷ 21 ns = 4.3 V. About 5 nH keeps it near 0.2 V.
- 100 nH with 1 nF also rings at 1 ÷ (2π√(100 nH × 1 nF)) = 16 MHz. A long lead can make a new peak.
- The drive bolts to the motor, and empty R8 joins its mounting net to power minus (x1 board file, value "DNP"). That is the short path. No housing space is needed.
- A side benefit nobody listed: a capacitor also holds the frame near battery minus during a spark. 8 kV × 150 pF = 1.2 µC; into 100 nF that is 12 V. Estimate only.

**Finding 6, edges and wires.**
- 250 ÷ 10 = 25 times. 20 × log 25 = 28 dB against 25 dB measured. Consistent.
- Slowing cost: ½ × 37.8 V × 30 A × 300 ns = 170 µJ; × 20 kHz = 3.4 W. Agrees.
- At our holding current it is less. 17.3 ÷ 15 = 1.15 N·m; ÷ 0.083 = 13.9 A, so about 1.6 W in the worst phase, ignoring gear loss.
- An x1 that reads the magnet on the motor shaft must sit within about 2 mm of it, so its motor wires are short anyway. A 13 mm ferrite ring may not fit on them. Chin's useful ferrites were on signal cables.

**Finding 7, twisting.**
- NASA table I, two wires then twisted: −14.7 and −15.0 dB at 1 MHz; −12.9 and −13.1 at 5 MHz; −6.2 and −16.8 at 10 MHz; 4 to 8 dB worse against 4 to 10 dB better from 50 to 400 MHz.
- We never planned the frame as a return, so "worse than a chassis return" does not describe our robot.
- 20 kHz ripple and its first harmonics gain almost nothing from twisting. Edge noise above 10 MHz does.
- *Correct wording:* "Plus and minus always side by side. Twist them where the wire allows."
- Above about 50 MHz the authors blame standing waves on a 50 cm cable, so those figures belong to their set-up.

**Finding 10, CAN diode.**
- TI: starts to conduct at 25.5 to 35.5 V, slope 0.57 Ω. At 37.8 V: (37.8 − 35.5) ÷ 0.57 = 4 A up to (37.8 − 25.5) ÷ 0.57 = 22 A, if the wiring allows.
- That is about 150 W or more, without end. A small signal diode will not survive.
- The x1's TCAN1057A is rated ±58 V (TI p. 1). I did not reopen the TCAN1042HGV sheet.

**Finding 11, shields.**
- STOPBOARD 218 compares capacitance per metre. That is electric pickup, and the NASA authors say one joined end stops much of it.
- Is magnetic pickup a danger? Ripple slope is at most about 25 V ÷ 9.9 µH = 2.5 A/µs.
- Tied motor wires 4.5 mm apart, 20 mm from a 2 mm signal loop, 2 m long: about 9 nH shared, so about 0.02 V.
- Loose wires, a rough 0.2 µH: 0.5 V before the filter. The limit is 1.48 V.
- So no both-ends shield is needed. "Join it at the board end" is a useful note, not a contradiction.

**The "ignores reset" card.**
- VIRTUALJOINT's backup table already has an output stage that ignores "off" with a broken reset lead. The motor let go at **30 ms** with the supply cut, and never without it.
- The card expects 13 ms. That figure is for a shorted transistor. The card's own alarm, "after the brake", is met by 30 ms against a 24 to 32 ms brake.
- The likely reason for 13 against 30 ms is the capacitor at the drive. STOPBOARD line 180 says its break-by-break walk lets the voltage vanish at once. The virtual joint keeps 1.2 mF at the heavy drive (`data.py`).
- By hand, 1.2 mF holds ½ × 1.2 mF × 37.8² = 0.86 J. At 30 A the copper burns 1.5 × 900 A² × 0.024 Ω = 32 W, so a drive can run on for about 27 ms after the cut. Real losses shorten that.
- Turning on the 1 Ω clamp after the cut would empty 1.2 mF in about 4 ms. *My proposal, not studied. The clamp now has only its own comparator.*
- *Better card:* in the virtual joint, cut the supply with the capacitor charged, and compare with and without the clamp turned on after the cut. Light load, medium priority.

## What I could not check

- The Ljubljana, Vertiq, Franka and NSF sources: not reopened.
- Winding-to-body capacitance, brake size and joint mass: assumed above.
- Whether every x1 mounting screw really touches the motor body. Anodising may insulate it.
