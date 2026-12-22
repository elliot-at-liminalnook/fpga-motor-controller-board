# Build the runner and the smoke adapter into ../build/bench (git-ignored).
O := ../build/bench
CXXFLAGS := -std=c++17 -O2 -ffp-contract=off -Wall -Wextra -Wno-misleading-indentation
CFLAGS := -std=c11 -O2 -ffp-contract=off -Wall -Wextra
all: $(O)/bm_run $(O)/smoke.so
$(O)/bm_run: runner.cpp plant.hpp json.hpp bm_api.h bm_ext.h bm_sup.h | $(O)
	g++ $(CXXFLAGS) runner.cpp -o $@ -ldl
$(O)/smoke.so: smoke_adapter.c bm_api.h | $(O)
	gcc $(CFLAGS) -shared -fPIC -fvisibility=default smoke_adapter.c -o $@ -lm
$(O):
	mkdir -p $@
.PHONY: all
