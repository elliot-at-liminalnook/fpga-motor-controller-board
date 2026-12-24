# Second look: the count

*2026-12-23. Reading and hand sums only. Counts [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md) on [REPORT](REPORT.md). A change needs two of three votes.*

**Buy the first drives: that stands. Eight changes stand, most of them corrected. The at-rest check for the x1 current fault fell 0 to 3.**

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Changes that stand

Files are under `docs/independent-commercial/`.

| No. | Final wording | Votes | Evidence | File |
|---|---|---|---|---|
| 1, 2 | **Stop boards:** ceramic capacitors off edges and break-off tabs, flexible-ended types there, exact parts named | 3 | Maker's own cure; NASA paper | `topics/STOPBOARD.md` |
| 1 | **X-ray** pads under chips, mainly for shorts and open joints. At most 50% empty solder | 2; one says optional | TI SLUA271C, p. 11 | same |
| 1 | **Check the solder mask** (coating between pads) around fine-pitch chips before ordering | 2 | Designer of the 94-of-100 batch blamed his mask setting | same |
| 3 | **Record the sum of the three phase currents at set-up.** Re-enable first, avoid full duty, use the swing over a full electrical turn. No pass limit yet | 3 | Healthy amplifier gains may differ by ±3% (DRV8353 sheet) | `topics/FIRSTJOINT.md` |
| 4 | **Find the current step with a slow, small current through zero**, motor connected, on n1 and x1 | 3; n1: 2 | See "Settled" | `topics/FIRSTJOINT.md`, `EVIDENCE-DRIVES.md` |
| 5 | **Copied moteus:** clear boot bit 26, program an identity. **Bought:** read the bit once | 3 | ST RM0440 Rev 9, pp. 91, 111 | `topics/BUILDOPEN.md`, `topics/FORK.md` |
| 6 | **Reset test, same rule on all pages:** gates off after 100 µs, find out why. Current still flowing at 1 ms, or a miss, fails. Vary the drive's state | 3; 1 ms: 2 | The pages measure different things | `MEASURE.md:114`, `topics/RESETSTOP.md:166` |
| Table | **After a failed reset test, try the small fix first**, then another drive | 2 | The line skips the fix | `RECOMMENDATION.md:13` |

**Text corrections that stand**

- `WHERE-CUSTOM.md:16` (3): a sum check should see a dead current sensor in most loaded positions. It can miss one at low load. Untested on a board.
- Finding 7 (3): 91 against 82 bad runs of 630 (our simulation) does not separate moteus from Revision E. State the noise used, 0.04 A; the maker gives 0.36 A for x1.
- `topics/BUILDOPEN.md:158` (2): $124 is for an unchanged copy; about $95 with a stop input. Both are our estimates.

## Settled at the source

- **Rest hides the step.** The code comment places it "as the current crosses zero" (`fw/drv8323.cc`, above `reg7`). The drive also stores a new zero at each enable (`fw/bldc_servo.cc`, `ISR_DoCalibrating`).
- **The change log says n1 shows it most.** Our first joint uses an n1. Our pinned source has the cure.
- **1 ms can cost more than the report's 3.2 mm,** which counts only the wait for the brake. If the drive pushes at 60 A, reviewer 2 gets about 9 mm at 2.7 rad/s and 21 mm at 12 rad/s. I repeated the braking part and agree. Our usual limit is 25 mm. *Estimate, no friction.*

## Changes that fell

| Change | Votes | Why |
|---|---|---|
| Log currents at rest to find the step | 0 | A faulty drive can pass |
| Trigger: 25% against 12.5% bad runs, 0 false stops in 60 | 0 | Sixty runs last about 66 s. Use false stops per hour |
| Finger-copy money limits | 1 | One could not check; one says our page has them |
| Faster finger winding first | 1 | No run supports it. Simulate before buying |

Finding 9 (no copy to save money) has 2 votes, but is already our advice.

## Undecided

| Question | What would settle it |
|---|---|
| Fail the reset at 0.3 ms, not 1 ms? (1 vote) | Choose the allowed hand travel at full speed; redo the sum with friction |
| Demand 3,000 pulls? (1 clear vote) | A stated need for a 0.1% miss rate |
| Read the reset-pin mode too, bits 29:28? (1 vote) | The fact is settled: value `10` disables the reset pin (RM0440, p. 111). I would add it |
| Order a few stop boards first? (1 vote) | A decision at ordering |
| Pass limit for the current sum | Recordings from healthy drives |

**Not covered:** full text of the web posts, option bits of a real drive, and what the factory loader does to the motor pins.
