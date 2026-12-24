# Review of the drafted corrections in CLAIMS.md

**Do not paste CLAIMS.md as it stands. Of its 37 rows, 12 can go in as written, 24 need the wording below (V6 only in part), and one (U1) belongs to [card 5](../guide/apply/win-05.md).** None is dropped, and no old text has changed: I found every quoted sentence in its page, at the line given.

*2026-12-23. Reading and hand sums only. No test, script or simulation was run, and no page was edited. Project numbers are simulation or estimates.*

## The four errors that matter most

1. **C8 brings back a settled mistake.** It says that 2 of 76 robots fell "when one joint did" lose its supply. The switch vote and the third judge say that brake and reset stopped that joint before its supply was cut. So the 2 of 76 is no evidence for a switch per joint ([count](../switch/SECOND.md), [final](../debates/switch-per-FINAL.md)).
2. **C4 blames Revision E's monitor with another board's noise.** The 0.36 A belongs to the moteus x1. The newest estimate for Revision E's own circuit is 0.104 A ([brief](../BRIEF.md), [missed](../MISSED.md)).
3. **Three rows would break a test.** C7, P2 and V5 hold links that start with `../../topics/`. From the target pages these lead nowhere, and `test_documents.py` checks every local link. They must start with `topics/`.
4. **P1 says that "nobody has measured a real drive".** The maker has measured an n1 (CONTROLLERS 161). What nobody has published is the slow noise of a c1.

## Verdicts

"Keep" means: paste the text in CLAIMS.md. "Reword" means: use the text in the next section instead.

| Row | Verdict | Reason |
|---|---|---|
| C1 | Reword | True. But the sentence that follows starts with "That compares it with", and would then point at the wrong thing. The estimate also needs "at gain 40" |
| C2 | Reword | Numbers agree with the thermal review. The draft loses the link to THERMAL. "Keep the rest" must hold: a test needs `14:1` and `PACKAGE.md` here |
| C3 | Reword | True, but it stops at 36 and 32 A. The newer page and its review plan on 31 A ([heat](../followup/drive-heat-again.md)) |
| C4 | Reword | See error 2. The stored files hold 98 such stops for the x1 set and 96 for the n1 set |
| C5 | Keep | I opened ODrive's manual again, through a page summary. It describes both encoders and names no product in that section |
| C6 | Reword | The vote was to *simulate* 45 ms, on lowering jobs, as a stress case. "Test the design at 45 ms" says more than that |
| C7 | Reword | Broken link. The vote also says to cut after *every* reset |
| C8 | Reword | See error 1. The draft also contradicts the bold sentence before it, unless it is marked as an exception |
| P1 | Reword | See error 4 |
| P2 | Reword | Broken link. Its numbers pass the number check in `test_corpus.py`, by reading |
| N1 | Reword | Right: 0.62 ÷ √3 = 0.36 A, in the maker's test code. The next sentence, "Those are at amplifier gain 20", needs a clear subject |
| N2 | Keep | Agrees with two votes ([count](../followup/regen-limit-COUNT.md)). The remark that the encoder review is unfinished is out of date: [it exists](../followup/x1-encoder-age-REVIEW.md) and upholds the claim |
| N3 | Reword | The effect appears only while turning under load. At 50 mA both encoder rows give 104 mA |
| N4 | Reword | "As shipped" is wrong for the c1 figures: the 13 mA limit is for gain 40 without averaging |
| N5 | Keep | Matches the maker's changelog and a 3 of 3 vote |
| N6 | Keep | 3 of 3 votes: MIT except nine ST files. Replace only the sentence "MIT, but the maker no longer develops the board." |
| N7 | Reword | Sums are right: 12 × 0.064² ÷ 2 = 25 mA, and 12 × 0.128² ÷ 2 = 98 mA. They are upper values, because this error may partly cancel the others |
| N8 | Keep | Follows from N2 |
| K1 | Reword | The draft puts two table cells into one |
| K2 | Reword | "Low-ratio actuator" is a guess: the paper does not name the tested unit |
| F1 | Keep | All three rows match `emulator/README.md` |
| F2 | Reword | True, with 3 votes on the finding. Pasted in place, it separates "Then stop the other limbs" from what it follows |
| F3 | Reword | 3 of 3 votes. Join it with F2, because both change the same bullet. Card 17 changes line 102, not this one |
| F4 | Keep | 442 against 410 a second is 7.9% in the stored file |
| F5 | Reword | Two votes ask to say that the 9.4 ms comes from an isolated core at fixed clock speed ([count](../followup/permission-time-COUNT.md)) |
| V1 | Keep, first | 3 of 3 votes for "nothing older than 1.2.1". The pin reports the same version number as 1.2.1, so also record the Git hash |
| V2 | Reword | True. The draft drops the link to PROTECTION and gives no source for 86 ms. `9 to 65 ms` must stay, because a test looks for it |
| V3 | Keep | Agrees with the timer vote ([open](../open/SECOND.md), change 1) |
| V4 | Keep | The maker's written list is confirmed in [revisions](../field/revisions.md) |
| V5 | Reword | Broken link. The 66 to 69 V is in REGEN's table, line 41 |
| V6 | Line 82 keep, line 98 reword | As C7: after every reset |
| U1 | **Leave to card 5** | The card puts nearly the same sentence, with the same numbers, before line 69. Its one extra fact is offered below |
| U2 | Reword | Range agrees with the [fix list](../code-joint/FIXLIST.md), F3. It needs a place, and the result in millimetres |
| U3 | Reword | True. At line 107 it would split "The list has 57 faults" from "All but one play". Put it under the table |
| U4 | Keep | |
| S1 | Keep | The link is right for this page |
| S2 | Reword | "Kind guess" can be misread. 2.06 ÷ 0.6 = 3.4 and 4.47 ÷ 0.6 = 7.5, so "three to eight times" is right |

## Exact words

Links are written for the target page.

### CLAIMS

**C1, line 7.** Replace from "With better settings" up to and including "Neither noise has been measured."

```text
With better settings the two tied, unless the bought drive has more than about 6 to 8 mA of slow current noise per phase. That compares it with a Revision E assumed to have 3 mA ([showdown](topics/SHOWDOWN.md)). Neither noise has been measured. Below 300 Hz the limit is about 5 to 7 mA, and our estimate for a moteus c1 at gain 40 is about 3 to 10 mA. So it could go either way. Fast and slow noise were never tested together, so the real limit is probably lower.
```

**C2, line 74.** Replace the first two sentences after the bold label.

```text
In the expected case an x1 at 8:1 [passes this burst](topics/THERMAL.md) at the delivered 120 A limit. There 8.5:1 clears the drive's heat only. With our own 60 A limit, by hand, 8:1 is cut to about 57 A even in the expected case, and the pessimistic case needs about 8.7:1. So the drive alone needs 9:1 or more.
```

**C3, line 81.** Keep the first two sentences. Replace the last two.

```text
The maker gives the 62 A for its best cooling at 24 V, and does not say whether the motor turns. A comment in its code gives 36 A for a locked motor with a fan, or 32 A with a more cautious setting. By hand, we plan on about 31 A for an x1 that holds still in 40 °C air with our settings. So do not use 62 A for a stalled joint. Nobody has measured it for this load. I did not recheck the S1 and Pro ratings.
```

**C4, line 40.** Add after "all at start-up †".

```text
. In our later joint simulation it stopped 98 of 98 healthy runs with 0.36 A of noise per reading, and 96 of 98 with 0.145 A. The 0.36 A belongs to a moteus x1. We estimate 0.104 A for Revision E's own circuit, and nobody has measured it
```

**C6, line 169.** Replace the second sentence.

```text
We expect the ones we chose to grip in 24 to 32 ms. That is not a guaranteed limit, so measure it. Also simulate a lowering job with 45 ms, as a stress case.
```

**C7, line 171.** Replace the item.

```text
3. **Open the supply branch after every reset, at least 3 ms later,** never before it or together with it. That could damage a drive ([reset stop](topics/RESETSTOP.md)). On a standing robot, let the healthy joints steady it first, then cut. How long to wait is not settled.
```

**C8, line 170.** Add at the end of the item.

```text
**Exception:** on a robot that stands or steps, brake and reset only the bad drive, and leave its neighbours powered at first. In our simulation 22 of 76 stepping robots fell when the whole leg lost its supply early, and 2 of 76 when only the bad joint was stopped ([robot stop](topics/ROBOTSTOP.md)).
```

### PROJECT-EVIDENCE

**P1, line 11.** Add after the last sentence.

```text
Fast and slow noise were never tested together, and nobody has published the slow noise of a real moteus c1.
```

**P2, line 42.** Replace the last sentence of the cell.

```text
Our [later model](topics/THERMAL.md) passes the burst at 8:1 in the expected case, at the delivered 120 A limit. With our own 60 A limit it is cut to about 57 A, by hand
```

### CONTROLLERS

**N1, line 161.** Replace the sentence on the forum figure and the one after it.

```text
Its test code gives 0.36 A per phase for an x1, or 4.5 codes. That is worked out from the sum of the three phases, and no raw data are published. All these figures are at amplifier gain 20.
```

**N3, line 323.** Replace the bullet.

```text
- **The x1 carries another encoder.** Its published drawing shows an MA600, and on paper that angle is fresh. All x1 rows here used the older angle of an AS5047P. So they may be too kind at 12 A while turning.
```

**N4, line 232.** Replace the sentence on c1, VESC and G431.

```text
For VESC and G431 there is no usable figure. For the c1 we have only our own estimate, 14 to 48 mA per reading at gain 40. On motor P that means a miss without averaging, and probably a pass with it.
```

Leave line 111 alone. Its words "the c1 has no figure" mean the maker's figure, and `test_documents.py` needs them.

**N7, line 9.** Replace the sentence on n1 and x1.

```text
At 12 A, moteus n1 stayed under 30 mA even at twice the speed. The x1 did too, but with an encoder it does not carry. With its own chip the error may grow by up to about 25 mA at 96 rad/s and 100 mA at twice that, by hand. It needs a new run.
```

### CALIBRATION

**K1, line 157.** Keep the first two cells. Replace the third.

```text
We found no open recordings. Play can grow: one published robot joint reached about 50 arcmin after long use, against about 5 on average for that actuator type. Its hours and load are not given, so do not apply the factor to our gear. Repeat the play and friction measurements together
```

**K2, line 155.** Add to the third cell.

```text
. A published test at rest with known weights points the same way: 0.164 N·m error from motor current, 0.032 from a joint sensor, with loads up to about 2 N·m
```

### FLEET

**F2 and F3, line 105.** Replace from "At 20 ms" to the end of the bullet.

```text
Then stop the other limbs, and restart gently. Why not 20 ms: in our test a planted 20 ms pause stopped healthy arms whose time-out was also 20 ms. We have not measured how often a real computer pauses that long. With our own firmware patch and its 20 ms permission, the drive lets go first and this hold never starts. **On a leg, do not count this hold as a stop.** When the carrying joint went silent, 3 of 24 simulated robots stayed up with a hip roll, 16 of 24 with a hip pitch and 24 of 24 with a knee.
```

**F5, line 125.** Replace the bullet.

```text
- Computer delays beyond a few tens of µs are not modelled. A published test under heavy load reached 9.4 ms without real-time priority, on a processor core set apart and at fixed clock speed. An older system reached 13.4 ms with priority but without a real-time kernel. Set the priority first, then add the kernel. Several USB adapters sharing one hub are not modelled either.
```

### VETO

**V2, line 28.** Replace the second sentence.

```text
They leave out the time to notice it, which is far longer: about 1 to 3 ms if the drive reports it. A watcher alone took 9 to 65 ms for a slipped angle sensor ([Protection](PROTECTION.md)), and up to 86 ms for a weak wrong voltage ([list](topics/USEIT.md)).
```

**V5, line 82.** Replace the second sentence.

```text
Otherwise a stuck drive's motor energy can push the supply past the drive's limit. Our model gave over 200 V, but it left out the surge diodes on n1, c1 and x1. They lower the peak only while they survive. Another study of ours, with the diodes and a braking drive, still reached 66 to 69 V, above the x1's 54 V ([regen](topics/REGEN.md)).
```

**V6, line 98.** Replace the sentence that starts with "Brake, then reset". Line 82 takes the draft's words.

```text
Brake, then reset, then cut the shared supply, at least 3 ms after every reset. The cut is there for failed power parts. On a standing robot, cut only after the healthy joints have steadied it. How long to wait is not settled.
```

### USEIT

**U1.** Paste nothing from the draft. If card 5 is in, one sentence may follow its paragraph:

```text
A freeze at rest gets shorter, by hand about 8 to 9 mm instead of 13.
```

**U2.** Add after the paragraph that starts with "Both distances are the furthest point of a swing". Put nothing between the table markers: `test_fresh2.py` compares what stands there.

```text
**The 63 mm is probably too long.** Our computer model leaves out the torque needed to slow the arm. By hand the repair takes off 8 to 23 mm, most likely 8 to 15, which leaves about 40 to 55 mm. It needs a new run.
```

**U3.** Leave lines 107 and 113 alone. Add below the closing marker of the fault table.

```text
One of the 17, "output stage ignores off", is not really planted yet, so ignore its result.
```

### CAPSTONE

**S2.** Add a bullet under "What this does not show".

```text
- **Current noise was a favourable guess, 0.6 code on every drive.** The maker's figures for the n1 and x1 are about three to eight times larger. Run the test of pressing by motor current, and the false-stop count, again with them.
```

## Tests that read these pages

Read, not run. With the words above I expect none to fail.

| Test | What it needs |
|---|---|
| `test_documents.py` | Working local links; `14:1` and `PACKAGE.md` in CLAIMS and PROJECT-EVIDENCE; `9 to 65 ms` in VETO and CAPSTONE; CONTROLLERS line 111 |
| `test_corpus.py` | Every longer number in PROJECT-EVIDENCE known to the project's records. The new 120 is known |
| `test_faceoff.py`, `test_ripple.py` | CONTROLLERS tables unchanged. So do not rename the rows "moteus" and "moteus, angle not late" by hand: the report program writes them |
| `test_fresh2.py` | USEIT tables between markers, "57 faults", "56 play" and the 109 and 102 mm sentence |
| `test_claims.py`, `test_market.py`, `test_schematics.py`, `test_characterize.py`, `test_fleet_need.py`, `test_capstone.py` | Phrases and table rows that no row here touches |

## What this review does not cover

- I did not look for errors that CLAIMS.md missed, and did not recheck its list of claims that still stand.
- Library only, not reopened at the outside source: the two arXiv papers (K1, K2), the maker's 62 A post (C3), the Linux delay papers (F5), the old crash code (V1) and ST's licence terms (N6).
- The 0.104 A in C4 comes from the brief and the list of missed points. I did not redo that sum.
