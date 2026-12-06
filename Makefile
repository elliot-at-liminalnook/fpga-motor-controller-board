.PHONY: check
check:
	@for s in sim/*/run.py; do echo "== $$s"; python3 $$s || exit 1; done
	@for s in docs/reference/*/verify.py; do echo "== $$s"; python3 -I $$s || exit 1; done
	@for s in board/*/check.py; do echo "== $$s"; python3 $$s || exit 1; done
	@for s in board/*/budget.py; do echo "== $$s"; python3 $$s || exit 1; done
	@for s in docs/research/*.py; do echo "== $$s"; python3 $$s || exit 1; done
	@echo "== tools/router/test_negotiate.py"; python3 tools/router/test_negotiate.py || exit 1
	@for s in board/*/planted.py; do echo "== $$s (plants a fault for every check; about twelve minutes)"; python3 $$s || exit 1; done
	@echo "All checks passed."
