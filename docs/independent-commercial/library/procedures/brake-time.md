**Not yet approved for use: desk study, never carried out.**

# Bench procedure: how fast the brake opens and closes, cold and warm

**Time the click of the brake's plate, with the brake alone on a table.** No motor, no gear, no arm, no weight, nothing that turns. If every fast closing clicks within 23 ms, the test found nothing against our simulated 24 to 32 ms. That is not proof. If any clicks after 28 ms, our figure is too short for this brake. In between, a click cannot decide.

2026-12-23, corrected the same day after a [safety review](brake-time-REVIEW.md). **Nothing was bought, built, run or measured.** Expected values are hand sums. This is not a safety certificate, and nothing here is approved for purchase.

## Who does what

- **A trained person makes every connection and every wiring change,** and signs for each one in the table below. The brake maker wants only trained personnel to connect it (brake p. 25). The module maker lets only professionals and specialists work on the module (module p. 1).
- **A beginner may** read the scope, read the thermometer and fill in the tables.
- **Somebody stays at the bench and watches the supply current** whenever the brake is powered. If you must leave, switch off first.

"Brake p." is mayr B.8981.EN, issue 23/11/2023. "Module p." is mayr B.0181002.EN, 20/09/2022.

## The decision it settles

Every fall distance in the project uses this time. By hand, one extra millisecond costs about 4.4 mm of hand travel at 6 rad/s and 0.8 mm from rest ([second review](../bench/SECOND-2.md)).

| Result | What we do |
|---|---|
| Fast circuit passes, cold and warm | Keep 24 to 32 ms in [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) as an estimate that survived one test. Go on to the torque test |
| Fast circuit fails | Rerun the joint with the measured time before building a stop board |
| Slow circuit clicks at 48 ms or later | Confirms that the fast switch-off is needed |
| Module's own delay over 5 ms | Add it to every fall sum, and rethink the module as a stop switch ([relay](../stopboards/relay.md)) |
| Opening takes over 140 ms | Do not use this brake. Ask the maker |

**What it cannot settle.** A click means "the plate moved", not "the brake holds". Torque belongs to [brake-torque](brake-torque.md). One brake says nothing about the next one.

## Words

- **Plate:** the steel disc in the brake (the maker's "armature disk"). The coil pulls it to open the brake. Springs push it back to close it.
- **Rotor:** the thin disc with the friction lining. In a robot it turns with the shaft.
- **Click:** the knock when the plate lands. A **piezo disc**, a coin-sized part that makes a voltage when shaken, picks it up.
- **t11 and t1:** the maker's times from switch-off to 10 % and to 90 % of the torque. **t2** is the opening time.
- **Opening pulse:** 24 V for a short time to open the brake. Then **holding voltage**, 8 V, keeps it open.
- **Fast switch-off:** the coil voltage may jump to about 70 V, so the current dies quickly. **Slow switch-off:** the current circles at low voltage and dies slowly.
- **Module:** the brake maker's own switching unit, ROBA-switch 24 V, type 018.100.2. It does both kinds.
- **Stuck module:** a failed one that stays at 24 V and never drops to 8 V.
- **Thermal cut-out:** a small switch that opens by itself when it gets hot.

## The main danger: a stuck module cooks the coil

- The module maker warns that electronic devices cannot be guaranteed fail-safe (module p. 1).
- Stuck at 24 V, the coil draws 24 / 9.55 = **2.5 A** and takes 24 × 2.5 = **60 W**. It is rated for 6.7 W (brake p. 15).
- **Neither the 3 A limit nor the 4 A fuse reacts to 2.5 A.**
- The brake weighs 0.52 kg. As steel, at about 480 J/(kg·K), it stores 250 J/K. So it warms by 60 / 250 = 0.24 K/s, or **about 70 K in 5 minutes**. The winding inside is hotter still. Its insulation class is 155 °C (brake p. 13).

Four guards, all needed:

1. **Watch the current.** Holding needs about 6.7 W / 24 V = 0.28 A. Above **0.5 A for more than 1 s** after an opening: output off.
2. **Turn the supply limit down to 1 A** once the brake is open for warming. A stuck module can then put only 1² × 9.55 = 9.6 W into a cold coil, about 11 W into a warm one. That is still above 6.7 W, so guard 1 stays necessary.
3. **A thermal cut-out on the brake body,** in the supply lead. When it opens, the brake closes. It feels the body, not the winding, so it reacts late.
4. **Stop at 80 °C** on the thermometer.

The 1 A limit is our own idea and untested. Step 9 tries it.

## Parts and instruments

| Item | Needed | Price seen |
|---|---|---|
| Brake, mayr ROBA-servostop size 80, type 8981.29_01, 24/8 V | As delivered. Open no housing screw (p. 19) | None published. Ask for a quote |
| ROBA-switch 24 V, 018.100.2 | Fast switch-off near 70 V, 8 V holding | None found in one search |
| 24 V supply, SELV/PELV type (isolated extra-low voltage) | 24 V ±0.5 V, 3 A or more. Limit adjustable **while the output is on**. Current display | $50 to 150 ([MEASURE](../../MEASURE.md) estimate) |
| Oscilloscope, 4 channels | 1 million samples/s or more, single capture. Input and 10:1 probes rated for 150 V or more | [Rigol DHO804, $459](https://www.transcat.com/rigol-dho804-70mhz-1-25gsa-s-4-channels). Input 300 V RMS, 400 V peak, no transient overvoltage allowed |
| Four 10:1 probes | Four PVP3150 come with the DHO804 | [A dealer](https://www.rapidonline.com/rigol-pvp3150-probe-150mhz-1-1-10-1-300v-high-impedance-passive-probe-10-4800) gives 300 V. The maker's probe guide could not be opened |
| Piezo disc, 1 MΩ resistor, thin insulating tape, block of foam | Any small disc. It only marks a moment | [$1.75](https://www.sparkfun.com/piezo-element.html) for the disc |
| Thermal cut-out | Opens at 80 to 90 °C, rated for at least 4 A at 24 V DC. Our design decision. **No part chosen: read its data sheet** | Not looked up |
| Multimeter with temperature probe | ±2 K, 0.1 Ω steps | $20 to 60 (MEASURE estimate) |
| Test resistor, 10 Ω, on a metal plate | ±5 %, **50 W or more**. It takes up to 58 W in the pulse and about 19 W after it | Not looked up |
| Toggle switch, 4 A fast fuse and holder, 1.5 mm² wire | Our design decision | Not looked up |
| Aluminium plate on a wooden board, clear plastic cover, ear and eye protection | No steel within 1.5 mm around the brake (p. 15) | Not looked up |

**What the fuse is for:** a failed supply or a wrong limit setting. It cannot blow while the 3 A limit works. It does not guard against a stuck module.

A current probe is not needed. The times come from voltage and sound.

## Wiring in words

Everything is unplugged while the trained person wires.

1. Supply plus → 4 A fuse → thermal cut-out → terminal 6. Supply minus → terminal 2.
2. Toggle switch between +24 V (after the cut-out) and terminal 4, the control input. It carries about 10 mA (module p. 4). Compare with the left drawing on module p. 3.
3. Coil red → terminal 9, coil black → terminal 10. Red is plus (brake p. 25).
4. **Change both small switch blocks before the brake is ever connected.** The factory setting is 0.45 s and 12 V (module p. 4). At 12 V this coil takes 12² / 9.55 = 15 W and is rated for 6.7 W.
   - Block S3: **0.15 s**. Block S2: **1/3, which is 8 V**.
5. Terminals 7 and 8: **no bridge** for the fast circuit. A bridge gives the slow circuit (module p. 4).
6. **Brake body:** one wire from its bare metal to terminal 2, at one point only. The module maker asks for a good earth connection on the brake's body (module p. 6).
7. Scope, all probes at 10:1: channel 1 on terminal 9, channel 2 on terminal 10, channel 3 on the piezo disc, channel 4 on terminal 4.
8. **Every probe ground clip goes to terminal 2 and nowhere else.** The clips are joined inside the scope. A clip on terminal 9 or 10 can short the supply.
9. Piezo disc: thin tape on the brake body first, then the disc, then tape over it. Its metal back must not touch the body. Put the 1 MΩ resistor across it. One side goes to terminal 2.
10. Show channel 1 minus channel 2 on the screen. That is the coil voltage.

**Either output terminal may leave the 0 to 24 V range at switch-off.** The sheet shows no inner circuit, so one of them could reach about 24 + 70 = +94 V or 24 − 70 = −46 V. Hence the cover.

**Why 0.15 s.** The brake asks for 2 to 3 times t2, so 140 to 210 ms (p. 18). Too short and too long are both listed as misuse (p. 19). The module's times are ±20 %, so 0.15 s can be 0.12 to 0.18 s. Measure it first, in part A. The 0.45 s proposed in [relay.md](../stopboards/relay.md) is outside the limit.

## Mounting

- **Type 8981.29101:** three M3 screws, 1.1 N·m. **Type 8981.29001:** three M4 screws, 2.6 N·m (brake pp. 16, 24).
- **On type 8981.29001 the screws may go at most 8 mm into the brake** (p. 17). Screw length = plate thickness + washer + at most 8 mm. Longer screws can stop the plate from moving, so the brake may not open (p. 23).
- The maker wants a mounting wall with a tensile strength of 300 N/mm² or more (p. 23). Check the aluminium grade, or ask him.
- **The coil side lies on the aluminium plate, facing down.** Both types are fixed at that face (drawings, p. 11). The loose rotor then rests on the moving plate.
- Never turn the brake over between runs. Gravity decides what the plate hits, and that can shift the click.
- If the holding rig of the torque test exists, fix the rotor to its locked stub shaft instead. Write down which you used, and never mix the two.

## Screen settings

A screen that is too short hides exactly the late clicks we look for. **Put the trigger one division from the left edge.** The DHO804 has ten divisions across, so nine remain after the trigger.

| Capture | Time per division | Visible after the toggle | Fail mark | Trigger |
|---|---:|---:|---:|---|
| Fast closing | 10 ms | 90 ms | 28 ms | channel 4 falling |
| Slow closing | 50 ms | 450 ms | – | channel 4 falling |
| Opening | 50 ms | 450 ms | 140 ms | channel 4 rising |

- Single capture. Switch the scope's roll mode off: it can start at 50 ms per division and slower.
- Channels 1 and 2: 20 V per division, zero line three divisions above the bottom. That shows −60 to +100 V.
- Channel 4: 5 V per division, zero line one division above the bottom. That shows −5 to +35 V.
- **If a trace touches the top or bottom edge, it is cut off and its value is wrong.** Go to 50 V per division and record again.
- **No click on the screen counts as a fail** until a longer recording shows it. Keep that trace.

## Check before power

- [ ] Supply output off, its lead unplugged.
- [ ] Coil by meter, **before it is joined to the module**: **9.55 Ω at 20 °C** (8² / 6.7, brake p. 15). Accept 9.0 to 10.1 Ω. Write down R₀ and the room temperature.
- [ ] Coil to brake body, before the body wire is fitted: open circuit.
- [ ] Supply minus to the mains earth pin: open or 0 Ω. Supply **plus** to earth: must not be near 0 Ω.
- [ ] Terminals 7 and 8 not bridged. Both switch blocks read back aloud.
- [ ] Screw length measured and written down.
- [ ] Tap the brake body with a pencil: channel 3 shows a spike.
- [ ] Cover on. No bare terminal can be reached. No rings, no watch.

## Steps

**A. Module alone, with the 10 Ω resistor in place of the coil.** The resistor gets hot. Keep it under the cover.

1. Supply to 24.0 V, limit 3 A, output off. Plug in, then output on.
2. Toggle on for 3 s, then off. The module needs 100 ms of rest between uses (module p. 4).
3. Read the 24 V pulse on the scope. Read the average voltage after it with the meter, across terminals 9 and 10.
4. Accept a pulse of **140 to 210 ms** and an average of **7.2 to 8.8 V**. If the voltage is outside, adjust the supply between 21.6 and 26.4 V. The module's own tolerance is ±20 %, so this may not be enough. **Still outside, or a wrong pulse: stop and ask the maker.**
5. The supply shows about 0.8 A after the pulse, not 0.28 A. A resistor does not smooth the 20 kHz pulses: 2.4 A for a third of the time. **Above 1.2 A for more than 1 s: output off.**
6. Zoom in on channel 4. The toggle must switch once, without chatter. If it chatters, change the switch.
7. Repeat three times. Write down the **module delay**, from the toggle to the end of the last 24 V pulse. Channel 3 must stay quiet.
8. Make it safe (below). The trained person connects the brake and signs.

**B. Cold, first contact with the brake**

The brake has rested unpowered overnight. Write down its body temperature. Cover on, ear and eye protection on. The brake can reach about 90 dB(A) (p. 14).

9. **Current and limit check.** Limit at 3 A. Toggle on. Listen for the opening click. Within 2 s the supply must show about 0.3 A. Turn the limit to 1 A and watch for 1 minute. The average coil voltage must not change. If it sags, or the brake closes, do not use the 1 A limit. Then **do not run part D**.
10. Limit back to 3 A. Toggle off, make it safe.
11. **Input check.** The trained person moves channel 3 from the piezo disc to terminal 6, at 5 V per division. Do **three fast closings**, one a minute. The 24 V input must stay under **26.4 V** each time. If not, stop and ask the maker.
12. Make it safe. Channel 3 goes back to the piezo disc.
13. **Noise check with the real coil.** Record one closing with the disc taped on. Then lift the disc off, lay it on foam beside the brake with the same wires, and record **five closings**. Channel 3 must show no spike when the coil voltage jumps, neither at switch-off nor when the current runs out. A faint copy of the real click through the air is allowed. Tape the disc back.

**Why step 11:** a brake coil can push its energy back into the supply. If all 0.25 J went into 1000 µF, the input would rise to √(24² + 2 × 0.25 / 0.001) = 33 V. The module allows 28.8 V (24 V + 20 %, p. 3). The maker says that no outside parts are needed (p. 2), but not where the energy goes. **During the opening pulse the coil holds up to 2.2 J, nine times more. So never toggle off within 2 s of toggling on,** except in an emergency. After such a stop, repeat part A.

**C. Cold runs**

14. Fast circuit. Toggle on and save the **opening**. Watch the supply current.
15. At least 2 s later, set the closing screen and toggle off. Save the **closing**. The wait lets the current settle: 5 × 74 ms = 0.37 s after the pulse.
16. One cycle a minute, no faster. The brake stays on for 10 s at most, so it stays cold. Repeat until you have **ten openings and ten closings**. Keep the odd ones too.
17. Make it safe. The trained person bridges terminals 7 and 8 and signs. Cover on.
18. Repeat steps 14 to 16 for the slow circuit.

**D. Warm, both circuits**

Allow two to three hours. The body's time constant is about 250 J/K × 5.6 K/W = 1400 s, or 23 minutes. So warming takes **about 70 minutes**.

19. Make it safe. The trained person removes the bridge and signs. Cover on.
20. Limit 3 A. Toggle on. Check for about 0.3 A. **Then turn the limit to 1 A.** Stay at the bench and watch the current. Read the temperature every 5 minutes.
21. Go on when it changes by less than 1 K in 10 minutes. Stop heating at 80 °C, which is our own limit.
22. **Turn the limit back to 3 A.** At 1 A the brake may not open again.
23. Ten cycles, one a minute: about 55 s on, 5 s off. The brake stays warm. **Check the current after every opening.** At 3 A, a stuck module adds about 13 K in one 55 s phase.
24. Make it safe. The trained person takes both coil wires off the module. Measure the coil at once: R₁. Coil warming = (R₁ / R₀ − 1) / 0.0039 per K. Same meter, same leads as for R₀. One 0.1 Ω step is 2.7 K, so quote it as ±5 K.
25. The trained person puts the coil back, fits the bridge and signs. Repeat steps 20 to 24 for the slow circuit.

## Reading a trace

- **Time zero, closing:** the end of the last 24 V pulse. In the fast circuit the coil voltage then jumps to about −70 V.
- **Time zero, opening:** the coil voltage steps up to 24 V.
- **Current gone:** the coil voltage falls back from −70 V to zero. **Mark this point on every fast trace.** It can make an electrical spike that looks like a good, early click.
- **Click:** the first place where channel 3 passes three times the height of its quiet band.
- **A "click" within 1 ms of the "current gone" mark is "cannot tell".**
- **Module delay:** toggle to time zero. It is not in the data sheet. Write it down separately. The real stop has it too.
- **Throw a trace away only for one reason, fixed now:** channel 4 shows the toggle switching more than once. Save it, mark it "bounce", and do one more cycle.

## What to expect, by hand

Inputs: 20 and 90 ms to 90 % torque, 15 and 60 ms to 10 % torque, 70 ms to open (brake p. 18). These are means, "typically ±20 %". The maker's slow figures are for switching ahead of a rectifier. We assume that the bridge acts alike.

**The coil is an estimate.** The maker publishes no inductance. We infer a time constant of (60 − 15) / ln(8.8 / 4.8) = 74 ms, so 0.71 H. It assumes the brake lets go at half the holding current.

| Quantity | Sum | Middle | Range |
|---|---|---:|---:|
| Current gone, fast, cold | 74.2 × ln(78 / 70) | 8.0 ms | 5 to 15 |
| **Click, fast, cold** | 15 + 74.2 × ln(78 / 74) | **19 ms** | 15 to 23 |
| Click, fast, coil 40 K warmer | 15 + 64.1 × ln(78 / 74.6) | 18 ms | 14 to 22 |
| **Click, slow, cold** | brake sheet's 60 | **60 ms** | 48 to 72 |
| The same, from the module sheet | 6 to 10 times 15 | – | 90 to 150 |
| Click, slow, coil 40 K warmer | 15 + 64.1 × ln(8.8 / 5.43) | 46 ms | 37 to 55 |
| **Opening, cold** | maker's 70 | **70 ms** | 56 to 84 |
| Opening, coil 40 K warmer | 64.1 × ln(2.17 / 0.64) | 78 ms | 63 to 94 |
| Body warming while held | 6.7 W × 5.6 K/W | 37 K | rough: assumes 10 W/m²K |

**The two sheets disagree about the slow circuit.** Bridging makes switching "approx. 6 – 10x" longer (module p. 2), but the brake's table gives 60 / 15 = 4 times. If the slow click comes at 90 ms, our own sums move the fast one to 15 + 124 × 0.053 = 21.5 ms. At 150 ms it moves to 15 + 223 × 0.053 = 27 ms. So the slow run also tests our coil estimate.

**Warm should be faster to close and slower to open.** The slow circuit should show it best, about 14 ms. The maker confirms only the second half (p. 21).

**From click to grip.** The maker's own gap between 10 % and 90 % torque is 20 − 15 = 5 ms. Our circuit gives 6.4 ms, or 8 ms with 20 % added. So **grip = click + 5 to 8 ms**. We treat the click as the 10 % point. That is an assumption, and only a torque test can check it.

## Tables to fill in

**Wiring sign-off.** One line for each change, signed by the trained person before power comes back.

| Change | Checked | Name, time |
|---|---|---|
| Module, cut-out, fuse and 10 Ω resistor wired, switch blocks set | | |
| Brake connected, body wire fitted | | |
| Channel 3 to terminal 6 | | |
| Channel 3 back to the piezo disc | | |
| Bridge in, cold slow run | | |
| Bridge out, warm fast run | | |
| Coil off, R₁ measured, coil back, bridge in | | |
| Coil off, R₁ measured again | | |

**Results.** Date ____ Brake type and serial ____ Room ____ °C  R₀ ____ Ω  R₁ fast ____ Ω  R₁ slow ____ Ω  Pulse ____ ms  Holding ____ V  Highest input ____ V  Screw length ____ mm  Rotor: loose / fixed

| No. | Open, cold (ms) | Close fast, cold | Close slow, cold | Open, warm | Close fast, warm | Close slow, warm |
|---:|---|---|---|---|---|---|
| Expected | 70 | 19 | 60, or 90 to 150 | 78 | 18 | 46 or more |
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| 4 | | | | | | |
| 5 | | | | | | |
| 6 | | | | | | |
| 7 | | | | | | |
| 8 | | | | | | |
| 9 | | | | | | |
| 10 | | | | | | |
| Longest | | | | | | |
| Longest − shortest | | | | | | |
| Current gone (ms) | – | | – | – | | – |
| Body °C | | | | | | |
| Module delay (ms) | | | | | | |

"Open" uses the openings of the fast run. Save every trace under its number.

## Pass, fail, cannot tell

Judge the **longest** of the ten, not the mean.

| Reading | Pass | Cannot tell | Fail |
|---|---|---|---|
| Closing click, fast | 23 ms or less | over 23, up to 28 ms | over 28 ms, or no click seen |
| Longest − shortest, fast | 3 ms or less | over 3, up to 5 ms | over 5 ms |
| Module delay | 5 ms or less | – | over 5 ms |
| Opening click | 84 ms or less | over 84, up to 140 ms | over 140 ms, or no click |
| Slow ÷ fast, means | 2 or more | – | under 2: bridge or trace is wrong |

- **"Pass" means "not contradicted".** The step from click to grip is still assumed.
- **Why 23:** 23 + 1 (our error) + 8 = 32 ms, the slow end of our simulation.
- **Why 28:** 28 − 1 + 5 = 32 ms. Even the shortest gap then ends too late.
- **Why 140:** twice the mean opening time is the maker's end of wear (p. 18).
- **Why 5 ms of delay:** the limit set in [relay.md](../stopboards/relay.md). The delay adds directly to the fall and is **not** inside the 24 to 32 ms.
- The spread limits are our own choice.
- **A closing click under 14 ms** is also "cannot tell". Look for noise or a wrong time zero.
- **"Cannot tell" on closing:** do not repeat until you like the answer. Use the longest click + 8 ms in the simulation, and measure torque against time on a guarded rig later.
- **Ten good closings do not prove a good brake.** Up to 26 % of closings could still be late (95 % confidence: 1 − 0.05^(1/10)).

## Uncertainty of one closing time

| Source | Size |
|---|---:|
| Choosing where the click starts | 0.5 ms |
| Last pulse of the 20 kHz holding voltage | 0.05 ms |
| Reading the screen | 0.1 ms |
| Sound through 9 cm of steel, at about 5 km/s | 0.02 ms |
| Room temperature ±5 K | 0.1 ms |
| Together, as root of the squares | 0.52 ms |
| **Doubled, about 95 %** | **±1.0 ms** |

The sizes are our judgement, not measurements. **Not in this sum:** holding voltage. From 7.2 to 8.8 V it shifts the closing by ±0.8 ms, so record it. Also not included: the unknown step from click to torque.

## Stop conditions

Switch the supply output off at once if:

- **the supply shows more than 0.5 A for more than 1 s after an opening** (1.2 A with the resistor)
- the fuse blows or the thermal cut-out opens
- the 24 V input rises above 26.4 V (seen in step 11)
- the average holding voltage leaves 7.2 to 8.8 V
- there is no opening click, or the brake buzzes, chatters or closes by itself
- the body passes 80 °C, or anything smells or smokes
- the coil voltage passes 100 V, or the brake opens again after a switch-off

After a blown fuse or a failed coil the maker wants the module's function checked again (module p. 4). Return to part A. After the cut-out has opened, find the cause first. Do not just let it cool and go on.

**Losing power is safe here.** The brake just closes, and it holds nothing.

## Make it safe before touching anything

1. Toggle off. Supply output off. Unplug the supply's lead at the supply.
2. Wait 10 s. The coil holds 0.25 J at 8 V, and at most ½ × 0.71 × 2.51² = 2.2 J during the opening pulse. Either is gone within a second or two.
3. Lift the cover. Meter: terminal 6 to 2, and 9 to 10. Both must read **under 1 V**.
4. Check the temperature of the brake and the resistor. Above 45 °C, wait or wear gloves. The maker warns of hot surfaces.
5. Keep fingers and tools out of the brake's gap even now. It is spring-loaded.
6. Never clean it with compressed air or a brush, and do not breathe its dust (p. 26). Keep oil and grease away: they destroy the grip (p. 13).

## What it does not cover

- Torque, slip, or stopping something that turns.
- A brake next to a hot motor. Self-heating reaches perhaps 60 °C here, by estimate.
- A worn brake, other brakes of the same type, other mounting positions, or thousands of cycles.
- Our own stop board. Its clamp is 68 V, close to the module's 70 V, but it adds its own delays.
- The module as a safety device. The maker says it is not suitable as the only safety disconnection (module p. 2).
- A stop during the opening pulse, which our simulation puts at 33 to 64 ms.
- A relay contact in front of the module. That adds a separate delay.

## Experiment card: does the 1 A limit protect without disturbing?

- **Question:** does the module still hold a steady 8 V when the supply is limited to 1 A?
- **Why:** it is one of the four guards for the warm run, and it is only a hand sum.
- **Method:** step 9, with the real brake, watched for 1 minute, then for 10.
- **By hand:** 0.28 A on average. The 20 kHz pulses peak at 8 / 9.55 = 0.84 A, just below the limit.
- **Would change our minds:** the voltage sags, the brake closes, or the supply shows its limit light.
- **Load:** hardware. **Priority:** 1, before any warm run.
- **Not with the 10 Ω resistor.** It draws 2.4 A pulses and 0.8 A on average, so it would test the wrong thing.

## Sources

| Source | Used for |
|---|---|
| mayr B.8981.EN, 23/11/2023, pp. 11, 13–26 (project copy) | Ratings, times, ±20 %, pulse limit, wear, mounting, warnings. Maker's specification, high confidence. It says "warm" in the text and "cold" beside the table |
| Same, issue 15/11/2022, pp. 13–19 (project copy) | Same ratings and times, without the ±20 % |
| [mayr B.0181002.EN](https://hvhindustrial.com/pdfs/Mayr-ROBA-switch-24.pdf), 20/09/2022, pp. 1–6 | Module settings, terminals, 70 V, warnings. Maker's specification, on a dealer's site |
| Rigol DHO800 data sheets (project copies) | Input rating, ten divisions, roll mode, four probes. Maker's specification, high confidence |
| [brakes/times](../brakes/times.md), `studies/stopspec/circuits.py` | Coil estimate, 24.3 to 31.9 ms. Our simulation, medium confidence |
| [bench report](../bench/REPORT.md), card B, and [unknowns](../bench/unknowns.md), card B | The question and its limits |

**A measured comparison:** in a smaller brake with a 27 V clamp, the plate let go after 15 ms where the authors' model said 9 ms ([Baek 2026](https://www.mdpi.com/2075-1702/14/12/1392), taken from brakes/times, not reopened). So a click later than our 19 ms would not be a surprise.

## What changed after the review

**All five must-fix points are in:**

1. Stuck module: current rule, 1 A limit for warming, thermal cut-out, constant watch.
2. Longer screens, trigger one division from the left, and "no click seen" counts as a fail.
3. Noise check with the real coil and the disc on foam. A click near "current gone" is "cannot tell".
4. The 24 V input is now measured in three closings.
5. The trained person makes and signs every wiring change.

**Also corrected:** softer first paragraph, screw depth, body wire, tape under the piezo disc, voltage scales, both output terminals suspect, toggle chatter, R₀ and R₁ with the coil off the module, warm-up time, module tolerance, module delay limit, purpose of the fuse, 0.52 and ±1.0 ms, 2.2 J, slow click up to 150 ms, scope and probe ratings.

**Where this page departs from the review, and why:**

- **Coil side down, not up.** The drawings on brake p. 11 show both types fixed at the coil face. On a plate lying on a table, that face points down.
- **The 1 A limit is tried on the brake, not on the 10 Ω resistor.** The review expected 0.27 A from the supply. With a resistor it is about 0.8 A, because nothing smooths the pulses. For the same reason the resistor is now 50 W, not 25 W.
- **Channel 3, not channel 4, watches the input.** Channel 4 stays on the toggle, so the trigger still works.
- **A long screw blocks the plate** (brake p. 23). The review feared for the coil.

## What a second person must check

1. **The 1 A idea:** is 0.84 A of pulse peak close enough to trip a real supply's limit? Does the module start a new 24 V pulse if its input sags?
2. **The thermal cut-out:** choose a part, read its DC rating, and decide where it sits. How much hotter than the body is the winding with a stuck module?
3. **The input rise:** the figure of 1000 µF is an example. Look up the real supply. Is a stop during the opening pulse, with up to 2.2 J, safe for the module?
4. **The body wire to terminal 2:** does it fit the maker's rules for protection class III (brake p. 20) and the scope's own earth?
5. **The resistor sums:** 0.8 A and 19 W assume that the module has no smoothing inside. The sheet does not say.
6. **Voltages at the terminals:** the module's rated insulation voltage is 60 V DC (module p. 6), yet its output reaches about 70 V. Is the cover enough?
7. **The screws and the aluminium grade,** against the brake type actually delivered.
8. **The probe's voltage limit,** in the maker's own guide.
9. **Prices and the Baek paper.** Neither was opened again for this correction.
