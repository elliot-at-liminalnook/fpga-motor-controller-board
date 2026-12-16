# A passive spring buys time after a stop

**Slow the final part of the arm approach and retract the tip.** In simulation, a spring and a deeper parking position prevented the [250.5 gram-force (gf) strike](FLIGHT.md#cutting-power-still-leaves-motion). Changing the instant of power loss brought the impact back at up to **201.3 gf**. The 0.20 mm nominal gap is smaller than the distance the arm can coast.

## Return force costs continuous current

The [vertical tool](../../../revc/force/counterweight.py) begins centred at rest, as if just released from a fixture. A 16.05 g carriage and face weigh 0.1574 N. For a guide stiffness of 120 N/m, gravity alone moves the unpowered equilibrium back by 1.31 mm. Preloading the guide by another 0.1606 N shifts it to 2.65 mm. The coil has to push against both forces while the arm is working.

The arm model already charges gravity for the full tool at the housing. We add the weight times the carriage's relative travel and measure disk deflection from the equilibrium under its own weight. The sensor starts tared in that orientation. Its retainer still registers acceleration. A different orientation changes the return and the tare. A flipped tool would almost cancel this particular preload. Keep [orientation](PROJECTION.md) in the qualification tests.

At a 0.41 mm carriage extension and 1 gf, the approximate current is the sum of 0.00981 N contact, 0.0492 N spring force and the return force, divided by 2.22 N/A. The [test](../../../revc/force/tests/test_counterweight.py) requires agreement within 3 mA, equivalent to about 55 µm of spring extension. Winding heat equals resistance times the square of the effective current. Driver losses, system idle demand and orientation compensation cost extra.

| Mechanical choice | Clearance fault, peak | Motion with original gear play, peak | Coil heat while holding 1 gf | Both pressure changes and release on time |
|---|---:|---:|---:|---|
| Balanced, park 0.75 mm | 250.51 gf | 1.274 gf | 3.8 mW | Yes |
| Upright under gravity | 135.34 gf | 1.273 gf | 44.4 mW | Yes |
| Add spring preload | 43.09 gf | 1.260 gf | 134.3 mW | Yes |
| Add damping as well | 7.26 gf | 1.276 gf | 131.4 mW | Yes |
| Preload and park 2.55 mm | No contact | 1.262 gf | 134.0 mW | Yes |
| Preload, park 2.55 mm and add damping | No contact | 3.200 gf | 134.1 mW | No |

[Rows 0–11](../../../revc/force/evidence/counterweight.csv) pair 0.12° and 0.05° main transmission play. The arm uses its original 120 ms move. Deep parking also changes the rate limit for moving to and from park from 35 to 85 mm/s. Added damping means 3.5 instead of 1.4 N·s/m. The last row gained clearance after the veto but falsely signalled contact on the ordinary approach. The force estimate entered contact mode at 183.65 ms. The disk touched at 203.90 ms.

## A prescribed arm trajectory misses a key effect

The [62 early screens](../../../revc/force/evidence/return_screen.csv) replayed the original housing motion. Without changing any forces, this reproduced the 250.51 gf peak to 0.02 gf. The screen with a 0.318 N return, 3.5 N·s/m damping and the original parking depth then predicted 124.62 gf. When the two joint drives and moving coil actually reacted to one another, the peak was 7.26 gf.

The changed reaction moved the loss of permission from 128.15 to 130.15 ms. Housing speed just before power removal fell from 225 to 185 mm/s. Maximum travel past the nominal plane fell from 1.467 to 0.855 mm. The difference is consequential even though the changed mass is small. Recheck selected cases with both motors active.

Greater preload also has limits. A 0.75 N total return prevented contact in the coupled test and compressed the guide stop by 15.6 µm. A disconnected coil and a shorted coil do not slow alike. The main comparison assumes a zero-voltage winding after denial. A 36 Ω series resistance test includes the additional resistor loss under total heat. These assumptions need the real de-energized driver path.

## Expire permission during braking

The [first timing sweep](../../../revc/force/evidence/counterweight.csv) used the last row of the comparison. The arm begins moving at 20 ms, brakes from 120 to 140 ms and loses drive 0.10 ms after a veto.

| Expiry from start | Closest clearance or peak |
|---|---:|
| 115 ms | 0.901 mm clear |
| 120 ms | 169.1 gf |
| 122 ms | 201.3 gf |
| 124 ms | 197.3 gf |
| 126 ms | 99.5 gf |
| 128 ms | 0.251 mm clear |

## A slower arm reaches the same point with less stopping distance

The [second timing sweep](../../../revc/force/slow_stop.py) moves the arm the same distance over 160, 200 and 240 ms. At full extension the small-angle calculation gives a vertical cruise speed of 38.4 mm divided by the duration minus 20 ms for the ramps. The original 120 ms trial gives 384 mm/s. The alternatives give about 274, 213 and 175 mm/s.

I used a 2.0 mm parking depth for the main sweep. A setup error in an exploratory script passed a duration as a distance. The travel veto stopped the probe. I separated these inputs, repeated the trials and added a regression that checks both units. The first three saved comparisons also test the earlier 2.55 mm depth at the start of braking.

All 45 nominal trials expired at one of 15 times from 12 ms before braking to the end of the 20 ms ramp. None hit the object. Their worst remaining clearances were 0.339, 1.234 and 1.667 mm for the respective durations. The tool could still exceed its own travel limit. At 200 ms, a 0.06 mm gap, 1.4 N·s/m damping and permission ending 10 ms into braking, the tool stayed clear but ran 6.8 µm into the mechanical stop.

In total, the [83 slower trials](../../../revc/force/evidence/slow_stop.csv) all reached the requested expiry and avoided the wall. One failed the internal travel test. Doubling integration resolution at 2 ms into braking changed the smallest remaining gap by 63, 8 and 12 µm respectively. We flag any change over 80 µm, about a quarter of the smallest coarse gap. The measured simulation speeds at that cut must agree with the cruise estimate to 7 mm/s. The ramp has just started. Small changes in the path can still move an encoder across an edge.

Use 200 ms as the next comparison point. It costs 80 ms over the original and left over a millimetre clear even at the smaller test gap. No guarantee follows between sampled instants, at other orientations or under different conditions. The calculations assume the simulated brakes engage. A lost support path, different friction, a broken spring, changed winding state or an object inside the estimated gap can defeat it. The spring only withdraws a light tool. An arm carrying weight still needs [mechanical support](AFTER_TRIP.md). [Rebuild](../../../revc/force/README.md#check-passive-retraction-before-trusting-a-pressure-command).
