# Review: the steel shaft helps, but the page is too sure of 40 mm, of the loose bar and of the input key

Written 2026-12-23. Reviews [steel-shaft-or-other-gear.md](steel-shaft-or-other-gear.md). Reading and hand arithmetic only. Joint loads are our simulation or estimates; nothing was built or measured.

## Verdict

**The main choice survives for a guarded bench: REV kit, strong steel bar, named grade.** The bar table, the catalogue ratings and the prices we could open are right.

**Four things must change before anyone orders or draws parts.**

1. **"40 mm of steel gets just under our 65 mrad stop rule" is not shown.** The recommended bar may be up to 0.1 mm undersize. That alone allows about 28 mrad of free turning.
2. **The input key was left out.** It is 2 × 2 × 8.5 mm and sees about 270 MPa on its side in the page's own 105 N·m case. This may be the weakest part once the bar is steel.
3. **Turning the bar's corners down, as finding 3 suggests, roughly doubles the pressure in the socket.** The page's pressure sum uses sharp corners.
4. **The page omits the worst report on this gear:** about 15° of play after about an hour near 75 N·m. Its parent report has it.

**Words.** *Yield*: the stress where metal stays bent. *Play*: free movement before parts touch. *mrad*: a thousandth of a radian, 0.057°. *Key*: the small bar that stops a hub turning on its shaft.

## Verdict per finding

| Page item | Verdict | Why |
|---|---|---|
| Bar strength (sum 1) | **Holds** | All six torques recomputed. They mark first yield at the surface, not a bar twisted through (A) |
| Peak torque (sum 2) | **Holds for a load lowered at steady speed; low for a free fall** | 128 N·m, not 120, at 15:1 (B) |
| Stiffness and twist (sum 3) | **Sums right, conclusion not supported** | Bar tolerance and the borrowed gear stiffness each break the 65 mrad claim (C) |
| Socket pressure (sum 4) | **Right for sharp corners only** | 680 MPa with corners turned to 13.75 mm (D) |
| Input side (sum 5) | **Incomplete** | The key is the critical part (E) |
| 1. 1144 bar is a stock item | **Holds** | Page reopened: half inch, 100,000 psi, 3 and 6 ft. Its tolerance was not passed on |
| 2. 1018 and annealed 4140 too weak | **Holds, wording too strong** | They yield at the surface below 105 N·m, but would not twist through there (A) |
| 3. Kit accepts another shaft | **Holds** | REV's representative says any half-inch hexagon fits. The corner advice needs a limit (D) |
| 4. Input coupling | **Holds, risk understated** | See E |
| 5. PLE060 at 12:1 but not 15:1 | **Ratings hold; "best rated alternative" does not** | By the page's own sum it fails (F) |
| 6. No new rated gear under $300 | **Holds, strengthened** | Two more priced examples, both above $300 (G) |
| 7. WCP figures | **Holds, one gap** | The 8 mm coupler is a separate kit; the base kit has another input |
| 8. Steel cannot remove gear play | **Holds, but incomplete** | A loose bar can add play; growth omitted (C, H) |
| 9. Stock uncertain | **Partly checked** | Kit page: $36, in stock. Cartridge pages not reopened |

## Evidence and sums

**A. First yield is not failure.**
- A solid hexagon carries about 1.53 times its first-yield torque before the whole section yields.
- By hand: 2 × ⅓ × area 139.7 mm² × 6.35 mm = 591 mm³ × shear yield, against 387 mm³ at first yield.
- 1018: 591 × 0.577 × 372 = 127 N·m. 1144 at 690 MPa: 235 N·m.
- So 1018 is a poor choice, not a certain failure. Small lasting twists would add up with each stop.
- Type: estimate. Confidence: high on the geometry. Cracks, notches and repeated load are not included.
- Contrary evidence: steel does not end the problem. Builders report twisted steel shafts, one naming this gear family driven past a hard stop ([thread](https://www.chiefdelphi.com/t/to-those-who-have-twisted-their-hex-shafts-before-what-caused-it/518014), posts 4, 13, 19, 20). Grades and torques are not given. Type: user report. Confidence: medium that it happens.

**B. The peak depends on what the load was doing.**
- The page starts the gear at 17.3 N·m. That fits a load being lowered at steady speed: 69 + 51 = 120.
- In a free fall with a dead drive, the gear carries only 17.3 × 0.128 ÷ 0.308 = 7.2 N·m first. The change is then 61.4, so an instant step gives 68.6 + 61.4 = 130.
- The brake is not instant. mayr gives 15 ms to the 10% point and 20 ms to the 90% point, so a full rise of about 6 ms (B.8981.EN, switching times, size 80).
- The kit swings with a period of about 48 ms (1,267 N·m/rad against 0.0748 kg·m²). The rise removes only 3% of the overshoot: **128 N·m**.
- Bar margin: 154 ÷ 128 = 1.2 at 690 MPa; 129 ÷ 128 = 1.0 at the lower seller's figure.
- So the page's "at least 80 ksi" test is too low. At 128 N·m the bar needs 128,000 ÷ 387 ÷ 0.577 = 573 MPa (83 ksi) with no margin. **Ask for a certified 100 ksi.**
- Type: estimate, no friction or damping, both of which lower it. Confidence: medium. Our simulation gave 84, with less play than now reported.

**C. The bar's own tolerance can use up the margin.**
- The half-inch 1144 bar is sold at −0.004 to 0 inch, twice the band of the 1018 bar ([McMaster-Carr](https://www.mcmaster.com/products/carbon-steel-hex-bars/), read through a page reader).
- At the low end each flat has 0.051 mm of gap, even in a perfect 12.70 mm socket. The corner sits 3.64 mm off the flat's middle.
- Free turning: 0.051 ÷ 3.64 = 14 mrad each way, **28 mrad in all**. With corners turned to 13.75 mm it is about 37.
- The page counts about 17 for the hexagon. New total: gears 17 + hexagon 28 to 37 + twist 26 to 28 = **71 to 82 mrad, over the 65 limit.**
- Second reason: 1,614 N·m/rad is borrowed from a cable leg, and our model allows half of it. At 807, a 40 mm bar gives about 710 overall, 49 mrad of twist, and 84 with 35 of play.
- If the two sensors are matched at mid-play, only half the play counts. Then the first case is 49 to 55 mrad and passes.
- Type: maker's specification, then estimate. Confidence: high on the geometry; the socket's real size is unknown.
- **Fix:** measure the bar, pick or shim it to fit, and match sensors at mid-play. Do not claim the 65 mrad limit from shaft length alone.

**D. Turned-down corners cost contact.**
- With corners at 13.75 mm, each half-flat is √(6.875² − 6.35²) = 2.64 mm wide, not 3.67.
- Same method as the page: 6 × ½ × 2.64 × 11.1 × 1.76 = 154 mm³ × pressure, against 298.
- At 105 N·m: **680 MPa**, not 350. At 128 N·m: 830 MPa.
- REV's own shaft has these rounded corners, so its socket already works this way. REV states no socket material (drawing REV-21-2104, local copy `docs/datasheets/library/REV-21-2104-DR.pdf`, says "N/A").
- Type: estimate. Confidence: medium; the pressure pattern is assumed, and local yielding spreads it.
- **Fix:** keep full corners inside the socket if they fit. Turn only the length that sits in round bearings.

**E. The input key.**
- REV's drawing shows a 2.0 × 2.0 × 8.5 mm key with rounded ends in an 8 mm bore. Its straight part is 6.5 mm.
- Force at the page's 7.0 N·m: 7.0 ÷ 0.004 = 1,750 N.
- Side pressure over half the height: 1,750 ÷ (1.0 × 6.5) = **269 MPa**. Shear: 1,750 ÷ 16.1 mm² = 109 MPa.
- At 128 N·m at the joint the input sees 8.5 N·m: about 330 MPa and 130 MPa.
- A hardened key may tolerate this. A soft key, a soft hub or a loose fit may not, and a loose key also adds play. REV gives no material and no torque rating for the coupler.
- Source: [drawing REV-21-2108](https://revrobotics.com/content/docs/REV-21-2108-DR.pdf), 2022, read from our local copy. REV now ships a newer coupler, REV-25-2108, not checked. Type: maker's drawing, then estimate. Confidence: high on size, medium on stress.
- **Fix:** add the key to the parts to inspect after each set of stops.

**F. The PLE060 is not the best rated alternative.**
- Ratings confirmed on catalogue pp. 20–23: at 12:1, 44 cyclic, 65 maximum, 88 emergency, 1,000 times. Our copy has the same text as the maker's [May 2026 edition](https://cdn.neugart.com/fileadmin/user_upload/Downloads/Catalog_Chapters/05_2026/PLE/PLE_2026_05_EN.pdf).
- Its stiffness gives a period near 17 ms, so the brake's rise helps more here. From a free fall the peak is still about **109 N·m, above 88.**
- By the same sum it stays under 88 only if the brake gives at most about 5.6 N·m. mayr allows up to 7.
- A gear that fails our own check cannot be called the best rated one. **The PLE080 at 12:1 passes: 192 maximum, 240 emergency.** The page lists only its 15:1 version.
- It was rejected for its 2.6 kg. The page never states a mass limit, and on a fixed bench the housing does not move. `topics/LEGRATIO.md` 210 already names the PLE080 as the fallback.
- Harmonic Drive's HPGP-20 at 15:1 also passes: 217 N·m momentary (manual table 10.2). It weighs 1.5 to 1.9 kg; price not found.
- Type: maker's specification, then estimate. Confidence: high on ratings, medium on the peak.

**G. Price check on finding 6.**
- [Nanotec 60 mm, 15:1](https://nanotec.com/us/en/products/885-gple60-2s-15-f87): 44 N·m rated, 70 maximum, $487.60 in the page data.
- [Anaheim's 80 mm series](https://anaheimautomation.com/gearboxes/planetary-gearboxes/high-precision-gearboxes/gbpn-080x/) starts at $488 (search extract).
- One more search for 80 mm gears at 15:1 or 16:1 found nothing rated under $300. Marketplace gears were not searched.
- Type: vendor price. Confidence: medium.

**H. The omitted wear report.**
- One engineer saw play reach about 15° (262 mrad) after roughly an hour near 75 N·m on this gear family ([post 151](https://www.chiefdelphi.com/raw/505971/151)). He gives no rate and no cause.
- He recommends a rival gear, so treat it as a warning. Our steady load is 17.3 N·m.
- It matters here because our simulated stop, 84 N·m, is above that level.
- Type: user report. Confidence: low on cause, medium that it happened.

**I. 1144 has a direction.**
- It contains 0.24 to 0.33% sulphur for easy cutting. The sulphide threads lower ductility across the bar more than along it ([review, search extract](https://link.springer.com/doi/10.1007/s11668-015-9940-9)).
- Twisting also loads planes along the bar. We found no twist test on 1144, after two searches.
- Hardened 4140 would avoid most of this. McMaster lists it at 105,000 psi, but we could not confirm a half-inch hexagon.
- Confidence: medium on the effect, low on its size here. It is a reason to test, not to reject.

## What to change in the page

| Place | Change |
|---|---|
| Answer | Add: bar measured and fitted, sensors matched at mid-play |
| Answer | "Best rated alternative": PLE080 at 12:1 for a bench; PLE060 only with a weaker brake |
| Sum 2, card A | Free-fall case: 128 at 15:1, 109 at 12:1. Add the brake's 6 ms rise |
| Sum 3 | Withdraw "just under 65 mrad" |
| Sums 4 and 5 | Add rounded corners and the key |
| Finding 3 | Turn corners only where a round bearing sits |
| Finding 8 | Add the 15° report and the bar's tolerance |
| "Change our mind" | Raise 80 ksi to a certified 100 ksi |
| Card C | Load to 128 N·m, not 105, or the test misses the free-fall case |

## Added experiment card

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question | Why | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| How loose is the bar in the socket? | Decides C before any motor turns | Unpowered. Measure the bar across all three pairs of flats and the socket with gauge pins. Rock the bar by hand with a pointer | 0 to 28 mrad from the bar, plus the socket's own clearance | Over 20 mrad: shim, bond or choose another bar | Hardware, no power | 1 |

## Limits of this review

- Not rechecked: BaneBots, Thrifty, the NEMA 34 gear, RS, Zoro, AndyMark, the motor listing and the cartridge stock.
- OnlineMetals refused us, so the lower 1144 figures remain search extracts.
- The peak sums use two masses and one spring, with no friction, damping or play. Card A in the page must settle them.
