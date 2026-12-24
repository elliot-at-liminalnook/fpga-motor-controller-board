# Magnets and torque lost at high current: what our 60 A setting risks

*Written 2026-12-23. Reading and hand arithmetic only. We measured nothing and ran nothing.*

*Corrected on 2026-12-23. Where this page and [REPORT](REPORT.md) differ, use REPORT. The 85 A total is not a leading magnet risk: the part that opposes the magnets stops at 60 A. The 5% torque loss is a guess, not a design input.*

## The answer

**A true 60 A limit is unlikely to hurt this motor's magnets.** It is inside the maker's rating: 60 A with forced air, 80 A for 3 seconds. By hand, 60 A can cancel at most about a fifth of the magnets' field. That is a problem only if the magnets are a plain, low-temperature grade and also hot. The maker does not say which grade they are.

**Torque lost to saturation is probably small too, nearer 5% than 25%.** *Saturation* means the iron is nearly full of magnetic field, so extra current adds less torque. We compared the M8325s with four similar motors that were measured. The two sizes we checked, field added by current and torque per stator volume, both put it beside the one that lost nothing. This is an estimate. Nobody has published the curve for this motor.

**The real magnet risk is current that the 60 A setting does not control:**

1. **A short through the windings.** At 12 rad/s of the joint and 15:1, by hand, about 223 A flows. About 177 A of it pushes directly against the magnets.
2. **A drive fault.** Our own simulations reached 162 A and 264 A ([Package](../../topics/PACKAGE.md), line 218).
3. **The drive's own voltage protection.** `servo.max_current_A` limits two parts of the current separately. Together they can reach 85 A.

**Heat costs torque even when nothing is damaged.** Magnets at 82 °C give about 6 to 7% less torque. This comes back when they cool.

| Loss at 60 A, M8325s | Amount | Comes back? | Basis |
|---|---:|---|---|
| Saturation | about 5% (0 to 25% not excluded) | yes, at lower current | our estimate |
| Warm magnets, 57 K above set-up | 6 to 7% | yes, on cooling | maker's magnet data and one published test |
| Both, at 60 A | 4.98 falls to about 4.4 N·m | yes | hand |
| Lasting damage from a correct 60 A | not expected; unproven | **no** | hand, grade unknown |
| Lasting damage from a bare short when hot | possible with plain grades | **no** | hand, grade unknown |

## Words

- **Flux linkage, ψ:** how much magnet field one winding catches. It sets torque per amp.
- **q current:** the part of the current that makes torque.
- **d current:** the part that makes no torque. Negative d current pushes against the magnets.
- **Coercivity, Hcj:** how strong an opposing field a magnet stands before it loses most of its strength. It falls quickly with heat.
- **Knee:** the point on the magnet's curve where loss becomes permanent. It lies somewhat below Hcj.
- **Grade letters:** N42 and N52 are plain magnets. H and SH are made for heat.

## What it would change in our design

1. **Keep `servo.max_current_A` at 60 for the first test.** We found no magnet reason to lower it. At 15:1 the example leg's 34.56 N·m peak needs about 28 A cold, before friction and acceleration.
2. **Do not count the 60 A setting as magnet protection.** Add a separate limit on the total, √(d² + q²), if we write firmware. 80 A for 3 s is the only published ceiling.
3. **Keep field weakening off**, as Package already says. It uses negative d current on purpose.
4. **Prefer a resistor in any circuit that shorts the windings.** [Shorting](../landing/shorting.md) covers this in detail.
5. **Record magnet strength before the first powered test, and after every fault.** Turn the unpowered motor and compare its voltage at the same temperature. This is the only cheap way to see lasting damage.
6. **Ask the maker for the magnet grade and the largest safe d current at 100 °C.** The question is free. Sending it needs the owner.
7. **Do not lower the gear ratio on this page's estimate.** The torque test in [Leg ratio](../../topics/LEGRATIO.md) still decides 12:1.

## Hand calculation

Inputs are the maker's: 0.083 N·m/A, 20 pole pairs, 9.9 µH and 24 mΩ per phase.

**How strongly can the current oppose the magnets?**

- Flux linkage: 0.083 / (1.5 × 20) = 2.77 mWb.
- Winding's own flux at 60 A: 9.9 µH × 60 A = 0.594 mWb.
- Ratio: 0.594 / 2.77 = **21%**. At 80 A it is 29%.
- Current that would cancel the magnets fully: 2.77 mWb / 9.9 µH = 280 A.

Part of the winding's flux never reaches the magnets, so 21% is on the high side for the average. Local spots beside the stator slots can be worse. We could not calculate those without the motor's drawing.

One user's drive read 14.3 µH instead of 9.9 ([M8325s page](m8325s.md), finding 3). Then 60 A gives 31% and full cancellation comes at 193 A.

**Bare short at 12 rad/s, 15:1, with 3.1 mΩ of drive resistance**

- Rotor: 12 × 15 = 180 rad/s. Electrical: 180 × 20 = 3,600 rad/s.
- Voltage: 3,600 × 2.77 mWb = 9.96 V.
- Reactance: 3,600 × 9.9 µH = 35.6 mΩ. Resistance: 24 + 3.1 = 27.1 mΩ.
- Total: √(35.6² + 27.1²) = 44.7 mΩ. Current: 9.96 / 0.0447 = **223 A**.
- d part: 223 × 35.6 / 44.7 = **177 A**, or 63% of the magnets' field.

This assumes no saturation and steady speed. The first milliseconds can be higher.

**Is that enough to damage a magnet at 100 °C?**

We assume the magnet works at 80% of its full field with no current. That share is a guess for this kind of motor. The field inside is then H = Br × (1 − 0.8 × (1 − x)) / 1.332 × 10⁻⁶, where x is the share cancelled.

Example, N52: Br = 1.45 T × (1 − 0.0012 × 80) = 1.311 T. At 60 A, 1 − 0.8 × 0.79 = 0.368. H = 1.311 × 0.368 / 1.332 × 10⁻⁶ = 362 kA/m. Hcj = 875 × (1 − 0.0062 × 80) = 441 kA/m.

| Grade at 100 °C | Hcj left, kA/m | Field at 60 A | Share of Hcj | Field in the short | Share of Hcj |
|---|---:|---:|---:|---:|---:|
| N52 | 441 | 362 | 82% | 693 | **157%** |
| N42 | 481 | 328 | 68% | 628 | **131%** |
| N48H | 693 | 347 | 50% | 664 | 96% |
| N42SH | 892 | 327 | 37% | 626 | 70% |

- **60 A passes for every grade here, but N52 has little room.** With a 70% working point instead of 80%, N52 reaches 100%.
- **A bare short exceeds plain grades when hot.** N48H is on the edge.
- **At 80 °C and 60 A** N52 is at 68% and N42 at 56%.
- The N42 and N52 heat figures are measured only to 80 °C and 60 °C. The 100 °C values stretch them.
- N42 and N52 are already past their usual limits of 80 °C and 65 °C here, before any current.

**How hot are the magnets?** Unknown. Our model takes their rise as 0.6 of the winding's. For a 110 °C winding in 40 °C air: 40 + 0.6 × 70 = 82 °C. The 0.6 is our guess.

**Torque left at 60 A**

- Cold and ideal: 0.083 × 60 = 4.98 N·m.
- With our saturation guess: 4.98 / (1 + (60/258)²) = 4.72 N·m.
- With magnets 57 K warmer: × (1 − 57 × 0.00107) = 4.44, or × (1 − 57 × 0.0012) = 4.40 N·m.

## Findings

**1. The maker allows 60 A, and gives no magnet limit.**
- *Value:* 40 A free air, 60 A forced air, 80 A peak for 3 s. Phase amplitude.
- *Conditions:* air, winding and magnet temperatures are not stated.
- *Source:* [ODrive Motors, M8325s 100KV table](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html). The [EU shop page](https://eu.odriverobotics.com/shop/motor-with-encoder-magnet-m8325s-100kv) names no magnet either.
- *Type:* maker's specification. *Confidence:* high for the numbers. Medium that they imply magnet safety, because the maker does not say so.
- *Affects:* `topics/PACKAGE.md:136`.

**2. Small motors of this type lose 21 to 25% of their torque per amp near 50 to 58 A. One larger one loses none.**
- *Value:* see the table in finding 3.
- *Source:* moteus `docs/mpat.html:2764-2870` at `dfd74db6` (maker's fits); U8Lite from [Hsieh, Yeon and Herr](https://www.mdpi.com/2076-0825/12/8/318), analysed in [Motor evidence](../../EVIDENCE-MOTORS.md).
- *Type:* measured, then fitted. *Confidence:* high for those motors. We did not find how far the MAD8318 fit was tested in amps.
- *Affects:* `topics/LEGRATIO.md`, `topics/PACKAGE.md:113`.

**3. The M8325s should behave like the motor that lost nothing.**
- *Claim:* loss follows how much field the current adds, compared with the magnets: Lq × I / ψ. Torque per stator volume gives a similar picture.
- *Type:* our estimate from makers' data. *Confidence:* medium. Four motors is few, and the M8325s has one published inductance, not separate d and q values.
- *Affects:* `studies/gearing/catalog.py:39` (the 258 A guess), `EVIDENCE-MOTORS.md:44`.

| Motor | Current | ψ, mWb | Lq, µH | Lq × I / ψ | Torque per stator volume | Torque lost |
|---|---:|---:|---:|---:|---:|---:|
| be8108 | 57.83 A | 1.95 | 53.2 | 1.58 | 65 N·m/L | 25% |
| mj5208 | 57.83 A | 2.60 | 45.8 | 1.02 | 72 N·m/L | 23% |
| U8Lite | 49.7 A | 2.68 | 45.6 | 0.85 | not worked out | 21% |
| MAD8318 | 57.83 A | 2.20 | 19.2 | 0.51 | 41 N·m/L | 0% |
| **M8325s** | **60 A** | **2.77** | **9.9** | **0.21** | **37 N·m/L** | **unknown** |
| M8325s, user's reading | 60 A | 2.77 | 14.3 | 0.31 | 37 N·m/L | unknown |

- Example: mj5208, ψ = 8.3 / 304 / (1.5 × 7) = 2.60 mWb. 45.8 µH × 57.83 A = 2.65 mWb. Ratio 1.02.
- The project's 258 A guess already came from torque per stator volume. Lq × I / ψ is the new, separate check.
- Stator volume is read from the model name: 8325 as 83 mm across and 25 mm long. That is a common habit, not confirmed by ODrive.
- **What argues against us:** a motor designed with very thin teeth could already be near saturation from its magnets alone. Low inductance would not reveal that.

**4. Published "torque constants" of robot motors were usually measured far below 60 A.**
- *Value:* U8 tested at −5 to 5 A, result 0.141 N·m/A. RI50 tested at −8 to 8 A, result 0.105 N·m/A. Both motors were held still.
- *Source:* [Lee, Pan and Rouse](https://par.nsf.gov/servlets/purl/10297861), system identification section, pages 3 and 5; [Urs and others](https://arxiv.org/abs/2202.12365), sections 4.2 and 5.2.
- *Type:* measured. *Confidence:* high.
- *Meaning:* a straight line at 5 A says nothing about 60 A.
- *Affects:* any page that takes a constant from such a paper.

**5. Robot builders treat saturation and magnet damage as two separate limits.**
- *Claim:* above the saturation torque, torque per amp falls and software can correct it. Above a higher torque the stator starts to damage the magnets.
- *Source:* [Wensing and others, MIT Cheetah actuator](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf), figure caption on page 8 of the authors' copy. It gives no current for either limit in the text we searched.
- *Type:* published design explanation. *Confidence:* high for the principle, no value for ours.
- *Affects:* this page.

**6. Heat weakens every grade by the same small amount, but plain grades lose their resistance much sooner.**

| Grade | Br at 20 °C | Least Hcj at 20 °C | Br per °C | Hcj per °C | Measured up to |
|---|---:|---:|---:|---:|---:|
| [N42](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N42-151021.pdf) | 1.315 T | 955 kA/m | −0.12% | −0.62% | 80 °C |
| [N52](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N52-151021.pdf) | 1.450 T | 875 kA/m | −0.12% | −0.62% | 60 °C |
| [N48H](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N48H-151021.pdf) | 1.390 T | 1,273 kA/m | −0.12% | −0.57% | 120 °C |
| [N42SH](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N42SH-151021.pdf) | 1.310 T | 1,592 kA/m | −0.12% | −0.55% | 150 °C |

- *Type:* maker's specification, typical curves. *Confidence:* high for these magnets. Nothing links them to the M8325s.
- *Affects:* `joint/outside/data.py:12, 27`, which uses −0.107%.

**7. A grade's temperature limit is not one number.**
- *Value:* one seller lists 80 °C for N42, 65 °C for N52, 120 °C for 48H and 150 °C for SH. Another agrees on 80, 120 and 150 °C, but lists 60 °C for N52.
- *Sources:* [supermagnete](https://www.supermagnete.de/eng/physical-magnet-data); [e-magnets UK](https://e-magnetsuk.com/introduction-to-neodymium-magnets/temperature-ratings/). Both say shape or the surrounding magnetic circuit matters.
- *Type:* maker's specification (sellers). *Confidence:* high that they differ on N52. Thin magnets in a motor are the hard case.
- *Affects:* any future magnet limit in `PARTS.md`.

**8. The moteus current limit applies to d and q separately.**
- *Claim:* each is held to ±60 A on its own. The total can reach √(60² + 60²) = 85 A.
- *When:* only if the drive is also adding d current. When the supply rises too far, it adds *negative* d current, the direction that opposes the magnets.
- *How much:* 1 A for every 0.025 V above the start point. With our `servo.max_voltage` of 47.8 V that starts at 44.8 V and reaches 60 A at 46.3 V.
- *Source:* `vendor/moteus/fw/bldc_servo_control.h:1094-1104` and `1464-1484`; `bldc_servo_structs.h:658-661`.
- *Type:* code reading. *Confidence:* high for the two limits. Medium for 85 A in practice: the power limit or a hot-drive cut may act first.
- *Affects:* `topics/PACKAGE.md:136, 138`. Our clamp starts lower, so this needs a dead clamp.

**9. A wrong angle turns torque current into magnet-opposing current.**
- *Claim:* with 20 pole pairs, a quarter of an electrical turn is 4.5° at the motor, or 0.3° at the joint. All 60 A may then push against the magnets.
- *Value:* still the same 21%, as long as the drive holds 60 A.
- *Type:* estimate. *Confidence:* high for the geometry, medium for the result.
- *Affects:* fault cases in `topics/PACKAGE.md:218`, where the drive did not hold its limit.

**10. For neodymium magnets, the hot motor is the dangerous one.**
- *Value:* the current that damages 1% of the magnet volume falls as the magnets warm. In the paper's cold case, 20 °C, it was about 11 times the drive's maximum current.
- *Conditions:* car motors with magnets buried in the rotor.
- *Source:* [Politecnico di Torino, ECCE 2023](https://iris.polito.it/bitstream/11583/2985704/1/ECCE2023_safeStateModes.pdf), section II-D and figure 5, pages 4 to 6.
- *Type:* simulation. *Confidence:* high for the direction, low for transfer of the number.
- *Affects:* test order. Do fault tests with a cold motor first.

**11. Lasting damage can feed itself.**
- *Claim:* a magnet weakened by one short is weakened further by the next.
- *Source:* [Chalmers report 2016:1](https://publications.lib.chalmers.se/records/fulltext/248962/local_248962.pdf), introduction, page 6 of the PDF. The authors put it as a possibility.
- *Type:* published reasoning, not measured. *Confidence:* medium.
- *Affects:* step 5 of the design list above: check after every fault.

**12. The best motor-side temperature rule we found in our drive's own tools is 80 °C.**
- *Value:* the moteus performance tool uses `maxTemp: 80` for the mj5208, MAD8318 and be8108.
- *Source:* `vendor/moteus/docs/mpat.html:2769, 2797, 2853`.
- *Type:* code reading. *Confidence:* high for the value. The file gives no reason, so we cannot say it is a magnet limit.
- *Affects:* `topics/PACKAGE.md:153`, which allows 110 °C.

## Contradictions with our pages

| File and line | It says | What we found |
|---|---|---|
| `EVIDENCE-MOTORS.md:44` | If it behaves like two small motors, 57.83 A gives 26 to 27 N·m at 8:1 | Relative to their magnets, those motors add about 5 to 7.5 times more field with current. The MAD8318 is the closer match |
| `EVIDENCE-MOTORS.md:126` | Run the bench with `flux_half_a` at 91 to 102 A | Fair as a stress case. Too harsh as the expected M8325s |
| `topics/PACKAGE.md:113, 229` | "Loses torque like the small U8" fails the bad day | Still a valid warning. We now think it unlikely, not excluded |
| `topics/PACKAGE.md:136` | `servo.max_current_A` 60 is "just above the bad-day burst" | It limits d and q separately. The total can reach 85 A |
| `joint/outside/data.py:27` | Magnets lose 0.107% per °C | Magnet maker: 0.12%. At 57 K this is 6.8% instead of 6.1%, a small error |
| `topics/PACKAGE.md:58` | A bad day has a motor 10% weaker | Warm magnets alone use 6 to 7 of those 10 points. About 3 remain for a weak unit or lasting damage |

We agree with `topics/GEARING.md:148`: about 5% loss is the better guess, and only a test settles it.

## What remains unknown

- **Magnet grade, thickness and temperature limit of the M8325s.** Not on the maker's motor page, kit guide or EU shop page.
- **Its torque curve above 40 A.** Not found.
- **Its magnet temperature in use.** Our 0.6 share is a guess.
- **Lasting magnet damage measured on any drone-type motor.** We found none. This search was weak: the shared web-search budget had run out before we started. We opened known addresses and followed local references only. A proper search is still owed.
- **Local field beside the slots**, which could exceed our average.
- **How long a short can last before damage.** Our sums treat it as immediate.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**A. Torque against current to 60 A**
- *Question:* does the M8325s lose 5% or 25%?
- *Why:* it decides 12:1 and the bad day.
- *Method:* clamped motor, torque sensor, pulses under 1 s, several angles, winding cool. Go up in 10 A steps. Step 1 in Leg ratio already asks for this.
- *Expected by hand:* 3.24 N·m at 40 A and 4.72 N·m at 60 A.
- *Would change our minds:* below 4.2 N·m at 60 A.
- *Load:* hardware. *Priority:* high.

**B. Magnet strength before and after**
- *Question:* has any test weakened the magnets for good?
- *Why:* damage is silent. The drive would just draw more current.
- *Method:* motor disconnected from the drive. Turn it at a steady, measured speed and record the voltage between two leads. Note the rotor temperature. Repeat after each fault test, once cooled to the same temperature.
- *Expected by hand:* at 300 rpm, 31.4 rad/s × 20 × 2.77 mWb = 1.74 V per phase, 3.01 V peak between leads. No change beyond 1%.
- *Would change our minds:* a drop over 2% at equal temperature.
- *Load:* hardware, small. *Priority:* high. Do it on the day the motor arrives.

**C. How much torque does heat cost?**
- *Question:* is it 6 to 7% at our limit, and is 0.6 a fair share?
- *Why:* it uses most of the bad day's 10%.
- *Method:* repeat B straight after a long warm run, and again while cooling. Log winding and outer-rotor temperature.
- *Expected by hand:* 0.107 to 0.12% less voltage per °C of magnet warming.
- *Would change our minds:* over 9% loss at a 110 °C winding.
- *Load:* hardware. *Priority:* medium.

**D. Total current when the supply rises**
- *Question:* does the drive really pass 60 A in total?
- *Why:* the setting may not mean what we think.
- *Method:* in the existing bench with the maker's code, ask for 60 A of torque current while raising the supply from 44 to 47 V. Record d, q and the total.
- *Expected by hand:* d = −48 A at 46.0 V, total 77 A. d = −60 A at 46.3 V, total 85 A.
- *Would change our minds:* a total that never passes 60 A.
- *Load:* light. *Priority:* medium.

**E. d current in every simulated fault**
- *Question:* which fault opposes the magnets most?
- *Why:* our records give total amps. Only the negative d part matters here.
- *Method:* add the lowest d current to the fault records for the frozen encoder, frozen processor and shorted windings.
- *Expected by hand:* about −177 A for a bare short at 12 rad/s and 15:1, more in the first swing.
- *Would change our minds:* any likely fault beyond −200 A, or none beyond −80 A.
- *Load:* light if stored runs hold d current, otherwise heavy. *Priority:* medium.

## Sources opened

| Source | What we read |
|---|---|
| [ODrive Motors](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), [S1 kit guide](https://docs.odriverobotics.com/v/latest/guides/s1-kit.html), [EU shop](https://eu.odriverobotics.com/shop/motor-with-encoder-magnet-m8325s-100kv) | Ratings and constants, through a text extractor. No magnet data in any |
| Arnold data sheets N42, N52, N48H, N42SH (linked in finding 6) | Tables and notes, read directly. The curves themselves were not read |
| Arnold data sheets [N45SH](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N45SH-151021.pdf) and [N52M](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N52M-151021.pdf) | Tables. Not used in the sums |
| [Arnold talk on temperature coefficients](https://www.arnoldmagnetics.com/wp-content/uploads/2017/10/Understanding-and-Using-Reversible-Temperature-Coefficients-Constantinides-Magnetics-2010-psn-hi-res.pdf) | Word search. It says the knee can move differently from Hcj, which is why we call our shares rough |
| [supermagnete](https://www.supermagnete.de/eng/physical-magnet-data), [e-magnets UK](https://e-magnetsuk.com/introduction-to-neodymium-magnets/temperature-ratings/), [Arnold grade list](https://www.arnoldmagnetics.com/products/neodymium-iron-boron-magnets/) | Temperature limits by grade, through a text extractor |
| [Hsieh, Yeon and Herr](https://www.mdpi.com/2076-0825/12/8/318) | Method and limits. It mentions magnet damage only as a general risk |
| [Lee, Pan and Rouse](https://par.nsf.gov/servlets/purl/10297861), [Urs and others](https://arxiv.org/pdf/2202.12365) | Torque-constant sections |
| [Wensing and others](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf) | Passages on saturation and magnet damage |
| [Torino, ECCE 2023](https://iris.polito.it/bitstream/11583/2985704/1/ECCE2023_safeStateModes.pdf), [Chalmers 2016:1](https://publications.lib.chalmers.se/records/fulltext/248962/local_248962.pdf) | Passages on magnet damage, found by word search |
| [World Electric Vehicle Journal 15(11), 536](https://www.mdpi.com/2032-6653/15/11/536) | Through a text extractor. A 12-slot, 14-pole motor took a cold short without expected damage. No amps or degrees given |
| [T-Motor U8 Lite](https://store.tmotor.com/product/u8-lite-kv85-u-efficiency.html), [CubeMars RI80](https://www.cubemars.com/goods-1163-RI80.html) | Neither names a magnet grade or a magnet temperature limit |
| moteus code and `mpat.html`, our gearing catalogue, joint inputs and project pages | Lines named above |

**Could not open:** the US ODrive shop and the mjbots shop (refused, too many requests); K&J Magnetics (refused); B. Katz's MIT thesis on a low-cost actuator (summary only, the file was refused); an Aalto University thesis address we tried for magnet damage in motors (blocked, contents unverified); a frameless-motor data sheet from TQ (moved).
