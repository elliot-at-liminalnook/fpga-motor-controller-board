# Count distinct positions to avoid accepting a wandering band

**Stop using a symmetric band as a test for two stuck values.** With the D6374, OA reader, colored noise and slow motion on challenge 5912, a healthy sensor visited 8,432, 8,448 and 8,464 angle units in the same run. All were within 16 units of the starting code. The optical count changed by three and the wider rule questioned the sensor after 4.58 ms.

Keep the first rule. Replace the *additional* wider test with exactly two neighboring absolute codes. Require at least four changes between them. Any third position restarts the extra test. Use one true code of the configured primary resolution, three optical edges and the same 18-tick delay. Exercise the special case at zero angle. Retain new stationary, slowly moving, noisy, rapidly changing and simultaneous fault cases starting at confirmation lot 6100. Run the new implementation without changing thresholds. Keep the narrower rule as the direct baseline and preserve all failures.

A newly designed veto must reject failed transfers independently of these repeated-code checks. They cannot prove that a seemingly valid, changing word describes the physical rotor.
