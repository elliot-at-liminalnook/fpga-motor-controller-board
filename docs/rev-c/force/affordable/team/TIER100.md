# Tier $100 (round two, slug `tier100`): no passing design is under $100 at batch eight on econ's allowances

**Status: DRAFT 19:00 EST 2026-12-16, being updated. Simulation and calculation only. No number here is a physical measurement.**

## Conclusion (draft, transfer results pending)

- **At the protocol's base (batch 8, robot 24, econ's labor allowances), the $100 tier stays empty.** The cheapest design that passes in simulation is the FIT0483 100:1 gearmotor with a retrofitted 12-bit motor-shaft encoder, 10 N dither, the P_priced mechanics (2 kN/m linear spring, 60 N/m steel flexure pivot), Phidgets-like cell, free-air tare and relax=1. That is econ's `micro_lean_enc` bill: **$114.54** with the dead-weight station (calculation).
- **Putting the priced mechanics on the FIT0483 (my design F1) helps (simulation, 64 development devices).** Bench 97.6% [95.4, 99.3], wear ×1.35 94.8% [91.7, 97.2] (One gram 83%). The frozen C_fit0483 with the reference cable scores 96.6% and 95.5% on the same devices. The final run's wear failure (72% One gram on 256 devices) did not appear on these 64. Transfer devices 160–223 are pending.
- **Getting to $100 means relying on an unmeasured labor figure.** The cheapest route to $100 keeps F1's simulated capability. It shares the electronics across a 48-hinge robot ($5.83) and uses a commodity 1 kg cell ($2.31). It also cuts assembly from econ's 60-minute allowance to about 52 minutes. Without the robot-48 assumption, assembly must be about 45 minutes. These are what-ifs, not evidence.

## Terms

- **Retention**: fraction of the reference's successes the candidate also completes, per family, averaged over the six bench families (PROTOCOL.md).
- **Dead-weight station**: calib's $265 calibration fixture (one 200 g M1 weight + printed gravity fixture); 6.2 operator minutes per hinge.
- **Wear ×1.35**: the frozen condition `wear135`. Gear dry and load-dependent friction ×1.35 in the plant; controller constants not re-identified.
- **Motor-shaft encoder**: a 12-bit magnetic angle sensor (4096 counts per motor turn) on the motor's back shaft, so one count is 0.055 µm at the contact for the FIT0483 (calculation).

(Sections below are being filled.)
