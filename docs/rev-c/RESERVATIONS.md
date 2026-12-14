# A new drive must wait for the old one to release power

**Reserve the larger of the old and new current allowances during each change.** The supervisor can credit a reduction only after the correct branch installs the new limit and its actual current falls. A missing confirmation leaves the old capacity booked. If that blocks a critical motion, the robot needs a fallback plan. It cannot assume unused power.

The [first allocation study](ALLOCATION.md) assumed an immediate handoff. The separate [transaction experiment](../../revc/rtl/allowance.sv) implements the accounting rules in programmable logic and tests them without a connected motor. It can inform a software or hardware implementation. It cannot detect an inaccurate current sensor or a failed transistor.

## Allowing for wire drop and finite measurement changes the answer

In the 24-axis example the ideal 150 A planner lets two urgent heavy joints reach 54.9 A each. Now assume a possible 5% drop on the 23.2 V supply. Budget each branch at 22.04 V. Round branch demand **up** and available capacity **down** to the next 0.125 A increment. Count the electronics even at idle. The [80-case comparison](../../revc/evidence/grant-budget.csv) gives these results.

| Illustrative pack reserve | Remaining budget | Each urgent joint at 8 to 1 | Each urgent joint at 12 to 1 |
|---|---:|---:|---:|
| None | 150 A | 51.5 A | 40 A, full equivalent effort |
| 2% | 147 A | 49.2 A | 40 A |
| 5% | 142.5 A | 45.8 A | 40 A |
| 10% | 135 A | 39.7 A | 36.5 A |
| 20% | 120 A | Baseline needs 124 A | 26.1 A |

These percentages test sensitivity. Determine the needed reserve from sensor error, worst load slew, extra electronics, energy storage and time to enforce a smaller limit. Check each branch's current, power, temperature, stop path and direction separately. The same total torque at a different ratio requires verification of the actual transmission.

## Keep accounting valid through delayed or missing messages

1. Start a new session only after independent evidence of isolation, retirement of the old session, a stop test and a manual restart. Each branch starts at zero. A simultaneous stop must keep it blocked.
2. The single issuing authority checks each request against available capacity after all other reservations. It serializes increases and retains earlier allocations. A branch accepts only the next transaction number for its current session. It may have only one outstanding change.
3. The branch enforces its received limit locally. If its current is still decaying, the old capacity remains in use. Only a matching receipt and independently verified current within the new limit can release the excess. The independent monitor must prevent the current from rebounding above the confirmed allowance.
4. Stop, expiry or poor health removes permission. A stop latches the branch off. Reissuing the last message cannot restart it. Verify isolation before reclaiming capacity from an unreachable branch.
5. Keep separate budgets for drawing and returning power. A braking joint can disconnect. Never depend on that joint continuing to absorb or supply another joint's power. Local dissipation still has to work if the shared connection opens.

A 12-bit amount at 0.125 A represents up to 511.875 A. A larger allowance needs more bits or separate regions. A 32-bit transaction number would last about 49.7 days even at a change every millisecond. The model refuses wrap. A real design needs a safe rollover procedure and an independent session identifier that survives resets.

## What was proved, exercised and left open

**The reset case found a real logic defect.** At the first clock, reset used to clear the blocked state even if a stop arrived on that clock. The [new receiver](../../revc/rtl/allowance.sv) retains the stop. The [full-width test](../../revc/formal/lane.sv) still runs the discarded version as a deliberate fault. The solver finds a counterexample at step two.

| Evidence | Covered | Boundary |
|---|---|---|
| [Two-branch proof](../../revc/evidence/formal-allowances.json) | All reachable states after initialization, four-bit amounts, three-bit tickets, ten units shared. Delayed and lost messages, withheld readback and arbitrary delay before current falls | Simulated draw is bounded by the old or new allowance, whichever still applies. No independent analog measurement. |
| [One-branch proof](../../revc/evidence/formal-lane.json) | Full widths and any fixed 12-bit total. The old total fits. Changing one reservation preserves the total with all others held fixed through that transaction. | The arbiter must serialize updates and calculate available room without overflow. A sudden reduction of battery capability requires a separate protection path. |
| [48-axis software execution](../../revc/evidence/allowance.json) | 48 branches per direction, 24 sessions, 153,600 updates. Both trial budgets reached. Zero excess in the modeled demand. One full grant remained booked through 100 missing confirmations. | Verilator executes each transaction block. A C++ driver schedules messages, provides the shared arithmetic and simulates settling. No transport, timer or physical enforcement is present. |

The four reachability tests exercise transfer of the entire allowance, reduction while current is still decaying, full utilization across branches and a latched revocation. The six negative tests include premature reuse, assuming immediate current decay, accepting stale receipts, accepting another session, ignoring the other branch and forgetting a simultaneous stop. All six fail their intended safety checks. The harness trusts session validation, the origin and payload of fresh packets, and independent readback. It allows stale data and arbitrary missing packets. It does not prove that progress is always possible.

The [proof runner](../../revc/formal_run.py) runs unmodified [SymbiYosys at b21f778333ef](https://github.com/YosysHQ/sby/tree/b21f778333efc1e7c33fe22b56d43f87e4f759d4) from Claire Xenia Wolf and YosysHQ contributors under [ISC terms](https://github.com/YosysHQ/sby/blob/b21f778333efc1e7c33fe22b56d43f87e4f759d4/COPYING). The archived launcher removes the unsupported ABC logging option. It preserves proof constraints and exit status. The two-branch proof uses Berkeley ABC property-directed reachability. The wide proof uses Z3 induction. Other Z3 runs produce witnesses. The records identify signed Arch packages, tool digests, source commit, license hash and exact subjects. Local outputs stay in `revc/out/proofs`. No third-party tool is redistributed.
