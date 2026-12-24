# Regeneration limit: count of three reviews

**Keep `servo.max_regen_power_W` at `nan`. Seven wording changes stand; no setting or code changes.** Nothing was run or measured.

Vote 1 is [REVIEW](regen-limit-REVIEW.md), vote 2 is [VOTE2](regen-limit-VOTE2.md). Vote 3 is mine, written first. "Control" is moteus `fw/bldc_servo_control.h`, commit `dfd74db`.

## Stands

| Project file | Final wording | Votes | Evidence |
|---|---|---|---|
| `topics/PACKAGE.md:139`, `studies/package/spec.py:40` | "As delivered. A limit leaves the braking order alone and adds winding heat. In a hard stop it saves little or nothing." | 3 | Control 1431-1493 |
| `MEASURE.md:69` | Add: "Near 0 may help slow lowering. It is unproven and does not protect a hard stop. Size the clamp parts as if it did nothing. Check with a meter, not `power_W`." | 3 | Hand sums |
| `topics/PACKAGE.md:136` | Add: "Braking and heating current are limited separately, so the total can reach 85 A." | 3 | Control 1053-1055, 1094-1104 |
| `topics/TELEMETRY.md` | "Code 104 means the drive is heating the motor. At the current limit, 99 replaces it. Neither is a fault. Read both currents." | 3 | Control 1032-1034, 1186-1192, 1486-1488 |
| `library/battery/cells.md`, finding 9 | Replace the voltage half: "If voltage runs out, braking torque probably rises (inference). That needs 24 rad/s on 37.8 V; our top is 12." Keep the power-limit half | 2; vote 1 only says "inference" | Control 1135-1149 |
| `library/field/REPORT.md`, finding 4 | Add: "Needs a 60 A order and at least 2 rad/s at the joint. A hard stop lasts about 64 ms, not 3 s." | 2; vote 1 silent | 146 W ÷ (60 × 0.083) = 29 rad/s at the motor; vote 2, sum 1 |
| `CONTROLLERS.md:207` and table | "The late answer applies to AS5047P boards (n1, c1). The published x1 has an MA600, which answers fresh: use the row 'angle not late'." | 2; vote 1 left it open | [x1-encoder-age](x1-encoder-age.md) |

**In `regen-limit.md` (votes 2 and 3):** use the "one step ahead" column for an x1. Card 3 is answered on paper. At 12 rad/s, `nan` / `0` return 736 / 750 W cold and 705 / 689 W at 80 °C: a tie.

## Fell

- **A note on the current-check ratio.** Already in `library/patches/current.md`, finding 8. (I had voted for it.) Our ratio of 2 trips at 120 A.
- **85 A in `library/heat/magnets.md`.** Already there.
- **Sizing the bench capacitor from 0.25 J.** With the angle one step ahead, energy keeps coming at 6 rad/s, so there is no end value (vote 2).

## Undecided: only my vote

| Question | What settles it |
|---|---|
| `library/course/lesson-16.md:102` says to set 0 because the motor "burns the energy" | A second reader |
| `library/procedures/clamp-and-supply.md`, step E2, fails if the clamp fires. By hand, a healthy x1 may return about 0.1 J there, near the clamp's threshold (friction ignored) | Card 2 at 62.8 rad/s and 4 A. Until then, a flash means "cannot tell" |
| The page misses our existing runs with this setting, `studies/regen/vendor.json` | A second reader; I did not find which encoder timing they use |

**Those runs** used the maker's code in our simulation: another motor, 8:1 gear, 470 µF, 37.8 V, no path back.
- Setting 0 with the factory current ramp: peak 55.9 V, or ½ × 470 µF × (55.9² − 37.8²) = 0.40 J.
- Setting 0 with a ramp 100 times faster: peak 37.8 V. The current limit also differed (60 A, not 100 A).
- So the late start may matter. That motor's higher resistance flatters the setting.

## Next

Run cards 1 and 2 (light). A total under 65 A, or true power within 5 W of `power_W`, would reopen this count.
