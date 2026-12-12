# Roadmap by evidence gate

1. **Now · review.** Agree on [owner choices](DECISIONS.md#owner-review). Preserve the reproducible A reference and its failed tests. No implementation started.
2. **After review · [72-hour run](REV-B-PLAN.md).** Prove the common actuator contract on two motor models, compare P and H sensing, resolve bridge stress or document the failing envelope, demonstrate two-axis recording under load, and produce a design checkpoint. Do not promise two completed layouts.
3. **Electrical feasibility.** Require a reproducible driver and current chain, branch fault containment, credible thermal and cost budgets, clock and timing closure. If high power is blocked, proceed only with separately justified low-energy design work. Keep the H failure visible.
4. **Separately authorized physical characterization.** Correlate component models, instrumented joint loads, production stack and timing. Validate P on a finger and H on a supported limb or wheel surrogate. Establish ratings only from evidence. Release each variant independently.
5. **Robot validation.** Demonstrate scheduled 24 then 48 axes, shared power, correlated stops, fault containment, mixed hardware discovery, field recordings and replay. Compare the marginal cost of a third range using observed arm loads.
6. **Optional later work.** Intelligent envelopes, learned thermal models, onboard general-purpose processors or neural networks, large SDKs, ROS 2, commercial operations and automated physics-driven layout optimization are deferred. Keep calibrated raw data, time, versions, safety state and modular boundaries available for future use.

No milestone authorizes orders, external distribution, fabrication, programming or powered work. Every gate can return to the prior design stage.
