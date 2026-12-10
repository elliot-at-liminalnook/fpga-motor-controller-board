.PHONY: check
check:
	@for s in sim/*/run.py; do echo "== $$s"; python3 $$s || exit 1; done
	@echo "== fpga/dual/test_motion.py"; python3 fpga/dual/test_motion.py || exit 1
	@echo "== fpga/dual/test_cst.py (the module's top, its PLL and its pin file; about 20 seconds)"; python3 fpga/dual/test_cst.py || exit 1
	@echo "== sim/16_identify/quantization.py"; python3 sim/16_identify/quantization.py || exit 1
	@for s in docs/reference/*/verify.py; do echo "== $$s"; python3 -I $$s || exit 1; done
	@for s in board/*/check.py; do echo "== $$s"; python3 $$s || exit 1; done
	@for s in board/*/budget.py; do echo "== $$s"; python3 $$s || exit 1; done
	@for s in docs/research/*.py; do echo "== $$s"; python3 $$s || exit 1; done
	@echo "== tools/router/test_negotiate.py"; python3 tools/router/test_negotiate.py || exit 1
	@echo "== tools/router/cases.py"; python3 tools/router/cases.py || exit 1
	@echo "== board/channel/planted_sums.py (a planted fault for every line of blocks.py; about a minute)"; python3 board/channel/planted_sums.py || exit 1
	@echo "== board/channel/test_audit.py (the fixes of the 2026-12-06 audit, each undone in a copy and shown to fail)"; python3 board/channel/test_audit.py || exit 1
	@for s in board/*/planted.py; do echo "== $$s (plants a fault for every check; about twelve minutes)"; python3 $$s || exit 1; done
	@echo "All checks passed."
