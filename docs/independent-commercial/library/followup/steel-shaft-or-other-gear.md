# Keep the $100 REV kit for the first joint, but fit a short, close-fitting bar of certified strong steel

Written 2026-12-23 from reading and hand arithmetic, and corrected the same day after a review. Nothing was built or measured. Our joint loads are simulation or estimates.

## The answer

**First bench joint: the REV kit at 15:1, with its output shaft replaced by a half-inch hexagon bar of 1144 stress-relieved steel.** Ask for a certificate showing 100 ksi (690 MPa) yield. Keep at most 40 mm of it free. We found no other gear that meets the ratio, torque, mass and price limits with a published shock rating.

**A short steel bar does not by itself keep us under the 65 mrad stop rule.** The bar may be sold 0.1 mm undersize, which alone allows about 28 mrad of free turning. Measure the bar, shim it if it is loose, and zero the two angle sensors in the middle of the play.

**"Steel" alone is not enough.** Common 1018 bar and soft (annealed) 4140 bar start to yield below our 105 N·m brake shock. They would not twist through at once, but each hard stop could leave a small lasting twist.

**If the kit wears or rattles, the rated gear to ask for is the Neugart PLE080, at 15:1 or 12:1.** Our worst hand figure is 130 N·m at 15:1. The gear allows 176 as a maximum and 220 as an emergency stop. It weighs 2.6–2.7 kg, which a fixed bench can carry. The smaller PLE060 fails our own sum.

**The steel bar does not fix play inside the gear, the small input key, or the missing life rating.** One user reported about 15° of play after about an hour near 75 N·m. This choice is for a guarded bench, not for a leg.

**Words.** *Yield*: the stress where metal stays bent. *Play*: free movement before parts touch. *mrad*: a thousandth of a radian, 0.057°. *Key*: the small bar that stops a hub turning on its shaft. *Emergency-stop torque*: a peak the maker allows only a limited number of times.

## The candidates

"Shock" is 4 N·m × 1.75 × ratio, the strongest brake the maker allows. "Worst peak" is from sum 2: a falling load, no friction.

| Gear | Shock | Worst peak | Maker's figure for a peak | Play | Mass | Price | Verdict |
|---|---:|---:|---|---|---:|---|---|
| **REV kit 15:1, steel bar** | 105 N·m | 128 | Still load only: socket breaks at 250, 5:1 stage at 240 | 35 mrad new, one user, different stages | about 0.6 kg | $100 plus bar | **First choice, bench only** |
| WCP PlanetaryX 15:1, steel bar | 105 | about 128 | Still load only: socket held 320, 5:1 stage failed at 310 | not found | not found | not read | Equal idea; 8 mm coupler is a separate kit |
| **Neugart PLE080 15:1** | 105 | under 130 | 176 maximum, 220 emergency | under 2.6 mrad | 2.6–2.7 kg | by quote | **Passes. Rated fallback for a bench** |
| **Neugart PLE080 12:1** | 84 | under 121 | 192 maximum, 240 emergency | under 2.6 mrad | 2.6–2.7 kg | by quote | **Passes; more motor heat than 15:1** |
| Neugart PLE060 12:1 | 84 | 109 | 65 maximum, 88 emergency | under 3.5 mrad | 1.0–1.1 kg | by quote | Fails, unless the brake gives 5.6 N·m or less |
| Neugart PLE060 15:1 | 105 | about 120 | 70 maximum, 88 emergency | under 3.5 mrad | 1.0–1.1 kg | by quote | Fails |
| Harmonic Drive HPGP-14 15:1 | 105 | – | 56 momentary | 0.9 mrad or less | 0.51–0.63 kg | not found | Too weak |
| Harmonic Drive HPGP-20 15:1 | 105 | under 130 | 217 momentary | not read | 1.5–1.9 kg | not found | Passes; no price found |
| maxon GP 52 C 15:1 | 105 | – | 22.5 intermittent | 14 mrad average | 0.62 kg | not read | Too weak |
| Generic NEMA 34, 10:1 (TQEG34-G10) | 70 | not worked out | 78 momentary | up to 4.4 mrad | 3.0 kg | $107 | Heavy, and only 8 N·m above the shock before any overshoot |
| BaneBots P80 16:1 | 112 | above 112 | 115, "preliminary" (retailer text) | not found | 0.45 kg | $110, out of stock | No real margin, weak source |
| Thrifty cycloidal | – | – | about 75 at the output (seller) | about 5 mrad new, up to 17 worn (one user) | not found | $220 | 23:1, outside our ratio |

Do not compare the still-load figures with the rated ones. The first kind broke a part once. The second kind promises repeated use.

## Hand sums

**1. Which bar survives?** A solid hexagon 12.7 mm across flats resists 0.189 × 12.7³ = 387 mm³ × shear stress at first yield. Yield in shear is about 0.577 × yield strength.

| Bar | Yield strength | Torque at first yield | Against 105 | Against 128 |
|---|---:|---:|---:|---:|
| REV's bar, if 7075 aluminium in temper T6 | 430–503 MPa | 96–112 N·m | 0.91–1.07 | 0.75–0.88 |
| 1018 steel | 54 ksi, 372 MPa | 83 N·m | 0.79 | 0.65 |
| 4140 steel, annealed | 60 ksi, 414 MPa | 92 N·m | 0.88 | 0.72 |
| **1144 steel, stress relieved** | 100 ksi, 690 MPa | **154 N·m** | **1.47** | **1.20** |
| 1144, lower figure from another seller | 84 ksi, 579 MPa | 129 N·m | 1.23 | 1.01 |

- First yield is at the surface. The whole section yields at about 1.53 times that: ⅔ × 139.7 mm² × 6.35 mm = 591 mm³. So 1018 twists through near 127 N·m, and good 1144 near 235.
- An undersize bar (12.6 mm) loses 2.4%. The #10-32 end hole takes about 2%: (4.83 ÷ 12.7)⁴ = 0.021. Good 1144 then gives about 147 N·m, a margin of 1.15 on 128.
- Least yield strength for 128 N·m with both losses: 128,000 ÷ 387 ÷ 0.577 ÷ 0.976 ÷ 0.979 = **600 MPa (87 ksi)**, with no margin. That is why we ask for 100 ksi.
- Fatigue, bending and notches are not included.

**2. What peak does the gear carry? More than brake torque × ratio.**
- Joint model at 15:1: load 0.18 kg·m², motor side 5.69 × 10⁻⁴ × 15² = 0.128 kg·m², total 0.308.
- With the brake on, the gear carries on average 17.3 + 0.18 × (105 − 17.3) ÷ 0.308 = 69 N·m.
- A sudden step overshoots by about the size of the change. The change depends on what the gear carried before.
- *Load lowered at steady speed:* it carried 17.3. Change 51, peak 69 + 51 = **120 N·m**.
- *Load falling with a dead drive:* it carried only 17.3 × 0.128 ÷ 0.308 = 7.2. Change 61.4, peak 130.
- The brake is not instant. mayr gives 15 ms to the 10% point and 20 ms to the 90% point for size 80, so about 6 ms for the full rise. The kit swings with a period near 48 ms, so this removes only about 3% of the overshoot: **128 N·m**.
- Same sum at 12:1 with the PLE060: motor side 0.082, average 63, change 58, period near 17 ms. The brake's rise now removes 20%: **109 N·m**, above its 88. It stays under 88 only if the brake gives 5.6 N·m or less; mayr allows 7.
- PLE080: even an instant brake gives at most 130 at 15:1 and 121 at 12:1. Both are below its *maximum* torque, not only its emergency figure.
- Friction and damping lower these peaks. Play can raise them. Our simulation gave 84 N·m at 15:1, with less play than the user report.

**3. How far does the joint twist?** A sharp hexagon has a twist constant of 0.1156 × 12.7⁴ = 3,010 mm⁴. The table brackets it with round bars of 12.7 and 13.75 mm (2,554 and 3,509 mm⁴). Steel's shear stiffness is taken as 79.3 GPa. The gear itself is our borrowed 1,614 N·m/rad.

| Output shaft | Shaft alone | With the gear | Twist at 34.56 N·m |
|---|---:|---:|---:|
| Aluminium, 65 mm free | 1,055–1,450 N·m/rad | 640–760 | 45–54 mrad |
| Steel, 65 mm free | 3,116–4,281 | 1,063–1,172 | 29–33 |
| **Steel, 40 mm free** | 5,063–6,957 | **1,224–1,310** | **26–28** |
| Steel, 40 mm, gear half as stiff | about 5,960 | about 710 | 49 |
| PLE060, its own shaft | – | about 7,900 | 4.4 |

Now add play. The reported 35 mrad is roughly half gears (17) and half output hexagon (17).

| Case, 40 mm steel bar | Gears | Hexagon | Twist | Total | Under 65? |
|---|---:|---:|---:|---:|---|
| Play as reported | 17 | 17 | 26–28 | 61–63 | Barely |
| Bar at its smallest size, sharp corners | 17 | 28 | 26–28 | 71–73 | **No** |
| Same, corners turned to 13.75 mm | 17 | 37 | 26–28 | 80–82 | **No** |
| Smallest bar, sensors zeroed at mid-play | 8.5 | 14–18.5 | 26–28 | 49–55 | Yes |
| Play as reported, gear half as stiff | 17 | 17 | 49 | 83 | **No** |

- The 28: the bar may be 0.004 inch (0.10 mm) under size, so each flat has 0.051 mm of gap in a perfect socket. The corner sits 3.64 mm off the flat's middle. 0.051 ÷ 3.64 = 14 mrad each way.
- The socket's own clearance is unknown and adds to this.
- So the stop rule needs a measured bar, sensors zeroed at mid-play, and probably a limit that subtracts the expected twist. `topics/WHOLELEG.md` already proposes that last step.
- Our model's healthy machines used play of 2–30 mrad. The reported 35 is outside that range.
- The kit's supplied length is 76 mm, and its socket is 11.1 mm deep, which leaves 65 mm free.

**4. Does the socket crush a steel bar's corners?** Rough estimate: load rising from the middle of each flat to its corner, over 11.1 mm of depth.
- Sharp corners, half-flats 3.67 mm wide: 6 × (½ × p × 3.67 × 11.1) × 2.44 mm = 298 mm³ × p. At 105 N·m, p is about 350 MPa; at 128, 430 MPa.
- Corners turned to 13.75 mm, half-flats 2.64 mm wide: 154 mm³ × p. At 105 N·m, p is about **680 MPa**; at 128, 830 MPa.
- REV's own shaft has rounded corners, so its socket already works the second way. REV does not state the socket's material. Socket wear stays open.

**5. Input side: the key may be the next weak part.**
- At 105 N·m the gear input carries 105 ÷ 15 = 7.0 N·m; at 128 it carries 8.5.
- REV's drawing shows a 2 × 2 × 8.5 mm key in an 8 mm bore. The ends are round, so about 6.5 mm of side is straight.
- Force: 7.0 ÷ 0.004 m = 1,750 N. Side pressure over half the height: 1,750 ÷ (1.0 × 6.5) = **269 MPa**. Shear: 1,750 ÷ 16.1 mm² = 109 MPa. At 8.5 N·m: about 330 and 130 MPa.
- A hard key in a tight fit may live with that. A soft key, a soft hub or a loose fit may not, and a loose key adds play. REV gives no material and no torque rating.
- The 8 mm shaft itself sees 16 × 7.0 ÷ (π × 0.008³) = 70 MPa in shear, before the key slot.

## Findings

**1. A half-inch hexagon bar with enough strength is a stock item, but its size is loose.**
- Value: 1144 steel, 100,000 psi (690 MPa) yield, half an inch wide, −0.004 to 0 inch, sold in 3 and 6 ft lengths. The same page gives 1018 as 54,000 psi and −0.002 to 0 inch.
- Source: [McMaster-Carr, carbon steel hex bars](https://www.mcmaster.com/products/carbon-steel-hex-bars/), opened twice. Price not readable.
- Type: maker's specification (seller's table). Confidence: medium. The page was read through a page reader. Other sellers give 84 and 89.9 ksi for round 1144 bar ([example](https://www.onlinemetals.com/en/buy/carbon-steel/1-carbon-steel-round-bar-1144-stressproof/pid/28445), search extract).
- Limit: 1144 is a free-cutting steel with added sulphur. A [review](https://link.springer.com/doi/10.1007/s11668-015-9940-9) says this lowers ductility across the bar (search extract; the publisher blocked opening it). We found no twist test on 1144. This is a reason for card C, not for rejecting it.
- Affects: `joint/outside/PARTS.md` ("To make yourself").

**2. Two easy steel choices are too weak for repeated stops.**
- Value: 1018 and annealed 4140 start to yield near 83 and 92 N·m by our sum.
- Source: the McMaster page above; [half-inch annealed 4140 hexagon, 60,000 psi](https://www.zoro.com/zoro-select-alloy-hexagon-annealed-40h5-36/i/G115827308) (search extract). [AndyMark's half-inch hex stock](https://andymark.com/products/1-2-in-steel-hex-shaft-stock) is 1018 (search extract; the shop refused us).
- Support: builders report twisted half-inch steel hexagon shafts, on climbers and on highly reduced gearboxes driven past a hard stop ([thread](https://www.chiefdelphi.com/t/to-those-who-have-twisted-their-hex-shafts-before-what-caused-it/518014), posts 4, 13, 19, 20). They give no grade and no measured torque.
- Type: maker's specification, estimate, user report. Confidence: high on the order of strength, medium on the torques.
- Affects: `library/gears/REPORT.md` change 1, which should name a grade.

**3. The kit accepts another shaft. Keep its corners sharp inside the socket.**
- Value: socket half an inch, 0.438 in (11.1 mm) deep; a #10-32 screw holds the shaft; custom lengths are allowed. REV's representative said teams can buy steel shafts.
- Source: [kit page](https://www.revrobotics.com/rev-25-2109/); [launch thread, page 3](https://www.chiefdelphi.com/t/look-new-rev-product-max-planetary-gearbox/397835?page=3).
- Type: maker's specification; vendor claim. Confidence: high.
- Limit: REV's own bar has rounded corners (13.75 mm). A sharp bar may not fit round 13.75 mm bearings. Turn down only the length that sits in a round bearing, or use bearings with a hexagon bore. Turned corners inside the socket nearly double the pressure (sum 4). We do not know that sharp corners fit the socket; try it first.
- Affects: the joint frame, not drawn yet.

**4. The kit fits our motor side best, but needs a made part and a watched key.**
- Value: the kit includes an 8 mm coupler with a 2 mm key. The M8325s drives through M3 screws on a 31 mm circle; its small centre pin must not carry torque. Every gear here therefore needs a flanged shaft.
- The PLE gears clamp a plain shaft with no key: 11, 14 or 19 mm for PLE060, 19 or 24 mm for PLE080. That is the sturdier joint.
- Source: kit page; drawing REV-21-2108, 2022 (our copy `docs/datasheets/library/REV-21-2108-DR.pdf`); [motor listing](https://shop.odriverobotics.com/products/m8325s) (search extract); PLE catalogue p. 20.
- Type: maker's specification, then estimate (sum 5). Confidence: high on sizes, medium on key stress and motor. REV says kits now ship a newer coupler, REV-25-2108; its key was not checked.
- Affects: `joint/outside/PARTS.md`.

**5. The PLE080 passes our stop at both ratios. The PLE060 does not.**
- Value, PLE080: at 15:1, 110 N·m cyclic, 176 maximum, 220 emergency; at 12:1, 120, 192 and 240. Play under 9 arcmin.
- Value, PLE060: 44 cyclic and 88 emergency at both ratios; 65 maximum at 12:1, 70 at 15:1. Play under 12 arcmin, stiffness 2.3–2.8 N·m/arcmin.
- Emergency stops are permitted 1,000 times.
- Source: Neugart PLE catalogue pp. 20–23, our copy `docs/datasheets/revc/ple.pdf`, reopened. [Beckhoff's sheet for the 60 mm size](https://infosys.beckhoff.com/content/1033/ag2250_ba/8411826955.html) agrees, except 70 maximum at 12:1.
- Type: maker's specification, then estimate (sum 2). Confidence: high on the ratings, medium on the peaks.
- Which ratio: 15:1 keeps the motor as planned. 12:1 needs 25% more motor torque, so 1.56 times the copper heat.
- Affects: `topics/LEGRATIO.md`, which already names the PLE080 as the fallback. That stays right, and so does its rejection of the PLE060 for landings.

**6. We found no new, rated 15:1 or 16:1 gear of this strength under $300.**
- Value: a [Nanotec 60 mm 15:1](https://nanotec.com/us/en/products/885-gple60-2s-15-f87) is $487.60 in the page data, for 44 N·m rated and 70 maximum. An [Anaheim 60 mm 16:1](https://anaheimautomation.com/gearboxes/planetary-gearboxes/high-precision-gearboxes/gbpn-060x/) is $466 for 44 N·m rated. A [Schneider 60 mm 15:1](https://uk.rs-online.com/web/p/gearboxes/0654631) is about £474 for 70 N·m maximum. Anaheim's [80 mm series](https://anaheimautomation.com/gearboxes/planetary-gearboxes/high-precision-gearboxes/gbpn-080x/) starts at $488.
- Source: Nanotec page opened; the rest are search extracts.
- Type: vendor prices. Confidence: medium. Searched: 60, 70 and 80 mm and NEMA 34 gears, 10:1 to 16:1, by torque and price. Marketplace gears without checkable ratings were left out.
- Affects: `topics/LEGRATIO.md` "Gears you can get".

**7. WCP's similar kit has the higher still-load figures.**
- Value: 3:1, 4:1 and the half-inch output held 320 N·m; 5:1 failed at 310. The 8 mm keyed coupler (WCP-1477) is a separate kit; the base kit (WCP-1476) has a spline input.
- Source: [WCP load ratings](https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/load-ratings); [parts list](https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/individual-components).
- Type: maker's specification. Confidence: high on the figures. Price, mass, play and shaft material were not found.
- Affects: `topics/LEGRATIO.md`.

**8. Steel cannot remove the gear's own play, and that play may grow fast.**
- Value, new: about 35 mrad, roughly half from the gears and half from the output hexagon. A closer bar could remove at most about 17 mrad. A looser bar adds play (sum 3).
- Conditions: a couple of units, two 5:1 stages, no method given.
- Value, worn: about 15° (262 mrad) after about an hour near 75 N·m, from a linked video. No cause given. The writer recommends a rival gear.
- Why it matters: our steady load is 17.3 N·m, but our simulated stop is 84.
- Source: [post 154](https://www.chiefdelphi.com/raw/505971/154) (new); [post 151](https://www.chiefdelphi.com/raw/505971/151) (worn).
- Type: user reports. Confidence: low to medium on new play; low on the cause of the wear, medium that it happened.
- Affects: `joint/outside/data.py` (play).

**9. Stock is uncertain.**
- Value: kit $36, shown in stock. The 3:1 and 5:1 cartridges are $32 each; their page data says out of stock.
- Source: [kit](https://www.revrobotics.com/rev-25-2109/), [3:1](https://www.revrobotics.com/rev-21-2101/), [5:1](https://www.revrobotics.com/rev-21-2103/), all reopened 2026-12-23.
- Type: vendor claim. Confidence: medium; the cartridge pages also show a cart button.
- Affects: any order list.

## What would change our mind

- **A PLE080 quote the budget can carry:** buy it first for the bench. It passes every sum here.
- **Play above 60 mrad on a new kit,** or growth above 10 mrad in 30 hours: drop the kit for arms.
- **A supplier who cannot certify 100 ksi yield:** choose another bar. Hardened 4140 is the one to look for; we have not confirmed a half-inch hexagon of it.
- **More than 20 mrad of rock between bar and socket:** shim, bond or change the bar.
- **A walking leg:** none of the light gears here is shown to be fit. The landing load of 111 N·m exceeds the PLE060's emergency figure.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question | Why | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| A. What peak does the gear see in a stop at 12:1 and 15:1? | Decides the gear and the bar's margin | Joint model, brake 4 to 7 N·m with its 6 ms rise; load rising, lowered at steady speed and in free fall; stiffness 710 and 1,270 (kit), 7,900 (PLE060), 27,000 (PLE080); play 3.5, 35, 60 mrad | Free fall: 128 at 15:1 (kit), 109 at 12:1 (PLE060). Lowering: 120 at 15:1 | Under 88 at 12:1 brings PLE060 back; over 147 at 15:1 asks for a stronger bar | Heavy | 1 |
| B. Where are the play and twist? | Checks sums 1 and 3 | Unpowered. Lock the input, load ±17 N·m by lever, read angles before and after the hexagon, with each shaft | 35 mrad, half at the hexagon; steel bar twists 2.5–3.4 mrad at 17.3 N·m | Under 15 or over 60 mrad in all | Hardware | 1 |
| C. Does the bar keep its shape? | Catches the wrong steel | Unpowered, shielded lever rig. Scribe a line, load the bar alone to 128 N·m, unload, read the line | No lasting twist | Any lasting twist | Hardware | 2 |
| D. Do repeated stops wear the socket or the key? | No maker figure exists | Guarded inertia wheel, nobody in reach: 100 stops each at 40, 60, 84 N·m; repeat card B and inspect the key each time | No basis | Over 10 mrad gained, a crack, or a marked key | Hardware | 2 |
| E. How loose is the bar in the socket? | Decides the 65 mrad question before any motor turns | Unpowered. Measure the bar across all three pairs of flats and the socket with gauge pins. Rock the bar by hand with a pointer | 0 to 28 mrad from the bar, plus the socket's own clearance | Over 20 mrad | Hardware | 1 |

## Limits of this page

- The hexagon factors were derived by hand for this correction. We solved the twist equation with three terms, matched at three points on each flat. That gave 0.1890 × width³ for first yield and 0.1156 × width⁴ for twist. [Engineering Toolbox](https://www.engineeringtoolbox.com/torsion-shafts-d_947.html) prints 0.109 b³ and does not say what b is, so we do not use it.
- 79.3 GPa for steel and the 0.577 factor are handbook values; no source was opened today.
- The peak sums use two masses and one spring, with no friction, damping or play. Card A must settle them.
- Nobody has published a life, stiffness or wear rate for the REV stack that we could find.
- Shop pages of WCP, AndyMark, StepperOnline and Thrifty Bot refused automated reading. Figures from them are search extracts.

## Sources opened

- Project: `library/gears/REPORT.md`, `library/gears/kit.md` (part), `topics/LEGRATIO.md` (part), `topics/WHOLELEG.md` (part), `joint/outside/PARTS.md`, `joint/outside/data.py` (part).
- Catalogues on disk: Neugart PLE pp. 20–23; mayr B.8981.EN, section 5.2.5 (switching times) and torque tolerance (`docs/datasheets/rev-e/mayr8981.pdf`); Harmonic Drive HPGP manual, tables 10.1 and 10.2 (`hd_hpg_2014.pdf`); maxon GP 52 C (`maxon-gp52c.pdf`); REV drawings REV-21-2104 and REV-21-2108.
- Web, opened: REV kit, 3:1 and 5:1 pages; WCP load ratings and parts list; McMaster hex bars; Nanotec; Beckhoff AG2250; Engineering Toolbox; [TQEG34-G10](https://oyostepper.com/goods-968-TQEG-Series-Nema-34-Planetary-Gearbox-10-1-Backlash-15-Arcmin-for-Nema-34-Motor.html); [BaneBots 16:1 gearmotor](https://robotmarketplace.com/products/0-pdx16.html) (mass and price are for this version); Chief Delphi launch thread, posts 151 and 154, and the twisted-shaft thread.
- Web, search extracts only: Anaheim, RS, Zoro, OnlineMetals, AndyMark, ODrive shop, the 1144 review, [Thrifty Bot](https://thethriftybot.com/products/thrifty-cycloidal-gearbox), [BaneBots torque limit](https://www.desertcart.nz/products/33984022).
- On disk but not usable: `apex-dynamics-af-afr-catalog.pdf` is a saved "page not found" page, not a catalogue.

## Changed after review

The [review](steel-shaft-or-other-gear-REVIEW.md) was right on all its main points. Each was checked at the source or recomputed.

| Item | Before | Now | Checked how |
|---|---|---|---|
| 65 mrad stop rule | "40 mm of steel gets just under it" | Withdrawn; needs a fitted bar and sensors zeroed at mid-play | McMaster tolerance reopened; geometry recomputed |
| Best rated alternative | PLE060 at 12:1 | PLE080, at 15:1 or 12:1; PLE060 fails our own sum | Catalogue pp. 20–23 reopened; peaks recomputed |
| Worst peak | 120 and 109 N·m | 128 at 15:1 in free fall; 109 at 12:1, now with the brake's 6 ms rise | Recomputed; mayr section 5.2.5 |
| Steel certificate | At least 80 ksi | 100 ksi | Recomputed, with undersize and end hole |
| 1018 and annealed 4140 | "Too weak" | They start to yield; they do not twist through at once | Recomputed |
| Socket pressure | Sharp corners only, 350 MPa | Also 680 MPa with turned corners; turn only where a round bearing sits | Recomputed |
| Input key | Left out | About 270 MPa on its side | Drawing REV-21-2108 read |
| Wear | Left out | 15° report added | Post 151 opened |
| WCP coupler | "Has an 8 mm keyed coupler" | Separate kit | Parts list opened |
| Cards | A to D | A gains free fall; C loads to 128; D inspects the key; E is new | – |

Beyond the review:
- The PLE080 also passes at 15:1, which avoids the extra motor heat of 12:1. The review named only 12:1.
- The doubtful hexagon factor of 0.189 is now confirmed by our own derivation.
- The generic NEMA 34 gear is no longer rejected on mass alone: its 78 N·m leaves only 8 N·m above the 70 N·m shock for overshoot.

Not rechecked: BaneBots, RS, Zoro, AndyMark, the motor listing, and the Harmonic Drive and maxon figures.
