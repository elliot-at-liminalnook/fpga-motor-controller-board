# Motor controller engineering

Start with [the handover](board/HANDOVER.md), [verified status](board/STATUS.md)
and [owner requirements](board/features.md). Read [project rules](CLAUDE.md)
before making changes. Use the current dual design in board/dual. Preserve
the historical single-channel and VESC comparison baselines.

Engineering conservatism must be traceable to a requirement, physical constraint or credible failure scenario. Every significant cost, complexity or performance penalty should have a documented justification. Prefer measured evidence over speculative margins, and distinguish protection against a fault from continuous operation during that fault.

- Optimize useful speed and torque, robust shutdown, installed cost, weight,
  supply and assembly for robotics. Board outline is flexible. Consider
  sharing pack services without creating a common loss of braking.
- Separate owner requirements, datasheet limits, models and bench results.
  Record normal, peak, fault and unsupported cases. Keep provisional guards
  until evidence supports changing them. Record the reason and retest.
- Use open-source tools. Check provenance and authenticity before installing
  software. Keep generated files reproducible. Run heavy jobs serially on
  the shared workstation. Preserve local edits and unrelated sessions.
- Read manufacturer data and cite pins and limits. Record analytical checks,
  regression failures, numerical uncertainty and exact source revisions.
  Recheck schematic parity, layout, BOM, FPGA timing and package integrity
  after relevant changes. A clean design-rule report cannot qualify hardware.
- No fabrication, purchase, external transmission, programming or powered
  work is authorized by a review package. Keep the release holds visible.
  See the [next revision](board/REV-B-BACKLOG.md) for deferred options.
