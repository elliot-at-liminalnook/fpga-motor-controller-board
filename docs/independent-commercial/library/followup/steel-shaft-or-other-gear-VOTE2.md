# Vote 2: the steel bar and the PLE080 fallback hold, but 128 N·m is not the worst peak

Reviewer 2 of 3, 2026-12-23. Checks [steel-shaft-or-other-gear.md](steel-shaft-or-other-gear.md). Reading and hand sums only; nothing was built or measured. The other review was not opened.

**Result.** Keep the kit for the bench, fit a short 1144 bar, and hold the Neugart PLE080 as fallback. One number must change. If the motor is driving hard when the brake bites, the gear peak by hand reaches about 134–148 N·m, not 128. The bar's margin against first yield is then about 1.0, not 1.15.

## Votes

| # | Finding | Change | Verdict | My evidence |
|---|---|---|---|---|
| 1 | The kit's own bar is too weak | Replace it | **Uphold** | The [shaft page](https://www.revrobotics.com/.5in-Rounded-Hex-Shafts) says 7075, no temper. The [kit page](https://www.revrobotics.com/rev-25-2109/) says 27 g for 3 inches. Solid: 1.397 cm² × 7.62 cm = 10.6 cm³, so 29 g in aluminium and 84 g in steel. It is aluminium |
| 2 | 1144 at 100 ksi is strong enough; 1018 and annealed 4140 are not | Name the grade | **Uphold with correction** | Strength factor re-derived (sum A). 154 N·m bare, 147 with undersize and end hole. The 1.15 margin holds only for a peak of 128 (sum B). Whole section yields near 235, so the risk is a small lasting twist, not a break |
| 3 | Half-inch 1144 hexagon is a stock item, −0.004 to 0 inch | Buy it with a certificate showing 100 ksi | **Uphold with correction** | [McMaster](https://www.mcmaster.com/products/carbon-steel-hex-bars/) read: 100,000 psi, stress relieved, that tolerance, certificate with lot number. It does not say the certificate shows *yield*. Ask for a mechanical test report. Another seller lists 89.9 ksi and no test report for 1144 (search extract) |
| 4 | Worst gear peak is 128 N·m at 15:1 | Sizes the bar, and card C's 128 N·m load | **Not upheld as "worst"** | The two cases shown are right: I get 120 and 128. Left out: a stop while moving up (124), while pushing up hard (134), and a downward runaway (148). See sum B |
| 5 | PLE080 passes at 15:1 and 12:1 | Rated fallback | **Uphold with correction** | Catalogue pp. 21 and 23: 15:1 is 110 / 176 / 220 N·m, 12:1 is 120 / 192 / 240. My harsher peak, 150 with an instant brake, is still under 176. But it is above the 110 cyclic figure. Our eight-page copy does not say how often the 176 is allowed, only 1,000 times for 220. Count hard stops |
| 6 | PLE080 price is "by quote" | Ask for a quote | **Uphold with correction** | An 80 mm, 15:1, 176 N·m gear, Schneider GBX080015K, is listed near €650 ([RS](https://ie.rs-online.com/web/p/gearboxes/0654634), [Bürklin](https://buerklin.com/en/p/schneider-electric/accessories-for-motors-and-gears/gbx080015k/02P6302); search extract, both pages refused opening). Use it as a budget figure. That it is the same gear is unverified |
| 7 | PLE060 fails | Do not buy it for this brake | **Uphold** | 88 emergency at both ratios. At 12:1: mean 63.1, change 57.7, brake rise leaves 79%, so peak 109. It meets 88 only at 5.6 N·m of brake; mayr allows 4 + 75% = 7 (B.8981.EN p. 15) |
| 8 | Steel at 40 mm does not by itself meet the 65 mrad rule | Measure the bar, shim it, zero sensors at mid-play | **Uphold with correction** | Twist 34.56 ÷ 1,270 = 27 mrad. Bar play 0.051 ÷ 3.67 = 14 mrad each way. Zeroing gives about 50. But with a gear half as stiff it is 8.5 + 8.5 + 49 = 66, a trip even when zeroed. Subtracting expected twist is therefore needed, not "probably". A shim must be hard steel: it sees the 350–430 MPa of row 9 |
| 9 | Keep the bar's corners sharp inside the socket | Turn only bearing seats | **Uphold with correction** | Sum repeated: 298 and 155 mm³ × pressure, so 350 against 680 MPa at 105 N·m. Whether a sharp bar enters the socket is unknown, as the page says. Try one bar before machining several |
| 10 | The 2 mm input key may be the next weak part | Inspect it in card D | **Uphold** | Drawing REV-21-2108 shows 2.0, 2.0 and 8.5 mm. 7.0 N·m ÷ 4 mm = 1,750 N; over 1 × 6.5 mm that is 269 MPa. At a 148 N·m peak: 380 MPa. The kit page says newer kits ship a different coupler, so measure the key received |
| 11 | WCP PlanetaryX is an equal idea | Alternative purchase | **Uphold with correction** | [Ratings](https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/load-ratings) and [parts list](https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/individual-components) agree with the page. The base kit lists no output shaft and no 8 mm coupler. "Equal" is unproven: no play, mass or price was found |
| 12 | New play about 35 mrad; 15° after an hour | Guarded bench only; stop rules on growth | **Uphold** | [Post 154](https://www.chiefdelphi.com/raw/505971/154): about 2.0°, half at the output hexagon. [Post 151](https://www.chiefdelphi.com/raw/505971/151): about 15° after about an hour near 75 N·m, ratio not given. Two user reports, no method |
| 13 | Cartridge stock is uncertain | Check before ordering | **Uphold** | Both cartridge pages: $32, "OutOfStock" in page data, cart button shown |
| 14 | Harmonic Drive, maxon, NEMA 34, BaneBots, Thrifty and motor-listing figures | None are bought | **Could not check** | Not reopened. They do not change the choice |

## My sums

**A. Hexagon strength.** I solved the twist equation again with a constant and two harmonic terms, matched at 0°, 15° and 30° from the middle of a flat.
- With half-width 1, stress at the flat's middle is 1.226 × twist rate × shear stiffness.
- With the page's twist constant, first yield is at 0.1886 × width³. The page says 0.189.
- Saint-Venant's area rule, area⁴ ÷ (40 × polar moment), gives a twist constant of 0.117 × width⁴. The page says 0.1156. Both agree within about 1%.

**B. Gear peak.** Same inputs as the page: load 0.18 and total 0.308 kg·m², so the load's share is 0.584. Gravity 17.3 N·m, strongest brake 105 N·m. No friction, damping or play.
- The gear settles at 17.3 + 0.584 × (105 − 17.3) = 68.6 N·m when stopping a fall.
- It settles at 17.3 − 0.584 × (105 + 17.3) = −54.2 N·m when stopping an upward move.
- The peak is the settled value plus the change, times 0.97 for the brake's rise of about 6 ms (B.8981.EN p. 18).

| State when the brake bites | Gear before | Change | Peak | 147 ÷ peak |
|---|---:|---:|---:|---:|
| Lowered at steady speed | 17.3 | 51.3 | 118–120 | 1.23 |
| Falling, drive dead | 7.2 | 61.4 | 128 | 1.15 |
| Raised at steady speed | 17.3 | 71.5 | 124 | 1.19 |
| Raised hard, motor giving 34.56 | 27.4 | 81.6 | 134 | 1.10 |
| Driven down by a fault, 34.56 | −13.0 | 81.6 | **148** | **0.99** |

- The last two assume motor torque stops at the moment the brake bites. That is the worst timing, not the usual one.
- If the motor stops 18 ms earlier, the same sum gives about 103 and 118 N·m. The brake needs 15–20 ms to bite, so this is likelier.
- A larger fault torque than 34.56 N·m would raise the last row by 0.57 N·m per N·m.
- The project's simulated 84 N·m is lower than all of these.

## What to change on the page

1. Replace "worst peak 128" with "128 falling; up to about 148 if a driving fault ends as the brake bites".
2. State the bar's margin as 1.0 to 1.2 against first yield, and about 1.6 against twisting through (235 ÷ 148).
3. Load the bar to 150 N·m in card C, not 128. Slight yield is possible there, so use a spare bar.
4. Add three states to card A: moving up, pushing up hard, and a downward runaway, each with the motor stopping 0–20 ms before the brake bites.
5. Make "subtract the expected twist" a condition of using the 65 mrad rule.

## Not covered

Fatigue, bending, stress at the socket's edge, play impact, and the socket's material. Shop pages were read through a page reader.
