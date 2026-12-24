# Safety review of the brake-time procedure

**Verdict: do not use it yet. Five things must change first.** The basic idea is sound: the brake is alone, nothing hangs, nothing turns, and losing power closes it. But one failed part can overheat the coil without tripping any protection, and the screen settings can hide exactly the slow closings the test looks for.

2026-12-23. Reviews [brake-time](brake-time.md). Reading and hand sums only: nothing was built, run or measured. This is not a safety certificate.

Page numbers: **module** = mayr B.0181002.EN, 20/09/2022. **Brake** = mayr B.8981.EN, 23/11/2023 unless noted. **Scope** = Rigol DHO800 data sheets (project copies).

## Must fix

### 1. A stuck module cooks the coil, and no protection reacts

- **Failure:** the module stays at 24 V instead of dropping to 8 V. The maker warns that such devices "cannot be guaranteed fail-safe" (module p. 1).
- **By hand:** 24 V / 9.55 Ω = **2.51 A**. The power is 24 × 2.51 = **60 W** in a coil rated for 6.7 W (brake p. 15).
- **Nothing trips.** 2.51 A is below the 3 A limit and below the 4 A fuse. The stop rule "supply reaches its current limit" never comes true.
- **How fast:** 0.52 kg of mostly steel, at about 480 J/(kg·K), stores 250 J/K. 60 W / 250 J/K = 0.24 K/s, so about **70 K in the 5 minutes between two readings**, ignoring cooling. The winding is hotter than the body. Its insulation class is 155 °C (brake p. 13).
- **Fix:**
  1. Once the brake is open for the warm-up, turn the supply limit down to **1 A**. Normal holding needs only about 6.7 W / 24 V = 0.28 A from the supply. A stuck module could then put at most 1² × 9.55 = 9.6 W into a cold coil. Turn it back to 3 A before the ten cycles.
  2. New stop rule: supply current above 0.5 A for more than 1 s after an opening means output off.
  3. Fit a thermal cut-out on the brake body, in the supply lead. Choose it from a data sheet.
  4. "Stay in the room" becomes "stay at the bench and watch the current".
  5. First check with the 10 Ω resistor that 8 V holds steadily at the 1 A limit. The limit is our proposal and is untested.

### 2. The slow closings can fall off the screen

- Step 10 uses 5 ms per division, triggered by the toggle. On a ten-division screen with the trigger in the middle, only **25 ms** after the toggle is visible. The page sets no trigger position.
- The module's own delay comes first and is unknown. With a 5 ms delay, any click later than 20 ms is invisible.
- The fail mark is 28 ms. **So a failing brake shows no click, and a careful beginner may drop that trace or pick an earlier wiggle.**
- Openings have the same fault: 20 ms per division shows 100 ms, but the fail mark is 140 ms.
- The slow circuit too: the module sheet says 6 to 10 times slower (p. 2). 6 × 15 = 90 ms and 10 × 15 = 150 ms to the click.
- **Fix:** put the trigger one division from the left. Fast closing: 10 ms per division. Opening and slow closing: 50 ms per division. Add the rule: "no click on the screen counts as a **fail** until a longer recording shows it".

### 3. The noise check cannot find the noise that matters

- Step 5 looks for false spikes with a resistor in place of the coil. A resistor has almost no 70 V kick. The coil does.
- The coil voltage jumps twice: at switch-off, and again when the current runs out. The page puts the second jump at **5 to 15 ms**. The expected click is at **15 to 23 ms**.
- So an electrical spike can look like a good, fast click. The page doubts only clicks under 14 ms.
- **Fix:** add a control with the real brake. Lift the piezo disc off the brake, lay it on foam beside it with the same wires, and record five closings. Channel 3 must stay quiet. Then tape it back.
- Mark on every trace where the coil voltage collapses. A "click" within 1 ms of that point is "cannot tell".

### 4. One stop rule cannot be seen

- "The 24 V input rises above 26.4 V at switch-off" is the right worry: a brake coil can push energy back into the supply.
- **No channel watches the input.** Channel 4 is on terminal 4, which the open toggle cuts off from the 24 V at that very moment.
- **By hand, worst case:** if all 0.25 J went into a supply with 1000 µF at its output, V = √(24² + 2 × 0.25 / 0.001) = **33 V**. The module allows 28.8 V (24 V + 20 %, p. 3). The maker says no outside parts are needed (p. 2), so this is probably harmless, but he does not say where the energy goes.
- **Fix:** for the first three closings, put channel 4 on **terminal 6** and trigger on the coil voltage. Go on only if the input stays under 26.4 V. Then move channel 4 back.

### 5. The trained person leaves too early

- The page asks for a check "before the first power-up". The wiring then changes four more times: brake connected (step 6), bridge in (13), bridge out (15), bridge in (20).
- The brake maker says only trained personnel should **carry out** the connection (brake p. 25). The module maker allows only professionals and specialists to **work on** the device (module p. 1).
- **Fix:** the trained person makes or checks every change, and signs a line for each one. A beginner may read the scope and fill in the table.

## Should fix

1. **Screw depth.** On the version fixed from the coil side, size 80 has M4 threads with a **maximum depth of 8 mm** (brake p. 17, warning on p. 24). A longer screw may reach the coil. Give the length: plate thickness plus at most 8 mm. Torque 2.6 N·m (p. 16).
2. **Say which side is up.** With a loose rotor, gravity decides what the plate hits first. Coil side up: the rotor rests on the flange and the plate lands on it. Coil side down: the rotor lies on the plate and both must be lifted. That can shift the click. This is our reading of the drawing on p. 11. Choose coil side up, and never mix the two.
3. **Bond the brake body.** The module maker asks for a good earth connection on the brake's metal body (module p. 6). The page leaves it floating. Join it to terminal 2 at one point.
4. **Insulate the piezo disc.** Its metal back would touch the brake body. Put thin tape between them, or the body becomes part of the signal wiring by accident.
5. **Set the voltage scales.** The page gives none. Channels 1 and 2 need about −50 to +100 V on the screen. A clipped channel gives a wrong coil voltage that looks normal.
6. **"Terminal 10 reaches 94 V" is a guess.** The module sheet shows no inner circuit. Terminal 9 could instead swing to 24 − 70 = −46 V. Write "either output terminal may leave the 0 to 24 V range". Keep the cover.
7. **Toggle bounce.** A mechanical switch can chatter for some milliseconds. The module needs 100 ms between uses (p. 4). Zoom in on channel 4 in part A. If it bounces, change the switch. Discard a trace for bounce only by a rule written beforehand.
8. **Take the coil off the module to measure R₁.** The page measures it with the module still across it. Say the same for R₀.
9. **The coil temperature is rough.** One 0.1 Ω step is 0.1 / 9.55 / 0.0039 = 2.7 K. Use the same meter and leads both times, and quote about ±5 K.
10. **Say how long warming takes.** 250 J/K × 5.6 K/W = 1400 s, or 23 minutes. The "under 1 K in 10 minutes" rule then needs **about an hour**, twice. A person who does not expect this will walk away.
11. **What if 8 V cannot be reached?** The module's own tolerance is ±20 %, so 6.4 to 9.6 V (p. 3). A supply change of ±10 % cannot always bring it inside 7.2 to 8.8 V. Add: "still outside, stop and ask the maker".
12. **Soften the first paragraph.** A click within 23 ms does not make "24 to 32 ms stand". It fails to contradict it. The step from click to grip is still assumed, and one brake is not the type.
13. **Judge the module's delay too.** It adds directly to the fall. The [relay page](../stopboards/relay.md) says over 5 ms would change our minds. Put that limit in the pass table.
14. **The 4 A fuse cannot blow while the 3 A limit works.** Say that it only covers a failed supply or a wrong setting.

## Wrong numbers

| Place | It says | Should be |
|---|---|---|
| Uncertainty table | 0.53 ms, doubled ±1.1 ms | √(0.5² + 0.05² + 0.1² + 0.02² + 0.1²) = **0.52**, doubled **±1.0 ms**. The verdicts do not change |
| Make it safe, step 2 | The coil's 0.25 J | True at 8 V. Stopped during the 24 V pulse: ½ × 0.71 × 2.51² = **2.2 J**. The 10 s wait still covers it |
| Expected slow click | 48 to 72 ms | That is the brake table with ±20 %. The module sheet's 6 to 10 times allows **90 to 150 ms**. Show both |
| Parts table | Scope input rating unverified | CAT I 300 Vrms, 400 V peak (scope data sheet, PDF p. 10). It also forbids transient overvoltage |
| Parts table | Number of probes unverified | Four PVP3150 with the DHO804 (long data sheet, PDF p. 8). We did not find the probe's own voltage limit |

## Checked and right

- **Terminals:** 2 and 3 minus, 4 control, 5 to 7 plus, 8 and 9 output plus, 10 output minus (module p. 2). The toggle and fuse match the left drawing (p. 3).
- **Factory settings:** 0.45 s and 12 V (module p. 4, seen in the drawing). 12² / 9.55 = 15 W.
- **Opening pulse:** 140 to 210 ms (brake p. 18). Too short or too long is listed misuse (p. 19). Rejecting 0.45 s is right.
- **Average heating in the warm cycles:** (60.6 × 0.15 + 6.7 × 54.85) / 60 = 6.3 W, below 6.7 W.
- **Hand sums:** 19, 18, 60, 46, 70 and 78 ms all repeat. So does the 26 % for ten good closings.
- **All probe clips on terminal 2,** and the check that supply plus is not earthed.
- **Red plus, black minus** (brake p. 25). 90 dB(A) (p. 14). No air or brush cleaning (p. 26).

## Not checked

- The drawing inside the module, its input threshold and its delay. The maker publishes none of them in this sheet.
- Trigger position and number of screen divisions of the DHO804. Ten divisions with a centred trigger is our assumption.
- Prices, and the paper by Baek quoted at the end of the procedure.

## Experiment card

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

- **Question:** does the 1 A warm-up limit protect the coil without disturbing the 8 V?
- **Why:** it is the fix for must-fix 1, and it is only a hand sum.
- **Method:** module and 10 Ω resistor, no brake. Open at 3 A, turn the limit to 1 A, and record the average output and supply current for 10 minutes.
- **By hand:** 8 V, 0.8 A in the resistor, about 0.27 A from the supply.
- **Would change our minds:** the voltage sags or pulses, or the supply trips.
- **Load:** hardware. **Priority:** 1, before any warm run.
