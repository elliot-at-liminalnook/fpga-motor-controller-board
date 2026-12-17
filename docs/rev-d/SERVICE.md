# Change the tip without opening the drive

**Keep the sensor bracket, cable tensioner and guide as one registered unit during pad access.** The first question after a repair is which working interfaces the user had to disturb. In the simulated 48-axis systems a tip refit retained 336 of 422 fully working assemblies, versus 142 after full disassembly. An additional guided correction narrowed this to 412 versus 383. All axes here go through the same service event. Servicing just one finger has a different risk.

[Service model](../../revd/refurbish.py) · [Counts](../../revd/evidence/refurbish.json) · [Checks](../../revd/tests/test_refurbish.py) · [Manipulation after service](PANELS.md)

## Avoid opening interfaces that still work

Seed 981057433 covers 500 shops, each with 48 axes. Use only the previously successful serials, 23,909 of 24,000 for the original wide cassette. For complete robots, condition separately on all 24 or all 48 starting good. The starting point includes [one guided correction](DIAGNOSIS.md). Run another diagnostic after service. The last column models a separate intervention after that screen, with one allowed repair and a single retest. It cannot increase the score of the earlier campaigns.

| Disturbed parts | Previously usable axes still good | All 24 of 462 | All 48 of 422 | All 48 with one additional repair |
|---|---:|---:|---:|---:|
| None, repeat the readings | 23,864 | 442 | 383 | 419 |
| Harness | 23,781 | 408 | 332 | 411 |
| Harness and cassette attachment | 23,574 | 330 | 229 | 400 |
| Tip interface | 23,790 | 408 | 336 | 412 |
| All installation variables | 23,266 | 249 | 142 | 383 |

The harness option redraws missing, swapped and reversed connections. The cassette attachment also redraws clamp, seating and stop position. The tip refit changes adhesive, sensor angle, position and the three affected connection flags. Keep the molded material on this refit. A replacement from a new batch would need an additional experiment. Full installation uses the same rules as the task panel. [Tests](../../revd/tests/test_refurbish.py) compare the resulting mechanism field by field. The rates for each construction mistake remain unmeasured.

With the worn scenario, full service plus one correction returned 338 of 422 complete systems. Of the 23,909 previously successful axes, 18 were incorrectly cleared. Tripling construction mistake rates leaves only 29 of 266 previously complete systems ready immediately after a full refit. Another guided repair gets 204 ready. The first experiment assumes an identical mix of shops and builders throughout, so the number initially ready can differ greatly between scenarios.

## Test an untouched sample before blaming the builder

Repetition alone held 45 of 23,909 wide units. The stiff winner lost **3,338 of 21,679** on another reading with no disassembly. Of these, 3,300 got a pad action. Acting on the diagnosis returned 20,714 correctly usable axes, but also created 15 undetected bad units. A marginal pass followed by a failure is possible from measurement noise alone. The pressure proxy has 12% log variation. A real application needs independent confirmation before calling for disposal. Keep doubtful hardware disabled and never keep retrying until a reading happens to pass.

These are static commissioning outcomes. They measure neither the chance of keeping an object aloft nor the 95% functional service target. The [matching analysis](PANELS.md) uses that harder definition.
