# Motor controller engineering

**Revision E checkpoint.** Read the [recommendation](docs/rev-e/FINDINGS.md), [handover](reve/HANDOVER.md) and [unresolved gates](docs/rev-e/VERIFICATION.md). Preserve the three independent responsibilities and the adverse evidence. Use the [reproduction guide](reve/README.md) to check results. The historical research windows grant no continuing authority. Always distinguish warnings observed in a replay from actual simulated interruptions and hardware measurements.

Start with [Revision E](REV-E-PLAN.md), [status](STATUS.md), [vision](PRODUCT-VISION.md) and [requirements](REQUIREMENTS.md). Preserve the [D handover](revd/HANDOVER.md), [Revision C study](REV-C-PLAN.md), [rebuild and evidence](revc/README.md) and [B handover](board/rev-b/HANDOVER.md). Use [verification](VERIFICATION.md) for release gates. The process and tool rules in [CLAUDE.md](CLAUDE.md) also apply.

**The owner authorized Revision E controller research, architecture, digital models, software and offline simulation.** Preserve A through D at `a16aeba`, including C at `f8a0dd4`. Work in this thread in `reve` and `docs/rev-e`. No PCB development, fabrication, purchases, external distribution, programming devices or powered hardware work. Respect the fixed end time in the plan.

Keep the universal controller usable independently. Its examples exercise complete mechanisms. Its lab models hidden physical state, injects faults and scores outcomes. Neither may supply information a real controller could not acquire. Count time from physical event through measurement to applied action. An estimate is never an independent limit or a measurement. Require separate evidence for startup, fault response, residual motion and load support.

Keep the ten manipulation tasks and failure cases. A commissioning pass is a prediction. Evaluate it against independently computed outcomes and report unsafe acceptances, refused good assemblies and unidentified defects separately. Keep actual dimensions and future events out of deployed controller inputs. Draw fresh device lots for selection and final evaluation. Never translate synthetic yields into claims about human builders.

Engineering conservatism must be traceable to a requirement, physical constraint or credible failure scenario. Every significant cost, complexity or performance penalty should have a documented justification. Prefer measured evidence over speculative margins, and distinguish protection against a fault from continuous operation during that fault.

- Protection first. Prioritize predictable operation, useful robotics performance and precise responsive interaction. Maximum rpm is secondary. Compare price and weight across the installed system.
- Mark owner requirements, proposals, estimates, device limits, simulation and measurements separately. Record implied assumptions and failure consequences. Never claim measured torque from current alone or infer unpowered holding from powered control.
- Read [the audit](docs/rev-b/AUDIT.md) before reusing a block. Preserve the [A baseline](docs/rev-b/BASELINE.md), source, tests, known failures, archive and third-party licenses. Do not overwrite its outputs, change A's default build or quietly weaken acceptance. The single-channel and VESC reference designs remain historical.
- Keep previous studies frozen. Do not place new checks under A's Makefile wildcards. Use `python3 -B -c 'from revc.check import documents; documents()'` for older documentation without running B simulations. Check both documentation and engineering outputs. Keep generated tables reproducible. Record input revision, methods, tolerances, skipped tests and unresolved cases.
- Use open-source tools. Vet source, authenticity, dependencies and compatibility before installing. Run heavy jobs serially on this shared workstation. Preserve owner edits and unrelated sessions. Prefer independent calculations, manufacturer sources for parts, fault injection and explicit validation gates.
- Record new owner direction in the root decision and requirement records, update status and preserve the affected tests. Keep the review page consistent with the analysis. No release by implication.
- Use [the integrated FPGA, circuit and motor test plan](ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine). Preserve independent pin and polarity checks, a list of simulated shortcuts and permanent fault injections whenever the board, logic or motor interface changes. Keep C models and test results in revc and docs/rev-c. Separate the executed logic from modeled interfaces. Never label an untested connection as verified.

## Technical writing

Apply these principles to all new and revised technical documentation, including generated reports, design notes, test summaries and handovers.

1. **Lead with the conclusion.** Open each document and section with the answer or decision. Follow it with the evidence.
2. **Be specific.** Name the component, test or revision. Give numbers, units, conditions and a baseline when they help the reader judge a result.
3. **Write for one reader.** Assume a robotics builder learning power electronics unless the document has a different audience. Define unfamiliar terms and acronyms on first use.
4. **Make one point at a time.** Give each sentence one job. Split a paragraph if it takes more than one line to summarize its main idea.
5. **Use active voice.** Name the person, circuit, program or test responsible for the action.
6. **Cut what the reader won’t miss.** Remove filler, repetition and vague qualifiers. Keep the evidence and limits needed to interpret the result.
7. **State uncertainty once and precisely.** Say what the evidence establishes, what remains unknown and which test or measurement would resolve it.
8. **Explain why each finding matters.** Connect it to a design choice, a consequence for the robot or a recommended next action.
9. **Keep terminology consistent.** Use one name for each concept across prose, diagrams, tables and code references.
10. **Make the document easy to scan.** Use headings that state findings, tables for comparisons and numbered steps for procedures.
