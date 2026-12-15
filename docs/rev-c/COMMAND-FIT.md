# The independent torque check would reject normal arm motion

**The two programs cannot run together unchanged.** One tells the motor how much current to use every half millisecond. The other expects a smooth change over a full millisecond. Both programs did useful work in their separate tests. Together they disagree during the first millisecond of an ordinary lift.

[Inspect the first 20 updates](decision.html#permission/start_shoulder) · [Compare the contact case](decision.html#permission/wall_shoulder) · [Try a small change that fits](decision.html#permission/step3)

Keep the independent check. Resolve how a joint can make fast corrections under a slower plan before spending money on a circuit board.

## The first disagreement needs no fault

The [arm model](ROUTED-ARM.md) raises current gradually to support the arm before releasing the load. It holds each request for ten 50 µs motor updates. During the first half millisecond, it requests zero. During the second half it requests 0.619 A at the shoulder and 0.248 A at the elbow.

The [motor report](REQUEST-REPORT.md) represents the requested current with a signed integer. One step is about 6.10 mA at the shoulder and 3.05 mA at the elbow. The [independent processor](INTENT.md) calculates 20 intermediate values between two authorized points. It allows the report to differ by one step to account for rounding.

| Ordinary lift | First ten reports | Next ten reports | Largest compatible change between these groups |
|---|---:|---:|---:|
| Shoulder | 0 | 101 | 3 |
| Elbow | 0 | 81 | 3 |

A ramp close enough to zero for the first ten reports cannot jump that far at the next update. Even choosing the best possible starting and ending values after seeing the whole move cannot fix this. Of 279 one-millisecond intervals in the ordinary lift, 268 shoulder intervals and 270 elbow intervals had no compatible ramp.

## A real retreat also looks like a wrong command

During [unexpected contact](REACTION.md) the simulated shoulder request went from +3.73 to −22.52 A. The corresponding reports changed from +611 to −3,690, a jump of 4,301. The elbow changed by 4,958. The monitor expects two matching command histories. It receives no independent explanation for those changes.

- The [23 recorded withdrawals](../../revc/evidence/command-fit-events.csv) produced 46 changes across the two axes. The smallest was 4,301 steps. Even the largest ramp the decoder can represent can justify at most 1,313 steps from one update to the next, including the two rounding allowances.
- All 46 changes raised the request disagreement flag when the check used the last reported code as its reference. This is a deliberate test of a monitor that has missed a correction. The ramp bound holds even for an observer with perfect advance information.
- The [recordings](../../revc/evidence/command-fit-cases.csv) contain 22,626 complete one-millisecond intervals across the two axes. In 20,849, no ramp matched both halves. The set includes repeated conditions and failing moves. The count measures incompatibility of these interfaces. It has no interpretation as a field failure rate.

The [earlier arm witness](ARM-WITNESS.md) saw a second copy of the same local request. That can catch a change after publication. It cannot establish that the original decision made sense. The separate torque test asks a different question about agreement with an independently supplied request.

## Why three steps is a hard bound for this format

**The limit follows from the digital values each program accepts.** It applies to this particular constant request followed by another constant request. It sets no current or acceleration limit for the product.

1. Consider any difference between two legal permission endpoints. The decoder can accept endpoints from −13,107 to +13,107 under its broadest settings. This gives 52,429 distinct signed differences. The proposed motor profiles narrow that range.
2. For each difference, run the [actual ramp calculation](../../revc/m0/intention.c). Check all 20 transitions, including the step to the next endpoint. Translating both endpoints by the same amount translates the entire ramp. The greatest single change is 1,311. Each report can lie one step either side of its own reference. That gives the 1,313 figure.
3. For ten identical reports to pass, their first and last references must be at most two steps apart. Across all possible ten-sample windows this requires the endpoints of the whole ramp to differ by six steps or fewer. When the first ten reports start with the ramp, the limit is five.
4. Under that constraint, the largest change in the reference at any update is one step. Including the two reporting allowances gives three. The check also tries every possible matching start and end for both halves of each recorded interval. It even lets neighboring intervals choose their endpoints independently. Enforcing continuity could only remove matches.

## Even the closest ramp misses the first lift by 45 steps

The [interactive comparison](decision.html#permission/start_shoulder) tries every permitted endpoint change from −2,400 to +2,400 steps, with endpoints within ±9,830. For each change it finds the starting value that minimizes the largest difference. A monotone ramp is farthest from a constant request at one of the two ends of each half. This leaves four samples to check. The midpoint of the largest and smallest offsets gives the best start. Try both neighboring integers and keep the start within range.

The ordinary shoulder change needs a tolerance of at least 45 steps. The [wall example](decision.html#permission/wall_shoulder) needs at least 2,091. The actual tolerance is one. The optimized ramps even allow a negative initial value for the startup example. This deliberately gives the comparison more freedom than an actual first command. Keep the existing tolerance. The [tests](../../revc/test/test_studio.py) compare the optimization against every pair of endpoints for a smaller model.

## Check the interface before choosing the processor

**Next, require the controller to justify each local correction independently.** Test the same timed plan with free motion, a genuine obstacle and a corrupted sign inserted after the motion calculation. The independent path needs evidence of the actual motion, its allowed response and when that authority expires. An incorrect but consistent sensor reading remains a separate fault.

Reject an architecture that must bypass the monitor to retreat, relies on the same calculation to authorize itself or demands that the remote computer predict contact. Compare local computation and paired programmable logic on the same test. Retain the independent electrical trip and support for a load that loses torque. Changing processor technology alone cannot fix these two formats.

## Reproduce the comparison

Run `python3 -B -m revc.command_fit` and `python3 -B -m unittest revc.test.test_command_fit`. The [native test](../../revc/test/command_fit.cpp) executes the existing [report sender](../../revc/m4/share_request.h), [comparison](../../revc/m0/request_stage.c) and permission arithmetic on the workstation. It checks all 1,048,580 ramp transitions against rational arithmetic and sends 45,268 recorded requests through the report format. A second test enumerates every possible endpoint pair in a smaller range and checks all 20 entries directly.

The [reader](../../revc/command_fit.py) uses the same two extra header fields as the signed-report experiment. It uses the 80 A and 40 A sensing scales, six sample groups, fixed valid switch widths, centered current samples and synthetic arrival times. It checks the conversion to within 0.504 reporting steps. It omits partial final intervals. It does not simulate the full arm with the veto connected, establish an exact shutdown time or execute either processor’s instruction timing. The [manifest](../../revc/evidence/command-fit.json) records the sources and results.
