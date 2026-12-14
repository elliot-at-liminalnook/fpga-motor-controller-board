# Revision C will compare architectures before choosing one

**Active from December 14, 2026 at 17:27 UTC through December 15 at 17:27 UTC.** The owner moved the start forward at 17:25 UTC and stopped the earlier B schedule. Preserve the [Revision B handover](board/rev-b/HANDOVER.md). Work in this one thread. This is an architecture study with an integrated simulation platform. It has no layout or manufacturing deadline.

The current runtime ends December 15 at 13:48:09 UTC. That leaves 3 hours 39 minutes of the requested window outside the current runtime unless it refreshes. Keep a usable checkpoint before that limit. Run through the owner's cutoff if the runtime allows.

## Compare the same robot jobs

Use the [common trials](docs/rev-c/TRIALS.md), [competing architectures](docs/rev-c/CANDIDATES.md) and [evaluation platform](revc/README.md). Start with the physical signal map. Connect real logic and simulated electronics before attributing accuracy to an architecture. Compare other candidates with the same requirements and identify where evidence differs. Preserve engineering holds even if all software tests pass.

## The decision must earn an implementation

Deliver a recommendation a robotics builder can evaluate. Identify the strongest competing design and the measurements or changed assumptions that would reverse the choice. If material uncertainty prevents choosing, say what separates the finalists and which test resolves it. No architecture, component family, channel count or layout is selected at intake.

1. Start with the robot's tasks, failure consequences, cost and mass. Separate the owner's commitments from proposed acceptance criteria, simulations, component limits and missing measurements. Reopen inherited choices including the split between precision and power, the number of axes, controller technology, commutation and feedback, branch protection, cooling and shared power.
2. Develop genuinely different candidates. Compare them with the held B design and a commercial reference under matched motors, loads, supply, cooling, duty cycles and installed hardware. Quantify performance, efficiency, low-torque precision, reliability and manufacturing cost. Include shared infrastructure, harnesses, test effort, supply risk, thermal mass and credible common failures. Separate normal operation, peak use, fault survival and unsupported cases.
3. Build the [integrated motor simulation](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) as a reusable evaluation platform. Trace B's real programmable logic, electrical connections and feedback before granting it implementation credit. Separate behavioral models for alternatives from executed logic. Share stimuli, reference measurements and independent scoring. Preserve seeded faults, bypass lists, interactive traces, source versions and tolerances.
4. Show which candidates meet the requirements, where a tradeoff exists and how robust the ranking is to uncertain inputs. Connect every significant cost, complexity or performance penalty to evidence. Do not estimate field failure rates without data. Record remaining uncertainties and the cheapest decisive tests.

## Keep the checkpoint intact

Use the [B handover](board/rev-b/HANDOVER.md), [requirements](REQUIREMENTS.md) and [decisions](DECISIONS.md) as evidence. Keep the B package, results, failed cases, source hashes and attribution together. Keep A frozen. Run heavy jobs serially. Retain all physical and release holds. No purchases, fabrication, external distribution, hardware programming or powered work.
