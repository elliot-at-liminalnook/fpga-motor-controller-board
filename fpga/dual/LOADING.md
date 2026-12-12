# Offline configuration audit · programming on hold

No hardware access, device readback, loading or programmer installation
has been performed. A checksum is a file consistency check and provides
no authentication. The review package excludes the load image.

After the full build, run `python3 fpga/dual/file_integrity.py` from
the repository root. This inspects the specific uncompressed GW5A-25A
output of Apicula 0.36. Give a file path to check another build in the
same format. The checker reads bytes, does not import Apicula, and has
no device interface. It rejects unrecognized records. Review the format
if a different build changes the frame or memory organization.

## What the checker covers

- ID 0001281B, preamble, command words, byte alignment, frame count,
  row length, padding, slot location, four distinct RAM columns and
  agreement between the two labels and the actual footer.
- CRC-16/ARC with the standard 123456789 check value BB3D. Verify
  11,072 main frames, end record, one auxiliary slot, 1,024 RAM rows
  and the end of every RAM group. Follow the framing in the installed
  [Apicula package](https://github.com/YosysHQ/apicula) `bslib.py`.
  The slot preamble filler is excluded. Two fill bytes seed the first
  RAM group. Later groups begin with an empty CRC history.
- Sum consecutive big-endian 16-bit words in the reconstructed main
  matrix after removing the three leading pad bits from each frame.
  Require agreement with the footer modulo 65,536. A sum over the padded
  data is printed for comparison only. The sum excludes RAM and slots.
- Inject separate single-bit errors into in-memory copies of the device
  record, matrix, CRC, auxiliary slot, RAM and footer. All must be detected.
  These tests leave the original file unchanged.

The pilot at 05933f6 used slot 5 and RAM column selectors 6, 18, 23 and
24. The main checksum was AEAA. Keeping the pad bits would give BA14.
A preceding placement used slot 6 and produced B759 versus 788E. All
six mutations were rejected on both. Check the final build separately.

## Open-source loader candidate

Reviewed [openFPGALoader v1.2.0](https://github.com/trabucayre/openFPGALoader/releases/tag/v1.2.0)
as text only, tag resolving to `befbab4f646207dbaf1daf8b144dd980ad283dd5`.
The [board table](https://github.com/trabucayre/openFPGALoader/blob/v1.2.0/src/board.hpp)
maps tangprimer25k to an FT2232 profile. The [device table](https://github.com/trabucayre/openFPGALoader/blob/v1.2.0/src/part.hpp)
lists GW5A-25 with this ID. The [Gowin backend](https://github.com/trabucayre/openFPGALoader/blob/v1.2.0/src/gowin.cpp)
compares the target and file IDs but skips its checksum comparison
for GW5A. The [file parser](https://github.com/trabucayre/openFPGALoader/blob/v1.2.0/src/fsparser.cpp)
does not remove this family's three pad bits in its sum. A successful
tool exit cannot establish that the image stored or running is correct.
The parser also labels an 0B header as security enabled based on record
presence. Resolve its meaning for this family before any device use.

The unplugged module, a development baseboard, and the controller's
custom header have different power and cable arrangements. The header
exposes MOD_3V3, ground, TCK, TDO, TDI and TMS in that order. Check
the keyed fixture, levels, reference direction, isolation, independent
inhibit, accidental powering and shared USB ground. Review an authenticated
software distribution and dependencies, select a compatible programmer
and establish independent readback and recovery on separate hardware.
Persistent configuration, security and flash operations remain outside
this review. Keep the [bench holds](../../board/dual/BRINGUP.md) in force.
