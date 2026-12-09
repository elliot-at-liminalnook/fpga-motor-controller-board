# Lesson 12: switching on from the button

**What to take away:** the board as it stood until 2026-12-06 could not
switch itself on. One small diode fixes it. With the diode, the button
must be **held for about four seconds**, until the FPGA has loaded and
can hold the board on by itself.

Run it with `python3 run.py`. It takes about a minute.

## The idea

The board is switched on by a push button and switches itself off
(features.md, MkVI 5). Three parts take part:

- **The battery switch.** A MOSFET between the battery and the rest of
  the board, driven by a controller chip (TPS4811). The controller turns
  it on while its input line, `ON_REQ`, is high.
- **The button.** While pressed, it feeds a small share of the battery
  voltage to `ON_REQ` through large resistors (a **divider**: two
  resistors in a row, with the wanted voltage taken between them).
- **The hold gate.** Once the FPGA is running it raises `POWER_HOLD`,
  and a logic gate passes that on to `ON_REQ`, so the button can be let
  go. When the FPGA wants the board off, it lowers `POWER_HOLD`.

## The fault (audit 1.1)

The hold gate's output is **push-pull**: it drives its line high or
low, and never lets go while it has a supply. Until 2026-12-06 that
output was joined straight to `ON_REQ`.

Follow the start. The button raises `ON_REQ`. The switch turns on. The
supplies come up, the 3.3 V rail among them. Now the hold gate has a
supply, `POWER_HOLD` is still low (the FPGA has not loaded), so the
gate drives `ON_REQ` **low**. The button's resistors are far too large
to win. The switch turns off, about 12 ms after the press. The rail
dies, the gate lets go, the button raises `ON_REQ` again, and so on.

Run A shows it: the board switches on 22 times in the first second and
never stays on. The check that passed until then only worked out the
button's divider. It did not ask what else was on the line.

## The fix

A diode between the gate and `ON_REQ`. A diode passes current one way
only, so the gate can now only **raise** `ON_REQ`. When the gate is
low, the diode is off and the button decides.

Run B shows the board switching on once, the FPGA taking over after
4.07 s, the button being released at 5 s with the board staying on,
and the board switching off when the FPGA lets go.

## What it costs

- **Four seconds on the button.** The FPGA reads its design from the
  flash chip at 2.4 MHz at first (Lattice FPGA-TN-02039, page 26), and
  the design is 9.74 Mbit. Run C lets go after two seconds, and the
  board switches off. A design file can ask for a faster clock in its
  first bytes, which would shorten this; that has not been tried.
- **A lower held level.** The diode drops about 0.55 V, so the FPGA
  holds `ON_REQ` at about 2.75 V, not 3.3 V. The controller needs 2.0 V.

## What this does not cover

- The regulators are not simulated. The 3.3 V rail is simply taken to
  be up 6 ms after the bus passes 10 V. That is a guess.
- The controller's input has a pull-down inside whose strength TI does
  not give. The button's dividers were made stiffer on 2026-12-06 so
  that it matters less: `ON_REQ` is now 4.0 V at the lowest battery,
  twice what is needed.
- Contact bounce, and the FPGA's own power-on reset.
