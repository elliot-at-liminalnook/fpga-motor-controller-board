# Lesson 9. Fuses, contactors and why DC arcs

**Choose a fuse or contactor by its direct-current voltage first, then by the current it can break, and last by the current it carries.** At our 37.8 V, we estimate that an arc can keep burning across a few millimetres of air. A part made for a 12 V car may fail to stop the current.

Nothing here was built or measured. Pack and wire figures are estimates. This is not a work instruction for live batteries.

## After this lesson you can

- estimate the current of a dead short (the two supply wires touching directly);
- work out whether the fuse or the contactor opens first;
- reject an unsuitable fuse from its data sheet;
- explain why a loose plug can burn without blowing a fuse.

## The three parts

- **Fuse:** a metal strip that melts when too much current flows for too long. It works once.
- **Contactor:** a large relay, which is a switch moved by a coil. Current in the coil holds the contacts closed. Without it, a spring opens them.
- **Branch switch:** our transistor switch for one supply cable, called a branch. It should act in microseconds, but our [short-circuit page](../../topics/SHORT.md) calls it unproven.

The planned order is battery, contactor, fuse, branch switch, drives ([STOPBOARD](../../topics/STOPBOARD.md)). Our [fuse study](../battery/fuses.md) asks for a main fuse at the battery's plus terminal too. Without it, no fuse guards the contactor's own cable.

## Why direct current arcs

An **arc** is current flowing through hot, conducting gas.

1. As contacts part, the last touching point melts and bursts. That fills the gap with metal ions, which are charged atoms that carry current [1].
2. With fine silver contacts, an arc needs about 12 V [1]. Our battery has 37.8 V.
3. Household alternating current passes through zero twice per cycle. Each time, the arc can die.
4. Direct current has no such zero. The arc must be stretched until it needs more voltage than the circuit can give.

So a relay for 120 V alternating current is typically rated for only 28 or 30 V direct [1].

**How far is far enough?** A university group pulled car plug contacts apart at 48 V with a 0.3 Ω load. The arc reached 18 mm [2]. They fitted this formula, where "ln" is the natural logarithm, a calculator key:

arc volts = 11 + 8.52 × ln(1.3 × gap in mm + 1) + 2 × gap in mm ÷ amperes

Take a plain 1.5 Ω resistor as the load. It normally draws 37.8 ÷ 1.5 = 25 A from our battery. Now open a 3 mm gap and try 8.4 A:

- the arc needs 11 + 13.5 + 0.7 = 25.2 V;
- the resistor needs 8.4 A × 1.5 Ω = 12.6 V;
- together that is 37.8 V, exactly what the battery gives.

So the arc can continue, making about 25.2 V × 8.4 A = 210 W of heat. This is our estimate, and probably a high one: for the group's own 48 V test the formula gives about 24 mm, not the measured 18 mm ([finding 9](../battery/fuses.md)). Large capacitors at the drives may also end such an arc sooner (finding 10 there).

**Notice the current: 8.4 A, not 25 A.** An arc in line with a resistor *lowers* the current, so the fuse stays whole.

**A motor drive is not a resistor.** While it holds a steady power, it draws more current when its voltage sags. Suppose a branch draws 5 A, or 189 W. If an arc takes 25 V, the drive gets 12.8 V and needs 189 ÷ 12.8 = 15 A. That is three times more, yet far below a 60 A fuse. Real behaviour with an arc is not worked out.

Either way, a fuse does not detect this arc. Protection means sound plugs, never pulled under load.

## Worked sum: who opens first?

A heavy branch feeds two joints, each with a moteus x1 and an M8325s motor. Its two supply wires touch. Assume the branch switch has failed closed. Assume also that something switches off the contactor's coil at the moment of the short.

**1. Short-circuit current.** We guess 45 mΩ for battery and wiring.

37.8 V ÷ 0.045 Ω = **840 A**

**2. Rise time.** Wire inductance slows the rise. We guess 1 µH. Inductance divided by resistance gives the *time constant*, the time to reach about 63% of the final current.

0.000001 H ÷ 0.045 Ω = 22 µs. After five time constants, about 0.1 ms, the current is almost full. We ignore this delay below.

**3. Fuse.** Eaton's curve for the 60 A JJN shows about 400 A at 0.01 s, read by eye [3]. In such short times little heat escapes. So melting takes a nearly fixed amount of (current squared) × (time), written A²s:

(400 A)² × 0.01 s = 1,600 A²s

1,600 A²s ÷ (840 A)² = 0.0023 s = **2.3 ms**

The printed curve stops at 0.01 s, so this step goes beyond it.

**4. Contactor.** The Sensata GV24 releases at most **12 ms** after its coil is switched off [4].

**Result:** the fuse melts about five times sooner. In practice its lead is larger, because noticing the fault also takes time. But the curve shows average *melting* only. The arc inside the fuse adds time we do not know.

**5. Can each part break 840 A?**

| Part | Direct voltage of the breaking rating | Breaks | Verdict |
|---|---:|---:|---|
| Eaton JJN, 15–600 A [3] | 160 V | 20,000 A | Yes |
| Sensata GV24 [4] | 400 V | 3,000 A, rated for one time | Yes, then plan to replace it |
| Littelfuse MIDI 498 [5] | 32 V | 1,000 A | **No.** Voltage too low |

With a stiffer 5 mΩ battery the short is 37.8 ÷ 0.005 = 7,560 A. The JJN covers that. The contactor does not, so the fuse must act first. Even a closed GV24 is rated for only 4,000 A, for 20 ms [4].

**The fuse does not save the drive.** Transistors can die far sooner. The fuse protects the wire, if the wire is thick enough.

## One common mistake: choosing a fuse by its amperes

"The branch needs 60 A, so any 60 A fuse will do." The ampere number says what a fuse *carries*. The voltage and breaking ratings say what it can *stop*. The MIDI fuse above is rated for 32 V. At 37.8 V its maker does not promise that the arc inside goes out.

Do not size the fuse from the x1's 120 A either. That is its peak *output* to the motor [6]. We calculate 77 A from the *battery* when two heavy joints peak together and the battery is nearly empty.

**Why may a 60 A fuse see 77 A?** Because the peaks are short. The JJN-60 curve shows about 90 A for five minutes before it melts [3]. A steady 77 A would need a larger fuse.

## Two details for our boards

- **Do not add a diode across the GV24's coil.** Many relay circuits have one, to absorb the voltage jump when the coil is switched off. The ordinary 12, 24 and 48 V versions already limit that voltage inside. The maker warns that more suppression can slow release and spoil the breaking ability [4].
- **The brake coil can cause an arc too.** A coil resists any change of current, so its voltage jumps when a contact opens. For switching on the direct-current side, mayr asks for a protection circuit across the coil. To spare the contacts it asks for extra measures, such as contacts in series, and an opening of at least 3 mm [7]. Our board uses transistors there, plus a clamp, a part that limits the voltage.

## Three questions

**1. A branch plug works loose and arcs while the joint moves. Does the JJN-60 blow?**
Do not expect it to. With a resistor as load the current falls. With a drive it may rise, but in our example only to about 15 A.

**2. A damaged wire makes a poor short, 0.126 Ω in total. The branch switch has failed closed. Who opens first?**
37.8 ÷ 0.126 = 300 A. The JJN-60 curve gives roughly 20 to 40 ms, read by eye. The contactor needs at most 12 ms. So it wins, but only if something notices the fault within about 8 ms and switches off its coil.

**3. A braking joint pushes current back into the battery. Why does the contactor care?**
Its switching-life rating, and its best breaking, hold for one current direction. For opening against the other, the maker says to ask [4]. That is still open. While the contacts stay closed, direction does not matter.

## Read next in the project

1. [What a dead short does](../../topics/SHORT.md): a fuse for each branch.
2. [Fuses, contactors, connectors and cable](../battery/fuses.md): the main fuse, plugs and weak batteries.

## Sources

Opened 2026-12-23. The 18 mm in [2] is measured. The rest are makers' statements.

1. TE, [Contact arc phenomenon](https://www.te.com/en/products/relays-and-contactors/relays/intersection/contact-arc-phenomenon.html).
2. TU Dortmund, 2018, [48 V arc model](https://bs.etit.tu-dortmund.de/storages/bs-etit/r/Dokumente/Veroeffentlichungen/2018/2018_ESARS_State_Transition_Based.pdf), equation 2, table 1, figure 8.
3. Eaton, Technical Data 1025, December 2016, pp. 1, 3 ([copy](https://cdn.eicom.ru/media/PDF/593846.pdf)).
4. Sensata, GV24, 2022, p. 1 (breaking, 4,000 A), p. 2 (release), p. 5 (coil versions, note 8), p. 6 (direction, no diode) ([copy](https://assets.rs-online.com/v1678789118/Datasheets/f6335f709bf431fe7393bfa0ceba5ca2.pdf)).
5. Littelfuse, MIDI 498 sheet, stored copy, ratings table.
6. mjbots, moteus `docs/reference/hardware.md`, line 20.
7. mayr, B.8981.EN, 23/11/2023, pp. 5, 22 ([file](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf); we read a stored copy).

Project estimates (45 mΩ, 77 A): [SHORT](../../topics/SHORT.md). Brake transistors and clamp: [STOPBOARD](../../topics/STOPBOARD.md).

Checked by a second reader, 2026-12-23. Changed: a drive can draw more current through an arc, not less (sum and question 1 corrected); the arc sum now balances at 8.4 A; the contactor's 12 ms starts when its coil is switched off; why a 60 A fuse may see 77 A; mayr checked in the 2023 edition; several terms explained. The fuse curve was read again by eye and agrees.
