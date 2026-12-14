# Two monitored axes fit the ECP5 timing budget in simulation

**Use the ECP5 result as the stronger programmable-logic comparison.** The proposed two-motor calculation needs a 36 MHz clock. All five optimized placements on Lattice reached at least 57.63 MHz at the selected speed grade. A Gowin alternative appears faster, but its timing report misses the multiplier outputs. Neither result closes external timing or establishes a complete controller.

## The original arithmetic would have missed the deadline

A 36 MHz clock allows 27.78 ns to produce each registered result. The calculation that checks current originally took a path through a division by 20. Replacing that check with a direct comparison of the raw filter output exposed a second expensive operation. The pulse generator divided a duty command across several switching cycles. Exact small lookup tables now perform that division. Both changes preserve the clock at which a fault can remove permission. The [proofs and full motion runs](COMBINED.md) include failures in deliberately altered copies.

| ECP5 mapping, two axes | Logic sites | Registers | Target | Internal estimate |
|---|---:|---:|---:|---:|
| 60 kHz, before changes | 17,745 | 5,743 | 36 MHz | 13.15 MHz |
| 60 kHz, direct overrange check | 14,500 | 5,743 | 36 MHz | 33.34 MHz |
| 60 kHz, both changes, three placements | 14,356 | 5,737 | 36 MHz | 57.93–59.70 MHz |
| 100 kHz, direct overrange check | 14,656 | 5,743 | 36 MHz | 33.20 MHz |
| 100 kHz, both changes, two placements | 14,292 | 5,737 | 36 MHz | 57.63–61.64 MHz |
| 60 kHz without speed prediction, pulse watchdog and secondary current monitor, both changes | 11,335 | 4,883 | 36 MHz | 64.28 MHz |

The three additional features cost approximately 3,021 logic sites and 854 registers together at 60 kHz. The difference includes packing and the extra test ports. The complete case uses 59.1% of the 24,288 available combinational sites, nine of 56 memory blocks and six of 28 multipliers in the tool's accounting. The 256-entry two-value history uses only 1,024 bytes. Its memory does not cover a full motion recorder.

The [test wrapper](../../revc/rtl/compute.sv) retains the command path, stored parameters, diagnostic logic and trace readout. It substitutes synchronous registers for communications, calibration and the secondary converter interface. The power switch controls, encoders and primary sensor streams are exposed. The processor for trajectories, acquisition scheduling, network decoding, additional protection and an independent clock monitor remain system costs. The wrapper has no deployable reset sequence or pin design.

## The timing tools give different amounts of evidence

The [timing data](../../revc/evidence/compute.csv) distinguish a reported clock from the individual path groups. Counts and percentages refer to different physical logic structures on the two chips. Read blank delay fields as missing coverage. The [device log](datasheet-log.md) records the two package families.

- **Lattice LFE5U-25F-6BG256I.** The timing screen uses an ECP5-25, speed 6, CABGA256, with 70 automatic test pins. The tool reported endpoints on all 45 product register bits per axis. The optimized cases report worst delays up to 12.375 ns to those inputs. The [ECP5 backend](https://github.com/YosysHQ/nextpnr/blob/nextpnr-0.11.1/ecp5/arch.cc#L830-L838) looks up combinational delays through the embedded multiplier. That is more useful than a missing path, but does not validate the model. The largest optimized register-to-pin delay is 20.84 ns. Input/output constraints, signal loading, clock distribution, returned converter data and reset release need their own timing budgets.
- **Gowin GW5A-LV25MG121NC1/I0.** The three runs reported 96.64–101.34 MHz and used 12,752–12,868 lookup tables, 6,795 registers and 22 memory blocks. The two 27 × 18 multipliers exist in the synthesized logic. The 90 register inputs that receive their results have no timed data paths in the detailed report. No external delay groups appear. The [Gowin placement backend](https://github.com/YosysHQ/nextpnr/tree/nextpnr-0.11.1/himbaechel/uarch/gowin) needs package locations. The script divides the stimulus word into two bytes and assigns 62 test locations from a previous module, with E2 as clock. Their assignment has no electrical significance. Each run issued 371 warnings about attempts to use dedicated routes for test inputs before completing general routing. Retain the per-placement count. Recheck the actual multipliers, memory paths, physical clock and I/O with an independently justified delay model.

Verify the limits on both parts with a full implementation before choosing either. Never infer an external shutdown time from the reported clock. An external stop and the [separate clock observer](CLOCK.md) remain necessary even if all calculations finish.

## The component price alone does not decide the controller

A [DigiKey listing for the ECP5](https://www.digikey.com/en/products/detail/lattice-semiconductor-corporation/LFE5U-25F-6BG256I/9553919) indicated USD 24.04 for one or 19.36 each at 100. An [LCSC listing for the Gowin chip](https://www.lcsc.com/product-image/C45617374.html?whichImg=0) indicated USD 45.50 for one or 42.92 at 30. The latter is a bare-device reference price. A [Sipeed module](https://en.wiki.sipeed.com/hardware/en/tang/tang-primer-25k/primer-25k.html) has different sourcing, connectors and supporting components. The [module and dock](https://www.sparkfun.com/sipeed-tang-primer-25k.html) require a separate availability check. These indexed US price observations from December 14 are estimates. A purchase comparison must include all rails, configuration memory, clock, inspection, assembly and yield.

## Repeat placements locally

Run `python3 -B -m revc.compute` after the [tool setup](../../revc/README.md). The script resynthesizes each variant and places it serially. It deletes old timing output first. It sums the delays on the critical path and requires agreement with the reciprocal of reported frequency within 0.002 ns. The [manifest](../../revc/evidence/compute.json) names the inputs, tool dependencies, commands, seeds and hashes. The logic sources include the actual controller library and the C variants, with a portable multiplier on Lattice and an explicit device primitive on Gowin. No package is programmed.

The unmodified tools are [Yosys](https://github.com/YosysHQ/yosys) 0.66 and [nextpnr](https://github.com/YosysHQ/nextpnr) 0.11.1 by YosysHQ, Claire Wolf, David Shah and contributors, both under the ISC license. Technology mapping includes [Berkeley ABC](https://github.com/berkeley-abc/abc). The device databases use [Project Trellis](https://github.com/YosysHQ/prjtrellis) and [Project Apicula](https://github.com/YosysHQ/apicula). The [pinned runtime](../../revc/reference/pnr.json) and the local signed packages remain separate from the source and results.
