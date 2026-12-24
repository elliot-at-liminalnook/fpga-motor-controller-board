# Safety review of the gear bench test

**The basic idea is sound: no motor, no raised weight, little stored energy. But do not follow the page as written. Part C breaks its own load limit, one step spins a bare lever beside a hand, and the shaft twist reading can be wrong by a third while looking fine.**

Reviewed 2026-12-23: [gear.md](gear.md). Reading and hand sums only. Nothing was built or measured, and nobody has tried the procedure.

## Must fix

### 1. Part C goes past its own stop limit on every full-load pass

- The page sets scale A to 3,530 g with the input lever 10° *before* square. Raising then stretches the spring further.
- Output lever travel: 20° ÷ 15 = 1.33° = 0.0233 rad. At 500 mm that is 11.6 mm.
- Added pull: 11.6 mm × 0.4 N/mm = 4.65 N = 474 g.
- End of the pass: 3,530 + 474 = **4,004 g, or 19.6 N·m**. The page says never above 17.7 N·m, and stop at 3,600 g.
- The gear should survive this: 19.6 is 8 % of the socket's 250 N·m still-load failure figure ([REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings)). The harm is that a beginner learns to ignore the stop rule.
- **Fix:** start at 3,050 g. That gives about 3,290 g (16.1 N·m) at square and 3,520 g at the end. Compare with the friction law at the load actually read, not at 17.3.

### 2. The turnbuckle cannot reach the load, which invites re-hooking a stretched spring

- At 17.3 N·m the spring stretches 34.6 N ÷ 0.4 N/mm = **87 mm**. The turnbuckle has about 75 mm.
- Even the 3,050 g start needs 30 ÷ 0.4 = 75 mm, before any play, twist or slack in the line. Allow 85 to 105 mm.
- A spring with built-in starting tension needs less. That value is unverified, because the shop page refused us.
- A beginner who runs out of thread will pull the spring by hand and hook it on.
- **Fix:** end the line in a long threaded rod through the post, held by a nut, with at least 130 mm of thread. Add the rule: "Never hook or unhook a stretched spring."

### 3. The jammed-line advice loosens the part that holds the load

- The page says to back off the clamp that holds the post. The post is then loose, with up to 35 N and 1.5 J behind it, and a hand on it.
- **Fix:** forbid loosening any post, clamp or hook under load. The nut on the threaded rod in point 2 gives a second, gradual way to let go.

### 4. Part A spins the input lever with the cover off

- Step 5 fits the input lever. Step 6 then says to turn the output 20 times by hand. That is 300 turns of a 130 mm bar near the operator.
- By hand, at one output turn in 2 seconds: 7.5 input turns per second, a tip speed of 6.1 m/s and about 0.5 J.
- With the input stop pins in, it cannot turn at all. The page never says when to remove them.
- **Fix:** input lever and its pins **off** before any turning of the output. Say the same in part B, step 8, and part C, step 8.

### 5. The side pull can pass for shaft twist

- One line pulls the lever sideways with 35 N. The shaft sits only 11.1 mm deep in a loose socket ([drawing REV-21-2104](https://revrobotics.com/content/docs/REV-21-2104-DR.pdf)), so it can lean. A pointer on one side reads leaning as turning.
- The page expects 17.5 mrad of hexagon play. That is a gap of about 2 × 0.00875 × 3.64 = 0.064 mm across the flats.
- Possible lean, side to side: 0.064 ÷ 11.1 = 5.8 mrad. Over the 40 mm between pointers N and F: 0.23 mm, which reads as 2.3 mrad, or **1.15 mrad after halving**.

| Shaft | Expected twist | False twist, up to | Error |
|---|---:|---:|---:|
| Aluminium | 8.6 mrad | 1.15 | 13 % |
| Steel, same gap | 2.9 mrad | 1.15 | 40 % |
| Steel, bar 0.10 mm under size | 2.9 mrad | 1.8 | 63 % |

- The page claims ±0.23 mrad. Good steel could read 4 to 4.7 and fail the 3.5 limit. The page would then blame a slipped collar or "not steel".
- These are upper limits. The end screw and the torque itself may centre the shaft. Nobody has measured it. Confidence: medium.
- **Fix:** repeat every F, N and H reading with the pointers on the opposite side of the shaft, and average. Leaning then cancels and turning does not. Alternatively, pull both ends of a double lever equally in opposite directions.

### 6. A scale switched on under load can hide the load

- Scales switch themselves off. One maker's manual gives 4 minutes, and uses the same key for "on" and "zero" ([HS series manual](https://cdn.shopify.com/s/files/1/1453/4146/files/HS_Manual.pdf), sections "Keyboard layout" and "Auto off").
- That manual lists a starting zero range of ±10 % (error 4). If this means capacity, a 50 kg scale could zero away 5 kg. **That is more than our whole 3.5 kg load.** The page offers a 50 kg scale as the cheap choice.
- Our reading of "10 %" is an interpretation, and other scales will differ.
- The page covers a dead display only while making safe, not in the middle of a test.
- **Fix:** switch auto-off off, or use another scale. Never press on, zero or tare with a line tight. If a display goes blank, slacken everything, zero, and repeat the run.

## Should fix

1. **Put the spring under the cover.** It holds nearly all the energy, yet the page covers only the gear and levers.
2. **Give the safety cord a length.** If it goes tight during a pass, the spring stops working and the load jumps. It should stay slack to about 110 mm of stretch and catch before the spring's limit.
3. **Specify the lines.** No cord, hook or shackle is listed. Use steel wire or chain and closed shackles, rated well above 60 N. Stretchy rope stores energy.
4. **Lower the scale B limit from 2,000 g to 1,600 g.** If the output lever rests on a pin, scale A sees nothing. Then 2,000 g gives 1.96 × 15 = 29 N·m before friction. The highest expected reading is 1,386 g. Friction at the 5.3 N·m fail mark gives 1,536 g.
5. **Take the output lever off for part A, step 5.** If it touches a pin, a 2.7 kg pull gives 2.65 × 15 = 40 N·m before friction.
6. **Part C cannot use six flats.** One flat is 60°, or 2.5 input turns. The input lever then points the wrong way, and its key fits only one way. Use 120° steps (5 whole turns), or add a second post opposite.
7. **Three positions a third of a turn apart are not fully independent.** The input returns to the same angle each time, so the same input tooth position is sampled. Say so.
8. **"Move the lever to the next flat" is unclear.** Moving only the lever tests the same teeth again. The gear must turn 60° too.
9. **A 40 mm free shaft cannot carry collars 40 mm apart plus a lever.** Use 20 mm spacing. Steel twist is then only about 1.5 mrad, so point 5 above matters even more.
10. **The steel bar needs a threaded #10-32 hole in its end.** The kit's own shaft is sold tapped ([kit page](https://www.revrobotics.com/rev-25-2109/)). The parts list shows plain bar. Without the screw nothing holds the shaft in the socket. Ask a machine shop.
11. **Say which way round the scales go.** The hook must face the lever. Reversed, the scale also reads its own drag on the board. For a 150 g scale and a friction coefficient of 0.2 (both assumed) that is 30 g, against the 41 g being measured.
12. **Magnetic bases need steel.** The input stage is aluminium ([drawing REV-21-2106](https://revrobotics.com/content/docs/REV-21-2106-DR.pdf)), and the page does not name the rail material. Specify steel rails or clamp the indicators.
13. **Use the 3 % check only at 10 and 17.3 N·m.** At 2 N·m, 10 g scales alone give about 0.11 N·m, or 5 %. A correct rig would fail.
14. **Slow the film passes to a minute or more.** Scales may average their reading (unverified for these models). Lag lowers the raising value and lifts the lowering value, so friction looks too small.

## Wrong numbers

| Page says | Should be | Why |
|---|---|---|
| Highest load 17.3 N·m in part C | 19.6 N·m | Must fix 1 |
| Spring energy 1.5 J at most | 39.2² ÷ 800 = 1.9 J as written; 1.5 J after the fix | Same |
| Turnbuckle, about 75 mm | 130 mm of thread | Must fix 2 |
| Shaft twist ±0.23 mrad | Up to 1.15 to 1.8 more, all in one direction | Must fix 5 |
| Friction ±0.11 N·m, six flats | 2.67 × 0.1 ÷ √3 = 0.15; about 0.16 in all | Three usable positions; the 10 % spread is the page's assumption |
| Friction at 17.3 N·m, ± 0.25 in the results table | ± 0.3 | The page's rule of twice the sum |
| About $430 | More | It prices two 10 g scales, which the page itself calls too coarse for part A |

## Checked and found right

- Energy without the spring (0.2 J) and lever stress (17 MPa).
- Shaft stiffness: 1,239, 3,651 and 5,933 N·m/rad alone; 701, 1,119 and 1,269 with the gear.
- Every scale B value in part C, the friction formula, and the trial that returns 0.119 and 0.61.
- REV's 290, 240 and 250 N·m. They are still-load results, not working limits, as the page says.
- The make-safe order. Slackening the output first removes the source of the load.
- **Supply back-feeding and electrical fire do not apply:** no motor, drive, battery or supply is connected. Keep it so. A fitted motor would be turned at 15 times the output speed and could feed a drive.

## One failure at a time

| What fails | What happens | Covered? |
|---|---|---|
| Input line, part C | The gear turns backwards and the input lever hits its pin with up to about 0.6 J. The output line stays loaded | Yes, if pins and cover are on. Add: the line is still tight |
| Output line or hook | The spring lets go of up to 1.9 J | Only with must fix 1 and should fix 1 to 3 |
| Input lock, part B | About 0.2 J | Yes |
| Scale A blank or zeroed under load | Load unknown | No: must fix 6 |
| Lever resting on a pin | One scale no longer shows the gear's load | No: should fix 4 and 5 |

## Not checked

The spring's load limit, the hub's torque limit, the collars' grip and the rounded hexagon's true stiffness are all unverified. Shop prices were not rechecked, apart from the kit ($36) and the indicator set ($47.95).
