# Reference material

Other people's designs and documents, kept for study. Nothing here is our
own design.

| Folder | What | Licence |
|---|---|---|
| [vesc6](vesc6/README.md) | The official VESC 6 MK5 schematic, with a block-by-block review | CC BY-SA 4.0 |
| [vesc6_open_hardware](vesc6_open_hardware/SOURCE.md) | A community KiCad project following the VESC 6 schematics | MIT |
| [vesc6_mkvi_manual](vesc6_mkvi_manual/README.md) | A review of Trampa's VESC 6 MkVI user manual, revision 1.0 from 2022. The PDF itself came bundled with the community project. | None: Trampa's document |
| [fabricators](fabricators/README.md) | What three board assembly companies say they can make, read from their websites | Figures only, in `limits.json` |

## Read online, not stored: the official VESC firmware

The firmware that runs on Trampa's boards is open source (GPL version 3)
at <https://github.com/vedderb/bldc>. Its file
`hwconf/trampa/vesc6/hw_60_core.h` states which microcontroller pin does
what on each VESC 6 revision, including the MkVI. It was read at commit
`8264240b82ad1b536dfaf3269bc507ac348435bc` and is cited by line number in
[the MkVI feature list](../../sim/baseline_vesc6/mkvi-features.md). No
copy is kept here, so those citations are not machine-checked.

## Not downloaded: Trampa's current MkVI manual and wiring guide

We hold a 2022 copy of the manual (see the table above). The copies on
Trampa's website sit in a folder dated February 2024 and may be newer.
Trampa's server refuses automated downloads of them (it answers "403
Forbidden"), so they are not in this folder. They open normally in a
browser:

- Manual: <https://trampa.co.uk/vesc-6-mkvi-manual/>
  (the file is `https://trampa.co.uk/wp-content/uploads/2024/02/VESC-6-MKVI-MANUAL.pdf`)
- Wiring guide: <https://trampa.co.uk/wp-content/uploads/2024/02/VESC-6-MK6-HP.pdf>
  (its file name says "HP", a variant of the MkVI)

Both are Trampa's copyrighted documents with no open licence. If you save
them here, use a folder named `trampa_mkvi/`; it is listed in
`.gitignore` so they are not committed by accident.
