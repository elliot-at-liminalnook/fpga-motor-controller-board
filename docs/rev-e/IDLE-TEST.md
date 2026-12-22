# Use observed position to decide when a joint is parked

**A voltage estimate can be wrong about motion precisely when winding parameters change.** The [first park-only test](PARK-TEST.md) suppressed the heat correction throughout all 80 moving pushes. In the 16 parked warm or strong M83 drives, it ran for at most 25 of the 6,000 high-current periods. Using voltage-derived speed can mask actual standstill. Test a measurement-based alternative.

Keep the original three pulse comparisons. Every twentieth 50 µs control frame, compare the current raw position to one millisecond earlier. Allow an offset proposal only after two successive differences no greater than 32 of 65,536 counts of a turn, about 0.176°. Disable the new offset when comparisons fail or the high demand ends. Use only measured current, prior position and configured demand. Keep zero motion rights when the other checks withdraw. This motion indicator serves thermal optimization only. The independent motion check remains mandatory.

Test at least eight new devices at the same jobs and preserve bad cases. Include processor instruction and timing replay of the extended controller and the unmodified baseline. Check identical pairwise differences on every shifted command, original pulse limits, and rejection of invalid inputs. Do not infer coupled timing feasibility from functional success.
