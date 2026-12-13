# Shared battery and braking

**Reserve capacity until a reduction actually takes effect.** At a0380b7 the instantaneous allocator could give all 60 A of an example pack budget to one branch and move it all to another a millisecond later. Dropping only the first branch's reduction left 120 A of simultaneous permission. Repeating this test for a 15 A regenerative allowance produced 30 A of permission. This is a protocol counterexample. No such current was measured.

The [ledger](pack_grants.py) keeps the highest outstanding offer to each branch separately for draw and return. A new grant can reuse that branch's existing allowance. Reallocation to another branch waits for expiry or an authenticated acknowledgment that the reduction has been enforced. An acknowledgment never releases a newer offer. A node applies only increasing serial numbers in its current session. It stops granting locally at least 5 µs before the manager's expiry according to its own clock, covering the assumed maximum clock offset. The manager cannot renew a request with a stale timestamp. Clock rollback locks the affected side.

[Workload results](evidence/grants.csv) accompany 729 delivery histories for a two-branch swap and 24 longer trials with 12 or 24 branches. Each synthetic trial lasts 240 ms. A quarter of branches request 12 A draw each and another quarter request 4 A return each. Both sets move every 1, 4 or 20 ms. Each message has at most 5 ms of validity. Commands arrive at 1 kHz. The table shows how much of the requested current the active grants covered on average for **24 branches**. The fixed comparison divides both limits equally.

| Demand changes every | Fixed draw / return A | Clean delivery A | No acknowledgments A | Delays and reordering A |
|---|---|---|---|---|
| 1 ms | 15 / 3.75 | 30 / 7.50 | 15 / 3.75 | 24.05 / 6.01 |
| 4 ms | 15 / 3.75 | 45.25 / 11.31 | 30 / 7.50 | 40.97 / 10.25 |
| 20 ms | 15 / 3.75 | 57.25 / 14.31 | 49 / 12.25 | 56.45 / 14.10 |

No trial exceeded either budget. When demands changed each millisecond and no acknowledgments arrived, the benefit over fixed allocation disappeared. Never depend on another motor continuing to regenerate.

These are branch currents, separate from phase currents. The model assumes fixed net budgets after all reserves, trusted identity, no reboot that loses outstanding offers and instant enforcement at the branch. A real reduction needs measured current settling, an expiry guard for response time as well as clock uncertainty, and a new inhibited session after timer loss. An abrupt BMS refusal, noncompliant node or failed sensor still requires independent pack and branch protection, local dissipation and a support path. This is an offline manager candidate. No protocol, hardware or permanent current limit has been selected.

## When a shared brake can save money

**Size for overlapping stops before counting savings.** The [56-case screen](evidence/dump.csv) compares one mass stop with staggered motion. Each H node has two axes moving down at 12 rad/s against 3 or 9 N·m of gravity per axis. It assumes constant braking effort from the first instant. The pack takes no return current. The model credits no other branch drawing power. It is a sizing calculation for a commanded stop, with no credit for powered stopping after a veto.

The [calculation](shared_dump.py) sums positive triangular pulses as speed falls under constant deceleration. It checks the peak at every start, integrates across all slope changes and balances against mechanical work. The winding case credits the losses in the [isolated model](ride_through.py). The gross case omits losses to challenge dependence on that assumption. Neither covers the actual robot until inertia, motion and loss are identified.

| 24 H nodes at 30 A per axis, 9 N·m load | Peak returned power | Energy per stop | Shared paths including one spare |
|---|---|---|---|
| Together, winding losses | 6.02 kW | 586 J | 15 |
| 10 ms apart, winding losses | 2.57 kW | 586 J | 7 |
| 50 ms apart, winding losses | 0.62 kW | 586 J | 3 |
| Together, gross | 9.95 kW | 1,443 J | 24 |
| 10 ms apart, gross | 6.00 kW | 1,443 J | 15 |
| 50 ms apart, gross | 1.42 kW | 1,443 J | 5 |

A path is one hypothetical 6 Ω switch and load with ±10% resistance. At 54 V it can absorb at least 442 W rounded to the nearest watt. With one path unavailable, the surviving set must take the peak at 54 V, so an ideal fully engaged group cannot rise farther. Requiring that much power even at the 52 V turn-off point would raise the two simultaneous counts to 16 and 26. The model does not need the voltage to reach turn-off during peak braking. It assumes all required paths can engage together. At 80% of 1.73 mF per node the gross simultaneous 30 A screen reaches 54.55 V after a 100 µs delay from 54 V. A single isolated node at that power has about 748 µs to reach 58 V. Higher power shortens this window.

**A smaller current can require a larger energy rating.** Under the 9 N·m load, reducing phase current from 30 to 18 A lengthens modeled travel from 1.74 to 10.53 rad. Gravity feeds the system longer. With losses, group pulse energy grows from 586 to 2,974 J. That distance may be impossible for an actual joint. Conversely the highest instantaneous generation with these assumed losses occurs near 47.3 A, where a quadratic loss offsets the linear increase in power. The 60 A gross trial reaches 19.91 kW and would require 47 paths. These high-current sensitivities are conditional on an available burst. The screen grants no new burst or travel allowance.

### Cost decision

For 24 equivalent standalone paths priced at C each, the simultaneous winding example leaves 9C for all remaining local pulse protection and additional shared infrastructure to break even. That is **37.5% of C per node** before extra wiring, controls and cooling. Four independent six-node groups need 20 paths with one spare per group, leaving 16.7%. The gross simultaneous case leaves nothing for those extras in one group. This comparison tests whether a cost opportunity exists. The standalone reference has no spare and has not demonstrated equivalent fault tolerance. The [earlier $572 reference](../docs/rev-b/COST.md#robot-level-services) covers a different assembly and is not a path quote.

A five-second repeat interval gives 117 W aggregate mean in the 586 J example. A single stuck-on 5.4 Ω path at 50.4 V dissipates about 470 W continuously. Require independent stuck-on containment. Keep autonomous local pulse handling on every disconnected branch. Neither synchronized triggering, actual duty correlation, cable impedance, thermal sharing, failure selectivity nor component pulse ratings have been verified. No saving may rely on staggering a fault response.

## Expiry with current still flowing

In the zero-response reference at 94c938b, an offer can be fully reserved until expiry and still create an overlap in physical demand. Suppose another branch immediately draws the whole newly available 60 A. The old branch received no reduction. It checks permission every 50 µs and its input current takes 250 µs to fall linearly after withdrawal. With a clock 5 µs slow the last check before expiry can occur just one microsecond too early. The model then reaches **120 A**, with 10.44 mC above budget. Subtracting the fall time alone still leaves 71.76 A at handoff.

The [branch model](pack_grants.py) now requires an explicit response allowance in addition to 5 µs clock uncertainty. It rejects offers arriving inside that interval and withdraws existing permission early. Allowing 300 µs here covers both polling and the assumed fall time. Worst completion is one microsecond before reallocation on this discrete grid. That trades 6% of the 5 ms lease for settling margin when renewals stop.

The [36 comparisons](evidence/settling.csv) exercise all integer polling phases for 50 and 500 µs intervals, three clock offsets, 50, 250 and 1,000 µs linear decays and both power directions. The [test](settling.py) checks the final zero against the analytical upper bound and integrates excess current. All twelve cases reserving both delays eliminate modeled overlap. Existing grant throughput studies retain explicit zero-response settings. A real bound must include clock drift, scheduling jitter, sensing, actuation and worst measured settling. Acknowledgment still requires actual enforcement, never mere receipt. Abrupt limit changes, passive regeneration and loss of local control require independent protection.
