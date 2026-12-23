# HEADLINE

BULLETS

Everything here is **our simulation** around the maker's drive program, which really runs in each of the three joints (level 1, with our repairs). No leg was built or measured. Written LASTDATE.

## Words

- **Hip, knee, ankle:** here only the joints that swing the leg forwards and backwards.
- **Centre of mass:** the point where the weight of body and leg acts. While it is above the foot, the leg can stand. Past the heel or toe, it falls.
- **Branch:** the supply cable shared by the three drives. **Branch cut:** our stop board opens it.
- **Brake:** sits on the motor shaft, in front of the gear. It closes when its current stops.
- **Balance:** a small program in the robot computer. It reads the body's tilt and the three joint angles and leans the ankle and hip against a fall. A locked joint cannot do that.

## The leg

| Part | Value | Where from |
|---|---|---|
| Joints | Hip, knee and ankle pitch | The three that carry weight when the leg folds. Hip roll, hip yaw and ankle roll turn sideways and do not shorten the leg, so they are locked |
| Above the hip | 14.8 kg | Half of what sits above the hips of the 43.5 kg [robot](ROBOTPACK.md). The other half is the other leg's |
| Thigh, shin, foot | 3.1, 2.6, 1.3 kg; 0.35 m each for thigh and shin | Same robot file |
| Foot | 60 mm behind the ankle, 120 mm in front | Same robot file |
| Each joint | The [virtual joint](VIRTUALJOINT.md): 15:1 gear, moteus drive, 4 N·m brake | Unchanged |
| Supply and stop boards | One branch, one board pair, 0.5 Ω clamp | [RECOMMENDATION](../RECOMMENDATION.md) |

Holding the deepest crouch takes 32 N·m at the knee, 6 at the ankle and almost none at the hip. By hand: 14.8 kg × 9.81 × 0.212 m, plus the thigh.

**Two settings differ from the single joint.** The watcher's "faster than ordered" limit is 5 rad/s instead of 1.5, because a landing foot turns the joints that fast. And the leg has the balance program. Both were chosen on development legs.

## Healthy work

HEALTHYTEXT

<!-- healthy -->
<!-- end -->

Numbers are middle / worst.

## One fault, one joint at a time

FAULTTEXT

<!-- faults -->
<!-- end -->

"Hip sinks" counts from the lowest point of a planned stop of the same leg at the same moment. Middle / worst, for the legs that stayed up.

## Which stop should a loaded leg use?

STOPTEXT

<!-- stops -->
<!-- end -->

Three faults together: program frozen, strong wrong voltage, and the same with an output stage that ignores "off". "No brake" was tried with the frozen program only.

## While the leg swings

SWINGTEXT

<!-- swing -->
<!-- end -->

## How hard may it land?

DROPTEXT

<!-- drops -->
<!-- end -->

Development legs, with the watcher's motion limits switched off so that the landing itself could be seen.

## How the mechanics were checked

| Check | Agreement asked for |
|---|---|
| Thigh as a pendulum from 90°, exact period by hand | 0.001 % |
| Energy and momentum in free flight | 1 part in a million |
| Energy and floor push in a landing | 0.001 % and 0.2 % |
| 200 random poses against `openstack/robot`, a separate 3D method | 1 part in 100 million |
| A landing stepped by both | 0.02 mm |
| Knee torque by hand | 1 part in a billion; 3 % on the soft floor |
| Speed at which a locked leg tips over its heel, by hand | between 0.85 and 1.15 times |
| First 18 ms of a frozen knee, by hand | 35 %, because the hand sum leaves out the gear's give |
| Same leg with steps of 100 and 50 µs | 0.3 mm |

**Two mistakes of ours, found and kept as tests.** The first balance program slowly rocked even a healthy leg off its foot. All jobs were shorter than that and passed. It would have made every "keep balancing" stop look bad. And a locked leg that was slowly tipping over was first counted as standing, because the run ended too early.

## From one leg to a whole robot

The leg already runs on `openstack/robot`, which takes any robot file: pass `body=RobotLeg` (tested, same result within 0.02 mm). A whole robot still needs:

1. **More than one supply branch and board pair.** `rig.Rig` has one of each.
2. **A balance program for two feet, in 3D.** Ours keeps one foot under one body, in one plane.
3. **Speed.** Three drives take about 6 s of processor time for each simulated second, and two thirds of that is the drives' own code. 24 joints would take roughly a minute (estimate). Only the drives need to move to C++ threads, because they share nothing within a step.
4. **A rule for who may stop whom.** Today one board decides for its three joints only.

## Run it

    LEG_BITS=mine independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.wholeleg.study parts fault confirmation 0 16
    LEG_BITS=mine python3 -B -m independent.commercial.studies.wholeleg.study gather fault confirmation
    python3 -B -m independent.commercial.studies.wholeleg.page                     # writes the tables above
    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_wholeleg

Same for `well` and `drop`. Results: [faults](../../../independent/commercial/studies/wholeleg/results/fault-confirmation.json), [healthy work](../../../independent/commercial/studies/wholeleg/results/well-confirmation.json), [landings](../../../independent/commercial/studies/wholeleg/results/drop-development.json).

## What this does not show

LIMITS
