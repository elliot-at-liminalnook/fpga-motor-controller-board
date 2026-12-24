# Review: is the M8325s still the best first motor?

*2026-12-23. Review of [motor-choice.md](motor-choice.md). Reading and hand arithmetic only. Nothing was measured.*

## Verdict

**"Buy one M8325s, on test" survives as the cheap first step. "No better-documented motor we found clearly beats it" does not.**

1. **A stronger rival was missed: the TQ ILM85x23.** By data sheet it makes less heat, has far more speed room and has less rotor inertia. It costs more, needs a housing, and has no published thermal resistance.
2. **The rule for switching to the MAD 8318 is one-sided.** The page says 3.7 K/W. Its own numbers give anywhere from 1.3 to 3.7.
3. **A true 32 mΩ winding would probably fail the bad day on speed, whatever the cooling.** The page treats it only as a heat question.

**Suggested change:** test one M8325s and one MAD 8318 side by side, not the MAD only after the first fails. Get a delta-parallel price for the ILM85x23.

*K/W: degrees of rise per watt; lower is better. Km: torque per square root of heat; higher is better. Bad day: motor 10% weak, 30% more resistance, twice the gear friction. Delta-parallel: one of four ways to connect the same coils; it gives the most speed per volt.*

## New evidence against the page

### A. The TQ ILM85x23 was in a sheet the page opened

| | M8325s | ILM85x23, delta-parallel |
|---|---:|---:|
| Km, N·m/√W | 0.437 | **0.48** |
| Heat at 1.33 N·m, cold copper | 9.3 W | **7.7 W** |
| Cooling allowed, expected / bad day | 5.7 / 2.8 K/W | **6.8 / 3.3 K/W** |
| Phase voltage at 12 rad/s, 15:1, 3.84 N·m (12.9 V usable) | about 11.6 V | **about 9.8 V** |
| Rotor inertia | 5.3 kg·cm² (our estimate) | **0.98 kg·cm²** |
| Mass | 840 g, complete | 620 g, no shaft, bearings or housing |
| Hold current, expected / bad day | 16.0 / 20.2 A | 20.2 / 25.4 A |
| Price | $149 | €634 net, star-serial version without sensors |

- *Source:* [TQ servo-kit sheet Rev 0414](https://www.tq-group.com/filedownloads/files/products/robodrive/data-sheets/en/DRVA_DB_Servo-Kits_ILM_EN_Rev0414_Web.pdf), "Basic data" and "Delta-parallel" tables: 66 mN·m/A, 25 mΩ and 78 µH between terminals, 10 pole pairs. Price: [TQ shop](https://robodriveshop.tq-group.com/en/ILM85x23-VSS/311567-286841), 7 to 9 weeks.
- *Heat by hand:* 0.066 / √(1.5 × 0.0125) = 0.482, which matches the printed 0.48. (1.33 / 0.48)² = 7.7 W.
- *Speed by hand:* 3.84 / 0.066 = 58 A. ⅔ × 0.066 × 180 = 7.9 V, plus 58 × 0.0125 × 1.33 = 1.0 V. The inductance part is 1,800 × 39 µH × 58 = 4.1 V. Combined at right angles: 9.8 V.
- *Type:* maker's specification, then our estimate. *Confidence:* high on the data, medium on the comparison.
- *Against it:*
  - The hold needs about 26% more drive current. At 15:1 the burst is near 58 A, almost at our 60 A limit. We did not check a bad-day burst or the drive's heat.
  - TQ says heating depends strongly on installation.
  - We found no price for the delta-parallel or temperature-sensor versions.
- *Affects:* the page's answer, table and finding 8. A search of the project's pages and studies found no mention of this motor.

### B. The switching point depends on how the MAD's 1.516 K/W is read

The page does not know whether 1.516 K/W is an average or a hottest winding. It therefore gives the MAD 1.5 to 3.0 K/W. Its break-even then uses only 3.03, the end that favours the M8325s.

| MAD 8318 resistance | M8325s runs hotter above, MAD at 3.03 | MAD at 1.516 |
|---|---:|---:|
| 20.8 mΩ, 11.5 W | 3.7 K/W | **1.9 K/W** |
| 15 mΩ, 8.3 W | 2.7 | **1.35** |
| 15 mΩ with the article's own 115 rpm/V, 7.7 W | 2.5 | **1.25** |

- *Example:* 11.5 × 1.516 / 9.3 = 1.87.
- *Meaning:* the M8325s guess of 1.3 to 2.7 K/W lies mostly inside this range. The page cannot say which motor runs cooler.
- *Mixed inputs:* the page pairs the article's 15 mΩ with the tool's 120 rpm/V. The [article](https://blog-575.pages.dev/2025/04/24/improving-motor-constant-calibration-in-moteus) lists 115.
- *Type:* estimate. *Confidence:* high on the arithmetic.

### C. At 32 mΩ, speed fails first

- *Value:* the project's 20 kHz speed margin is 8.7% expected and only **1.0%** on a bad day (`studies/legratio/points.csv:872-877`).
- *By hand, bad day:* 32 mΩ in place of 24 adds 0.008 × 1.3 × 1.33 × 56.7 A = 0.78 V, about 6% of the 12.9 V available. That is more than the 1.0% left.
- *Expected case:* it adds 0.008 × 1.33 × 46.3 = 0.49 V, about 4%. It still passes.
- *What to change:* the page's row "32 mΩ and over 2.1 K/W" should read "32 mΩ: fails the bad day at 15:1 at any cooling".
- *Also:* finding 6 says 24 or 32 mΩ "does not change it". That is true for heat only.
- *Type:* our calculation, then estimate. *Confidence:* medium-high. The ratio study should be rerun.

### D. The tool behind the MAD data stops that motor at 80 °C

- *Value:* `maxTemp: 80` (`vendor/moteus/docs/mpat.html:2797`). The page allows 110 °C and does not mention this.
- *Effect at 80 °C in 40 °C air:* copper resists 1.22 times more. Expected: 40 / (11.5 × 1.22) = 2.9 K/W allowed. Bad day: 40 / (23.6 × 1.22) = **1.4 K/W**, below even the 1.516 reading.
- *Caution:* the tool uses 80 for several other motors too, so it looks like a cautious default, not a MAD rating. We found no maker's limit.
- *Type:* code reading. *Confidence:* high on the number, low that it is a real limit.

## Verdict per finding

| Page finding | Verdict | Our evidence |
|---|---|---|
| **Hold torque, Km and heat sums** | Upheld | 1.33 N·m, 16.0 A, 9.3 W, 11.5 W, 25.7 W and 15.9 W all repeat |
| **1. EC 90 flat fails the hold** | Upheld, with a condition | Sheet values confirmed. See note 1 |
| **2. DT 85 M does not fit 9 cells** | Upheld | Sheet values confirmed, and 13.9 V at 15:1 repeats. The 741 g **includes** a stainless mounting flange; it is 517 g without |
| **3. MAD 8318 heat data** | Upheld, incomplete | All values are in `mpat.html:2792-2816`. The 80 °C cap is left out (D) |
| **4. MAD resistance doubt** | Upheld, now leans to 15 mΩ | See note 2 |
| **5. Drive readings are weak evidence** | Partly upheld | See note 3 |
| **6. 18 A covers expected, not bad day** | Upheld for heat | We reopened the first tab: 60 A assumes "Extremely good forced air cooling". We did not reopen the 30% curve |
| **7. Newer maxon motors scale to 2.9 and 2.1 K/W** | Arithmetic upheld, weak evidence | Three maxon motors scale to 2.1, 2.9 and 5.7. That spread shows mass is a poor guide |
| **8. TQ offers no easy way out** | **Overturned for TQ** | See A. "Cooling unknown" also omits TQ's rated 1.44 N·m for the ILM85x13, above our 1.33, though its test mounting is not stated. Tecnotion not rechecked |
| **9. Maker prints no thermal resistance or inertia** | Upheld | Motor page and guide sheet reread. The sheet's 1.00E-04 kg·m² is a general input, not this motor |
| **Fix to `catalog.py`** | Upheld | Line 37 uses 20.8 mΩ with no note |

**Note 1, EC 90.** The failure rests on counting the winding-to-case part twice, for one phase carrying the peak while held still. That is sound physics for the unlucky rotor angle.
- Counted once, the winding settles near 98 °C and passes.
- Counted twice, with copper resistance following temperature, it settles near **138 °C**, not the page's 131. The page used copper at 110 °C.
- Its 4% speed miss assumes no field weakening (extra current that buys speed). Our project leaves that off for x1 (`topics/CURRENTCHECK.md:217`), so the miss stands.

**Note 2, MAD resistance.** A search extract of a [reseller page](https://rcdrone.top/products/mad-8318-ipe-kv100-kv120-brushless-motor) gives 29 mΩ for the 120 KV motor.
- If that is between two leads, as is usual, one phase is 14.5 mΩ. This agrees with the article's 15.
- The page itself refused us, so the lead-to-lead reading is unverified. *Confidence:* low to medium.

**Note 3, drive readings.** The 55% error, 2% average, 18% spread and 53% worst case are confirmed.
- The 55% belongs to the **moteus c1**, the small finger drive. The article blames removed dead-time compensation.
- It therefore says little about an ODrive S1. "33% too high would not be surprising" is a guess.

## What we could not settle

- The M8325s's cooling, resistance and inertia. No outside measurement turned up in two general searches and three forum threads.
- Whether the MAD's 1.516 K/W is an average or a hottest winding. The file does not say.
- Current M8325s stock and price: the shop refused us.
- We did not recheck the ILM85x13 or DT sensor-ring prices, the DT brochure's peak torque, or the 360 W maxon page.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question | Why it matters | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| **1. Does the ILM85x23 pass the full ratio check?** | It may beat the M8325s | Add the delta-parallel winding to the ratio study, 10:1 to 15:1, with drive heat and a guessed housing mass | Passes speed at 15:1 with about 3 V spare | Drive heat or the 60 A limit fails it on a bad day | Light, first |
| **2. Does 32 mΩ fail on speed?** | Changes the pass line for the first test | Rerun 15:1, 20 kHz with 32 mΩ | Bad day about 5% short | It still passes | Light, first |
| **3. Which motor runs cooler?** | Replaces the 3.7 K/W rule | Clamp an M8325s and a MAD 8318 on the same plate. Same torque, a sensor on each phase, 90 minutes | Too close to call | A difference over 20% in rise | Hardware, high |

Keep everyone out of reach of a powered or loaded joint.
