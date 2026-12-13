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
