.PHONY: check
check:
	@echo "== host/tests/run_all.py"; python3 host/tests/run_all.py || exit 1
	@for s in sim/*/run.py; do echo "== $$s"; python3 $$s || exit 1; done
	@echo "== sim/14_closed_loop/host_demo.py"; python3 sim/14_closed_loop/host_demo.py || exit 1
	@echo "== sim/24_battery_path/reverse.py"; python3 sim/24_battery_path/reverse.py || exit 1
	@for s in sim/*/dual.py; do echo "== $$s (the lesson redone on the two-channel board)"; python3 $$s || exit 1; done
	@for s in $(filter-out fpga/dual/tests/test_build_pins.py,$(wildcard fpga/dual/tests/test_*.py)); do echo "== $$s"; python3 $$s; rc=$$?; \
	  if [ $$rc -eq 2 ]; then echo "FAIL: $$s was NOT RUN (Verilator or a file it needs is missing; it says which). Not run is not a pass."; exit 1; \
	  elif [ $$rc -ne 0 ]; then exit 1; fi; done
	@echo "== board/dual/bringup_check.py"; python3 board/dual/bringup_check.py || exit 1
	@echo "== board/dual/test_regression_report.py"; python3 board/dual/test_regression_report.py || exit 1
	@echo "== board/dual/test_power_entry.py"; python3 board/dual/test_power_entry.py || exit 1
	@echo "== board/dual/fields/test_dc.py"; python3 board/dual/fields/test_dc.py || exit 1
	@for s in board/dual/fields/test_magnetic.py board/dual/fields/test_eddy.py board/dual/fields/test_sharing.py board/dual/fields/test_driver_port.py board/dual/fields/test_clock_edge.py board/dual/fields/test_contact.py board/dual/fields/test_coupling.py board/dual/fields/process.py board/dual/fields/test_spatial.py; do echo "== $$s"; python3 $$s || exit 1; done
	@echo "== board/dual/fixture.py"; python3 board/dual/fixture.py || exit 1
	@echo "== board/dual/bom.py (every part's rating against its net, and the parts list)"; python3 board/dual/bom.py || exit 1
	@echo "== fpga/dual/test_motion.py"; python3 fpga/dual/test_motion.py || exit 1
	@echo "== fpga/dual/test_cst.py (the module's top, its PLL and its pin file; about 20 seconds)"; python3 fpga/dual/test_cst.py || exit 1
	@echo "== fpga/dual/test_mul_dsp.py (the multiplier blocks' self-check, and the refusal to run when one is wrong)"; python3 fpga/dual/test_mul_dsp.py || exit 1
	@echo "== fpga/dual/build.py (place, route, timing, pins, the file to load; about five minutes)"; python3 fpga/dual/build.py; rc=$$?; \
	  if [ $$rc -eq 2 ]; then echo "FAIL: fpga/dual/build.py was NOT RUN: nextpnr or apicula is not installed (its first lines say where it looks). Not run is not a pass."; exit 1; \
	  elif [ $$rc -ne 0 ]; then exit 1; fi
	@echo "== fpga/dual/file_integrity.py"; python3 fpga/dual/file_integrity.py || exit 1
	@echo "== fpga/dual/tests/test_build_pins.py"; python3 fpga/dual/tests/test_build_pins.py || exit 1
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
