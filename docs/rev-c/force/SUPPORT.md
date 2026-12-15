# A small squeeze can tell the hand when to lift

**A flat lifting force has two meanings.** The object might have left the table, or the fingers might be sliding past it. Try a little more grip while the table still supports the object. If lifting force rises again, keep moving slowly. This test eliminated three early lift decisions in 256 simulated pickups, including one in a fresh set. It still depends on sensor quality, a firm enough surface and time to test the grip.

This builds on the [two-finger trials](PICKUP.md). We use the same 100–330 g masses, separate simulated motors and variable contacts. Each finger starts at 1 N. The hand moves up 20 mm. The test uses a **7.5 N request ceiling and 8 N actual force screen per finger**. These are simulation choices. They say nothing about what an egg, berry or human can tolerate. The controller cannot measure damage.

## The new test needs two kinds of force

Each finger measures the inward squeeze and the upward load. The controller uses the average squeeze and the sum of the loads. It can ignore the separate small patch and the optical displacement sensor used in the earlier study. This could simplify the fingertip. We still need a credible shear transducer. Normal pressure alone cannot give the supported weight.

1. Move upward at 2 mm/s. Estimate load growth over 12 ms windows. Look for a window with growth below 16 mN or 17% of the best rise. Wait until the total lifting force exceeds 80 mN. Filter readings at 90 Hz after 1 ms sampling and 1–4 ms transport.
2. Increase grip by at least 16% toward the test target, subject to the ceiling. Estimate effective friction from total load divided by twice the squeeze. Use the lowest estimate seen so far, floored at 0.22. Ask for 22% reserve over the current observed load at that friction. A coefficient below the floor can defeat the test.
3. Continue slowly. Reject this apparent lift if load increases by more than the larger of 7% or 16 mN. Try again at the next plateau. Accept a sustained plateau after a measured squeeze increase, or after a previous test when pressure already offers over 9.6% reserve at the estimated friction. After confirmation, continue slowly for 10 ms, then accelerate along a smooth 320 ms path.

The [implementation](../../../revc/force/bench/support.hpp) sees only delayed readings and commanded hand motion. The [object simulation](../../../revc/force/bench/object.hpp) independently determines true height, motion on the pads and contact force. The arm follows its trajectory exactly. The object cannot rotate. The contacts have no adhesion.

## A premature lift can survive the first check

The [original pressure test](../../../revc/force/evidence/recovery.csv) missed two false plateaus in cases 13 and 87 of set 509078. The load **fell** as friction changed from sticking to sliding. By the 26 ms decision it had recovered enough to look acceptable. It was still rising. The hand accelerated while the object was on the table.

Adding 5 ms fixed [both examples](../../../revc/force/evidence/departure_errors.csv). Checking the slope alone also worked on those cases. We kept both a 40 ms observation and a growth check below 38% of the previous maximum after the squeeze. A separate guard asks whether the early rise can clear 44 mN per 12 ms, estimated over the commanded initial travel. If it cannot, the simulated hand cancels upward travel after approximately 0.15 mm. An abort keeps pressure and cannot serve as a safe release or an unpowered hold.

## A sliding object needs extra force to stop

At 40% support loss for 10 ms an initially stationary object falls 0.196 mm. If grip can then support 120% of its weight, stopping takes another 20 ms and 0.392 mm. Merely restoring **100%** leaves downward speed unchanged. The [independent calculation](../../../revc/force/arrest.py) uses constant acceleration before and after the squeeze. It also tests a nonzero initial speed.

The [18 numerical checks](../../../revc/force/evidence/catch_distance.csv) include six cases that never stop. Finite pad elasticity adds distance. At 50 kN/m per pad, about 72 mm/s initial downward speed and a 6 ms wait at 67% support followed by 190% support, the ideal distance is 0.966 mm. The simulation gives 0.982 mm. The constant-friction segments agree to within 0.1 µm. These checks test the equations and numerical implementation. Real sliding friction, pad elasticity and vibration remain unmeasured.

## Rapid correction mostly changes the distance fallen

We reduced both friction coefficients by 45% at 0.80 s without warning. Of 128 simulated attempts, 118 had reached the hold with at least 15 mm of height. We counted a catch only when height then stayed above 1 mm. The [distances](../../../revc/force/evidence/reaction.csv) include failed catches. The peaks cover all 128 attempts.

| Response on the same contacts | Caught / 118 | Median fall | 90th percentile | Peak pressure force |
|---|---:|---:|---:|---:|
| Leave grip unchanged | 1 | 19.74 mm | 19.84 mm | 7.41 N |
| Increase grip at 185 N/s after sustained loss | 104 | 3.78 mm | 19.54 mm | 7.73 N |
| Update the target faster and refine it for 5 ms | 105 | 1.39 mm | 19.49 mm | 7.73 N |
| Also raise the reference speed briefly | 105 | 0.45 mm | 19.49 mm | **8.04 N** |

The last controller exceeded the 8 N screen twice. It estimated weight during departure, predicted the extra load from planned arm acceleration and reacted when support fell by 18% for 1 ms. It asked for 18% spare at the measured deficit, up to twice the pre-event pressure and at most 7.5 N. It allowed the target to grow at 1,600 N/s and its position reference to shift at 220 mm/s for 32 ms. Those are controller settings. No physical motor, sensor or independent protection path has demonstrated them.

The [next controller](../../../revc/force/qualification.py) tapered the final approach above 5 N. It also integrated persistent small deficits during hold, allowing 2.4% mismatch and triggering at 2.5 mm/s estimated lost velocity. That caught [four slow slides](../../../revc/force/evidence/recovery_debug.csv) missed by the original threshold. The remaining nine failures in this set required over 7.5 N to stop sliding in the constant-friction approximation.

A separate [16-case comparison](../../../revc/force/evidence/wrist_dip.csv) let the hand briefly follow the downward motion. The 20 mm/s version reduced median sliding from 0.351 to 0.178 mm among 15 held objects. Median fall increased from 0.394 to 1.056 mm. Both caught 14. This trial used an ideal arm and increased reference speed throughout for all variants. A falling object can travel farther even when it moves less relative to the skin.

## The revised grip still drops objects and runs out of motion

The [final test](../../../revc/force/evidence/departure.csv) used the integrated deficit, taper and revised departure check. The disturbance now came at 1 s. We observed another 450 ms. Set 509078 had informed the departure change. Set **868312** was fresh. Each row covers 128 attempts.

| Set | Friction | Early lifts | Caught | Caught within drive, stroke and pressure limits | Recovered | Median / 90th percentile fall |
|---|---|---:|---:|---:|---:|---:|
| 509078 | Baseline | 0 | 128 | 126 | 126 | under 1 µm / under 1 µm |
| 509078 | 45% loss | 0 | 118 | 107 | 107 | 0.460 / 1.066 mm |
| 868312 | Baseline | 0 | 128 | 127 | 127 | under 1 µm / under 1 µm |
| 868312 | 45% loss | 0 | 119 | 109 | **108** | 0.469 / 0.901 mm |

Recovery also requires a final height of 18 mm and less than 0.1 mm variation over the last 50 ms. In the fresh disturbance set, **ten catches** exceeded 8 mm of travel and one more failed final height. Peak contact force was 7.876 N. Simulated peak phase current was 2.28 A. The first decision took a median 5 ms and a 90th percentile 6 ms from the imposed change. This is decision time before the grip closes. No target processor timing was measured. Adding an optical departure check changed neither catch count nor recoveries.

Each of the nine drops in the fresh set required **7.72–10.54 N** per finger while sliding by the friction model. Two also exceeded 8 N at rest. An ideal stationary hand with a 7.5 N sustained command cannot rely on catching these. The mechanical options are better traction, more contact area where it raises traction, added support or a higher verified object force limit. More compute cannot supply missing friction.

## The hand still needs to know when its test is invalid

A 10 ms sensor transport delay cost time but produced no false departures in 32 trials. At 450 N/m tangential stiffness on each pad the new guard aborted all 32. That prevented the false confidence seen in the [earlier soft-pad test](../../../revc/force/evidence/probe_stress.csv) but left every object on the table. Raising the whole-pad noise per finger from 2–6 mN to 35 and 71 mN root mean square produced 3 and 16 early decisions in 32 each. At the higher noise the controller also made eight premature corrections without a disturbance.

The exact duplicate check caught identical frozen shear packets in the original 24-case fault test. A biased, replayed or noisy frozen output can pass it. A sudden unloading may also mean the user is taking the object. The rescue law would squeeze harder. **Only a task that explicitly permits this response could use it.** An independent limit must still veto force, travel and energy outside its permission. A powered grip cannot support an indispensable load on loss of power. This software study leaves the [protection holds](../../../VERIFICATION.md) in force.
