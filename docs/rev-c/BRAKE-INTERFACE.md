# A brake controller can consume the entire stopping allowance

**Keep a separate support path and check the time from fault to resisting torque.** The heavy joint's slower stroke allows just 6.62 ms before the coil begins to switch off in the size 90 example. Including 0.10 J of additional positive work cuts that to 4.16 ms. One commercial controller specifies 7 ms in its introduction and 8 ms in its detailed manual. Either time can exhaust the allowance. The comparison does not establish how fast a physical brake will close.

## One delayed switch can invalidate an otherwise useful speed

The [motion study](COAST-ROOM.md) estimates travel with 15° of example space. Keep its 17.28 N·m gravity load, 0.33° allowance for all relative travel, 20% longer mechanical response and a 97 ms stroke with a 12 to 1 primary gear. Test a separate 10 to 1 backup.

| Delay from the failure to switching off the coil | Size 90, ordinary energy | Size 90, add 0.10 J | Size 100, add 0.10 J |
|---|---:|---:|---:|
| Earlier 3 ms example | 13.06° | 14.36° | 10.96° |
| 7 ms module case alone | 15.21° | 16.64° | 12.74° |
| 8 ms module case alone | 15.77° | 17.23° | 13.21° |
| 3 ms external detection plus 8 ms module | 17.53° | 19.08° | 14.65° |

The last [size 100 result](../../revc/evidence/brake-interface-response.csv) uses 56.7 N·m of resisting torque and needs at least 54.05 N·m to satisfy this particular calculation. There is room for at most 0.573° of relative path motion. A path of 4,000 N·m/rad deflects 0.81° under 56.7 N·m. The [stiffness study](LOAD-PATH.md) must therefore carry through to moving operation. The heavier backup adds 140 g and 1.3 W while open per heavy joint. It still misses the fast stroke. A larger brake alone does not solve this problem.

## Compare the fault response before pricing a module

- [Mayr ROBA SBCplus type 021.100.2](https://www.mayr.com/produkte/dokumentationen/elektrische-komponenten/roba-sbcplus/b.021100.2.en.pdf#page=3) reports up to 7 ms. The [included Pilz PNOZ s50 manual](https://www.mayr.com/produkte/dokumentationen/elektrische-komponenten/roba-sbcplus/b.021100.2.en.pdf#page=71) gives an 8 ms maximum for input changes. Its separate 20 ms supply interruption entry is not an input delay. Neither entry establishes the reaction to a broken wire on the robot.
- [Pilz section 4.2.3](https://www.mayr.com/produkte/dokumentationen/elektrische-komponenten/roba-sbcplus/b.021100.2.en.pdf#page=21) warns that a fault in the negative pole can leave only the slow shutdown path. The module also turns off both outputs on a fault. Do not depend on a single module to preserve two independent actions. Determine which failures require the second path and how long each action can take.
- The module's first pages specify 5.5 A continuous per 24 V output and 45 °C ambient. The attached technical tables give 4 A and 55 °C. Compare against the lower of each for now. Confirm the order code, configuration, load pairing and ambient before allocation. The module lists up to four cycles per minute. Its two-channel enclosure is 45 × 100 × 120 mm. Sixteen such modules for 32 coils would occupy 8.64 litres of box volume before spacing or wiring. The included Pilz variants weigh 257–258 g each, roughly 4.1 kg for that many. This is an industrial comparison. It is absent from the earlier installed budget.
- The [ROBA switch 24 V](https://www.mayr.com/produkte/dokumentationen/elektrische-komponenten/gleichspannungsmodule/k.001.v04.en.pdf#page=9) has a shortest 150 ms release setting. Mayr explicitly rules out using that switch alone as the safety disconnect. Neither module has been confirmed as a match for these exact brakes.

A diode across a coil can extend engagement roughly six to ten times according to [Mayr section 7.4.2](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf#page=21). For illustration, stretching both response times sixfold in the rigid size 90 case would let the joint move 34.1° from rest **before the modeled torque rise even begins**. See the [time sensitivity](../../revc/evidence/brake-interface-slow.csv). This simple constant-load illustration cannot predict the actual motion through a large angle. It is separate from the unresolved negative-pole fault. A faster circuit must also contain the released magnetic energy. Require coil current, switch voltage, mechanical engagement and torque evidence at the actual clamp setting.

## A release pulse creates a heating constraint

Each of these examples uses 24 V briefly to release and 8 V to remain open. The [brake instructions, pages 18–21](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf#page=18) give the timing window and average-power calculation. Off time means no voltage applied to the coil. It differs from time spent powered and motionless.

| Cobot size | Mean release time | Guideline pulse | Minimum off time per guideline pulse at nominal powers | Pulse at the ±20% intersection |
|---|---:|---:|---:|---:|
| 60 | 35 ms | 70 ms | 0.564 s | 84 ms |
| 70 | 50 ms | 100 ms | 0.805 s | 120 ms |
| 80 | 70 ms | 140 ms | 1.126 s | 168 ms |
| 90 | 70 ms | 140 ms | 1.113 s | 168 ms |
| 100 | 70 ms | 140 ms | 1.115 s | 168 ms |

A size 90 example takes 71.6 W for 140 ms or 10.024 J. At 8 W nominal it takes 1.253 s per complete cycle to average that down, even with no powered hold interval. A hold at exactly 8 W changes neither the deficit nor the minimum off time. A 5% voltage increase at fixed resistance with five seconds of holding raises the estimate to 1.754 s. The calculation uses catalog powers. Coil temperature remains unknown. Continuous release, startup retries and emergency interruption require their own timing and energy records. Never defer a required stop to satisfy a release interval.

The maker gives two to three times separation time as the pulse range, with additional guidance for heat and wear. With ±20% variation, twice the longest separation equals three times the shortest. That leaves **one mathematical point with no tolerance**. The 150 ms switch cannot reach the size 60 range even at mean timing. The SBCplus's stated 100 ms minimum exceeds the 84 ms intersection there. Use [all seven sizes](../../revc/evidence/brake-interface-coils.csv) to identify tests, never as authorization to configure a device. Duty calculations address thermal loading. These holding brakes have limited emergency use and cannot serve as regular stopping devices.

## Reproduce the conditions

Run `python3 -B -m revc.brake_interface --local` and `python3 -B -m unittest revc.test.test_brake_interface`. The [record](../../revc/evidence/brake-interface.json) identifies the [source documents](datasheet-log.md#coil-control-changes-the-stopping-time) and [input calculations](../../revc/brake_interface.py). Changing the delay does not change which recorded frame has the most available energy. Replaying the 72 matching earlier cases from their rounded energy agrees within 0.000002°. Solving for the necessary torque in the same inequality gives the same classification in all 360 cases. The true electrical decay, hardware reaction, mechanical tolerances, breaking loads and time to carry weight are still open.
