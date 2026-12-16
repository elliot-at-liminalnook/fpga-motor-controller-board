# What does learning add over physics and per-device calibration? (Investigator 5, slug `learn`)

**Status: in progress (started 16:28 EST 2026-12-16). Conclusion pending.**

All numbers are simulation of the frozen single-finger C++ bench unless labelled
calculation, published or source price. There are no physical measurements.

## Conclusion (to be filled)

## Experiments planned

- E1 Sensorless contact force from current, encoder and command history (GM2804 model):
  physics with nameplate constants, population linear, per-device calibrated physics,
  population neural network, neural network plus per-device personalization.
- E1b Shortcut test: the same learners given the force request.
- E1c Distribution shift: motor temperature, worn gear friction, unfamiliar surface stiffness.
- E2 Cheap imperfect force sensor (hysteresis, creep, gain, offset, temperature) corrected
  by calibration versus learning.

## Results

## Failed hypotheses

## What these checks do not cover
