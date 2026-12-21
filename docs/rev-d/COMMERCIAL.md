# Stock steel and interchangeable drums deserve another test

**Keep the separate magnetic encoder. Compare a 100:1 drive with a 75:1 drive on a smaller drum. Try one thickness of steel for all six strips where space allows.** These choices retained useful motion in simulation. None produced a complete weekend build or qualified the $150 target. Slipping objects, undetected material weakness, commissioning instrumentation and independent protection still prevent release.

[Interactive comparison](commercial.html) · [Assembly and motion lab](index.html) · [Sourcing audit and primary sources](SOURCING.md) · [Shopping lists](../../revd/evidence/market_baskets.csv) · [Reproduction](../../revd/market/README.md)

## A common strip can do three jobs

A longer strip bends more under the same load. Doubling the free length cuts stiffness by a factor of eight in the small-deflection model. This lets a builder change the clamp spacing instead of splitting a hardened strip down its length. The experiment used two full-width parallel blades per stage, with a 0.75 mm gap before the second pair starts helping.

| First comparison | Drive and drum radius | First / second / guide thickness in mm | Free spans in mm | Eight-axis checkout | ±1 gram-force wins / 240 | Lift / 120 | Rescue / 31 moving | Place / 120 |
|---|---|---|---|---:|---:|---:|---:|---:|
| Custom baseline | 3075 · 6.2 mm | 0.20 / 0.30 / 0.12 | 24.5 / 21.25 / 40 | $1,700 | 166 | 110 | 5 | 83 |
| Nominal catalog | 3073 · 4 mm | 0.2032 / 0.254 / 0.127 | 32.5 / 23.5 / 43.5 | $1,728 | 140 | 110 | 4 | 80 |
| Robust search | 3075 · 6.2 mm | 0.2032 / 0.2032 / 0.127 | 32.5 / 19 / 44 | $1,722 | 167 | 110 | 5 | 85 |
| Robust strips, 50:1 | 3073 · 4 mm | Same | Same | $1,723 | 143 | 110 | 4 | 82 |
| Integrated encoder | 5191 · 6.2 mm | Same | Same | $1,710 | 40 | 110 | 4 | 84 |

The first row allows arbitrary dimensions and a $5 custom spring and guide allowance. It uses the original wide cassette with 6 mm spring width, 12 mm guide width and a real motor. It is an unconstrained geometry reference, not a global performance bound. The other rows use 12.7 mm wide [feeler stock](SOURCING.md). The 50:1 comparison isolates most of the small-step loss to the drive change. Directly observing tip force still matters. Replacing 16,384 counts per motor revolution with 12 increases ideal cable movement per count from 0.024 to 32.3 µm. The model changes quantization only. It gives the integrated encoder the original calibration and health checks, an optimistic assumption.

The [search](../../revd/market/optimize.py) checked 675 stock combinations twice, using half-millimeter span increments near the analytical optimum. It minimized the 95th percentile of the largest relative stiffness error, plus four times the mechanical rejection fraction and 0.01 times dollars of strip stock per start. Those weights are exploratory. Nominal selection ignored scatter. Robust selection used 960 correlated samples. The independent check found **23.26%** worst-stage error at the 95th percentile versus **22.96%** for nominal selection. The robust choice saved $0.56 of stock per start. It did not improve that error metric. With the same gauge in both stages the thickness errors are shared.

The motor search screened four catalog ratio and drum combinations for speed per dollar at 6.55 N. The robust branch also required adequate force with 20% loss. This stress is a design scenario. [Pololu](https://www.pololu.com/product/3075/specs) reports typical speed variation of ±20% and no-load current variation of ±50%. These are different parameters. The coupled model retains D's friction, motor, transmission, temperature and sensor distributions. It does not independently reproduce every extreme. The short search screens have no thermal qualification.

## A longer guide removes one cause of false confidence

On the first 9,600 simulated starts the robust cassette had 9,153 initial and 9,557 final good clearances. Four defective assemblies slipped through and two usable assemblies were refused after correction. Only 167 of 200 systems cleared all 48 axes correctly. Increasing scatter 60% left 9,271 correct clearances, 90 false acceptances and 58 complete systems. A wider load-cell span distribution left 6,596 correct clearances and zero complete systems. See the [station evidence](../../revd/evidence/market_search.json).

The commissioner's measurements cannot distinguish identical unloaded geometry made from weaker steel. At an assumed 320 MPa static strength the first lot reported **4,084 false clearances**. The inherited hazard definition omits bending yield. Its zero hazardous acceptances conceal this failure. Keep the historical count and add a separate overstress check. No archived threshold changed.

A [new lot of 9,600 starts](../../revd/evidence/market_length.json) tested a 70 mm guide made from the same Starrett 667-8 strip used by both springs. Its 95th-percentile peak bending stress fell from 335 to 309 MPa. At 320 MPa the station cleared **3,351 overstressed short guides or springs and zero overstressed long assemblies**. Four other bad assemblies still cleared. At 250 MPa the long configuration let 7,708 overstressed units through. No supplier proof strength or life data justify choosing one of these scenarios as reality.

On a separate 120-pair motion lot, the longer guide changed small adjustments from 163 to 166 wins, kept 117 lifts and two rescues in 30 slides, and lost one placement. The stock-only price change was +$11.72 across eight axes. The extra 26 mm of free length needs a new packaging study. The cost model holds the body and wiring fixed. Substituting a 0.254 mm secondary strip without moving its clamp lowered small adjustments to 155 wins. Moving the clamp to 24 mm restored 165. The study assumes a known replacement, no unidentified material mismatch.

## Changing a printed drum is a credible supply fallback

The original drum range lost the 20% force margin when the 100:1 drive disappeared. Search 34 pitch radii per substitute, maximizing similarity in cable travel per motor radian. Leave 1.5 mm of radial material beyond a 1.5 mm shaft radius and half the cord diameter. This screen says nothing about retention, key strength, line life or multilayer winding.

| Fresh third lot | Radius | Small step / 240 | Lift / 120 | Place / 120 | Moving estimate at 4.5 N |
|---|---:|---:|---:|---:|---:|
| 100:1 | 6.2 mm | 172 | 110 | 86 | 424 mA |
| 75:1 | 5.9 mm | 167 | 110 | 80 | 486 mA |
| 75:1 resized | 4.7 mm | 180 | 110 | 88 | 417 mA |
| 50:1 | 4.0 mm | 166 | 110 | 81 | 495 mA |
| 50:1 resized | 3.2 mm | 176 | 107 | 84 | 426 mA |

The [75:1](https://www.pololu.com/product/3074/specs) alternative matched motion per motor radian within 0.37%. It recovered the modeled reserve at nearly unchanged cost. The [50:1](https://www.pololu.com/product/3073/specs) alternative came within 0.69% but lost three lifts. On the manufacturing screen the smaller drums gave 9,552 and 9,471 correct final clearances respectively among 9,600 starts. The same absolute drum error matters more at a smaller radius. Both are same-manufacturer alternatives. A Pololu-wide outage remains unresolved.

All five versions rescued just three objects per 120 attempts. The resized 50:1 had 31 moving objects, the others 32. The [supplier's general continuous guidance](https://www.pololu.com/product/3075/faqs) corresponds to 375 mA for these motors. The moving estimates above exceed that value. No sustained 4.5 N claim follows. Check the [thermal history](DUTY.md), pulse current, rail grants and independent shutdown together.

## The weekend build fails even with a larger budget

The [basket model](../../revd/market/basket.py) charges for whole packs, imperfect builds and the shared equipment needed to attempt commissioning. All rows use the short robust configuration. One to 48 axes assume owner labor. The 96-axis case includes four 24-axis systems, one station and labor at $45/hour.

| Working axes sought | Starts | Estimated cash | Allowances in cash | Allocated per axis¹ | Installed per axis | Per axis with 99% fill inventory² |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | $1,269 | $661 | $952 | $1,269 | $1,269 |
| 2 | 3 | $1,343 | $687 | $514 | $672 | $672 |
| 8 | 9 | $1,722 | $828 | $177 | $215 | $223 |
| 24 | 25 | $3,057 | $1,339 | $115 | $127 | $136 |
| 48 | 50 | $5,629 | $2,459 | $111 | $117 | $122 |
| 96 | 100 | $10,566 | $4,705 | $107 | $143 | $147 |

¹ Allocated cost excludes freight, station, labor and unused pack contents. It retains whole board orders, spares, setup and shared infrastructure. Checkout is a budget with missing-item estimates. No complete supplier cart exists.

² The default rounds expected starts up after combining the simulated correct-clearance fraction with an assumed 97% other yield. The extra stock column targets an independent 99% probability of filling the order. For 96 axes the default gives just 74% and the alternative buys 104 starts. Correlated material errors can defeat both. Labor includes eight additional preparation minutes per start, 20 minutes per bank, fixture preparation and installation. It excludes development and waiting for prints, curing and delivery.

Assume one $25 assembly shipment and $9 per other named supplier. Taxes, tariffs, sales margin, import restrictions and freight for unassigned vendors remain unknown. The eight-axis case uses ten named vendors, $121 of modeled assembly tariffs, $107 of commissioning and preparation equipment, and estimated 18.8 labor hours. A single printer needs roughly another 18 machine hours at two hours per start. The [earlier $149 estimate](COST.md) shared infrastructure across 24 axes and a station across 80, and assumed kit quantities. It cannot serve as checkout guidance.

| Weekend question | Finding |
|---|---|
| Complete list and small quantities? | **Blocked.** Nine named offers have no quantified stock in the eight-axis basket. Wires, clamps, tensioner, support and protection remain partly unspecified |
| Fully assembled electronics? | **Blocked.** Named active parts have a provisional route. No schematic, verified timing, assembly files, complete passives or quote |
| Print or purchase all mechanics? | **Blocked.** Stock strips avoid long precision cuts. Clamping, spring gap, drum retention, pad mold and housing remain concepts |
| Commission and diagnose? | **Partial simulations.** Weights, lever, markers and optics still need registration. A common scale error, wrong wiring with the same reversed reference and weak material can escape |
| Replace a part years later? | **Open.** Swappable drums help with ratio changes. No history establishes future availability or multiple qualified manufacturers |

## The encoder supply is harder to replace than the motor

The [supply search](../../revd/evidence/market_supply.json) ranks basket cost after motor force, encoder increment and known stock screens. Unknowns stay visible. No entry has full procurement clearance. For eight axes the lowest nominal candidate uses the integrated encoder. Adding the precision screen selects the separate sensor. With 100:1 unavailable the same screen finds the resized 75:1 for $1,722.21. Losing the MT6701 leaves no precision candidate. Excluding the four modeled US-only shopping paths also leaves none. These are explicit supplier-loss scenarios, without evidence that a particular country has those restrictions.

Doubling the preamplifier price adds $45.11 per eight. A minimum of 100 encoders adds $100.09. Moving the main bank to double-sided Standard adds $56.28. The alternative CAN part adds $3.71. Changing the shunt saves only $1.25 and requires a different footprint. Those changes retain the original task curves as a cost sensitivity. The model gives no performance credit for an untested substitution.

## Independence and next decisions

1. **Qualify the guide load path first.** Obtain traceable material and edge specifications. Compare the proposed strips with a guided coil. Check the larger envelope, limit stops and cyclic stresses. A static model cannot qualify fatigue.
2. **Keep rescue and loss of power separate.** The fast local response needs a real shear path with measured latency and false alarms under arm acceleration. Verify braking, mechanical support, independent trips, regeneration, restart and release before considering a build.
3. **Close the sensor and production gaps.** Verify magnet fit, bridge dynamics, processor timing and cable interference. Establish a second high-resolution encoder and a second motor manufacturer. Price a real assembly only after a separate change of scope.
4. **Measure builder effort when authorized.** Time unfamiliar users, check the shared reference and track service failure. The estimates do not establish human success.

The three fresh motion lots contain 840, 480 and 600 paired simulations including all variants. The first contains a precision reference with only one successful rescue. The other two compare interventions to their own controls. Never pool these denominators or claim 90% retention. Even the larger earlier [fast-response trial](../../revd/evidence/rapid.json) reached 91.75% mean retention but only 40 of 60 matched rescues against a minimum of 45. Its ordinary lot rescued 25 of 144 moving objects. All engineering holds remain in force.
