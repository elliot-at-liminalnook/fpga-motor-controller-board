# Motor controller engineering

Start with [status](STATUS.md), [vision](PRODUCT-VISION.md), [owner review](DECISIONS.md#owner-review) and [architecture](ARCHITECTURE.md). Use [requirements](REQUIREMENTS.md) for scope and units, [verification](VERIFICATION.md) for evidence and [the next plan](REV-B-PLAN.md) for sequencing. The root documents supersede older product guidance. The process and tool rules in [CLAUDE.md](CLAUDE.md) apply alongside this file.

**Revision B engineering implementation is authorized.** Proceed autonomously under REV-B-PLAN.md using explicit provisional inputs. A is a frozen reference on engineering hold. No fabrication, purchases, external distribution, programming or powered hardware work. A new authorization is required for physical work.

Engineering conservatism must be traceable to a requirement, physical constraint or credible failure scenario. Every significant cost, complexity or performance penalty should have a documented justification. Prefer measured evidence over speculative margins, and distinguish protection against a fault from continuous operation during that fault.

- Protection first. Prioritize predictable operation, useful robotics performance and precise responsive interaction. Maximum rpm is secondary. Compare price and weight across the installed system.
- Mark owner requirements, proposals, estimates, device limits, simulation and measurements separately. Record implied assumptions and failure consequences. Never claim measured torque from current alone or infer unpowered holding from powered control.
- Read [the audit](docs/rev-b/AUDIT.md) before reusing a block. Preserve the [A baseline](docs/rev-b/BASELINE.md), source, tests, known failures, archive and third-party licenses. Do not overwrite its outputs, change A's default build or quietly weaken acceptance. The single-channel and VESC reference designs remain historical.
- Keep B planning analyses and assumptions in docs/rev-b. Do not place new checks under A's Makefile wildcards. Run `python3 -B docs/rev-b/check.py` after changes. Check both documentation and engineering outputs. Keep generated tables reproducible. Record input revision, methods, tolerances, skipped tests and unresolved cases.
- Use open-source tools. Vet source, authenticity, dependencies and compatibility before installing. Run heavy jobs serially on this shared workstation. Preserve owner edits and unrelated sessions. Prefer independent calculations, manufacturer sources for parts, fault injection and explicit validation gates.
- Record new owner direction in the root decision and requirement records, update status and preserve the affected tests. Keep the review page consistent with the analysis. No release by implication.
