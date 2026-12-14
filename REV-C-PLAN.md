# Revision C will compare architectures before choosing one

**Start after the Revision B checkpoint.** The owner authorized a 24-hour architecture study in this main thread on December 14 at 13:25 UTC. If B closes at 19:48 UTC, the study runs until December 15 at 19:48 UTC. On December 14 at 13:48 UTC the runtime extended to December 15 at 13:48:09 UTC. That covers B and the first 18 hours of C. Check for a further extension at handoff. Carry forward unfinished work if it stops earlier. Preserve the elapsed and remaining allocation. This window sets no layout or manufacturing deadline.

## The decision must earn an implementation

Deliver a recommendation a robotics builder can evaluate. Identify the strongest competing design and the measurements or changed assumptions that would reverse the choice. If material uncertainty prevents choosing, say what separates the finalists and which test resolves it. No architecture, component family, channel count or layout is selected at intake.

1. Start with the robot's tasks, failure consequences, cost and mass. Separate the owner's commitments from proposed acceptance criteria, simulations, component limits and missing measurements. Reopen inherited choices including the split between precision and power, the number of axes, controller technology, commutation and feedback, branch protection, cooling and shared power.
2. Develop genuinely different candidates. Compare them with the held B design and a commercial reference under matched motors, loads, supply, cooling, duty cycles and installed hardware. Quantify performance, efficiency, low-torque precision, reliability and manufacturing cost. Include shared infrastructure, harnesses, test effort, supply risk, thermal mass and credible common failures. Separate normal operation, peak use, fault survival and unsupported cases.
3. Build the [integrated motor simulation](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) as a reusable evaluation platform. Trace B's real programmable logic, electrical connections and feedback before granting it implementation credit. Separate behavioral models for alternatives from executed logic. Share stimuli, reference measurements and independent scoring. Preserve seeded faults, bypass lists, interactive traces, source versions and tolerances.
4. Show which candidates meet the requirements, where a tradeoff exists and how robust the ranking is to uncertain inputs. Connect every significant cost, complexity or performance penalty to evidence. Do not estimate field failure rates without data. Record remaining uncertainties and the cheapest decisive tests.

## Keep the checkpoint intact

Use the [B handover](board/rev-b/HANDOVER.md), [requirements](REQUIREMENTS.md) and [decisions](DECISIONS.md) as evidence. Keep the B package, results, failed cases, source hashes and attribution together. Keep A frozen. Run heavy jobs serially. Retain all physical and release holds. No purchases, fabrication, external distribution, hardware programming or powered work.
