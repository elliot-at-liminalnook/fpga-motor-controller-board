# Tune the foot before adding a timed reflex

**Ordinary local feedback and a damped contact beat pulling the foot up before touchdown.** At 1.2 m/s just 3/32 fresh legs settled cleanly on the original interface. A model that prescribed the combined compliance of foot and ground predicted 32/32. Simulating the moving components individually cut that to 25. The [separate plate test](TOE.md) measures the cost of that simplification.

## Pulling back consumes travel

The [first comparison](FLIGHT.md) gave 28 early force warnings in 32 fast landings. A clocked program can act before a contact sensor. The [scheduled drop](TOUCHDOWN-TEST.md) starts 14 mm above the ground with ±2 mm variation. The controller knows the program start and a declared task. No signal supplies true height, actual leg speed or the contact instant. The unchanged 2 kHz compression stream comes from the earlier sensor model. A timed activation is **not** evidence that the robot touched the ground.

The [inexpensive search](../../reve/evidence/touchdown-rank.csv) scored 3,649 laws on 16 assemblies each. It used the local control function at 2 kHz and integrated the leg at 10 kHz with approximate motor torque. Eleven finalists ran again on the full 20 kHz switched motor loop, including delayed measurements, 60 kHz switching, current slew and branch dynamics. Three of the 176 settling verdicts changed. The impact-qualified verdicts agreed here.

The best retraction on those [selection cases](../../reve/evidence/arrival-summary.csv) requests −18 A for 15 ms and waits until 19 ms from the start to let feedback take over. It reduced the worst impact from 649 N to 492 N against the original gains. Four of 16 crossed the 65 mm travel boundary. The best ordinary gain settled all 16. All 16 still crossed the 327.54 N force warning.

## The new assemblies change the decision

Each row pairs [the same 32 new assemblies](../../reve/evidence/sole_held-scores.csv) with the same input supply, loading and sensor noise. A clean trial requires settling over the last 40 ms, contact, stroke, sample integrity, normal electrical screens and no impact warning. It does not cover an electrical fault or support after a shutdown.

| Contact and local behavior | Settled | Clean | Peak force | Leg travel |
|---|---:|---:|---:|---:|
| Original · previous gains | 24 | 1 | 594 N | 52.6 mm |
| Original · retuned feedback | 32 | 3 | 597 N | 51.0 mm |
| Original · timed response | 27 | 2 | 594 N | 53.6 mm |
| Original · early retraction | 25 | 3 | 484 N | ≥65 mm |
| Softer · retuned feedback | 32 | 32 | 280 N | 46.1 mm |
| Softer · timed response | 2 | 2 | 270 N | 48.9 mm |
| Softer · early retraction | 21 | 21 | 308 N | 64.8 mm |

The selected feedback uses 32 radians/s as its response parameter and 0.75 damping ratio. A start-of-motion clock was especially poor at predicting when to push on a softer contact. Timing the response is also vulnerable to a missed step. The controller should support local sensor-driven laws and explicit deadlines. Give a timed program a separate privilege, a time bound and an independent way to decide whether contact actually occurred.

## Treat an effective damper as a target

The [42-contact search](../../reve/evidence/sole-quick.csv) put a spring in series with the ground. For a common force, deflections add. The resulting stiffness is the reciprocal of the sum of the two reciprocal stiffnesses. The simple plant prescribes a total damper acting only during compression. The winning target used a 32 kN/m sole and 160 N·s/m effective damping, with ±10% and ±20% scatter respectively. The second parameter means 160 N at 1 m/s closing speed. This estimate could bypass the floor's own dynamics.

On the new devices the same effective contact retained 32/32 at 55% inductance. It managed only 3/8 at 1.5 m/s on a separate challenge and 6/8 with twice the rotor inertia. Missing samples stopped all eight. No absent-ground case qualified. Reducing the contact law to these two numbers allowed fast screening. Before specifying the mechanism, restore the shoe's own moving mass and allow the damper to see only its own relative motion.

[Prescribed contact test](SOLE-TEST.md) · [Time histories](../../reve/evidence/sole_held-signals.csv.gz) · [Per-case results](../../reve/evidence/sole_held-cases.csv.gz) · [Compiled controller](../../reve/controller/touchdown.h) · [Selection](../../reve/evidence/sole.json) · [Holdout](../../reve/evidence/sole_held.json)
