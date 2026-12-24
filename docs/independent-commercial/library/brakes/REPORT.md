# Brakes: the chosen brake is strong enough, but only a hard push proves it, and nobody guarantees its speed

2026-12-23. Corrected after a [citation audit](../audit/brakes.md) and a [second review](SECOND.md). Reading and hand sums only: nothing was built or measured.

**The answer**

- **Keep the friction brake on the motor side.** Dry and cool, it holds 3.5 times our load.
- **Raise the start test to 1.3 times the load,** counted at the brake, and repeat it about every 8 hours or shift. Coil current cannot show lost friction.
- **24 to 32 ms stays our estimate, not a limit.** 45 ms is a stress case.
- **No argument for a custom drive.**

*Grip time* runs from coil off to 90 % torque. Where [times](times.md), [torque](torque.md), [detect](detect.md) or [places](places.md) differ, use this page.

## What it changes in our design

All six survived the second review, reworded.

1. **Push test:** 1.5 N·m *net on the brake*, arm hanging, raised slowly, held 1 to 5 s, with an angle limit and nobody near (finding 1).
2. **Slip limit:** measure how far a healthy brake turns before changing our 3.4° (finding 2).
3. **45 ms:** also simulate it on *lowering* jobs, as a stress case. Not urgent (finding 3).
4. **Grease:** no path from gear to brake. Shield without contact, and keep the push test (finding 5).
5. **Planned stop:** the drive stops the arm first, if the risk assessment allows it. Faults brake at once. A second brake never waits (finding 6).
6. **Brake check before the reset:** study only (finding 8).

## Findings

**1. Test with 1.3 times the load, at the latest after 8 hours or a shift.**
- *Value:* 1.3 × 17.3 / 15 = 1.5 N·m at the brake, about 18 A peak with the arm hanging. Two brakes: each alone against 1.0 times the load.
- *Trap:* pushing a level arm up, the brake feels only 1.5 − 1.15 = 0.35 N·m. A nearly dead brake passes.
- *Limit:* torque is inferred from current. The data sheet says 0.083 N·m/A. At 0.0755, the lowest our bench plan accepts (our estimate, `topics/BENCHDAY.md`), the push is only 1.18 times the load.
- *Source:* [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334) p. 9, items 2.1 to 2.3 (German accident insurers, vertical axes). mayr's [test leaflet](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf) p. 1 cites them: one source, not two.
- *Type:* safety guidance, our estimate. *Confidence:* high for the text.
- *Affects:* `topics/STOPBOARD.md`.

**2. Our slip limit may reject good brakes.**
- *Value:* our handover (passing the load from drive to brake) allows 3.4° at the motor. mayr allows 5° for friction to build up, plus play and twist.
- *Limit:* mayr means a brake test. If the angle grows evenly, our load needs 1.4°. After a false alarm the drive holds on.
- *Source:* leaflet p. 1. `studies/holdarm/hold.py` line 25.
- *Type:* maker's specification, code reading. *Confidence:* high for both limits, low for the effect.
- *Affects:* `hold.py`, `topics/BENCHDAY.md` step 4.

**3. The maker's 20 ms is a mean. No source gives an upper limit for our circuit.**
- *Value:* size 80, DC side: 20 ms, typically ±20 %, coil peaks below 1200 V. Our 68 V clamp adds about 5 ms by hand.
- *Why 45 ms:* mayr's 70 V spark unit is 2 to 4 times faster than a diode (no brake size given). For size 80 he prints 90 ms for *AC-side switching*, which we take as the diode time: 90 / 2 = 45 ms. His p. 21 gives a diode about 6 to 10 times 20 ms: 30 to 100 ms with the unit. So 45 ms is **our choice**.
- *Source:* mayr [B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf) (2023-11) pp. 18, 21. [DC modules](https://hvhindustrial.com/pdfs/Mayr-DC-voltage-modules.pdf) p. 11.
- *Type:* maker's specification, our estimate. *Confidence:* high for his values, medium for ours.
- *Affects:* `joint/outside/brake.py`.

**4. By hand, our held load drops 16 mm in 32 ms and 32 mm in 45 ms.**
- *Conditions:* from rest, hand at 0.4 m, 60 N·m brake, 0.308 kg·m², rigid gear, no friction. Angle = 39.5 × t².
- *Limit:* play, reaction time and starting speed add to this.
- *Source:* [review](REVIEW.md) B, recalculated. *Type:* estimate. *Confidence:* medium.
- *Affects:* `topics/NEEDS.md` line 55. Its 32 and 42 mm are right for its 30 N·m brake.

**5. Holding torque is ample when dry, and gone with oil.**
- *Value:* 4 N·m is "very likely", not guaranteed. Heat takes 10, 20 or 30 % above 60, 80 or 100 °C. The arm slips below 29 % of 4 N·m. With oil, grease or water the torque is lost.
- *Source:* B.8981.EN pp. 13, 15, 19. [Monitor manual](https://www.mayr.com/produkte/dokumentationen/elektrische-komponenten/roba-brake-checker/b.0286002.en.pdf) p. 2: coil monitoring cannot judge torque.
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* gear housing.

**6. A passed push does not prove a short stop.**
- *Value:* a brake weakened to 1.5 N·m passes. By hand it then needs 0.49 to 0.75 m from 6 rad/s, with and without gear friction. mayr allows 200 J per stop, 1000 times up to 2500 rpm, and rules out regular stopping. Ours uses about 8 J.
- *Source:* B.8981.EN pp. 16, 19. DGUV p. 3 (only a *slightly* longer stop) and item 1.6 (drive first, if the risk assessment permits). [Sum](SECOND-2.md).
- *Type:* maker's specification, guidance, estimate. *Confidence:* high for the texts.
- *Affects:* `topics/STOPBOARD.md` rule 3.

**7. We found no 2.5 to 5 N·m brake with a guaranteed grip time of 25 ms or less.**
- *Value:* Kendrion's 20 ms (2.5 N·m) and 25 ms (5 N·m) are maxima, but end when the brake has *closed mechanically*. The later time for the torque has no published value.
- *Source:* [High Torque manual](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Operating_instructions-high_torque_line-BA_86_611..P00.pdf) pp. 45, 46, 48 (DC side, varistor).
- *Type:* maker's specification. *Confidence:* high for Kendrion, medium overall.
- *Affects:* `RECOMMENDATION.md`.

**8. Universal Robots checks the brake even after an emergency stop.**
- *Value:* if a brake did not engage, the motors stay on and hold the arm. Our handover does this for planned stops only.
- *Source:* [UR service page](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-serv-man/UR20/serv-man-safe-brake.htm).
- *Type:* maker's instruction. *Confidence:* high for the behaviour.
- *Affects:* `topics/HOLDARM.md`.

**9. Brakes normally sit on the motor side. One maker adds one after the gear.**
- *Value:* Kassow's patent adds a toothed output brake, because a torn gear frees the arm. An output friction brake weighs 5 times more for half the torque.
- *Source:* [US 11,850,736](https://patents.google.com/patent/US11850736B2/en), description. mayr [B.8980.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-classic/b.8980.en_23-11-2023.pdf) p. 15.
- *Type:* patent, maker's specification. *Confidence:* high for the principle, unverified for sold robots.
- *Affects:* nothing. Our second gear is our own idea.

## Corrections our pages need

| File and line | It says | Better |
|---|---|---|
| `topics/STOPBOARD.md` 255 | Test at 17.3 N·m or more | 1.5 N·m net on the brake (22.5 at the joint), arm hanging |
| `topics/STOPBOARD.md`, "Test at every start" | No interval for the brake test. Line 355 is about supply faults | Add: after about 8 hours or a shift, in a safe pose |
| `topics/STOPBOARD.md` 186, `ARCHITECTURE.md` 93 | 20 ms needs up to 1,200 V | 1200 V is mayr's upper limit, not a need |
| `RECOMMENDATION.md` 113 | Buy a fast brake | Fit the clamp and measure the grip time |
| `PROTECTION.md` 198 | A counterweight helps if a coupling breaks | Our model: it holds 287 of 300 slipping gears, 28 of 300 broken couplings |
| `topics/NEEDS.md` 55 | 42 mm at 32 ms | Add: 16 mm with our 60 N·m brake |

## What remains unknown

- A measured grip curve for a brake this size (thin search).
- How friction grows with angle.
- Torque left after grease or months of holding.

Open proposals with one vote are in [SECOND](SECOND.md).

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A. How fast does it grip?** | Bench, no arm: 3 brakes, 30 stops each, diode, 68 V, 200 V | 90, 25, 22 ms | Any stop over 32 ms at 68 V | Hardware, 1 |
| **B. How far does a good brake turn?** Sets our slip limit | Bench: push to 1.15 and 1.5 N·m | 1.4° to 5°: our files disagree | Always under 2°: keep 3.4° | Hardware, 1 |
| **C. What does 45 ms do?** 90 to 108 ms already stopped 16 of 16 | Virtual joint, lowering, 25, 32, 45 ms | Longer, no falls | New falls at 45 ms | Heavy, 3 |
| **D. Does the push find weak brakes?** | Simulate 30, 45, 100 % torque | Only 30 % fails | Today's handover finds it too | Light, 1 |
| **E. Does the REV gear jam or spin free?** Decides the second holder | Twist to failure behind a shield, 3 samples | Mostly spins free | All still hold 34.6 N·m | Hardware, before anybody stands below |

## Changes that fell

- **Bench push of at most 3.2 N·m.** mayr's manual p. 25 allows a slow push to the lower torque limit, which we read as 4 N·m.
- **"HOLDARM's tables are empty."** They are filled now.
- **45 ms as a first job.** A brake of 90 to 108 ms was already simulated (`topics/VIRTUALJOINT.md`).

## Corrected after the citation audit

All ten audit corrections were checked at the source and applied, two with small changes (Franka wording, Beckhoff pages).

- **Franka patent:** the brake sits around the motor's rotor, on its drive or output side. The patent does not say which side of the gear.
- **90 ms** is mayr's AC-side value, not a printed diode time.
- **0.0755 N·m/A** is now marked as our estimate.
- **Pointers:** stale HOLDARM and BENCHDAY rows removed. STOPBOARD 355 is about another test.
- **SOURCES:** Kbee, Kendrion PM, Beckhoff and SEW rows corrected. The audit's Beckhoff pages were one too low in our PDF.
- **Links:** those to B.8981.EN, B.8980.EN and the brochure now go to mayr's own files.
- **Withdrawn earlier:** Kendrion's times as a "stronger promise", the hoist patent as support for 3.4°, drops of 42 and 83 mm for our brake.
- **Confidential sources:** a text search of this folder and of the makers' PDFs behind it found none, so nothing was deleted.
