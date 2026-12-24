# Compared: shorted half bridge, blind value against ours

**The two do not contradict each other on heating, but they disagree on protection time.**
**The blind page expects the driver to act in 5 us. In our simulation the x1, as delivered, acts after 35 to 44 us.**
Ours fits the x1 better, because its small capacitors empty in about 1 us and the trip then loses sight of the fault.
[SHORT](../../topics/SHORT.md) gives no destruction time. It should gain one sentence with a range, and one about the late trip.
No part choice changes.

Written 2026-12-23. Every project number is our simulation (ngspice) or an estimate. Nothing was measured, and no code was run for this page.

## Terms

- **Dead-transistor case:** one transistor of the pair has failed short, and its healthy partner turns on. This is our closest match to the blind page's fault.
- **Transistor trip:** the driver chip switches off when the voltage across a switched-on transistor stays too high for a set delay.
- **Avalanche:** the voltage exceeds the transistor's limit, and the transistor turns the wiring's stored energy into heat.
- **Undervoltage lockout:** the driver switches everything off when its supply is too low.

## The two values

Blind values are from [fet-short.md](fet-short.md). Ours are from `independent/commercial/studies/short/`, files `runs_x1_dead.json` and `runs_c1_dead.json`.

| Quantity | Blind | Ours |
|---|---|---|
| Conditions | About 38 V, held steady, 60 V 1.8 mohm part | x1: 37.8 V, 68 uF effective, battery path 30 mohm and 1 uH, 80 V 1.06 mohm part. c1: 24 V, 28 uF |
| Peak current | about 1,000 A | x1 1,825 A; c1 546 to 660 A |
| Destruction, fed by nearby capacitors | **8 us** (3 to 30) | **None stated.** SHORT says only "Expect to lose the board" |
| Destruction, limited by the battery | **a few ms** (1 to 10) | **None stated** |
| Switch-off command, trip as delivered | **5 us** (3 to 8), including gate discharge | x1 **35 to 44 us**; c1 **8.4 to 10.4 us** |
| Same, x1 trip lowered to 200 mV, 4 us delay | not covered | 4.2 us typical, 15.7 us with a slow chip |
| Same, x1 at 200 mV, 2 us delay | not covered | 2.2 to 2.9 us |
| Heating of the healthy transistor | 320 C rise assumed to destroy it | x1 140 to 186 C as delivered, 33 to 49 C with either lower setting. c1 43 to 49 C as delivered |

Our times end at the command. The gate must then empty.
For the x1 that adds up to about 195 nC / 100 mA = 2 us (onsemi FDMT80080DC p. 2; TI SLVSDY6A pp. 14, 52).

## Do they agree?

**1. Capacitor phase: yes, once the capacitor size is included.**
- The x1 stores 0.5 x 67.7 uF x (37.8 V)^2 = 48 mJ. At the full printed capacitance it is 121 mJ.
- The blind page needs about 170 mJ in one transistor, and warns that a small capacitor may empty first. The x1 is that case.
- At 1,825 A the charge lasts 67.7 uF x 37.8 V / 1,825 A = 1.4 us.
- So the 8 us figure does not apply to an x1 on its own capacitors. It needs a supply that stays near 38 V.

**2. Protection time: no.**
- The blind page starts its clock when the voltage passes the trip level, and assumes it stays there. On the x1 it does not.
- The capacitors empty before the 4 us delay ends, so the voltage falls and the delay starts again.
- The chip next sees a fault when battery current builds up. The delivered level is 700 mV (`vendor/moteus/fw/drv8323.h`, lines 311 to 319), which needs 0.7 V / 1.06 mohm = 660 A.
- By hand: the path is about 34.6 mohm, so current heads for 1,092 A with a time constant of 29 us. It passes 660 A after 27 us.
- Add about 1 us for the capacitors and 4.2 us for the chip: 32 us. Our simulation gives 35 us, a gap of 9%. The hand sum leaves out ringing.

**3. Battery phase: yes, as far as a hand sum can show.**
- At 1,092 A the x1 transistor makes 1.3 kW cold and 2.1 kW at its 125 C resistance (1.74 mohm typical, p. 2).
- Figure 12 on p. 5, read by eye and scaled from a 125 C to a 320 C rise, gives roughly 1 to 3 ms. That is inside the blind range.
- This ignores the bond and copper limits. The part is rated 254 A continuous.

## What neither page says clearly

**A. On a delivered x1 the dangerous moment may be the switch-off, not the short.**
- At the late trip about 760 to 850 A flows in the battery wiring. Of the 164 to 233 mJ in the healthy transistor, 130 to 193 mJ is avalanche.
- The maker tests avalanche at 75 A. The 1,734 mJ rating is for 34 A (p. 3, note 3). Neither covers 800 A.
- Our heating rule uses 0.0022 C/W per root-us, from Figure 12. The blind page uses 0.004 for a smaller chip.
- With the blind value our 140 to 186 C becomes 254 to 338 C. From a 60 C start that is 314 to 398 C, inside the published 300 to 500 C failure range.
- So on paper the healthy transistor may or may not survive.

**B. The driver's undervoltage lockout may act first, and our model leaves it out.**
- The x1's chip switches off if its transistor supply pin stays below 6.1 to 6.8 V for 10 us, typical (SLVSDY6A p. 15).
- By hand the supply stays under 1,092 A x 4.6 mohm = 5.0 V during the battery phase. Switch-off could then come near 11 us, at about 320 A.
- That would be gentler. But the chip restarts by itself when the supply returns (p. 50), so it might strike the short again.
- What the moteus firmware does in that moment is **unverified**.

**C. The branch switch would come first, if it works.**
- Battery current passes 140 to 180 A after 4 to 5 us. Add up to 1.6 us for the switch, and about 1 us for the capacitors: 6 to 8 us.
- SHORT already calls that switch unproven.
- The fuse needs about 2 ms at 840 A (SHORT). That is as long as the transistor lasts, so it cannot be counted on to save one.

## Which is better supported

| Point | Better | Why | Confidence |
|---|---|---|---|
| Switch-off time on a c1 or x1 | **Ours** | Uses the real capacitors, trip levels and delays. One hand sum agrees within 9% | medium: wiring and capacitance are guesses, lockout is missing |
| Switch-off time with a stiff supply | **Blind** | Three driver data sheets agree on about 4 us of delay | medium |
| Temperature at which silicon fails | **Blind** | Two published sources. We give none | medium: about avalanche, not this fault |
| Time to destruction | **Blind**, but only as a range | We have no value. Its own cases run from 1 to 60 us | low |
| Heating per pulse | **Neither** | The two rules differ by 1.8 times. Ours is read from the right part's curve | low |

One blind point does not fit moteus. It says these chips retry by default.
The moteus firmware selects "latched", so an overcurrent trip stays off until cleared (`drv8323.h` line 305). The lockout in B is separate.

## Should our value change?

**No number in SHORT needs to change. Three sentences do.** Proposed text:

1. After "Expect to lose the board" (line 93): "As delivered, the x1 took 35 to 44 us to switch off in this case, because its capacitors empty before the trip delay ends. Most of the heat then comes from the switch-off itself. We do not know whether the second transistor survives."
2. In "What this does not show": "How long a transistor lasts. An outside estimate gives 3 to 30 us on a stiff 38 V supply and 1 to 10 ms when the battery limits the current. No published test of a 40 to 100 V silicon part was found."
3. In the same list, the lockout sentence covers the c1 only. Add: "The x1's chip has a similar lockout at 6.1 to 6.8 V after 10 us, also not modelled. It could switch off sooner than our 35 us, and then restart."

One line elsewhere is too strong. [CURRENTCHECK](../../topics/CURRENTCHECK.md) line 241 says a short inside the bridge "is over in microseconds".
On a delivered x1 that is tens of microseconds in our simulation, and possibly milliseconds if nothing trips.

## What that would move

- **Buying moteus drives:** nothing. A drive with a failed transistor is scrap either way.
- **Lowering the x1 trip to 200 mV:** a stronger reason to want it, since heating falls from 140-186 C to 33-49 C. SHORT's warning still wins: a false trip drops a loaded joint. Measure the real trip first.
- **The branch switch:** more valuable, because it may be the fastest protection against this fault. Its redesign matters more.
- **Stop boards:** nothing. They act in milliseconds and cannot save a transistor here. They still close the brake and cut the supply.
- **Revision E:** do not copy 700 mV with a small capacitor bank without checking this effect.

## Experiment card

- **Question:** when does a delivered x1 driver really switch off if one transistor has failed short?
- **Why it matters:** trip, lockout and branch switch give 35, 11 and 6 to 8 us. Only the first is in the model.
- **Method:** add the 6.4 V, 10 us lockout with automatic restart to the existing dead-transistor circuit. Repeat with 40, 70 and 100% of printed capacitance and with 0.2 and 1 uH of battery wiring.
- **Expected by hand:** first switch-off near 11 us at about 320 A, with 0.5 x 1 uH x (320 A)^2 = 51 mJ in the wiring, against about 290 mJ at 764 A.
- **Would change our minds:** repeated restarts that add up to more than 200 mJ, or a supply that stays above 6.8 V.
- **Load:** light to heavy, a few dozen circuit runs. The blind page's hardware test comes after it.
- **Priority:** medium.

## Limits of this comparison

- The faults are not identical. Ours has one transistor already failed at 3 mohm. The blind page has two healthy ones sharing the heat. We never simulated both healthy transistors switched on together.
- Our x1 has no other drive's capacitors on its branch. A second x1 would add up to 48 mJ through the wiring.
- Data sheets reopened here: FDMT80080DC pp. 1 to 3 and 5, and DRV8353 pp. 15 and 50 to 52. The blind page's other sources were not reopened.
