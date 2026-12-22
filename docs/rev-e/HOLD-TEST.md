# A static brake rating cannot decide an emergency catch

**Check the time before braking and the work after it.** Use the [Chr. Mayr B.8981.EN manual](https://mayr.com.sg/wp-content/uploads/2025/03/b.8981_Cobot.en_.pdf) for the ROBA-servostop Cobot 8981.29_01 family. These are reference sizes and properties, with no part selected or mounting promised. Preserve [the source record](../../reve/evidence/arrest-sources.json) and the [seven transcribed sizes](../../reve/reference/cobot.csv). The manual reserves this brake for holding with limited emergency stops. A recurring landing must use another mechanism.

## Model the actual penalties from the beginning

Add the entire brake mass to the falling body and the manufacturer's inertia to the motor. Keep the original controller parameters and calibrated gear scale. Include 24 V release peak and 8 V sustained demand separately. In the powered case each brake adds to the moving mass even though it supplies no force. Re-run the normal [landing](LAND.md) for each. Separately test a sudden supply interruption at 15 ms, a compression sensor freeze then a detected fault, and a later interruption at 250 ms. Keep travel or setup failure before the event in the denominator.

Use direct-current switching mean times on a cold brake at nominal gap (pp. 3, 18). Assume zero torque until t11, then a linear increase to 90% at t1, then to full at the same slope. This interpolation is a proposal. Keep the controller vote and withdrawal delays separate. Apply the minimum speed factors for three ranges from p. 16 and report speed and single-event friction work overruns. Check static gravity, holding response, post-cut slip and vibration against [the transfer score](ARREST-TEST.md). Use the complete gate-to-diode handoff and unpowered gravity. Never imply this qualifies the device.

## Try to invalidate a favorable choice

Record nominal, warmer and higher-torque comparisons. A 90 °C torque factor of 0.8 follows p. 15. The same page permits +75% variation and warns that reaching the nominal lower value depends on friction conditions. Mean timing is no upper bound. A delayed scenario with 1.5 times the tabulated times is an assumed stress, independent of the temperature factor. Include extra delay from control electronics, total failure, a fictitious zero-lag brake and a refined step. Test on unseen assemblies. No validation of actual air gap, coupling, wear, torque, switching time, packaging or independent status contacts without physical evidence.
