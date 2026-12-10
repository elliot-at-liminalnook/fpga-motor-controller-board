# Suggested edits: board/GUIDE.md, section 9 "The FPGA module"

Read as an owner who is new to power electronics. Nothing in the project was changed. Line numbers are as of 2026-12-10.

## 1. Line 1059: "it holds every motor line off while the FPGA starts" (claim wider than the text below)
- Original: "it holds every motor line off while the FPGA starts"
- Suggested: "it holds the 17 lines that could start a motor low while the FPGA starts (switch commands, enable requests, trip resets and the watchdog kick)"
- Why: "every motor line" is vague. Later the section names exactly 17 lines, and it says the chip selects and CAN_TX are held by other means.

## 2. Line 1059: "connects 41 signals to it" (count does not match the later breakdown)
- Original: "it brings the programming pins out to a header, and it connects 41 signals to it"
- Suggested: "it brings the four programming (JTAG) pins out to a header, and it connects 41 other signals to it (45 FPGA pins in all, out of 75)"
- Why: line 1083 gives 41 signal pins plus 4 programming pins. The summary should not leave the reader to add them up. Lines 1108-1109 also wire READY and DONE. Say whether those count among the 41, the 4, or neither.

## 3. Line 1065: "Hirose rates each contact at 0.3 A and 50 V" / line 1076: "Five contacts at 0.3 A each can carry 1.5 A"
- Original: "Five contacts at 0.3 A each can carry 1.5 A; the board allows 200 mA for the module"
- Suggested: "Five contacts at 0.3 A each would carry 1.5 A if they shared the current perfectly. They do not share it exactly, but the 200 mA the board allows for the module is less than one contact's rating, so the sharing does not matter here."
- Why: 1.5 A assumes equal sharing, and the text does not say so. The second sentence gives the reader the point: the margin holds even if a single contact carries everything.

## 4. Line 1070: "Hirose advises against holding a board up by its connectors alone (p21), so the four holes take 1.5 mm spacers."
- Original: "so the four holes take 1.5 mm spacers"
- Suggested: "so the four 1.7 mm holes take spacers 1.5 mm tall (the same as the mated socket height, so the spacers do not push the sockets apart). The spacer part and its source are: [to fill in, or 'no reference, design decision']."
- Why: "1.5 mm spacers" could mean diameter or height. The spacer's own source is not given.

## 5. Line 1072: "turned half a turn"
- Original: "So the module can be plugged in turned half a turn, which puts 5 V on the wrong pins."
- Suggested: "So the module can be plugged in rotated by 180 degrees. Then the board's 5 V reaches pins that are not meant to have it, and the module may be destroyed. [State what those pins are, if the pin list shows it.]"
- Why: "half a turn" is less plain than "rotated by 180 degrees", and the sentence does not say what the result is.

## 6. Line 1077: "VCCIO0/1, VCCIO2/3 and VCCIO6/7" (unexplained names)
- Original: "VCCIO0/1, VCCIO2/3 and VCCIO6/7 all go to the board's +3V3"
- Suggested: "The module brings out three bank-supply pins, VCCIO0/1, VCCIO2/3 and VCCIO6/7. Each feeds two banks (VCCIO means 'supply for input/output', and the numbers are the banks). All three go to the board's +3V3"
- Why: VCCIO is never explained. Neither is the fact that one pin feeds two banks.

## 7. Line 1084-1085: motor 2's encoder is missing
- Original: "Motor 1 is on J2, banks 2 and 3, plus its three encoder inputs on bank 5. / Motor 2 is on J1, banks 7 and 6."
- Suggested: "Motor 2 is on J1, banks 7 and 6, including its encoder inputs." (or name the bank they are really on)
- Why: the reader is left to wonder where motor 2's encoder goes. That matters because the P33 review point (line 1091) applies only to bank 5.

## 8. Line 1087: "a job while the FPGA loads its design"
- Original: "No pin is used that also has a job while the FPGA loads its design."
- Suggested: "No motor signal uses a pin that the FPGA also uses while loading its design (for example to read its flash or to set how it loads). Such a pin could toggle during loading and move a motor line."
- Why: "has a job" is vague, and the reason for the rule is not stated.

## 9. Line 1095: "For some hundreds of milliseconds after power-on"
- Original: "For some hundreds of milliseconds after power-on, the FPGA drives none of its pins (lesson 20, part 2)."
- Suggested: "From power-on until the design has finished loading, the FPGA drives none of its pins. Lesson 20, part 2 estimates this at about [N] ms, from [source: flash size and loading clock]."
- Why: the number has no value and no condition. How long loading takes depends on the size of the design and the loading clock.

## 10. Line 1097: "under the 0.8 V that the logic gates still read as low" (no source, unclear which gates)
- Original: "a line sits at 0.61 V, under the 0.8 V that the logic gates still read as low"
- Suggested: "a line sits at 0.61 V. The chips these lines feed (name them: for example the SN74LVC gates and the DRV8353 inputs) read anything below 0.8 V as low ([datasheet, page/table]). So the line reads as low, with 0.19 V to spare."
- Why: 0.8 V needs a part and a datasheet citation (the CLAUDE.md rule). "The logic gates" is not specific, because the 17 lines go to several different chips.

## 11. Line 1097: a long sentence with two pull-up figures
- Original: "Gowin's manual says this part actually uses its weaker "Medium" pull-up while loading (UG987 section 3.3.1): 150 µA at most, which gives 0.23 V (`sim/20_module_socket/README.md`)."
- Suggested: "In fact the chip uses its weaker "Medium" pull-up while loading (Gowin UG987 section 3.3.1). That pull-up gives at most 150 µA, so the line sits at 0.23 V. The 400 µA case above is the worst case, kept as a margin (`sim/20_module_socket/README.md`)."
- Why: split into shorter sentences, and say why both figures are given (worst case against the expected case).

## 12. Line 1099: "The cost: 2.2 mA from the module for each line the FPGA later drives high"
- Original: "The cost: 2.2 mA from the module for each line the FPGA later drives high"
- Suggested: "The cost: when the FPGA drives one of these lines high (3.3 V), 2.2 mA flows through its 1.5 kΩ resistor to ground (3.3 V / 1.5 kΩ). That comes out of the board's +3V3, through the FPGA's bank supply. With all 17 high it would be 37 mA; in use [N] are high at once."
- Why: the source of 2.2 mA (Ohm's law) is not shown. "From the module" is unclear, because the banks are fed from the board's +3V3 (line 1077). The reader also needs the total.

## 13. Line 1105: "the header's reference pin"
- Original: "so the header's reference pin and the pull-ups use it"
- Suggested: "so the header's reference pin (pin 1, which tells the programmer what voltage the FPGA's pins use, so it matches its own signals to it) and the pull-ups use it"
- Why: "reference pin" is a new term and is not explained.

## 14. Line 1111: "After loading, the same ball becomes SSPI_CSN, the chip-select of a second programming mode"
- Original: "After loading, the same ball becomes SSPI_CSN, the chip-select of a second programming mode; the pull-up keeps that mode switched off"
- Suggested: "The same ball can also serve as SSPI_CSN, the chip select for loading the FPGA over a second serial port (Gowin calls it slave SPI). Pulling it high keeps that way of loading switched off (UG987 section 4.1.1). R141 holds TCK low for the same reason: so that JTAG sees no false clock edges when nothing is plugged in. [Confirm against UG987 figure 4-1.]"
- Why: "after loading" does not fit a mode that loads the chip, and "a second programming mode" is not explained. R141 (line 1110) is the only start-up resistor given no reason.

## 15. Line 1130 and line 1134: "ordinary clock wiring" and "could run at 65.7 MHz"
- Original (1130): "bringing E2's clock to the PLL over the chip's ordinary clock wiring"
- Suggested: "E2 is not one of the pins wired straight to the PLL, so its clock reaches the PLL through the chip's general wiring, which can add jitter"
- Original (1134): "could run at 65.7 MHz against the 36 MHz needed"
- Suggested: "nextpnr's timing estimate puts the fastest safe clock at 65.7 MHz, against the 36 MHz needed. This is the tool's estimate, under its own timing model for this chip, and it has not been measured on a real chip"
- Why: "ordinary clock wiring" does not say what is ordinary about it, or why that matters. The 65.7 MHz figure has no condition: it comes from a tool, with the open tools' timing model for the GW5A, and is not a measurement. Also say once, in a few words, what yosys, nextpnr and gowin_pack each do (turn the code into logic, place and route it, write the file to load), and what a "logic cell" is.
