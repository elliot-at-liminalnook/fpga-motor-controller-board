# Face: what fingertip face P_priced needs (simulation and calculation only)

**Status: 2026-12-16 19:05 EST, draft 1. Investigator slug `face` (round two). Nothing here is a
physical measurement.** Code `revc/force/affordable/team/face/`, outputs
`revc/out/affordable/team/face/`.

## Conclusion so far

**A cheap single-layer face loses about a fifth of the reference's successes. The P_priced result
depends on the reference face's two-stage design (simulation, DEV 0-31).** The design point is the
frozen P_priced with only its `face_*` world fields changed. It kept 95.8% with the reference face.
A bare rigid printed tip kept 75.6% [69.0, 82.1]. A cast Dragon Skin 30 pad behaved the same as the
rigid tip. A Dragon Skin 30 dome kept 83.4% and a printed TPU 95A dome kept 75.0%. All of them failed
Touch and Squeeze on hard and thin objects, because first contact overshot the 2 gf limit. The rigid tip
reached 17 gf on the hard device. A single linear spring cannot fix this. Faces of 300 N/m or softer
fail Hold, One gram, Track and Squeeze because they compress 3-15 mm. Faces of 1 kN/m or stiffer fail
Touch.

Round 2 (running) tests cheap two-stage faces, built like the reference face: soft up to a printed
gap, then a stiff backing.

<!-- results and thresholds are filled in below as runs finish -->
