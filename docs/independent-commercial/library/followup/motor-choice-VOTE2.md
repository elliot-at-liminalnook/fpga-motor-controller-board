# Motor choice: independent vote 2

*2026-12-23. Reviews [motor-choice.md](motor-choice.md). Reading and hand sums only. Nothing was measured or run. The first review was not opened.*

## Result

**Buy one M8325s for test: upheld. Three of the reasons and pass lines are not.**

1. **"The only motor that passes our bad day" is not upheld.** The MAD 8318 fails on motor heat at 20.8 mΩ, not on x1 current. At its other measured value, 15 mΩ, it passes by about 1%.
2. **The x1 current sum uses a different burst from the model it quotes.** With the project's own burst, the TQ ILM85x23 fits at 15:1 by about 0.4%, not 4% short. Both answers are too close to call.
3. **The 33 mΩ limit is not a reject line.** It moves from about 30 to 47 mΩ with two inputs nobody has measured: inductance and back-EMF (the voltage a turning motor makes).

*Bad day: motor 10% weak, 30% more resistance, twice the gear friction, pessimistic x1. K/W: degrees of rise per watt.*

## Votes

| # | Finding | Change it would cause | Verdict | My evidence |
|---|---|---|---|---|
| 1 | M8325s is the best first motor | Buy one, on test | **Uphold with correction** | Maker's page: 24 mΩ, 0.083 N·m/A, 9.9 µH, no K/W or inertia. Guide sheet: $149, 841 g. It gives the most torque per ampere of the motors that are fast enough. Drop "the only motor that passes" |
| 2 | Do not buy 24 before two tests | Holds a bulk order | **Uphold** | Bad-day speed margin is 1% (`points.csv`). Cooling, inertia and true resistance are all unpublished |
| 3 | MAD 8318 fails the bad day on x1 heat "however well cooled" | MAD kept as comparison only | **Not upheld** | Sums A and B. The project's check gives the x1 about 6% spare. Motor heat fails by 15% at 20.8 mΩ and passes by 1% at 15 mΩ. Comparison only is still fair until its resistance is known |
| 4 | ILM85x23 is 4% short at 15:1 and passes 16:1 by 2% | Price it, check 16:1 | **Uphold with correction** | TQ sheets confirm 66 mN·m/A, 25 mΩ, 78 µH, 0.98 kg·cm², 620 g. Ask for a price and run the check, but include 15:1. The pass and fail labels are not upheld (sum A) |
| 5 | No price found for its delta-parallel wiring | Ask TQ | **Uphold** | The shop lists delta-parallel, Hall and temperature sensor as options, with no separate price. Star-serial: €633.94 net, 7 to 9 weeks |
| 6 | Over 33 mΩ, reject 15:1 "at any cooling" | Changes gear or motor after test A | **Not upheld** | Sum C. I repeat 33 mΩ with their inputs. It drops to 30 mΩ with the 14.3 µH from the same report as the 32 mΩ. It rises to 47 mΩ if the weak motor also has weak back-EMF |
| 7 | Take the measured part out of the 30% resistance allowance | Changes the bad-day rule | **Uphold** | Adding 30% to a measured 32 mΩ gives 41.6 mΩ. The topic pages state the 30% but not what it covers |
| 8 | Over 2.4 K/W "fails the bad day on heat" | Keep or replace the motor | **Uphold with correction** | It is a sound flag, not a reject line. The heat report says crossing it cuts current by about 3%, and the load alone is held to about 4.2 K/W. Reject above 4.2, investigate between |
| 9 | Four-wire test first; 48 mΩ expected between leads | First bench test | **Uphold with correction** | 2 × 24 = 48 mΩ is right. Add inductance and back-EMF to the same test, because sum C needs all three |
| 10 | Hot-winding test: about 43 °C rise at 20 A | Second bench test | **Uphold** | 1.5 × 0.024 × 20² = 14.4 W cold. At 2.55 K/W with copper warming: 36.7 / (1 − 0.143) = 43 °C |
| 11 | MAD resistance is 15 or 20.8 mΩ | Note it in `catalog.py` | **Uphold** | Both are printed: calibration article (0.015, 115 rpm/V) and `mpat.html` (0.0208, 120 rpm/V). It matters more than the page says: it flips the bad day |
| 12 | Add the ILM85x23 to the ratio study | Light computer run | **Uphold** | It is not in `catalog.py`. Run 14:1 to 18:1 |
| 13 | maxon DT 85 M is too slow at 15:1 | Not bought | **Uphold** | Sheet: 71.4 rpm/V. On 21.8 V between leads it tops out near 1,560 rpm unloaded. We need 1,719 rpm |
| 14 | ILM-E85x23 is too slow | Not bought | **Uphold** | ⅔ × 0.124 × 180 = 14.9 V against 12.6 V |
| 15 | ILM-E85x13 star-parallel fails | Not bought | **Uphold with correction** | I get 13.3 V against 12.6 V. With weak back-EMF it is a tie. Heat is the stronger reason: by the project's mass rule it holds about 14 A and needs 24 A |
| 16 | maxon EC 90 flat fails | Not bought | **Uphold on speed** | Product page: 81.6 mN·m/A, 98.3 mΩ, 133 µH, 0.849 and 0.87 K/W, €306.41. I get about 13.7 V against 12.6 V, using 11 pole pairs, which I did not verify. Catalogue page 329 refused me, so its 0.89 K/W is unchecked |
| 17 | moteus misreads the maxon and M8325s sensors | Firmware change | **Uphold** | `fw/thermistor.h` fixes 4050. A 3435 sensor at 110 °C has 776 Ω, which moteus reads as about 94 °C |
| 18 | Side-by-side MAD test only if test B exceeds 2.4 K/W | Delays about $247 | **Uphold with correction** | The order is reasonable, but its stated reason (vote 3) is wrong. Prices confirmed: $198 plus $49 shipping. A four-wire reading of a MAD would settle more than another heat estimate |

Not checked: the Tecnotion sheet, the TQ ILM85x13, landing loads, and prices of housings and bearings.

## My sums

**A. x1 current.** The page divides the *moving* current, which includes spinning up the rotor, by the hold. The project's check (`studies/package/sweep.py`, `joint`) divides the *standstill burst* by the hold.

- Bad-day hold: (17.28 × 1.238 + 1.217) / 15 / 0.9 = 1.674 N·m.
- Bad-day standstill burst: (34.56 × 1.238 + 1.217) / 15 / 0.9 = 3.26 N·m.
- The ratio is about 2 for every motor, so the pessimistic x1 allows 25.6 A (`heat.json`, 20 kHz, 37.8 V).

| Motor at 15:1 | Hold | x1 margin, project's burst | x1 margin, page's burst |
|---|---:|---:|---:|
| M8325s | 20.3 A | +26% | +8% |
| MAD 8318 | 24.2 A | **+6%** | −8% |
| ILM85x23 | 25.5 A | **+0.4%** | −4% |

- The page's burst is a fair, harsher question. A joint starting from rest does need rotor torque.
- It also overstates the heat. The motor turns one electrical cycle in about 20 ms at 100 rad/s², so the heat soon spreads over all three phases. The 200 ms locked burst does not.
- Neither is proven, so neither should decide a purchase. The ratio study should state which burst it means.

**B. MAD 8318 motor heat, bad day.** The project counts 1.516 K/W twice for the hottest phase.

- Heat allowed per K/W: 70 / 1.33 = 52.6.
- At 20.8 mΩ: √(52.6 / (1.5 × 0.0208 × 1.3 × 2 × 1.516)) = 20.7 A against 24.2 A. **Fails by 15%.**
- At 15 mΩ: 24.4 A against 24.2 A. **Passes by 1%.** With the 115 rpm/V printed beside it, the hold is 23.2 A and it passes by 5%.
- At the maker tool's 80 °C default limit it fails either way.
- Its speed margin on the bad day is 7.7% (`points.csv`), better than the M8325s's 1%.

**C. M8325s resistance limit at 15:1, bad day.** Usable phase voltage is 12.6 V. Speed is 180 rad/s, current 56.7 A, and 3.6 mΩ is drive and sensing.

| Assumption | Cold winding limit |
|---|---:|
| Page: full back-EMF, 9.9 µH | 33 mΩ |
| Full back-EMF, 14.3 µH as the ODrive S1 stored | 30 mΩ |
| Back-EMF also 10% weak, 9.9 µH | 47 mΩ |

- Working for the first row: √(12.6² − 2.02²) = 12.43 V. Less 9.96 V of back-EMF leaves 2.47 V. 2.47 / 56.7 = 43.6 mΩ hot, less 3.6, divided by 1.2145 for warm copper = 33 mΩ.
- If weak magnets cause the 10% loss, back-EMF drops too. The bad-day speed margin is then about 10%, not 1%. The page calls this "slightly harsh"; it is the largest term.
- The opposite case is not checked anywhere. A motor 10% *stronger* than printed needs about 12.9 V and would fail on speed. That is my what-if, not a known tolerance.

## What to change on the page

- Replace "the only motor here that passes" with "the only one that passes with the resistance values we chose".
- Give motor heat, not x1 heat, as the MAD 8318's bad-day failure, and tie it to 20.8 mΩ.
- Mark the ILM85x23 "too close to call" at 15:1 and 16:1.
- Replace the 31 and 33 mΩ lines with: measure resistance, inductance and back-EMF, then rerun the ratio study.
- Treat 2.4 K/W as "look closer" and 4.2 K/W as "reject".

## Sources opened

- [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) and [motor guide sheet](https://docs.google.com/spreadsheets/d/12vzz7XVEK6YNIOqH0jAz51F5VUpc-lJEs3mmkWP1H4Y). The shop refused me, so stock is unverified.
- TQ [servo-kit sheet Rev 0414](https://www.tq-group.com/filedownloads/files/products/robodrive/data-sheets/en/DRVA_DB_Servo-Kits_ILM_EN_Rev0414_Web.pdf), [ILM85x23 sheet](https://www.tq-group.com/filedownloads/files/products/robodrive/extended_data-sheets/DRVA_DB-ILM-Kits_ILM85x23_Rev201.pdf) page 2, [ILM-E sheet Rev 0107](https://www.tq-group.com/filedownloads/files/products/robodrive/data-sheets/en/DRVA_DB_Servo-Kits_ILM-E_EN_Rev0107_Web.pdf), and two shop pages ([ILM85x23](https://robodriveshop.tq-group.com/en/ILM85x23-VSS/311567-286841), [ILM-E85x13](https://robodriveshop.tq-group.com/en/ILM-E85x13-VSP/332806-332539)).
- maxon DT 85 M catalogue page 251 (local copy) and [EC 90 product page](https://www.maxongroup.com/maxon/view/product/607937).
- [Calibration article](https://blog-575.pages.dev/2025/04/24/improving-motor-constant-calibration-in-moteus) (mirror address), `vendor/moteus/docs/mpat.html`, `vendor/moteus/fw/thermistor.h`.
- [MAD 8318 reseller page](https://ozrobotics.com/shop/mad-components-8318-ipe-120kv-efficient-drone-motor/).
- Project: `studies/package/sweep.py`, `heat.json`, `studies/legratio/parts.py`, `sweep.py`, `points.csv`, `studies/gearing/front.py`, `catalog.py`, heat `REPORT.md` and `m8325s.md`, `topics/PACKAGE.md`.

## Limits

- Every margin here comes from the project's model or hand sums, not from hardware.
- Margins under about 5% are smaller than the input errors.
- Iron saturation for the TQ motors is my fit to TQ's 20% point at 8.31 N·m.
