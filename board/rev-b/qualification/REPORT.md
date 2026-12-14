# The component report covers every fitted part and every exclusion

**Keep Revision B on engineering hold.** A matched part number identifies what to inspect. A matched placement says the exporter preserved it. The board can still fail in assembly, during operation or after loss of power. Use the [checkpoint record](../HANDOVER.md) to identify the relevant board and archive.

## Find an answer for one part

Open `qualification/index.html` after extracting the local checkpoint. It runs offline. Start with a reference such as U2402, an exact ordering code including its packaging suffix, a connected signal or a risk group. Select the individual placement before reading the checks. A resistor can be lightly loaded in one circuit and critical to shutdown in another.

1. **Check the exact component.** Read the full order code, package and rating conditions. The manufacturer links identify the document, revision and location. The evidence table records the source hash where retained. A web observation without the original file cannot establish the same provenance.
2. **Compare the connections and physical fit.** Read each pin and the view used for the comparison. Follow the measurement tables for the actual copper, mask, paste and drill data. A drawing example does not specify a manufacturer's complete process capability.
3. **Read the individual circuit use.** Compare the load, fault and temperature entries with the stated part conditions. Some entries are partial or unverified. Absolute maximum ratings describe limits. They give no assurance of ordinary performance there.
4. **Use the next action to close a gap.** Check the stated uncertainty, the other parts on the same circuit and any required physical measurements. Do not infer a failure rate from the number of components affected by a shared issue.

## Match the population to this revision

The `e631886711e3` board has 1,177 positions. The manufacturing assembly includes 1,130 fitted components. R2304, an optional bus termination, makes 1,131 orderable positions. It has no paste in the default assembly. Fourteen wire terminals and twelve test points appear in the circuit as non-orderable features. Twenty mechanical holes appear only on the board.

The 145 manufacturer and ordering-code pairs include 81 small passive codes, 37 Texas Instruments codes and 27 other device codes. The program compares the set of pairs with the source register before grouping positions. It stops if two makers share a bare code. The external module, mating cable assemblies, cooling, power and mechanical load support still require separate integration.

### Why 148 original identifiers became 145 order codes

**The [original count](README.md#initial-inventory-december-14) included two board features.** At commit `dde19b0` there were 146 orderable codes and 1,149 electrical references. At board `e631886711e3` there are 145 orderable codes and 1,157 electrical references. Subtract the same 26 wire and test lands from either population. Neither count includes the 20 mounting holes.

The [3.3 V supply change](LOGIC.md) added C910, C911, R906–R910 and U903. All previous references remain. Seven use different order codes. C908 also changed function to a supply bypass. Three order codes entered the list and four left it because other positions reuse several parts.

| Reference | Original order code | Reviewed order code |
|---|---|---|
| C907 | CC0805KKX7R6BB475 | CC0805KKX7R7BB106 |
| C908 | CC0603CRNPO9BN6R8 | CC0603KRX7R9BB104 |
| C909 | CC0805KKX7R7BB106 | CC1210KKX7R8BB226 |
| L902 | SRP4020TA-2R2M | SRP4020TA-R47M |
| R903 | RT0603BRD07448KL | RT0603BRD0756K2L |
| R904 | RT0603BRD07100KL | RT0603BRD0710K2L |
| U902 | TLV62569PDDCR | TPS628303KRZER |

This comparison uses the reference, function, manufacturer and full part number in each earlier schematic instance and the checked drawing index in the manufacturing ZIP. Use the archive's assembly list for quantities.

### The searchable report and its tables share a single inventory

| File under `qualification/` | Use it to check |
|---|---|
| SUMMARY.md | Key decisions, outstanding risks and the source and archive hashes |
| parts.csv | Each complete order code, count, use sites and least complete status in each category |
| positions.csv | Every action, exclusion, rotation, position, drawing label and fitted quantity |
| checks.csv | All 19 questions for each of 1,131 placements, or 21,489 separate decisions |
| uses.csv | Each installed function, signals, operating duty, stresses and next action |
| pins.csv and pads.csv | Symbol contact, physical pad, role, net, intentional open, mechanical pad and exposed copper |
| coverage.csv | Number of positions and codes at each status, separately for every question |
| thermal.csv | Modeled heating and cooling assumptions by position |
| sources.csv | Maker documents by code, version, locator, link and retained hash |
| fabrication.json | Independent comparison against this exact ZIP |
| manifest.json | Input and output file hashes, record counts and board identity |

The summary and per-position entries distinguish **verified within scope**, **partial**, **discrepancy**, **unverified** and **N/A**. Each open item has a reason and a next action. Critical, high and review are triage priorities. They are independent of whether a check passed. A discrepancy may be a model disagreement or a conditional limit exceeded in a trial. The details distinguish either case from a confirmed design error.

## Rebuild from the retained sources

Run inside `board/rev-b`. Use the [checked local environment](../independent/README.md#dependencies-and-credit), KiCad with its matching Python bindings, ngspice, the [manufacturer documents](../datasheet-log.md) and [passive files](../passives.md). The full workflow needs the local project history for the earlier feed comparison and the checked-in routing records. It does not download packages, fetch data sheets or authorize manufacturing. Rerun on an otherwise idle workstation. Solvers run one at a time.

~~~sh
python3 -B qualification/rebuild.py --list
nice -n 12 python3 -B qualification/rebuild.py
~~~

The [stage file](rebuild-steps.json) gives the exact sequence. The [runner](rebuild.py) reads the saved schematic and checks the circuit against its netlist. It reconstructs the generator placement list without saving the design. It checks the routed board and then the independent archive export. Each step records its command, result, finish time, elapsed seconds and relevant hashes in `out/qualification/workflow-*.jsonl`.

**Verify the retained ZIPs before regenerating working files.** The `board` stage leaves the KiCad design intact but rewrites the exported netlist and copper cache. Timestamps alone can change file hashes. Rebuild the dependent studies after refreshing those inputs. An older review stays readable with the standalone reader even if the working files have changed.

| Stage | Evidence |
|---|---|
| board | Schematic, rules, programmed placement against board, inventory, parts, assembly and independent fit |
| supply and metering | Local rails, reset, cutoff, current, temperature-dependent calibration and contact loading |
| planes and brakes | Routed copper, returns, current division, brake energy and capacitor duty |
| signals | Ethernet, clock and sensor coupling, including signed temperature response |
| loops and edges | Switching, return current, gate behavior, detector loading and numerical failures |
| independent | Thermal comparisons, formal properties, motor cases, mutation, sensitivity and circuit comparisons |
| sites | Six switching locations, failed components, late interruption and model resolution |
| package | Assembly fixtures, schematic, plots, positions, rule checks, local manufacturing ZIP and source readback |
| readback | Extracted source, independent fabrication checks, artwork measurements, audit, regenerated comparison and outer package |

**An unresolved comparison still returns a failing exit code.** The workflow records disagreements, failed executions, unsupported and skipped independent tests. It can finish a held review despite an unresolved secondary result. A missing or stale record cannot serve as current evidence. All required primary steps must succeed except the specifically recognized incomplete fault-detector solve on this PCB. The runner verifies the board, failure names, fresh table and all 32 case dispositions before proceeding after that failure. It still returns failure. A changed failure set requires a new engineering review.

## Recheck a specific ZIP

**For a portable file check, use the [standalone reader](../manufacturing/README.md#check-the-sealed-files-without-rebuilding).** It matches the embedded viewer data to the tables and assembly files without relying on installed design software. The full check below also reconstructs the report using the retained sources.

After the input stages, `python3 -B qualification/rebuild.py --from-stage package` exports a new file. To retain an existing export, set `ZIP` to the absolute path of the manufacturing review ZIP, then use the first command below. Never pass the outer checkpoint or a Revision A file in its place.

~~~sh
nice -n 12 python3 -B qualification/rebuild.py --from-stage readback --archive "$ZIP"
~~~

The readback step refreshes results and can produce a new outer archive. For **verification without replacing results**, set `BUNDLE` to the absolute path of the associated outer ZIP and run the following command from the repository root.

~~~sh
python3 -B docs/rev-b/check.py --revb-archive "$ZIP" --revb-checkpoint "$BUNDLE"
~~~

Omit `--revb-checkpoint` and its path to verify only the component report and read existing secondary results. The [bundle checker](../manufacturing/checkpoint.py) compares the extracted files with current evidence and the unchanged manufacturing ZIP. It also checks every comparison's board identity and the upstream license files.

The [report program](report.py) writes `out/qualification/report-<first 12 digits of ZIP SHA-256>`. Its `--live` option is only a draft. The required final command uses `--archive`, followed by a separate `--verify` call that reconstructs the records. A self-consistent set of file checksums alone cannot substitute for this comparison.
