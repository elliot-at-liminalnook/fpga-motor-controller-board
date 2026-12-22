# A real damper sees only the velocity across its own ends

**Keep ordinary compression feedback and a separate moving foot in the evaluation.** Replacing the [ideal contact](TOUCHDOWN.md) with two springs and a moving plate turned seven of 32 apparent successes into failures. The impact stayed low. The body oscillated too long.

## The ground and the shoe can move together

The [separate plate](TOE-TEST.md) adds 50 g below the foot. A 32 kN/m linear spring connects them. A damper opposes relative motion during compression at 160 N·s/m. Ground compliance and damping remain on the other side of the plate. A damper provides no resistance when its ends move together, even when both are moving rapidly. The simplified contact law had assigned damping to the entire motion against the floor.

| Same 32 motors and 1.2 m/s release | Clean | Peak ground force |
|---|---:|---:|
| Prescribed contact | 32 | 280 N |
| Moving plate | 25 | 309 N |
| Triple the plate mass | 25 | 313 N |
| Same 50 g plate, damp rebound too | 29 | 309 N |
| Same 50 g plate, 120 N·s/m in compression | 24 | 317 N |

The seven misses on the second row reached 30.8–35.6 mm/s in the last 40 ms. The limit is 30 mm/s. These are narrowly missed settling checks. A faster release at 1.5 m/s is a different failure. None of 32 trials with the original plate passed all checks, and ten stopped early. See [all 224 landings](../../reve/evidence/toe-cases.csv.gz).

## A softer spring lowers peak load without improving completion

The [mechanical search](../../reve/evidence/toe_search-quick.csv) combined ten stiffnesses, ten compression losses and three return characteristics. The fast estimate favored 28 kN/m and 200 N·s/m on both strokes. The full drive settled 15/16 with those choices. Among the [switched finalists](../../reve/evidence/toe_search-selection.csv), 240 N·s/m at that stiffness settled 16/16 cleanly with the lowest maximum impact among full passes.

On [32 more assemblies](../../reve/evidence/toe_fresh-scores.csv), 28 were clean at 1.2 m/s. The original moving plate achieved the same count. The new peak was 307 N against 324 N. The new plate used up to 9.71 mm of spring stroke, dissipated up to 1.46 J, and sustained up to 305 N internal compressive force. A timed retraction gave 22 clean landings and a timed response without retraction gave two. At 0.6 m/s the ordinary controller achieved 32, at 1.5 m/s only two.

The next test [retunes the same controller](RESPONSE.md) for the new load. On the four ordinary misses the leg still met the position band. End speeds reached 31–38 mm/s.

## Check the force on each moving mass

[The numerical model](../../reve/lab/toe.hpp) solves the foot and body midpoint velocities, eliminates the plate velocity and tests the sign of compression for a unilateral ground solve. The contact calculation preserves elastic energy when the foot leaves the floor. We substitute the answer into all three original equations and the plate force law at every step. The original 224 trials had maximum force residual below 1.2 billionths of a newton and maximum mechanical balance discrepancy below 21 trillionths of a joule. Four smaller mechanical steps changed the normal peak by less than 0.002 N. Those are numerical checks. The floor and hardware models are unmeasured.

An initial energy check caught a bookkeeping error where the floor spring still used the upper foot position. Results here use the corrected plate coordinate. The extra mass, guided tension on rebound, spring linearity, force law, 22 mm allowance and assembly variation remain design assumptions. The mechanism needs force versus speed, stroke, heat, wear and rebound measurements before costing a real option. There is no qualified damper in this price model.

[Results and hashes](../../reve/evidence/toe.json) · [Optimization](../../reve/evidence/toe_search.json) · [Fresh tests](../../reve/evidence/toe_fresh.json)
