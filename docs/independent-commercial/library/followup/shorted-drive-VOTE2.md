# Vote 2: one drive shorts the battery

*2026-12-23. Independent reviewer 2 of 3, on [shorted-drive.md](shorted-drive.md). The other review was not read. Reading and hand sums only. Nothing was built, simulated or measured. Every wire, battery and short resistance is a guess.*

**The sums are right. The first instruction is not.** "Put a fuse at each heavy joint" is only right if the fast branch switch is dropped. The page itself says a joint fuse does nothing behind that switch.

**Safe to do now:** work out the real cable numbers, and write the ride-through test. Buy neither joint fuses nor joint switches yet.

**Two corrections matter:** moteus's 1 ms supply reading is too slow to fix the dip, and the x1's "51 V" diode does not limit the kick to 51 V.

## Votes

| # | Finding | Change it would cause | Verdict |
|---|---|---|---|
| 1 | Fuse at each heavy joint | Buy and wire one JJN-30 per heavy joint | **Not upheld** as a general instruction. Upheld as one option, without a fast branch switch |
| 2 | A joint fuse does nothing behind the fast branch switch | Choose one layout per branch | **Uphold with correction:** the fuse-only layout has a cost the page leaves out |
| 3 | Do not buy 24 fast switches yet | No purchase | **Uphold** |
| 4 | Neighbours stay above 10 V if own path ÷ shared path is at least 0.36 | Work out the cable first (card 1) | **Uphold** |
| 5 | A short dip can leave an x1 limp until a stop command | Ride-through firmware (card 2) | **Uphold** |
| 6 | Try scaling by the existing 1 ms supply reading | Part of card 2 | **Not upheld** as a fix for a dip under 1 ms |
| 7 | A fast joint loses control of its current in the dip | Test card 2 at 12 rad/s | **Uphold** the effect; the ampere figures stay low confidence |
| 8 | The kick may pass 47.8 V, and perhaps 54 V | Test the kick in cards 1 and 2 | **Uphold with correction:** the x1's diode gives no help here |
| 9 | JJN-30 suits one heavy joint | Part choice | **Uphold with correction:** ratings yes; fit and selectivity still open |
| 10 | Reject 80 V blade fuses | Parts list | **Could not check** |
| 11 | Slowing the branch switch is not shown to be safe | Do not do it | **Uphold** |

## My evidence

**1. Joint fuse.**
- Our stop board has a branch switch that trips at 140 to 180 A and opens within 1.6 µs ([STOPBOARD](../../topics/STOPBOARD.md), "Supply branch").
- A dead short in case A draws 1,112 A. A JJN-30 needs about 576 A²s ÷ 1,112² = 0.47 ms. The switch is about 300 times faster.
- So in the design we advise today, the joint fuse acts only if the switch has failed. The JJN-60 branch fuse already covers that case, if the wire is thick enough.
- [SHORT](../../topics/SHORT.md) already asks for wire that survives the branch fuse, including the taps to single drives.
- A joint fuse does earn its place if a tap must be thinner than that.

**2. The missing cost of "joint fuses and no fast branch trip".**
- WHOLELEG has a frozen drive that draws 160 A. The branch switch stops that in under 1 ms.
- A JJN-30 is slower there. Eaton's curve gives 130 A at 0.1 s and 240 A at 0.01 s. On a log scale, 160 A melts it in 0.1 s × (130 ÷ 160)^3.76 = **about 46 ms**.
- The brake grips in 24 to 32 ms, so the fuse is slower than the brake. This layout still needs a branch cut on command.
- Type: estimate from a printed average curve. Confidence: medium.

**4. Dip.** Redone from the voltage divider.
- A: 37.8 × 14 ÷ 34 = 15.6 V. B: 37.8 × 14 ÷ 50.5 = 10.5 V. C: 37.8 × 4 ÷ 40.5 = 3.7 V. D: 37.8 × 14 ÷ 32.75 = 16.2 V. E: 24.8 × 14 ÷ 50.5 = 6.9 V.
- Limit: 10 ÷ (37.8 − 10) = 0.36.
- The cell's 7 mΩ is in Molicel's public sheet, version 1.2. The same sheet gives 15 mΩ for direct current.
- With 15 mΩ, case B's shared part is 9 × 15 ÷ 2 + 5 = 72.5 mΩ, and the point falls to 37.8 × 14 ÷ 86.5 = **6.1 V**. So a two-cell-wide battery is worse than the table shows if the dip lasts.

**5. Latch.** I read the chip sheet and the code.
- TI SLVSDY6A: supply pin trips at 8.0 to 8.8 V, battery pin at 6.1 to 6.8 V, both with a typical 10 µs filter. Section 8.3.6.1: the chip frees its fault line when voltage returns.
- The x1 schematic shows a DRV8353S, a MAX17760 regulator and 22 µF on its output.
- `drv8323.cc`, `fault()`: a low fault line counts at once. `bldc_servo_control.h` 1781–1794: that, one supply reading above the maximum, or one below 4.0 V sets a fault.
- `ISR_MaybeChangeMode`: in fault, every new drive command returns without action. Only stop leaves it.
- **Useful for the patch:** table 6 shows low supply recovers by itself, but a transistor overcurrent stays latched at moteus's setting. A line that frees itself is therefore not an overcurrent. It could still be overheating, which also recovers by itself. The patch should read the chip's fault bits before resuming.

**6. The 1 ms reading.**
- In moteus's filter, a "1000 Hz" setting means a 1 ms time constant (code comment, lines 43–47).
- After 0.5 ms at 15.6 V it still reads 15.6 + 22.2 × e^(−0.5) = **29.1 V**. The output is then 15.6 ÷ 29.1 = 54% of the request, against 41% with the slow filter.
- When supply returns, it reads low and the output is 37.8 ÷ 29.1 = 1.3 times too high.
- The patch needs the unfiltered reading, or a much faster filter. Add that as a third arm in card 2.
- The slow filter's "2 Hz" likewise means a 0.5 s time constant. The page's conclusion does not change.

**7. Fast joint.**
- Generated voltage: 0.083 ÷ 1.5 × 180 rad/s = 9.96 V peak per phase. The most 15.6 V can make is 15.6 ÷ √3 = 9.0 V. Speed limit 9.0 ÷ 9.96 × 12 = 10.9 rad/s.
- Current error for an ideal 600 Hz loop slowed to 41%: rates 1,556 and 2,740 per second, 9.9 µH, peak at 0.48 ms, 17.5 A per volt. Times 6.1 V = **107 A**. This matches the page.
- The code does use the slow filter to scale output (lines 589, 871). Confidence: high for the effect, low for the amperes.

**8. Kick.** Redone as a coil, resistor and capacitor in series, with instant opening.
- 1 µH: damping 0.52, peak at 72 µs, 37.8 + 9.5 = **47.3 V**. That is 0.5 V under our 47.8 V fault.
- 2 µH: damping 0.37, peak at 90 µs, 37.8 + 21.7 = **59.5 V**.
- Five neighbours, 2 µH: damping 0.60, peak at 0.29 ms, 37.8 + 3.8 = **41.6 V**. This confirms the figure the page had not redone.
- In `studies/regen/bus.py`, 1 µH is before the branch and 1 µH is in it. Two heavy joints on one branch can therefore share up to 2 µH. The 60 V row is a real case, though other branches would add capacitance.
- **The diode:** Vishay's SMBJ51D sheet says 51 V is where it stays off. It starts to conduct at 57.6 to 61.8 V and holds 81.2 V at 7.4 A. It does nothing below 54 V and almost nothing at 60 V. Remove it from the page's list of things that lower the peak.

**9. JJN-30.**
- Eaton 1025, December 2016, stored copy p. 1: 160 V and 20 kA direct current for 15 to 600 A.
- Page 3, my reading of the curve: 45 A at 300 s, 100 A at 1 s, 240 A at 10 ms; 400 A at 10 ms for the 60 A fuse. Same as the page.
- With ±15% reading error, "45 A for 300 s" could be 38 A. The joint's peak is 41 to 43 A. Long or repeated peaks are therefore not cleared.
- Melting doses 576 and 1,600 A²s are right. Melting alone does not prove which fuse opens, because arc time is unknown.

**Published guidance (page's finding 4).** I opened both.
- The car-network paper does report under 5 V for more than 150 ms, peaks near 34 V and just over 29 V, and prefers electronic fuses for voltage stability.
- It also says more than 1 mF with low series resistance cut the kick below 20 V. Our 1.2 mF per heavy drive points the same way.
- Danfoss section 3.1 does describe healthy inverters tripping while fuses clear. Section 3.3 still requires supply fuses.

**10. Blade fuse.** The stored file is a web page, as the page says. The maker's sheet was not read, so I give no vote.

**11. Slower switch.** TI SLPS414B limits the 400 A pulse rating to 100 µs. We would need about 500 µs at 278 A each. I did not re-read the safe-area chart.

## Wording I would accept

"Keep the branch fuse and switch. Work out the cable, then test ride-through firmware. Add a joint fuse only where a tap is too thin for the branch fuse, or where the fast branch switch is dropped. In that case keep a branch cut on command."

## Not checked

- The 0.9 ms hold-up of the 12 V rail, beyond its arithmetic: 22 µF × 3.2 V ÷ 0.075 A = 0.94 ms. The 75 mA is a guess.
- The Mersen arc guidance and the diode-across-a-fuse article.
- Any effect of the clamp, gradual fuse opening or the shorted drive's own inductance.
