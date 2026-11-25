.PHONY: check
check:
	@for s in sim/*/run.py; do echo "== $$s"; python3 $$s || exit 1; done
	@for s in docs/reference/*/verify.py; do echo "== $$s"; python3 -I $$s || exit 1; done
	@echo "All checks passed."
