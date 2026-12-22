# Can a passive moving coil replace the wrist motor?

**Reject a passive support that sags too far, even if it reduces vibration.** A hand can yield slightly to a tug without software. Moving a coil through a magnet generates voltage. A closed path lets a current flow that resists motion. The same mechanism can provide active force when driven. Compare these possibilities against the [local motion request](BOUNCE-TEST.md) and the fixed wrist.

## Test the load through the coil

Evaluate published moving masses, force constants, resistance, inductance, suspension stiffness and available travel from the [catalog sources](../../reve/reference/voice.tsv). Include a guided 180 g hand, a 1 g allowance moving at coil speed for a fitting, a spring preloaded to carry the hand, 1 N s/m guide damping, and an ideal lever giving 1–12 times as much motion at the coil. Exclude a proposed combination when a 360 g payload alone deflects it over 1.5 mm or over 80% of the smaller available stroke in either direction. Recheck at −10% added spring stiffness. A 20 mm lift must still clear 18 mm after contact shear, transient movement and slip. No allowance for tilt, cable drag, a falling hand or spring failure. Flag those separately.

Use the same 20 masses and combined contact stiffnesses as [the active study](SETTLING.md). Test a closed, unpowered coil, a broken wire and an ideal viscous element. Maximize the slowest decay rate across the nominal grid and a hot winding (+30% resistance, −10% force constant), 20% more carried mass and ±10% support spring cases. Check extra held variations separately. Ties within 0.01/s prefer less reflected mass, then lower static sag. Keep one low-travel comparison with a stricter 150 µm limit. This is an alternative fixture. No change to the active test or confirmation rules.

## Keep motion and energy honest

Cross-check the modes by independently calculating the mechanical and electrical response. Use measured parts only as far as published data warrant. In a moving grasp include base acceleration, back reaction on the hand and the energy stored in the coil and guide. A change in support before the shear alarm may change the alarm itself. Require recomputation or independent reproduction of that decision before using a recorded grip. Count no passive rescue toward a frozen manipulation score.
