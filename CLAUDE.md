# Project rules

This is a teaching project. The owner is new to motor drives and power
electronics. Being understandable and checkable matters more than being
finished quickly.

## Writing

- Explain each new term the first time it appears.
- One idea per lesson. State what the reader should take away.
- Say what a check does not cover as well as what it does.

## Verification

- Every simulation has a hand calculation, and a script that fails if the
  two disagree by more than a stated tolerance. Explain any remaining gap.
- Every schematic connection to an IC gets an entry in the datasheet
  reference log: part, pin, datasheet page or figure. A choice with no
  source is logged as "no reference, design decision".
- Never state a part's pinout, rating or behaviour from memory. Read the
  datasheet and cite it.
- Build schematics one block at a time. Run ERC after each block.
- After layout, run `kicad-cli pcb drc --schematic-parity`.
- When a custom design rule is added, add a test that plants a violation
  and confirms DRC catches it.
- `make check` must pass before any work is called done.

## Tools

- Only open-source tools, installed from Ubuntu's archive where possible.
  Ask before adding anything from another source.
- Edit KiCad files as text and use `kicad-cli`. No GUI automation.
- Nothing is sent for fabrication without the owner's own review.
