# A defensible setup needs separate evidence for sign, scale and physical zero

**Never accept an inferred zero on electrical agreement alone.** An independent fixture caught each isolated sensor polarity, scale and turn-direction error in 32/32 simulated cases. Shared reference failures defeated it. After changing the encoder by 0.9 mechanical radians, five cases still passed electrical alignment and all 32 had a displaced joint zero. Keep those outcomes separate.

## Make a second prediction from a different source

The [offline checker](../../reve/controller/consistency.py) compares an independently ordered optical pair with the sign inferred from [turn records](COORDINATE.md). With the second pickup under half a turn in the positive direction, the sign of the short arc between the readings should match the encoder's positive sense. This needs a fixture that physically establishes which side is positive. Both the original and shifted locations must agree. The wheel still cannot identify absolute shaft zero.

For voltage, the synthetic isolated station presents eight known combinations of two levels on the three measurement inputs before and after the turn recordings. They produce three signed differences, each −2.5 V, zero or +2.5 V. A quiet level appears under two different common voltages. The test requires distinct run labels, all states, 32 observations per level in this experiment, <15 mV maximum deviation from a state mean and <17 mV error per mean. Those are proposed screening thresholds at a single test voltage. They do not bound full-scale error, dynamic settling or isolation safety. The run number cannot prove actual sample provenance. A separately supervised fixture must check its own connections. The stimuli in this simulation never connect to an energized winding.

The [480 attempts](../../reve/evidence/polarity-tests.csv) cover eight new challenge devices in each of four motor and encoder pairings. The test checks the electrical calibration before any optional torque shaping. It uses the angle and gain screens. The torque column records the mean of ideal sinusoidal-current torque over each turn, then the median across proposed settings. It is diagnostic. A correct average could hide a torque reversal.

| Fault family | Before checks | After checks | What remains |
|---|---:|---:|---|
| Nominal | 32 proposed | 32 correct | Simulated electrical fit only |
| All voltage leads inverted, common 13% low gain or wrong turn direction | 32 proposed each | 0 proposed each | Isolated faults visible |
| Reversed pickup labels, weak test level, duplicate test ID, one disconnected input, path changed before the second test | 32 proposed each | 0 proposed each | A useful motor fit is insufficient when the witness fails |
| Both fixture and voltage pickup inverted, or fixture bypasses the inversion | 32 proposed each | 32 wrong each | About −100% of desired torque |
| Low gain plus matching high test source | 32 proposed | 32 wrong | About +115% torque |
| Both optical and independent direction marks mirrored | 32 proposed | 32 wrong | About −100% torque |
| Phase order changed later | 32 proposed | 32 wrong | Little average torque and alternating direction |
| Encoder moved after setup | 32 proposed | 27 electrically wrong, 32 displaced references | Invalidate the stored origin after any work on the assembly |

At seven pole pairs, 0.9 rad × 7 = 6.3 rad electrical. That is only 0.96° past a full electrical cycle. The [regression](../../reve/tests/test_consistency.py) retains a case that passes commutation with a 51.57° mechanical shift. The new stale-zero column is **independent scoring from known installation motion**. A deployed controller lacking a separate reference cannot do this check. Require a physical index tied to the correct mechanism, independent position evidence or a reviewed rehoming procedure after replacement. Even a perfectly locked rotor map cannot detect a slipping gear output.

## Treat a reference IC as a starting point

[TI REF3025EAIDBZR, §6.5](https://www.ti.com/lit/ds/symlink/ref30.pdf#page=5) specifies 2.4975–2.5025 V at the listed 25 °C, zero-load conditions. The model adds up to 1 mV shift per branch, independent 2 mV reading noise, up to 5 mV offset, 0.2% gain error and signed 16-bit conversion over ±30 V. [JLCPCB C53222239](https://jlcpcb.com/partdetail/TexasInstruments-REF3025EAIDBZR/C53222239) showed $1.3874 at one, $1.1659 at ten and ten in the stock field on December 21. This extended component had a pre-purchase minimum of seven in the snapshot. The [other part](https://jlcpcb.com/partdetail/TexasInstruments-REF3025AIDBZT/C96625) had a price conflict. Keep it unpriced. [Captured terms](../../reve/evidence/polarity-stock.json).

The reference alone does not include a switch matrix, safe source isolation, keyed connector, calibrated readout, external mounting witness, proof of path identity, host software or labor. The separate high-impedance recording path still needs its own design and qualification. All work here is offline.
