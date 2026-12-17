# Integrator log (principal investigator), 2026-12-16

Deadline: budget window resets 22:00 EST (03:00 UTC). Leave handover complete by ~21:40.

## Done
- 16:25 baseline commit 44b2bb9 (paused agent's work), shared interface 969d8a5.
- 16:30–19:15 twelve investigators + twelve reviews (workflow wf_13f99524-081).
- 18:35 v1 freeze d1eea37; final run 18:31–18:44: P_priced 95.6% [94.1, 97.0] MEETS (evidence in team/final/evidence/).
- Spread attack (SPREAD.md), calib2 self-test (CALIB2.md): deployable One gram 77.8% pooled, 81.8% with self-test.
- Handover sections 2–12 merged (07b9f74); exec summary corrected (894081a).

- 19:42–19:55 v2 final run (freeze 93d2ec0): V2_priced 96.2% [95.0, 97.3] MEETS; V2_fit0483 FAILS (One gram 69%). Evidence in team/final2/evidence/.
- 19:51 round two done (FACE, MANIP2, INDEP2, ATTACK2, TIER100, EMBED2) and ROUND2-REVIEW.md written.
- 19:58 handover §2.5 (v2) and §2.6 (round two), exec summary bottom line and item 10, §11 and §12 updated; three datasheets logged.
- 20:03 checks: 338 affordable unit tests pass (team/run, 292 s); C documentation check passes; handover links 0 missing.
  `make check` not run (AGENTS.md: documentation check alone during C).

- 20:09 X1 sensitivity: V2_priced with pessimistic cell hysteresis 92.9% MEETS, Squeeze 76.0% (margin 2 devices). team/x1/.

- 20:17 X1 under wear135: 90.6% INCONCLUSIVE. Fixed the trip reload in x1.stored_rows (test added).

## Still open (for the next agent)
See handover §12 items 1–13 and §11. Most decisive: measure the Phidgets 3132 hysteresis loop (X1).
