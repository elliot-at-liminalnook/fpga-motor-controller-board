# Safety review of the brake holding-torque procedure

2026-12-23. Reviews [brake-torque](brake-torque.md). Reading and hand sums only. Nothing was built or run.

**Conclusion: do not use it yet. The basic idea is good:** no hanging load, no motor, and under 1 J of stored energy. I found no likely way to a serious injury in Part A. But one step pushes the brake past the page's own limits, and a jammed fixture would pass as a good brake. Part B leaves out a wire link, and nothing but the operator stops an overheating coil.

Sources, all the maker's own:

- **[M22]** B.8981.EN, issue 2022-11, `docs/datasheets/rev-e/mayr8981.pdf`. The procedure uses this one.
- **[M23]** B.8981.EN, issue 2023-11, `docs/datasheets/revc/mayr-8981.pdf`. Newer, and already in the project.
- **[SW]** B.0181002.EN, `docs/datasheets/library/mayr_roba-switch-24.pdf`.
- **[LF]** Static brake test leaflet, `docs/datasheets/library/brake_mayr_statictest_en.pdf`.

## Must fix

**1. The slip check goes over the torque limit.** Part A step 5 says "at every row" to add two turns of the nut.

- On the 3.20 N·m row, 2 mm more travel adds 1.7 N (4 N·m brake, soft cord) to 4 N (7 N·m brake, stiff cord).
- That gives 17.7 to 20 N, times 0.2 m = **3.5 to 4.0 N·m**. The page's own stop mark, 1.68 kg, is 3.3 N·m.
- Part C is done "as Part A". There the same check gives **4.2 to 4.65 N·m**, over the maker's 4 (M22 p. 25). It can pull the lining through.
- *Fix:* judge slip on the way up, from the rise since the row before. Never add turns at the top row. Say that Part C has no slip check.
- Confidence: high, it follows from the text and the page's own table.

**2. A jammed fixture passes.** The page says "Much less turn than this is also good." It is not.

- A hub that rubs on the coil bore, a screw head that touches, or a tight bearing also holds 3.2 N·m, with almost no turn. The brake could be dead.
- The drag is measured only *before* the brake is fitted.
- The maker's last fitting step is to turn the shaft and check that the rotor does not grind (M23 p. 24, step 6). He also asks for a release check with power (p. 25, 10.3). The procedure skips both, because Part A has no electricity.
- Linings can also stick after damp storage (M22 p. 13). That too looks like a strong brake.
- *Fix:* before any pass counts, open the brake once with the Part B wiring, lever off, and turn the hub a full turn by its knob. Then measure the drag again. Treat a turn below about 1.5° at 3.20 N·m as "cannot tell". The 1.5° is our mark: a 7 N·m brake should turn 2.3°, but the straight-line rule is itself a guess.
- Confidence: high for the gap, medium for the 1.5°.

**3. A scale that switches itself off can hide the load.** Part A takes minutes per pull.

- Shop listings for 50 kg hanging scales name automatic switch-off after 2 or 3 minutes, and a hold function that freezes the reading. I saw this in search summaries only; the pages refused access. Vendor claim, medium confidence.
- If a scale restarts under load and calls that load zero, the next reading is too low. Example: 1.0 kg lost, then 1.632 kg shown, is 2.63 kg, or **5.2 N·m**. No model's restart behaviour was checked.
- An M6 nut gives no warning by feel. 16 N is nothing to it.
- *Fix:* if the display goes dark, freezes or changes unit, unwind to a slack cord and start the pull again. Before use, test the scale: leave 1 kg on it for 5 minutes, then add 0.6 kg. It must follow. Better, put a second scale of another make in the same line.

**4. Part C has no margin left.** The page says the true value stays at 3.99 N·m.

- That sum allows 1 % between the scales. Step 4 of the preparation accepts 2 %. The worst case is then 4.75 %, and 3.85 × 1.0475 = **4.03 N·m**.
- The stop mark of 1.98 kg is 3.88 N·m as read, and up to 4.07 true.
- From 1.963 to 1.98 kg is about a tenth of a turn. A quarter turn too far adds up to 0.1 N·m.
- *Fix:* best, drop Part C. It cannot settle its question. The rated torque is measured while slipping at 1 m/s, the lever measures the breakaway from standstill (LF p. 2). If it stays: target 3.70 N·m (1.886 kg), stop mark 1.93 kg. Then 1.93 × 9.807 × 0.2 × 1.0475 = 3.97 N·m at worst.

**5. A lever that slips on its hub condemns a good brake.** The two marker lines cover rotor to hub and body to plate. Nothing marks lever to hub.

- If that joint moves, the tip moves, the pull fades and both lines stay whole. The verdict table calls that "Fail".
- Play in the lever bolts also counts as brake turn. Example: 0.2 mm at 15 mm radius is 0.8°, or 2.7 mm at the hook. The decision at 1.15 N·m turns on about that much.
- *Fix:* a third line, lever to hub. Use a tight pin or a clamped square, not bolts in loose holes. Read the ruler also at 0.10 kg, and report the turn from there as well.

**6. Part B: nothing trips if the coil stays at full voltage.**

- If the module fails to drop to 8 V, the coil keeps drawing 2.5 A. That is 60.6 W in a coil listed at 6.7 W holding (M22 p. 15), nine times as much. The maker warns of coil failure from overheating (p. 21).
- 2.5 A is below the 3 A supply limit. A fuse in series with that limit does not blow either. **Only the operator's eyes and the 10 s rule stop it.**
- *Fix:* look at the current before touching the hub. Over 0.5 A after one second means off. Use a spring-return switch held by hand, so letting go removes the power. Name the fuse; [brake-time](brake-time.md) uses 4 A. Say plainly that it protects the wires, not the coil.

**7. Part B: a wire link is missing.** The maker's drawing for slow switch-off shows **two** bridges, 4 to 5 and 7 to 8 (SW p. 3). The page names only 7 to 8.

- Terminal 4 is the control input (SW p. 2). Without the first bridge the brake will probably not open. A beginner then starts changing live wiring.
- *Fix:* list both bridges. Also say why the small switches matter: the factory setting is 0.45 s and 12 V (SW p. 4). At 12 V the coil takes 12² / 9.5 = 15 W, over twice its holding power.

**8. No warning against thread glue.** Someone who sees a marker line break will reach for it. The newer manual forbids it on the rotor screws, because it can reach the lining (M23 p. 23). It suggests screws with a ready-made locking coat.

## Should fix

| # | Problem | Fix |
|---|---|---|
| 1 | The page uses the 2022 manual. The 2023 one corrects the screw numbers on p. 24, bans thread glue and gives limits for the opening pulse | Cite [M23]. Delete the note about the wrong numbering |
| 2 | Shimming is asked for, but not which screws to leave alone. Opening the housing screws is prohibited (M22 p. 19), and springs sit behind them | "Never loosen a screw that came fitted in the brake" |
| 3 | Dust: "damp wipe or suction". The lining is marked H372, and the maker asks for a tested dust-class H vacuum (M22 p. 26). A household one may blow fine dust out | Damp wipe only, unless a class H vacuum is at hand |
| 4 | Supply described as "isolated". Brake and module ask for SELV or PELV, both safe extra-low-voltage types (M22 p. 5, SW p. 3) | Name the type in the parts list |
| 5 | Screw class missing. The maker's parts list says 8.8 (M22 p. 12). Soft stainless screws may not take 1.1 N·m | Add "class 8.8" and a length for each screw |
| 6 | The rotor height, 15.65 ± 0.2 mm, is a design number but not a check. Tightening six screws over a gap bends the rotor | Measure it before tightening. The maker puts it first (p. 24, step 1) |
| 7 | Hub drag adds to the reading and makes the brake look better. No step says to subtract it | Subtract it in the form. Count it only as a loss |
| 8 | The lying scale is not supported. At 2.5 N it sags, and if its body rubs on the table the friction may count | Rest it on a smooth strip, hook towards the lever, body towards the rod |
| 9 | The stop marks in kg hold only for a 200 mm lever. With 250 mm, 1.68 kg is 4.1 N·m | Print the stop marks in N·m with the formula, or forbid other lengths |
| 10 | The ruler stands at the "lever tip", the sum uses 200 mm. A tip at 210 mm reads 5 % too much | Mark a line at 200 mm and read there |
| 11 | "May go on to the joint" reads like approval. Moving the brake can soil or misplace it. The maker wants the function checked after fitting (M22 p. 5) | Add: a pass here does not replace the push test on the joint |
| 12 | Scales often show lb and other units too (listings). 1.632 lb is only 1.45 N·m, and a weak brake would pass | Write the unit in every row. The bottle check at the end catches it, so make that check a condition for "Pass" |
| 13 | In Part B the module can make 70 V if bridge 7 to 8 falls off (SW p. 4) | Check the bridge by meter before each session, cover on |

## Wrong numbers

| Page says | Should be | Why |
|---|---|---|
| Worst-case error 3.75 %, ±0.12 N·m | **4.75 %, ±0.15 N·m**, plus scale B's own error, which nobody has stated | The go condition accepts 2 % between scales, the sum uses 1 % |
| A reading of 3.20 means at least 3.08 N·m, 2.7 times the load | At least **3.05 N·m, 2.6 times** | Same |
| Highest true value 3.32 N·m | 3.35 N·m | Same. Still under the manual's 4, but over the leaflet's 3.2. For a true ceiling of 3.2, pull to 3.05 (1.555 kg) |
| Part C true value 3.99 N·m | 4.03 N·m, or 4.07 at the stop mark | Must fix 4 |
| Bearing drag known to ±0.02 N·m | At best about ±0.04 N·m | One 10 g step is 0.02 N·m. The allowed zero shift of 20 g alone is 0.04 |
| Two turns add 1.5 to 2.3 N | About 1.7 to 4 N | A 7 N·m brake is stiffer: 16 N over 8 mm is 2 N/mm |
| Keep the 3.4° limit if the turn is up to 2.4° | Up to **2.1°** | 2.4 × 1.43 is already 3.4. The ±0.3° reading error was left out |
| Elastic energy 0.04 J | About 0.15 J | The brake's own twist adds ½ × 3.2 × 0.070 rad = 0.11 J. Still harmless |
| "Ask mayr" whether 120 to 180 ms is allowed | The answer is in M23 p. 18: 2 to 3 times the 70 ms opening time, so 140 to 210 ms | 180 is fine, **120 is too short**. Measure the module's real time first |

## Checked and right

- Torque, pull and turn columns of the main table; all rows recomputed.
- Size 80 values: 4 N·m +75 %, 24 V then 8 V, 60.6 and 6.7 W, 0.4 mm feeler, 1.5 mm distance to magnetic metal, 48.5, 40 and 33 mm (M22 pp. 15, 17).
- Screw torques 1.1 N·m for M3 and 2.6 N·m for M4 (M22 p. 16). Wire colours (p. 25). Coil 9.5 Ω.
- The leaflet's 1.25, 1.3, 5° and 1 to 5 s (LF p. 1).
- Module terminals 2, 5, 8 and 10 (SW p. 2).
- The present program does ask for 4.3 N·m over 280 rows (`independent/commercial/studies/benchday/steps.py`, line 77; code reading).
- **Supply back-feeding:** no motor turns, so nothing generates. With bridge 7 to 8 the coil current dies out inside the module.
- **Broken cord:** little energy, a screen and two posts. Enough.

## Not checked

- Whether the module really stays off without bridge 4 to 5. The manual only shows the drawing.
- The restart behaviour of any real scale.
- The fixture's strength and fit. It is not drawn, so items 2 and 5 cannot be closed on paper.
