# Vote 2 on smallest-stop.md

*2026-12-23. Independent check of [smallest-stop.md](smallest-stop.md). Reading and hand sums only. Nothing was built, simulated or measured. Joint numbers are our estimates. The other review was not opened.*

## Result

**The direction holds: cut at once when pulses stop, and wait only when enable falls. Four details that would be bought, set or tested need correcting.**

1. **The bought switch has a 27 nF capacitor on its gate.** The page did not read that part of the drawing. Opening takes about 0.3 to 0.9 ms, not 0.2 to 0.5 ms.
2. **The 1.2 mF capacitor is not part of the x1.** The x1 has 36 ceramics of 4.7 µF, 169 µF on paper. A capacitor of at least 1 mF must be on the parts list.
3. **The 0.6 s wait is too short with the mayr module at 450 ms.** Use about 1.0 s until the coil current is measured.
4. **The ±5 % delay capacitor is not a must.** After a planned cut a healthy drive still holds from its capacitor for roughly 60 to 80 ms.

## Votes

| Finding | Change | Verdict | Own evidence |
|---|---|---|---|
| **1.** Supply cut is the only path if the gate driver is broken | Fit a supply switch; reset is an addition | **Uphold with correction** | A |
| **2.** A turning joint keeps a cut drive awake, but it only brakes | None; test it | **Uphold** as reasoning, not as a result | B |
| **3.** Cut at once on lost pulses, wait on lost enable | Two timing paths | **Uphold** | C |
| Hand sum 5: 37 mm with S, 107 to 410 mm with a relay | Transistor switch, not relay | **Uphold with correction**: about 40 mm | C, D |
| **4.** Two memories, U5 and U8 | Added latches | **Uphold** on paper | E |
| U9, U10 and U11 limit the start button | Three more chips | **Uphold** on paper | E |
| Hand sum 3: the delay needs a ±5 % capacitor; 9 ms (or 3 ms) of module delay kills the design | Choice of part; "change our mind" limit | **Not upheld** | F |
| No motion for 0.6 s if the module is set to 450 ms | Setting and start program | **Uphold with correction**: about 1.0 s | G |
| **5.** Buy mjpower-ss: direction and switch pins | High-side drive; onboard switch removed or locked off | **Uphold with correction**: add a bleed resistor | H |
| **5.** It opens in 0.2 to 0.5 ms | Timing | **Not upheld**: 0.3 to 0.9 ms by hand | D |
| **6.** The plain relay fails on time | Relay out | **Uphold** the direction; the relay times are weak | I |
| **7.** "Health wire stuck" is two faults | Split the fault row | **Uphold** | Table 7-1 of the timer sheet: a steady level starts nothing, an edge does |
| **8.** Q5 has no spare current | Larger switch | **Uphold with correction**: helpful, not urgent | J |
| **9.** S is for one bench joint, not 24 | Do not buy 24 switches | **Uphold** | K |
| **10.** The mayr module must not be the only safety disconnection | Second brake path | **Uphold** | B.0181002.EN p. 2 says so directly |
| 212 h for S | Planning | **Uphold with correction**: the subtraction only | K |

## Evidence

**A. Gate driver.** DRV8353 section 8.3.6.1: low voltage on either VM or VDRAIN switches all outputs off.
- The limits are 8.0 to 8.8 V at VM and 6.1 to 6.8 V at VDRAIN.
- The x1 drawing labels show +12V and V+ at the chip. I did not follow each wire.
- The first pin to fall wins. The 12 V rail probably sags once the bus is near 9 V, so the chip may stop there, not at 6.1 V. This is reasoning: the rail was not checked.
- It changes little. To 6.1 V: 0.5 × 0.0012 F × (37.8² − 6.1²) V² = 0.835 J. To 9 V: 0.809 J, 3 % less.
- **The chip restarts by itself when the voltage returns** (same section). That is one more reason to keep latch U5.
- No failure rate for this fault was found, so "matters most" is a judgement. A reset lead still acts sooner when the chip is healthy.

**B. Turning joint.** With the battery cut, average push along the motion needs energy, and only the moving joint can supply it. So on average the motor can only slow it.
- Winding voltage, line to line: 0.083 / 1.5 × √3 × 15 = 1.44 V per rad/s at the joint. Then 6.1 V needs 4.2 rad/s, or about 5.2 with two diode drops of 0.7 V (assumed).
- That agrees with the project's 3.6 to 4.9 rad/s.
- A stage that still switches can also return energy at lower speed. Holding 17.3 N·m, copper loss is 1.5 × 13.9² × 0.0295 = 8.6 W. With 2 W for the board (a guess), 10.6 / 17.3 = 0.6 rad/s is enough. The motor is then braking, so this is not a new push.

**C. Direction of the two delays.** mayr B.8981.EN p. 15 gives 4 N·m for size 80. At the joint: 4 × 15 = 60 N·m, without gear loss.
- Push at 60 A plus load: 60 × 0.083 × 15 + 17.3 = 92 N·m. The brake alone loses by 32 N·m.
- Row S repeats: 1.35 rad/s after 4.5 ms, 2.92 rad/s at 32.5 ms, 0.093 rad in all, 37 mm.
- The relay row repeats too: 12.6 ms and 42.5 ms give 0.268 rad, 107 mm.

**D. Opening time of mjpower-ss.** The last part of the [drawing](https://github.com/mjbots/power_dist/blob/main/hw/mjpower-ss/mjpower_ss.kicad_sch) shows **C1 = 27 nF, 100 V, to ground**. By wire coordinates it joins the gate line through R2 = 1 kΩ. TI describes this arrangement for a slower start (TPS2490 sheet, 7.3.3).
- The chip pulls the gate down with 1.8 mA at least, 2.4 mA typical. The gate sits 12 to 16 V above the output.
- Gate charge is 176 nC typical and 246 nC at most, at 10 V. I saw this only in a search summary: Nexperia refused access.
- Typical, 14 V: (3 × 176 × 1.4 + 27 × 14) nC / 2.4 mA = (739 + 378) / 2.4 = **0.47 ms**.
- Slow end, 16 V: (3 × 246 × 1.6 + 27 × 16) nC / 1.8 mA = (1,181 + 432) / 1.8 = **0.90 ms**.
- These empty the gate completely. The transistors stop earlier, so 0.3 ms is a fair low end.
- **Effect:** the page's 4.5 ms starts the energy sum at 0.65 ms, before the switch is open. Starting at 1.5 ms, power ends near 5.1 ms: 159 W × 3.6 ms + 74.7 N·m × 0.0036 rad = 0.84 J.
- The hand then travels about **40 mm**, not 37. S still beats the relay clearly.
- Loads up to 4,000 µF are allowed by the [maker's page](https://blog.mjbots.com/2024/09/19/mjpower-ss/), so 1.2 mF fits.

**E. Logic.** Traced against TI's tables for SN74LVC1G74 (8-1) and SN74LVC1G123 (7-1).
- Start: U10 holds U5 on although clear is low. The first pulses raise "keep on", then U9 removes U10's hold. The order is right.
- Enable falls before the first pulses: U3 raises "keep on" for 45 ms, U9 is set, and U5 then clears. Safe.
- Health wire stuck high at start: releasing clear makes one 0.5 ms pulse. Then U5 clears. The module's answer to such a short pulse is unknown.
- **Gap:** the 10 ms delay for Q5 has no part in the list.
- This is a paper trace. Experiment B must still come before any board.

**F. The planned-stop delay.** The page treats the end of the 45 ms as the end of holding. That is not so for a healthy drive.
- Its own sum 4 gives about 80 ms of holding after the cut. Mine: 0.809 J / 10.6 W = 76 ms. With 5 W for the board instead of 2: 60 ms.
- The x1 program faults only below 4.0 V (`fw/bldc_servo_control.h`, `kUnderVoltage`), so the gate driver's limit comes first.
- Worst listed gap, a stop while the brake is still opening: 64.2 − 44 = 20 ms. That is inside 60 ms. The 8 mm drop should not happen.
- **This needs the added capacitor.** The x1 alone has 36 × 4.7 = 169 µF (`hw/x1/bulk_capacitance.kicad_sch`), and ceramics lose capacitance under voltage. By hand that is at most 0.11 J, or 11 ms.
- It does not help if the drive stops, or if the arm is being accelerated.
- So a steady capacitor is good practice, but 9 ms of module delay is not a reason to drop the module.

**G. Wait after opening.** mayr gives the opening pulse as 450 ms ± 20 % (p. 4), so up to 540 ms. The 150 ms setting can be 120 ms, below the 140 ms mayr asks for (B.8981.EN p. 18). So 450 ms is the right setting.
- Afterwards the current must fall from 2.5 A to 0.84 A. Our estimate of the coil's time constant is 74 ms, with a range of 44 to 141 ms (`studies/stopspec/circuits.py`).
- At 0.6 s only 60 ms have passed. With 74 ms: 0.84 + 1.68 × e^(−60/74) = 1.59 A. It has **not** settled.
- The brake would then close about 74 × ln((15.2 + 70) / (8 + 70)) = 6.5 ms later than the table says. With 141 ms it is about 18 ms later.
- STOPBOARD's 0.6 s follows a 140 ms pulse, so it leaves 460 ms to settle. The same allowance here gives 540 + 460 = **1.0 s**.

**H. Switch pins and direction.** Followed by wire coordinates.
- One pin goes to the battery side through R8 = 3.3 kΩ. The other goes to EN through R6 = 499 kΩ, with R7 = 140 kΩ to ground. There is **no** capacitor at EN; the 10 nF part sits on TIMER.
- The leak limit repeats: 1.22 V / 140 kΩ = 8.7 µA.
- **Simple cure, missing from the page:** 100 kΩ from the switched pin to ground at the board. That pin must fall below 1.22 × 639 / 140 = 5.6 V. The leak limit becomes 5.6 V / 86 kΩ = 65 µA, and 1 nF of cable costs about 0.16 ms instead of 1.2 ms. It is a design proposal, not tested.
- All three transistors have the tab on the battery side. That the tab is the drain **could not be checked** at Nexperia (HTTP 403). Check it before buying.
- mjbots names the pins "switch ground" and "switch positive". The "ground" pin is really the EN side. Do not assume it is ground.

**I. Relay times.** The 10 and 20 ms are in Pilz's 2012 sheet for the PNOZ s4, only for its stop input. The same sheet gives 40 and 80 ms after a power failure.
- Another Pilz sheet in our library lists 55 to 90 ms for the PNOZ X1P.
- The TE SR4 sheet gives no release time that I could find. So 107 to 410 mm is an example, not a limit for SR4.

**J. Q5.** The brake draws 60.6 W / 24 V = 2.5 A while opening and 6.7 W / 24 V = 0.28 A while held (B.8981.EN p. 15). TI's 2.5 A is a continuous rating, and the pulse lasts about half a second. The lowest current limit is quoted as 3.5 A; I did not recheck it. The module's own inrush is unknown, so test before changing the part.

**K. Whole robot and hours.** ROBOTSTOP shows 22 of 76 falls with a leg cut and 2 of 76 with one joint cut (our simulation). The switch report says that good result needs no switch per joint. 24 × $84 = $2,016.
- `hours.csv` gives 445 h for the logic board and 162 h for the branch board, 607 h together. The subtraction to 212 h is right. The page itself lists the missing work, so 212 h is a floor, not a plan.

## Do first

1. Correct the switch opening time and add the bulk capacitor to the parts list.
2. Add the bleed resistor to the wiring and to experiment E. Expect 0.3 to 0.9 ms there.
3. Set 1.0 s before motion with the mayr module. In experiment D, record how long the coil current takes to settle.
4. In experiment A, let the drive hold from its capacitor after the cut. Run it with 1.2 mF and with the bare x1.

## Not checked

- Nexperia's own sheet: pin table and gate charge.
- SN74LVC1G08 and SN74LVC1G10 sheets, module and SR4 prices, and the 34 g mass.
- The x1's health pin during boot, and its 12 V rail as the bus falls.
- `circuits.json` was read, not rerun.
