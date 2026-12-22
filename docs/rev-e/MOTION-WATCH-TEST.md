# Recognize stale readings before the position error grows

**Require healthy slow and changing motion to survive any new rule.** In [the wheel test](WITHDRAWAL.md) the independent optical counter moved enough to question a repeated magnetic code long before the electrical angle estimates disagreed. A single optical edge close to a code boundary proves very little. Timing skew can create the same symptom.

## Compare only observations already available

At 60 kHz read an independent counter with 2,000 edges per mechanical turn and the latest completed 12- or 14-bit absolute position, ignoring any temperature or check bits. At the start of a stable run store the optical counter. Wait a whole number of ticks before trusting a later optical sample, so that an older magnetic reader has time to catch up. Compare movement up to that delayed optical sample. Reset the reference when the reported magnetic position leaves the chosen band. A new observation can only withdraw permission. Preserve every original alarm independently.

## Keep false alarms and misses visible

Select on synthetic lots 5720–5735 with the original encoder, optical and motor models, additional zero-noise, refresh and delay cases and a range of primary and secondary phases. Include low speed, start, rest, high speed, vibration, reversal and sudden slowdown. Require zero healthy alarms on this set. Among remaining options minimize the number of moving freezes with no signal in the observation interval, then the 95th percentile and mean of detection delay including the missed cases censored at the end. Break ties by smaller code band, then shorter memory, then fewer edges. Grade slow freezes separately. No success at rest is expected. Test alternating adjacent codes, correlated readings and optical counter faults as distinct challenges.

Freeze the choice before testing a new population. Reuse the existing current-loop and position histories on new devices for the intervention comparison. Keep violations of optical limits explicit. An estimate from replaying the drive up to the proposed veto has no authority to certify motor safety or performance after it.
