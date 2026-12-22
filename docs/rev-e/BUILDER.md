# Start with the job and the motor you have

**Run a read-only comparison before considering setup.** The planner explains what needs measuring, checks the power interface and flags missing evidence. It uses only the Python standard library. There is no command to drive a motor. No result clears a hardware hold.

From the repository root, list the known motors and try three jobs.

```sh
python3 -Bm reve.controller.review --list
python3 -Bm reve.controller.review --motor N20Q --task touch --sensors shaft
python3 -Bm reve.controller.review --motor D50 --task land --point 34.56 12 8 .90 42
python3 -Bm reve.controller.review --custom reve/examples/unfamiliar.json --task spring
```

A [short JSON file](../../reve/examples/unfamiliar.json) can describe any motor. Use `name` and `drive`, one of `three`, `brushed`, `stepper` or `network`. The last type includes drives with a built-in controller. For a synchronous motor, supply `phase` as true **only** with per-phase resistance and inductance and peak phase current for the sine convention. Optional fields are `pairs`, `Nm_A`, `R_mohm`, `L_uH`, `peak_3s_A` and `rated_rpm`. Omit uncertain numbers. Never put stall current in the peak field. A familiar name does not fill in missing values.

Use `--json` for a planning record. The interface reports assumptions, required observations, responsibilities, objections, evidence and holds separately. A successful invocation means the review ran. Check the `issues` field. Even an empty list allows only further offline comparison. `permission` always stays null.

## Select observability before software

| Job | Additional information beyond shaft observation and independent motion evidence | Scope |
|---|---|---|
| `effort` / `speed` | Verified current and motor scale for torque | [Current law](FIELD.md), [speed boundary](OVERRUN.md) |
| `track` / `spring` | Output position after lost motion | [Timed trajectory](RETIME.md), [arm response](CONTACT.md) |
| `moment` | Output position and calibrated torque measurement | [Load-specific control](DELIVERED.md) |
| `touch` | Output position, force after friction and independently unloaded zero | [Gripping](PORT-HAND.md) |
| `carry` | Touch plus shear, relative slip and separate load support | [Recovery failure](GRIP.md) |
| `balance` | Timed inertial measurements and a physical catch | [Wheel monitor](OBSERVER.md) |
| `land` | Body motion, load travel, independent support through rest | [Interruption](ARREST.md) |

These conservative research profiles name the information needed for their proposed guarantees. One physical assembly may provide several observations. A role name cannot make two readings independent. For example, two packets from a single frozen encoder can agree perfectly. The current step tests, outer-loop laws and measurement paths ran in separate combinations. The planner does not supply firmware for every combination.

A proposed loaded hinge can use `--carries-load --loss transfer` to specify a bounded handoff to independent support. The [standing experiment](STANDING.md) has its own balance rule. There is no indefinite continuation. Power loss still needs an independent physical answer. `--support`, `--veto`, `--clock` and `--unloaded-reference` are statements of assumed equipment in a study. They supply no evidence of health. Use `--readers main separate` to identify proposed paths. Different labels cannot rule out the same wiring error.

## Ask for torque at a speed

The five `--point` numbers are output torque in newton metres, output speed in radians per second, reduction, efficiency as a fraction and available direct voltage. On a synchronous three-phase model, torque divided by reduction, efficiency and the motor constant gives peak phase amperes. Multiply joint speed by reduction to get shaft speed. For zero direct-axis current the two voltage components are resistance times current plus two thirds of motor constant times shaft speed, and inductance times electrical speed times current. The magnitude times √3 gives the ideal modulation voltage. Winding heat is 1.5 times phase resistance times squared peak current.

| Illustrative point | Current | Finding |
|---|---:|---|
| D5065, 34.56 N·m, 12 rad/s, 8:1, 90%, 42 V | 154.84 A | Exceeds the documented 85 A three-second peak |
| M8325s, same point | 57.83 A | Below the catalog peak. Thermal performance and shutdown remain open |
| M8325s, 24 rad/s, 12:1, 90%, 25.2 V | 38.55 A | Even the ideal case requires 29.45 V |
| BotWheel, 2.4 N·m, 11 rad/s, direct, 24 V | 2.52 A | 26.4 W at the wheel plus about 7.64 W in copper |

This is a positive steady motoring calculation. Check peak duration, magnetic saturation, heating, regeneration, acceleration, manufacturing variation, circuit overhead, support and extra load separately. A 3 s peak or one [catalog comparison](MOTORS.md) cannot establish continuous operation.

The [tests](BUILDER-TEST.md) checked [22 motors](../../reve/evidence/builder-motors.csv), [198 job pairings](../../reve/evidence/builder-jobs.csv) and [682 missing observations](../../reve/evidence/builder-probes.csv.gz). The [154 demand records](../../reve/evidence/builder-points.csv) include just 42 with enough published information for the current and voltage comparison. A second calculation samples the three windings every half degree, integrates their power, checks torque and compares maximum line voltage within 0.002%. It checks arithmetic under the same assumptions. For example, the gimbal model passed all 168 of its selected motion comparisons yet **none** of the 12 ordinary setup attempts on the original range. Do not substitute a fitted simulation for [independent setup](INTAKE.md).
