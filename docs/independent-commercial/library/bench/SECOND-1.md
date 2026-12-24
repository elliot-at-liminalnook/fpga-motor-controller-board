# Second look 1 of 3: the sources mostly say what the bench report says, with five corrections

2026-12-23. Lens: source. I opened the cited files, code lines and pages again. Nothing was run, bought or measured. Sums are by hand. I had not read the other second looks.

**Uphold the safety changes:** brake test limit, one stop action for power and coil, series diode, brake timed early, honest relay row. **Correct five points:**

1. The forum thread **does** name the motor. It is our M8325s, on an ODrive S1.
2. "4 N·m" must mean torque delivered, not torque ordered. mayr's own leaflet gives a lower figure, 3.2 N·m.
3. The 28 V clamp is our choice. No source gives it, and a diode already protects the supply.
4. The drive burns returned energy at 24 V only if a setting is changed.
5. The reset-wire "contradiction" with RECOMMENDATION is not one.

## Verdicts

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

| No. | Change | Verdict | My evidence |
|---|---|---|---|
| 1 | Correct BENCHDAY: the arm is raised to 70 degrees before step 7 | **Uphold** | `steps.py` lines 5, 67–72, 80, 100–102; BENCHDAY 30 against 37 |
| 2 | Limit the brake test to 4 N·m | **Uphold with correction** | mayr B.8981.EN pp. 15, 25; mayr static-test leaflet p. 1; `steps.py` 77 |
| 3 | One stop action opens motor power and brake coil | **Uphold** | `steps.py` 94; `hardware.py` 8, 48, 56 |
| 4 | Time a real brake before the stop boards; switch the coil on the direct-current side | **Uphold** | mayr p. 18, table for size 80; travel table recalculated |
| 5 | The simulated "plain relay" had no contact delay; rerun it with 10 ms | **Uphold** | `layers.py` 22; `boards.py` 68, 87, 106–108; `data.py` 40, 42 |
| 6 | Measure the winding without the drive, first | **Uphold with correction** | Forum posts 1, 4, 8; ODrive motor page; moteus author's test |
| 7 | Plan for 57 to 165 W returned, not 52 W | **Uphold with correction** | `steps.py` 71–72; recalculated; moteus `bldc_servo_control.h` 1432 on |
| 8a | Series diode in the bench supply lead | **Uphold** | EX354 manual, printed pp. 2, 8, 9; moteus `electrical-setup.md` 110; MEASURE safety step 4 |
| 8b | Bench clamp near 28 V | **Uphold with correction** | Same sources give a limit, not a setting |
| 8c | State a supply current limit for each step | **Uphold** | `steps.py` 94 says only "24 V with a fuse" |
| 9 | Do not let a 7 % torque gap alone overturn the advice | **Uphold with correction** | Lee 2019 IV-B; Urs 2022 |
| 10 | Judge gear friction with lever and scale | **Uphold** | `data.py` 22, recalculated; REV page |
| Table | RECOMMENDATION 13, reset wire | **Not upheld** | VIRTUALJOINT, "Which layers earn their place" |
| Table | Other seven rows | **Uphold** | Lines read; MEASURE is in the parent folder |
| Card E | Bare c1 shows whether reset ends the output | **Uphold with correction** | The c1 cannot clear an x1 |

## Details

**1. Raised arm.** 17.28 × (1 − cos 70°) = 11.4 J. With 0.308 kg·m² that is 8.6 rad/s, or 3.4 m/s at 0.4 m. With 0.83 kg·m² it is 2.1 m/s. Both ends hold. The program states the danger correctly; only the page is wrong. The program lists ten steps, the page eight.

**2. Brake test.** The manual says to push slowly up to the lower tolerance limit (p. 25). The tolerance is only upward, +75 %, so that limit is 4 N·m (p. 15).
- *Delivered, not ordered:* the program orders 4.3 because warm magnets give about 5 % less. With cold magnets the brake then gets the full 4.3. Order less, by the uncertainty in torque per ampere.
- *Warm brake:* 3.6 N·m holds for over 60 to 80 °C only. Over 80 to 100 °C it is 3.2.
- *Lower figure from the same maker:* the leaflet that p. 25 points to asks for a lowest brake torque of 1.25 × the test torque. That gives 4 ÷ 1.25 = 3.2 N·m cool and 2.9 at 60 to 80 °C. It also suggests holding for 1 to 5 s. The program ramps in 0.28 s and holds 25 ms.
- *My reading:* 4 N·m is allowed for a rare commissioning test. Repeated tests should follow the leaflet. A 3.2 N·m push cannot prove BENCHDAY's 3.6 N·m pass mark, so the page must say which test it means. The brakes area's panel ([SECOND](../brakes/SECOND.md)) also kept 4 N·m.

Leaflet: `docs/datasheets/library/brake_mayr_statictest_en.pdf`, 04/26/2022, p. 1. Confidence: high.

**3. Stop action.** The coil has its own switch. In `hardware.py` the computer throws it, so a frozen computer leaves the coil on. That makes card D's "computer frozen" case the important one.

**4. Brake time.** Size 80: 20 ms and 90 ms to 90 % torque; torque starts at 15 and 60 ms. The page calls these mean values for a cold brake at nominal air gap. I recalculated all ten entries of the travel table and they agree within 1 mm. The 60 N·m assumes a brake at its nominal 4 N·m and the full load torque all the way. Page 19 adds that the times need the right protection circuit and exclude the delay of the control parts. The project copy is dated 15/11/2022. I did not establish whether a newer one exists.

**5. Relay.** The row removes the boards' rules but keeps the health timer, 0.17 to 0.29 ms, and the brake time of 24.28 to 31.85 ms. No contact time appears. Ten milliseconds more, from 28 to 38 ms at 6 rad/s, is 203 − 159 = 44 mm.

**6. Winding.**
- *Forum:* post 8 holds 0.0320 Ω and 14.3 µH. Post 1 says the writer bought the M8325s kit with an S1. Post 4, by another member, says the same. The file's 20 pole pairs and 0.0827 N·m/A match that motor. "The post names no motor" is true of post 8 only and misleads.
- *Confidence rises* from low to medium that one real M8325s read 32 mΩ on its drive. It stays one unit. Cable, temperature and what the drive includes are not stated.
- *Maker:* 24 mΩ and 9.9 µH, phase to neutral. No temperature is given on the page, so BENCHDAY's "at 25 C" is an assumption.
- *moteus test:* 18 % and 53 % are there, for the 2025-03 version. It used five other motors on r4.11, n1 and c1. **No x1 and no M8325s was tested.** The pair left out, c1 with the 15 mΩ motor, was about 55 % off. That is the motor closest to ours in resistance.
- *Card A:* 5 A through two leads gives 5 × 2 × 24 mΩ = 240 mV, or 320 mV at 32 mΩ. Correct.

**7. Returned power.** Peak speed 6.25 rad/s is right. The turning mass alone returns 206.6 × 0.308 = 64 W or 206.6 × 0.833 = 172 W. Gravity takes about 7 W there, which leaves 57 and 165 W.
- *Correction:* 165 W needs an arm of 0.83 kg·m², which nobody has chosen. The 59 to 64 A belongs to that arm only. It is a close call, not a failure, because the motor's own heating and gear friction also take power.
- *Correction:* the voltage-triggered burning starts near `servo.max_voltage`. Our settings have 47.8 V (`data.py` 34), far above a 24 V bench. For the bench, lower that setting or set `servo.max_regen_power_W` near 0, as the maker advises for a supply that cannot absorb energy. Neither is in BENCHDAY.

**8. Supply.** The manual covers the EX354D and EX354Tv: up to 40 V from outside (printed pp. 2, 8), and it cannot sink current (printed p. 9). The moteus guide calls an inexpensive lab supply "the most dangerous". The diode follows from both. 28 V is a sensible untested step above 24 V, not a maker's figure. With the diode fitted it limits the voltage at the drive; it is not needed to save the supply.

**9. Torque per ampere.** Lee: 0.141 against 0.137, 3 %. Urs: 0.105 ± 0.002 against 0.094 ± 0.002, 12 %. Both compare torque per ampere with **voltage per speed**. Both papers suggest an imperfect wave shape as a cause. Our kit compares the drive with a torque flange, so these gaps do not carry over directly. They justify a second method, not a new limit. BENCHDAY already requires the weighed arm to agree and a second drive to be tried.

**10. Gear.** Friction at 17.28 N·m is 0.609 + 0.119 × 17.28 = 2.66 N·m at the joint. Raising minus lowering is 2 × 2.66 ÷ 15 = 0.355 N·m, or 362 g at 0.1 m. The inputs are our estimates. The REV page lists breaking loads only.

**Reset wire.** RECOMMENDATION asks for another drive if reset does not stop a **frozen** drive. The "0 of 66" row removes reset while the drive's own watchdog still works, on three machines of which two stood still. The same page shows what reset does when another part is broken too: the motor lets go after 3.8 ms with it, 30 ms without. Keep the advice.

**Card E.** The c1 and x1 share the reset wiring in the design files. A sold board is unproven. A good c1 result does not clear the x1; repeat the card on the x1 that will be used.

## Limits of this check

- Web pages for the forum, the ODrive page, the moteus author's test, REV and the patent came through a page reader. The mayr, EX354, Lee and Urs files were read as text.
- The moteus author's test was read at the mirror address the report cites, not at an original address.
- I did not check the "little heat margin" in the BENCHDAY 62 row, only its sum. Nor did I check "the cash plan does not test our intended parts", "219 of 432" or the reaction-time source.
