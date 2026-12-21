# Can faster local feedback earn its hardware cost?

**Change the control deadline and keep the switching frequency and component models fixed.** The [20 kHz comparison](MOVING-GAIN-TEST.md) found an important cost of stability margin. The fast 24-sample predictor passed 158 of 224 tasks, compared with 186 for its unsafe-margin predecessor with the same low-speed angle policy. Both met all 32 holding tests. Only eight of 32 vibration cases passed with the stronger margin. This makes contact response a meaningful test of faster computation.

## Two deadlines mean different hardware

For the same 60 kHz bridge keep the 20 kHz angle and position algorithm. Read the same 1.5 million current samples per second and channel. Try a second loop that responds to each carrier. Use the average and first moment of 25 current readings per winding, the same software charge estimate and the same imposed motions. Keep 20 kHz external commands and the same 50 µs torque metric. Also retain carrier peaks.

1. Allow a whole carrier for feedback. Apply current changes two carriers after the latest observed carrier started. A sufficiently quick processor or logic pipeline could do this within 16.67 µs.
2. Try a shorter path. The last sample midpoint is 333 ns before the boundary and the earliest nominal high transition is 667 ns after it. During that last microsecond the controller must receive the last conversion, finish the arithmetic and guarantee a legal pulse. Standard timer preload at the boundary leaves only the first 333 ns. A simulated advantage would require a specific implementation and margin.
3. Compare the [return tests](GAIN-TEST.md) at both deadlines with a separate one-interval model. Fit voltage feedback subject to both loop limits. First reject growing or low-margin cases. Record static model assumptions, memory growth, quantization and energy. Include a simple current regulator using only the slower speed estimate. Check whether it receives feedback through that estimate.
4. Use selection 3420–3423 before a new challenge. Reverse, hold, vibrate and collide as in the seven-duty table. Preserve all current ceilings and out-of-scope starts. Include actual changes to commanded torque. List analog, arithmetic and timing shortcuts. An algorithm that needs tomorrow's samples or cannot plausibly finish is an experiment only.
