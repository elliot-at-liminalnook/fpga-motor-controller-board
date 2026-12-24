# Second safety attack on the start-angle procedure

**First version, work in progress. Do not use [start-angle](start-angle.md) yet.**

*2026-12-23. Desk review only: nothing was run or measured.*

Candidate problems, still being checked against sources:

1. The supply lead is unplugged and refitted about 150 times, but polarity is checked only once. The drive has no reverse protection.
2. The filter setting 0 stays in the drive if the reader stops early. Only step 19 restores it.
3. The brake day cannot be done as written: its cases need whole input turns, which a closed brake prevents.
4. The brake day trips the page's own stop rule: 5 degrees of brake movement is 0.014 turn, the limit is 0.003.
5. PASS rule 6 judges a 10.5 mrad change that 35 mrad of play can hide.
