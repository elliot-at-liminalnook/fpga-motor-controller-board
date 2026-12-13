#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
# Readback remains available even if a numerical dependency has gone missing.
case " $* " in
    *" --report "*|*" --summary "*|*" --help "*) ;;
    *) source "$here/../geometry_env.sh" ;;
esac
exec nice -n 12 python3 -B -u "$here/suite.py" "$@"
